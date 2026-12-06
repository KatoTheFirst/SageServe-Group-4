import numpy as np
import pandas as pd
from pathlib import Path

from experiments.peak_correction import run_holdout
from experiments.peak_correction.hoang_an import cham_gd3 as C
from experiments.peak_correction.hoang_an.chay import MODES
from experiments.peak_correction.hoang_an.chay_gd3 import command


def test_command_matches_run_holdout_except_seed_and_end_time(tmp_path, monkeypatch):
    for mode in ("reactive", "p1", "none"):
        got = {}
        monkeypatch.setattr(run_holdout.subprocess, "run", lambda cmd, **kw: got.setdefault("cmd", cmd))
        conf, overrides = MODES[mode]
        run_holdout.run(mode, tmp_path, {mode: conf}, "tr", overrides)
        ref = [{"seed=0": "seed=2", "end_time=86400": "end_time=172800"}.get(a, a) for a in got["cmd"]]
        assert command(mode, "tr", 2, tmp_path / mode) == ref
        assert "seed=0" in got["cmd"] and "end_time=86400" in got["cmd"]


def test_instance_hours_window():
    # 1 instance từ đầu; instance thứ 2 chỉ có ở giờ đầu (bị bỏ) và ở ngày sau
    t = np.arange(0, 2 * C.DAY, 60)
    rows = [dict(time=x, instance="westus_llama2-70b_0_0", model="llama2-70b") for x in t]
    rows += [dict(time=x, instance="westus_llama2-70b_0_1", model="llama2-70b") for x in t if x < 3600 or x >= C.DAY]
    mem = pd.DataFrame(rows)
    assert C.instance_hours(mem, 3600, C.DAY)["llama2-70b"] == 23
    assert C.instance_hours(mem, C.DAY, 2 * C.DAY)["llama2-70b"] == 48
    assert C.instance_hours(mem, 3600, C.DAY)["bloom-176b"] == 0


def test_day1_metrics():
    trace = pd.DataFrame([
        # id, arrival, type, model, scenario
        (0, 10.0, "prod", "bloom-176b", "IW-N"),     # IW-N, trễ (ttft-1 = 70 > 60)
        (1, 20.0, "prod", "bloom-176b", "IW-F"),     # IW-F, trễ nhưng không tính cho Bloom
        (2, 30.0, "prod", "bloom-176b", "IW-N"),     # IW-N, đúng hạn
        (3, 40.0, "prod", "llama2-70b", "IW-F"),     # đúng hạn
        (4, 50.0, "prod", "llama2-70b", "IW-F"),     # trễ
        (5, 100.0, "dev", "llama2-70b", "NIW"),      # xong đúng hạn
        (6, 200.0, "dev", "llama2-70b", "NIW"),      # xong sau arrival + 86400
        (7, 300.0, "dev", "llama2-70b", "NIW"),      # không có trong global_router: trễ
        (8, 90000.0, "dev", "llama2-70b", "NIW"),    # đến ngày sau: không chấm
        (9, 90000.0, "prod", "llama2-70b", "IW-F"),  # đến ngày sau: không chấm
    ], columns=["request_id", "arrival_timestamp", "workload_type", "model_type", "scenario"])
    g = pd.DataFrame([
        # id, ttft, response, completion, sla, type, model
        (0, 71.0, 80.0, 90.0, 60, "prod", "bloom-176b"),
        (1, 3.0, 5.0, 25.0, 1, "prod", "bloom-176b"),
        (2, 2.0, 5.0, 35.0, 60, "prod", "bloom-176b"),
        (3, 1.5, 2.0, 42.0, 1, "prod", "llama2-70b"),
        (4, 2.5, 3.0, 53.0, 1, "prod", "llama2-70b"),
        (5, 5.0, 10.0, 86400.0, 86400, "dev", "llama2-70b"),
        (6, 5.0, 10.0, 86601.0, 86400, "dev", "llama2-70b"),
        (8, 5.0, 10.0, 90010.0, 86400, "dev", "llama2-70b"),
        (9, 50.0, 60.0, 90060.0, 1, "prod", "llama2-70b"),
    ], columns=["request_id", "ttft", "response_time", "completion_time", "sla", "workload_type", "model_type"])
    r = C.day1_metrics(trace, g)
    assert r.loc["bloom-176b", "miss_pct"] == 50          # IW-N: 1/2
    assert r.loc["llama2-70b", "miss_pct"] == 50          # toàn bộ IW ngày đầu: 1/2 (bỏ id 9)
    assert r.loc["llama2-70b", "iw_n"] == 2
    assert r.loc["llama2-70b", "niw_n"] == 3 and r.loc["llama2-70b", "niw_late"] == 2
    assert r.loc["bloom-176b", "niw_late"] == 0
    assert r.loc["llama2-70b", "p95"] == pd.Series([1.5, 2.5]).quantile(.95)   # id 9 không vào P95


def test_score_k_rule_uses_only_reactive():
    tol = pd.DataFrame({"delta": 0.0, "d": 0.0, "k_gd2": 5}, index=C.MODELS)
    rows = []
    for sl in C.SLICES:
        for s in C.SEEDS:
            for m in C.MODELS:
                rows.append(dict(slice=sl, mode="reactive", seed=s, model=m, ih_day1=10, p95=1, miss_pct=0,
                                 niw_late=100 + 10 * s))    # dao động Reactive = 20 > 5
                rows.append(dict(slice=sl, mode="p1", seed=s, model=m, ih_day1=9, p95=1, miss_pct=0,
                                 niw_late=100 + 10 * s + 20 + (1000 if (sl, s) == ("B", 2) else 0)))
    k, det, pairs = C.score(pd.DataFrame(rows), tol)
    assert (k.k == 20).all() and (k.quyet_dinh == "dao động Reactive").all()
    assert len(pairs) == 6 and pairs.dat.sum() == 5
    assert not pairs.set_index(["slice", "seed"]).loc[("B", 2), "c4_niw"]
