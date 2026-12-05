"""NV2 (§6.3): Load Predictor trong vòng lặp mô phỏng – quan sát TPM, huấn luyện ARIMA-60 mỗi giờ, log dự báo vs thực tế."""
from collections import defaultdict
from types import SimpleNamespace as NS
from unittest.mock import Mock

import numpy as np
import pandas as pd
import pytest

import global_arbiter as G
from generate_causal_arima_forecasts import fit_forecast


def make(mode, monkeypatch, now):
    a = object.__new__(G.MilpGlobalArbiter)
    a.forecast_mode, a.observed, a.forecast_log = mode, defaultdict(lambda: defaultdict(float)), []
    file_fc = pd.DataFrame({"Time": np.arange(0, 7200, 60), "Predicted": 7.0})
    a.forecast_df = {0: {"m": file_fc}}
    a.region_clusters = {0: NS(arbiter=NS())}
    monkeypatch.setattr(G, "clock", lambda: now[0])
    return a


def test_observe_bins_tokens_per_minute(monkeypatch):
    now = [125.0]
    a = make("online", monkeypatch, now)
    a.observe(0, "m", 100)
    a.observe(0, "m", 50)
    assert a.observed[(0, "m")][2] == 150


def test_online_fits_last_60_minutes(monkeypatch):
    now = [0.0]
    a = make("online", monkeypatch, now)
    rng = np.random.default_rng(0)
    tpm = 1e5 + 1e4 * np.sin(np.arange(60) / 9) + rng.normal(0, 1e3, 60)
    for m, v in enumerate(tpm):
        now[0] = 60.0 * m
        a.observe(0, "m", v)
    df = a.predict_hour(0, "m", 3600.0)
    assert len(df) == 60 and df.Time.iloc[0] == 3600.0
    assert np.allclose(df.Predicted.values, fit_forecast(tpm)[0])


def test_first_hour_and_offline_use_file(monkeypatch):
    now = [0.0]
    for mode, t in [("online", 0.0), ("offline", 3600.0)]:
        df = make(mode, monkeypatch, now).predict_hour(0, "m", t)
        assert (df.Predicted == 7.0).all() and len(df) == 60


def test_window_aligned_to_minute_grid(monkeypatch):
    # ILP chạy ở request đầu tiên sau mốc giờ (vd. 3600,3 s) – không được lấy nhầm phút đầu của giờ sau
    now = [0.0]
    a = make("offline", monkeypatch, now)
    fc = pd.DataFrame({"Time": np.arange(0, 3 * 3600, 60), "Predicted": np.r_[np.full(60, 1.0), np.full(60, 2.0), np.full(60, 9.0)]})
    a.forecast_df = {0: {"m": fc}}
    df = a.predict_hour(0, "m", 3600.3)
    assert len(df) == 60 and df.Predicted.max() == 2.0 and df.Time.iloc[0] == 3600


@pytest.mark.parametrize("mode,local_targets,global_target", [
    ("none", [11, 22], 23), ("fixed", [12, 24], 25), ("quantile", [51, 82], 83),
])
def test_ilp_peak_inputs_and_log(mode, local_targets, global_target, monkeypatch, tmp_path):
    arbiter = G.MilpGlobalArbiter(".", 3600, "immediate", 10800, peak_correction=mode, peak_min_samples=1)
    arbiter.models, arbiter.regions = 1, 2
    arbiter.model_list, arbiter.model_to_idx_mapping = ["m"], {"m": 0}
    arbiter.region_routers = {r: NS(model_endpoint_routers={"m": None}) for r in range(2)}
    arbiter.num_instances_log = {"time": []}
    arbiter.current_allocations = lambda: [[[1]], [[1]]]
    arbiter.milp_allocator = Mock()
    for region in range(2):
        # Regional peaks occur in different minutes, for both forecasts and observations.
        values = np.zeros(60)
        values[region] = (region + 1) * 10
        arbiter.forecast_df[region] = {"m": pd.DataFrame({
            "Time": np.arange(180) * 60, "Predicted": np.tile(values, 3),
        })}
        arbiter.dev_df[region] = {"m": pd.DataFrame({
            "arrival_timestamp": [3600], "prompt_size": [(region + 1) * 600],
        })}
        arbiter.observed[(region, "m")].update({region: 10000, 60 + region: [50, 80][region], 120: 9000})

    for hour in range(3):
        monkeypatch.setattr(G, "clock", lambda: hour * 3600)
        arbiter.get_ilp_forecast(".")
    _, local, joint = arbiter.milp_allocator.get_ilp_allocations.call_args.args
    assert local == [local_targets] and joint == [global_target]
    monkeypatch.chdir(tmp_path)
    arbiter.save_results()
    log = pd.read_csv("ilp_peak_log.csv")
    joint_log = log[log.region == "global"]
    assert joint_log.raw_iw_peak_tpm.tolist() == [20, 20, 20]
    assert joint_log.actual_iw_peak_tpm.iloc[:2].tolist() == [10000, 80]
    assert pd.isna(joint_log.actual_iw_peak_tpm.iloc[-1])
    assert joint_log.history_samples.tolist() == [0, 0, int(mode == "quantile")]
    assert joint_log.iloc[-1].niw_buffer_tpm == 3
    assert joint_log.iloc[-1].ilp_demand_tpm == global_target
    assert pd.read_csv("forecast_log.csv").pred_peak_tpm.tolist() == [10, 20] * 3


def test_peak_correction_min_samples_and_sliding_window():
    arbiter = G.MilpGlobalArbiter(".", 3600, "immediate", 18000, peak_correction="quantile",
                                  peak_history_hours=2, peak_min_samples=2, peak_quantile=0.5)
    # Signed residuals of completed hours 1, 2 and 3 are +50, -10 and -10 TPM.
    arbiter.observed[(0, "m")][60] = 60
    targets = [arbiter._ilp_peak(hour * 60, "m", 0, 10, 0) for hour in range(5)]
    assert targets == [10, 10, 10, 30, 10]


def test_quantile_scale_only_changes_selected_model_iw_margin():
    arbiter = G.MilpGlobalArbiter(".", 3600, "immediate", 86400, peak_correction="quantile",
                                  peak_min_samples=1, peak_margin_scale={"bloom-176b": 0.5})
    arbiter.region_routers = [0]
    for model, expected in [("bloom-176b", 33), ("llama2-70b", 53)]:
        arbiter.observed[0, model][60] = 50
        for region in [0, None]:
            arbiter._ilp_peak(60, model, region, 10, 3)
            assert arbiter._ilp_peak(120, model, region, 10, 3) == expected


def test_sustained_peak_uses_complete_windows_and_joint_regional_load():
    arbiter = G.MilpGlobalArbiter(".", 3600, "immediate", 86400, peak_correction="quantile",
                                  peak_min_samples=1, peak_target_minutes=10)
    arbiter.region_routers = [0, 1]
    arbiter.observed[0, "m"].update({minute: 40 for minute in range(110, 120)})
    arbiter.observed[1, "m"].update({59: 10000, 60: 500, 111: 30, 120: 10000})
    for region, expected in [(0, 40), (1, 50), (None, 50)]:
        assert arbiter._ilp_peak(60, "m", region, 20, 3) == 23
        assert arbiter._ilp_peak(120, "m", region, 20, 3) == expected + 3
    assert arbiter._observed_iw_peak(60, "m", None) == 500


@pytest.mark.parametrize("window", [0, 61, 1.5, True])
def test_invalid_peak_target_minutes(window):
    with pytest.raises(ValueError, match="peak_target_minutes"):
        G.MilpGlobalArbiter(".", 3600, "immediate", 86400, peak_target_minutes=window)
