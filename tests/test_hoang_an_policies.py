from unittest.mock import Mock

import pytest
from hydra import compose, initialize_config_dir
from pathlib import Path

from experiments.peak_correction.hoang_an import policies
from experiments.peak_correction.hoang_an.policies import RisingForecast

M = "llama2-70b"


def rising_arbiter(**kw):
    a = RisingForecast(".", 3600, "immediate", 86400, peak_correction="quantile", peak_quantile=1.0,
                       peak_min_samples=1, peak_history_hours=24, peak_target_minutes=1, **kw)
    a.region_routers = [0, 1]
    return a


def fill(a, region, minutes, value):
    for m in minutes:
        a.observed[region, M][m] = value


def test_rising_label_per_region_and_global():
    a = rising_arbiter()
    fill(a, 0, range(0, 60), 10)
    fill(a, 1, range(0, 60), 30)
    a.pred_sum[(0, M, 60)] = 60 * 20      # 20 > 10: tăng
    a.pred_sum[(1, M, 60)] = 60 * 20      # 20 < 30: không tăng
    assert a._rising(60, M, 0)[0] is True
    assert a._rising(60, M, 1)[0] is False
    assert a._rising(60, M, None) == (False, 40, 40)   # toàn cụm: cộng vùng rồi so; 40 = 40 không phải tăng
    a.pred_sum[(1, M, 60)] = 60 * 21
    assert a._rising(60, M, None)[0] is True
    assert a._rising(0, M, 0)[0] is False             # giờ 0 không có giờ trước


def test_margin_only_on_rising_hours_and_history_from_rising_hours():
    a = rising_arbiter()
    fill(a, 0, range(0, 60), 10)
    a.pred_sum[(0, M, 60)] = 60 * 20
    assert a._ilp_peak(60, M, 0, 50, 7) == 57                  # tăng nhưng chưa có mẫu
    fill(a, 0, range(60, 120), 80)
    a.pred_sum[(0, M, 120)] = 60 * 100
    assert a._ilp_peak(120, M, 0, 60, 7) == 60 + 30 + 7        # sai số giờ 1 = 80 - 50
    fill(a, 0, range(120, 180), 200)
    a.pred_sum[(0, M, 180)] = 60 * 50                         # 50 < 200: không tăng
    assert a._ilp_peak(180, M, 0, 70, 7) == 77                 # không cộng biên
    assert [e for _, e in a.peak_errors[(0, M)]] == [30, 140]  # vẫn nhận sai số giờ 2 (giờ tăng)
    fill(a, 0, range(180, 240), 10)
    a.pred_sum[(0, M, 240)] = 60 * 20
    assert a._ilp_peak(240, M, 0, 5, 0) == 5 + 140             # giờ 3 không tăng: không thêm sai số
    assert len(a.peak_errors[(0, M)]) == 2
    log = a.ilp_peak_log
    assert [r["rising"] for r in log] == [True, True, False, True] and {r["correction"] for r in log} == {"rising"}


def test_margin_scale_applies():
    a = rising_arbiter(peak_margin_scale={M: 0.5})
    fill(a, 0, range(0, 60), 10)
    a.pred_sum[(0, M, 60)] = a.pred_sum[(0, M, 120)] = 60 * 1000
    a._ilp_peak(60, M, 0, 50, 0)
    fill(a, 0, range(60, 120), 80)
    assert a._ilp_peak(120, M, 0, 60, 0) == 60 + 15


def test_rising_requires_quantile():
    with pytest.raises(ValueError):
        RisingForecast(".", 3600, "immediate", 86400)


def test_predict_hour_records_zero_filled_sum(monkeypatch):
    import pandas as pd
    a = rising_arbiter()
    df = pd.DataFrame({"Time": [3600, 3660, 9999], "Predicted": [5.0, 7.0, 100.0]})
    monkeypatch.setattr(policies.MilpGlobalArbiter, "predict_hour", lambda *args: df)
    a.predict_hour(0, M, 3600)
    assert a.pred_sum[(0, M, 60)] == 12.0


def test_release_only_never_scales_up(monkeypatch):
    now = [0]
    monkeypatch.setattr(policies, "clock", lambda: now[0])
    base = Mock()
    monkeypatch.setattr(policies.GlobalArbiterARIMAChecking, "scale", base)
    ep = Mock(model_name=M, min_instances=2)
    ep.instance_counts.return_value = (3, 0)
    a = policies.PressureRelease.__new__(policies.PressureRelease)
    a.low_since, a.changes = {}, {}
    a._can_scale = Mock(return_value=True)
    a.memory_utilization = Mock(return_value=0.3)
    a._scale_down = Mock(return_value=True)
    a._scale_up = Mock(return_value=True)
    a.log_state = Mock()
    for t in (0, 599):
        now[0] = t
        a.scale(ep)
    a._scale_down.assert_not_called()
    now[0] = 600
    a.scale(ep)
    a._scale_down.assert_called_once_with(ep, "request")
    calls = base.call_count
    a.changes[M] = -1                       # ILP đang đòi giảm: không trả thêm, để luật gốc xử lý
    now[0] = 1300
    a.scale(ep)
    assert a._scale_down.call_count == 1 and base.call_count == calls + 1
    a.memory_utilization.return_value = 0.95
    a.scale(ep)
    a._scale_up.assert_not_called()
    assert base.call_count == calls + 2
    other = Mock(model_name="llama3.2-3b", min_instances=2)
    a.scale(other)
    assert base.call_count == calls + 3


@pytest.mark.parametrize("name,target,bloom", [
    ("milp_sustained_l2", "global_arbiter.MilpGlobalArbiter", 0),
    ("milp_rising", "experiments.peak_correction.hoang_an.policies.RisingForecast", 0.5)])
def test_configs_compose(name, target, bloom):
    with initialize_config_dir(config_dir=str(Path(__file__).resolve().parents[1] / "configs" / "global_arbiter"),
                               version_base=None):
        cfg = compose(config_name=name)
    assert cfg._target_ == target and cfg.peak_correction == "quantile" and cfg.peak_quantile == 0.95
    assert cfg.peak_target_minutes == 10 and cfg.peak_min_samples == 2 and cfg.peak_history_hours == 24
    assert dict(cfg.peak_margin_scale) == {"bloom-176b": bloom}


# ---- GĐ2: MemoryRules ----
import logging  # noqa: E402

B = "bloom-176b"


def memory_rules(monkeypatch, now, util=0.85, ready=3, pending=0, model=M, max_instances=None):
    monkeypatch.setattr(policies, "clock", lambda: now[0])
    base = Mock()
    monkeypatch.setattr(policies.GlobalArbiterARIMAChecking, "scale", base)
    ep = Mock(model_name=model, min_instances=2, max_instances=max_instances)
    ep.instance_counts.return_value = (ready, pending)
    a = policies.MemoryRules.__new__(policies.MemoryRules)
    a.low_since, a.changes, a._fail_minute = {}, {}, {}
    a.cluster = Mock()
    a.cluster.region.region_name = "westus"
    a._can_scale = Mock(return_value=True)
    a.memory_utilization = Mock(return_value=util)
    a._scale_down = Mock(return_value=True)
    a._scale_up = Mock(return_value=True)
    a.log_state = Mock()
    return a, ep, base


def memrule_lines(caplog):
    return [r.getMessage() for r in caplog.records if r.getMessage().startswith("MEMRULE,")]


def test_memrules_scale_up_when_full_and_ilp_done(monkeypatch, caplog):
    now = [100]
    a, ep, base = memory_rules(monkeypatch, now, util=0.85)
    with caplog.at_level(logging.INFO):
        a.scale(ep)
    a._scale_up.assert_called_once_with(ep, "request")
    base.assert_not_called()
    (line,) = memrule_lines(caplog)
    assert line.split(",")[:6] == ["MEMRULE", "100", "westus", M, "up", "bo_nho_tren_80"]


def test_memrules_up_requires_delta_le_0_no_pending_and_cooldown(monkeypatch, caplog):
    now = [100]
    a, ep, base = memory_rules(monkeypatch, now, util=0.95)
    a.changes[M] = 1                                  # ILP còn phần tăng: để LT-UA gốc xử lý
    a.scale(ep)
    a.changes[M] = 0
    ep.instance_counts.return_value = (3, 1)          # có máy đang khởi động
    a.scale(ep)
    ep.instance_counts.return_value = (3, 0)
    a._can_scale.return_value = False                 # cooldown
    a.scale(ep)
    a.memory_utilization.return_value = 0.8           # đúng 80%: chưa vượt
    a._can_scale.return_value = True
    a.scale(ep)
    a._scale_up.assert_not_called()
    assert base.call_count == 4 and not memrule_lines(caplog)


def test_memrules_ceiling_and_failed_up_are_logged_once_per_minute(monkeypatch, caplog):
    now = [120]
    a, ep, base = memory_rules(monkeypatch, now, util=0.9, ready=4, max_instances=4)
    with caplog.at_level(logging.INFO):
        a.scale(ep)
        a.scale(ep)
    a._scale_up.assert_not_called()
    assert [l.split(",")[4:6] for l in memrule_lines(caplog)] == [["up_fail", "tran"]]
    caplog.clear()
    ep.max_instances = None
    a._scale_up.return_value = False                  # cụm hết chỗ
    with caplog.at_level(logging.INFO):
        a.scale(ep)
        a.scale(ep)
        now[0] = 180
        a.scale(ep)
    assert [l.split(",")[4:6] for l in memrule_lines(caplog)] == [["up_fail", "khong_cap_duoc_may"]] * 2
    assert base.call_count == 5                       # không tăng được thì vẫn chuyển cho LT-UA gốc


def test_memrules_release_after_600s_respects_floor_and_ilp(monkeypatch, caplog):
    now = [0]
    a, ep, base = memory_rules(monkeypatch, now, util=0.3, ready=3)
    with caplog.at_level(logging.INFO):
        for t in (0, 599):
            now[0] = t
            a.scale(ep)
        a._scale_down.assert_not_called()
        now[0] = 600
        a.scale(ep)
    a._scale_down.assert_called_once_with(ep, "request")
    assert [l.split(",")[4:6] for l in memrule_lines(caplog)] == [["down", "thua_600s"]]
    now[0] = 1300
    a.changes[M] = -1                                 # ILP đang đòi giảm: không trả thêm theo luật này
    a.scale(ep)
    assert a._scale_down.call_count == 1
    a.changes[M] = 0
    ep.instance_counts.return_value = (2, 0)          # tại sàn: không bao giờ "thừa"
    a.low_since.clear()
    for t in (2000, 3000, 4000):
        now[0] = t
        a.scale(ep)
    assert a._scale_down.call_count == 1


def test_memrules_only_bloom_and_llama2(monkeypatch):
    now = [100]
    a, ep, base = memory_rules(monkeypatch, now, util=0.99, model="llama3.1-8b")
    a.scale(ep)
    a._scale_up.assert_not_called()
    base.assert_called_once()
    a2, ep2, _ = memory_rules(monkeypatch, now, util=0.99, model=B)
    a2.scale(ep2)
    a2._scale_up.assert_called_once()


def test_memory_rules_config_target():
    import yaml
    cfg = yaml.safe_load((Path(__file__).resolve().parents[1] / "configs/arbiter_repo/arbiters/memory_rules.yaml")
                         .read_text(encoding="utf-8"))
    assert cfg["_target_"] == "experiments.peak_correction.hoang_an.policies.MemoryRules"
    assert cfg["overheads"] == {"spin_up": 0, "spin_down": 0, "reclaim_spot": 0}


def test_chay_modes_gd2():
    from experiments.peak_correction.hoang_an.chay import MODES
    assert MODES["p1"] == ({"peak_correction": "none"},
                           [f"controller.regions.{r}.arbiter=memory_rules" for r in range(3)])
    assert MODES["p2"] == ({}, ["global_arbiter=milp_sustained_l2"]
                           + [f"controller.regions.{r}.arbiter=memory_rules" for r in range(3)])
