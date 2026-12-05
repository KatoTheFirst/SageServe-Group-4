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
