"""Biến thể mặc định tắt (TIEU_CHI.md mục 5, TIEU_CHI_GD2.md mục 5); không đổi hành vi của class cũ."""
import logging

import numpy as np

from arbiter import GlobalArbiterARIMAChecking
from global_arbiter import MilpGlobalArbiter
from simulator import clock

from experiments.peak_correction.adaptive import MODELS


class PressureRelease(GlobalArbiterARIMAChecking):
    """Chỉ phần trả máy của AdaptivePressure: thừa bộ nhớ liên tục 600 s và ILP không đòi giảm thì trả 1 máy.
    Không có nhánh tăng máy khi bộ nhớ > 80%."""

    def __init__(self, cluster, overheads):
        super().__init__(cluster, overheads)
        self.low_since = {}

    def scale(self, model_endpoint):
        name = model_endpoint.model_name
        if name in MODELS:
            utilization = self.memory_utilization(model_endpoint)
            ready, pending = model_endpoint.instance_counts()
            spare = (not pending and ready > model_endpoint.min_instances and utilization is not None
                     and utilization * ready / (ready - 1) < 0.55)
            now = clock()
            if not spare:
                self.low_since.pop(name, None)
            elif name not in self.low_since:
                self.low_since[name] = now
            if (spare and self._can_scale(model_endpoint) and self.changes.get(name, 0) >= 0
                    and now - self.low_since[name] >= 600):
                if self._scale_down(model_endpoint, "request"):
                    self.low_since[name] = now
                    self.log_state(model_endpoint, utilization)
                    return
        super().scale(model_endpoint)


class RisingForecast(MilpGlobalArbiter):
    """Biên quantile chỉ cộng khi dự báo giờ tới (trung bình theo phút) > tải IW trung bình giờ vừa qua;
    lịch sử sai số chỉ nhận các giờ đã gắn nhãn tăng."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.peak_correction != "quantile":
            raise ValueError("RisingForecast requires peak_correction=quantile")
        self.pred_sum = {}

    def predict_hour(self, region_id, model_name, cur_time):
        df = super().predict_hour(region_id, model_name, cur_time)
        start = int(cur_time // 60)
        # Cùng chuỗi ILP dùng: điền 0 cho đủ 60 phút.
        minutes = range(start * 60, start * 60 + 3600, 60)
        self.pred_sum[(region_id, model_name, start)] = float(
            df.set_index("Time")["Predicted"].reindex(minutes, fill_value=0).sum())
        return df

    def _rising(self, start_minute, model, region):
        if start_minute < 60:
            return False, None, None
        regions = list(self.region_routers) if region is None else [region]
        pred = sum(self.pred_sum.get((r, model, start_minute), 0.0) for r in regions) / 60
        observed = [self.observed.get((r, model), {}) for r in regions]
        past = sum(s.get(m, 0.0) for s in observed for m in range(start_minute - 60, start_minute)) / 60
        return pred > past, pred, past

    def _ilp_peak(self, start_minute, model, region, raw_peak, niw_buffer):
        key = (region, model)
        rising, pred_mean, past_mean = self._rising(start_minute, model, region)
        previous = self.previous_raw_peak.get(key)
        errors = self.peak_errors[key]
        if previous is not None and previous[0] == start_minute - 60 and previous[0] >= 60 and previous[2]:
            actual_peak = self._observed_iw_peak(previous[0], model, region, self.peak_target_minutes)
            errors.append((previous[0], actual_peak - previous[1]))
        while errors and errors[0][0] < start_minute - 60 * self.peak_history_hours:
            errors.popleft()
        self.previous_raw_peak[key] = (start_minute, raw_peak, rising)
        sample_count = len(errors)
        margin = 0.0
        if rising and sample_count >= self.peak_min_samples:
            margin = max(0.0, float(np.quantile([e for _, e in errors], self.peak_quantile)))
            margin *= self.peak_margin_scale.get(model, 1.0)
        corrected = raw_peak + margin
        target = corrected + niw_buffer
        self.ilp_peak_log.append({
            "hour": start_minute // 60, "start_minute": start_minute, "model": model,
            "region": "global" if region is None else region, "actual_iw_peak_tpm": None,
            "correction": "rising", "history_samples": sample_count,
            "raw_iw_peak_tpm": raw_peak, "margin_tpm": margin, "corrected_iw_peak_tpm": corrected,
            "niw_buffer_tpm": niw_buffer, "ilp_demand_tpm": target,
            "rising": rising, "pred_mean_tpm": pred_mean, "past_mean_tpm": past_mean,
        })
        return target


FLOOR = 2   # sàn số máy của một endpoint (MIN_DEPLOYMENT_INSTANCES)


class MemoryRules(GlobalArbiterARIMAChecking):
    """GĐ2 (TIEU_CHI_GD2.md mục 5): luật bộ nhớ của AdaptivePressure cho Bloom và Llama-2, ngưỡng giữ nguyên.
    Tăng: bộ nhớ > 80%, ILP hết phần tăng (δ ≤ 0), không có máy đang khởi động, hết cooldown, dưới trần.
    Trả: thừa liên tục ≥ 600 s (không có máy đang khởi động, ready > sàn, util·ready/(ready−1) < 0,55) và δ ≥ 0.
    Còn lại chuyển cho LT-UA gốc. Mỗi lần luật kích hoạt ghi
    MEMRULE,<giây>,<vùng>,<mô hình>,<up|down|up_fail>,<lý do>,<bộ nhớ>,<ready>,<pending>,<δ>
    (up_fail: luật đòi tăng mà không tăng được; tối đa 1 dòng/phút/endpoint/lý do)."""
    UP_UTIL, SPARE_UTIL, SPARE_SECONDS = 0.8, 0.55, 600

    def __init__(self, cluster, overheads):
        super().__init__(cluster, overheads)
        self.low_since = {}
        self._fail_minute = {}

    def _memrule(self, endpoint, action, reason, utilization, ready, pending, delta):
        if action == "up_fail":
            key, minute = (endpoint.model_name, reason), int(clock() // 60)
            if self._fail_minute.get(key) == minute:
                return
            self._fail_minute[key] = minute
        region = getattr(getattr(self.cluster, "region", None), "region_name", "?")
        logging.info(f"MEMRULE,{clock()},{region},{endpoint.model_name},{action},{reason},"
                     f"{utilization},{ready},{pending},{delta}")

    def scale(self, model_endpoint):
        name = model_endpoint.model_name
        if name in MODELS:
            utilization = self.memory_utilization(model_endpoint)
            ready, pending = model_endpoint.instance_counts()
            floor = max(FLOOR, model_endpoint.min_instances)
            spare = (not pending and ready > floor and utilization is not None
                     and utilization * ready / (ready - 1) < self.SPARE_UTIL)
            now = clock()
            if not spare:
                self.low_since.pop(name, None)
            elif name not in self.low_since:
                self.low_since[name] = now
            delta = self.changes.get(name, 0)
            if self._can_scale(model_endpoint) and not pending:
                if utilization is not None and utilization > self.UP_UTIL and delta <= 0:
                    cap = model_endpoint.max_instances
                    if cap is not None and ready >= cap:
                        self._memrule(model_endpoint, "up_fail", "tran", utilization, ready, pending, delta)
                    elif self._scale_up(model_endpoint, "request"):
                        self._memrule(model_endpoint, "up", "bo_nho_tren_80", utilization, ready, pending, delta)
                        self.log_state(model_endpoint, utilization)
                        return
                    else:
                        self._memrule(model_endpoint, "up_fail", "khong_cap_duoc_may", utilization, ready, pending,
                                      delta)
                if spare and delta >= 0 and now - self.low_since[name] >= self.SPARE_SECONDS:
                    if self._scale_down(model_endpoint, "request"):
                        self.low_since[name] = now
                        self._memrule(model_endpoint, "down", "thua_600s", utilization, ready, pending, delta)
                        self.log_state(model_endpoint, utilization)
                        return
        super().scale(model_endpoint)
