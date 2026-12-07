"""F1 (TIEU_CHI_NIW.md): chuyển vùng NIW kiểu admit_paced cho một tập mô hình chọn được.
Mỗi mô hình trong `models` chạy đúng luật paced của batch_admission.BatchAdmissionRouter (nhịp 3 s, đầu hàng đợi đã chờ
≥ 30 s, bộ nhớ vùng nguồn ≥ 60%, vùng đích < 50% và không có NIW tại chỗ sẵn sàng, tối đa 1 gửi mỗi vùng nguồn và 1 nhận mỗi
vùng đích) với giới hạn gửi/nhận tính RIÊNG từng mô hình, nên việc thêm mô hình không đổi quyết định của các mô hình còn lại.
Mặc định models=("bloom-176b",) giống hệt admit_paced của lead. Không dùng giờ trong ngày hay mốc kết thúc mô phỏng."""
import logging

import simulator
from global_router import inter_region_delay
from experiments.peak_correction.batch_admission import BatchAdmissionRouter

AGE, SOURCE_MIN, TARGET_MAX = 30, 0.60, 0.50


class ModelSetAdmissionRouter(BatchAdmissionRouter):
    def __init__(self, *args, models=("bloom-176b",), **kwargs):
        super().__init__(*args, admission_mode="paced", **kwargs)
        self.models = tuple(models)
        if not self.models:
            raise ValueError("models must not be empty")

    def release_waiting(self, now):
        for name in self.models:
            self.release_model(now, name)

    def release_model(self, now, name):
        sim = simulator.sim
        usage = self.memory_usage(name)
        busy = sorted((q[0].arrival_timestamp, region) for region, q in sim.opp.get(name, {}).items()
                      if q and q[0].arrival_timestamp <= now - AGE and usage.get(region, 0) >= SOURCE_MIN)
        received = set()
        for _, origin in busy:
            if self.no_reroute:
                continue
            queue = sim.opp[name][origin]
            request = queue[0]
            for target in self._candidate_regions(request):
                if target in received or target == origin or usage.get(target, 1) >= TARGET_MAX:
                    continue
                # Vùng đích ưu tiên NIW sẵn sàng của chính nó.
                local = [source.get(name, {}).get(target) for source in (sim.opp, sim.batch_prod)]
                if any(q and q[0].arrival_timestamp <= now for q in local):
                    continue
                queue.popleft()
                simulator.async_count += 1
                simulator.schedule_event(inter_region_delay(),
                                         lambda r=request, t=target: self.request_arrival(r, region_id=t))
                received.add(target)
                self.releases_by_model[name] += 1
                self.releases[origin, target] += 1
                break
