from experiments.peak_correction.adaptive import AdaptiveForecast
from experiments.peak_correction import adaptive
from unittest.mock import Mock


def test_adaptive_targets_use_completed_blocks_and_preserve_niw():
    arbiter = AdaptiveForecast(".", 3600, "immediate", 86400)
    arbiter.region_routers = [0, 1]
    for minute in range(30, 60):
        arbiter.observed[0, "llama2-70b"][minute] = [10, 20, 40][(minute - 30) // 10]
        arbiter.observed[1, "llama2-70b"][minute] = 10
    arbiter.observed[0, "llama2-70b"][60] = 99999
    assert arbiter._ilp_peak(60, "llama2-70b", 0, 30, 7) == 57
    assert arbiter._ilp_peak(60, "llama2-70b", None, 30, 7) == 67
    assert arbiter._ilp_peak(60, "llama2-70b", 1, 30, 7) == 18
    assert arbiter._ilp_peak(60, "llama3.2-3b", 0, 30, 7) == 37
    assert arbiter._ilp_peak(0, "llama2-70b", 0, 30, 7) == 37


def test_pressure_reclaim_requires_low_utilization_after_removal_for_600s(monkeypatch):
    now = [0]
    monkeypatch.setattr(adaptive, "clock", lambda: now[0])
    monkeypatch.setattr(adaptive.GlobalArbiterARIMAChecking, "scale", lambda *args: None)
    endpoint = Mock(model_name="llama2-70b", min_instances=2)
    endpoint.instance_counts.return_value = (3, 0)
    arbiter = adaptive.AdaptivePressure.__new__(adaptive.AdaptivePressure)
    arbiter.low_since, arbiter.changes = {}, {}
    arbiter._can_scale = Mock(return_value=True)
    arbiter.memory_utilization = Mock(return_value=0.3)
    arbiter._scale_down = Mock(return_value=True)
    arbiter._scale_up = Mock(return_value=True)
    arbiter.log_state = Mock()
    for t in (0, 599):
        now[0] = t
        arbiter.scale(endpoint)
    arbiter._scale_down.assert_not_called()
    now[0] = 600
    arbiter.scale(endpoint)
    arbiter._scale_down.assert_called_once_with(endpoint, "request")
    arbiter.memory_utilization.return_value = 0.9
    endpoint.instance_counts.return_value = (3, 1)
    arbiter.scale(endpoint)
    arbiter._scale_up.assert_not_called()
    endpoint.instance_counts.return_value = (3, 0)
    arbiter.scale(endpoint)
    arbiter._scale_up.assert_called_once_with(endpoint, "request")
