import pandas as pd

from experiments.peak_correction import peak_screen, run_holdout
from experiments.peak_correction.hoang_an_niw import cham_niw as C
from experiments.peak_correction.hoang_an_niw import chay_niw as R


def test_paced_overrides_match_lead_peak_screen(monkeypatch):
    got = {}
    monkeypatch.setattr(peak_screen, "run", lambda mode, root, configs, trace, extra: got.update(extra=extra, configs=configs))
    peak_screen.simulate("admit_paced")
    lead = got["extra"][4:]   # bỏ seed, end_time, trace.dir, arima_traces (ngày đủ 24 giờ dùng mặc định)
    assert sorted(R.PACED) == sorted(lead)
    assert got["configs"] == {"admit_paced": {}}


def test_command_is_run_holdout_plus_seed_and_end(tmp_path, monkeypatch):
    got = {}
    monkeypatch.setattr(run_holdout.subprocess, "run", lambda cmd, **kw: got.setdefault("cmd", cmd))
    R.run_one("paced", 2, 93600, tmp_path)
    cmd = got["cmd"]
    assert cmd[cmd.index("run.py"):cmd.index("run.py") + 3] == ["run.py", "seed=0", "end_time=86400"]
    assert cmd[-2:] == ["seed=2", "end_time=93600"]            # override cuối thắng
    assert f"trace.filename={R.TRACE}" in cmd and "long_term_scaling=True" in cmd
    assert f"output_dir={(tmp_path / 'paced_seed2').as_posix()}" in cmd
    assert "global_router.admission_mode=paced" in cmd
    got.clear()
    R.run_one("original", 1, 86400, tmp_path)
    assert "global_arbiter.peak_correction=none" in got["cmd"] and not any("global_router" in a for a in got["cmd"])


def test_score_cutoffs_and_true_late(tmp_path, monkeypatch):
    trace = pd.DataFrame([
        (0, "llama2-70b", "dev", 10.0, 86400, 0),      # xong đúng hạn
        (1, "llama2-70b", "dev", 86000.0, 86400, 2),   # đến cuối ngày, xong sau END: tồn nhưng đúng hạn
        (2, "llama2-70b", "dev", 100.0, 86400, 0),     # xong sau arrival + 86.400: trễ thật
        (3, "llama2-70b", "dev", 200.0, 86400, 0),     # chưa xong khi bài kết thúc
        (4, "bloom-176b", "prod", 50.0, 60, 1),        # IW trễ: ttft − 1 > sla
        (5, "bloom-176b", "prod", 60.0, 60, 1),        # IW đúng hạn
    ], columns=["request_id", "model_type", "workload_type", "arrival_timestamp", "sla", "origin"])
    g = pd.DataFrame([(0, 500.0, 0.0, "llama2-70b", "dev"), (1, 87000.0, 0.0, "llama2-70b", "dev"),
                      (2, 86600.0, 0.0, "llama2-70b", "dev"), (4, 200.0, 70.0, "bloom-176b", "prod"),
                      (5, 300.0, 5.0, "bloom-176b", "prod")],
                     columns=["request_id", "completion_time", "ttft", "model_type", "workload_type"])
    monkeypatch.setattr(C, "finished", lambda folder: g)
    monkeypatch.setattr(C, "run_end", lambda folder: 93600.0)
    monkeypatch.setattr(C, "instance_hours", lambda folder: pd.Series({m: 1.0 for m in C.MODELS}))
    s = C.score(tmp_path, trace).set_index("model")
    assert s.loc["llama2-70b", "niw_pending"] == 3 and s.loc["llama2-70b", "niw_late_true"] == 1
    assert s.loc["llama2-70b", "niw_unfinished_end"] == 1
    assert s.loc["bloom-176b", "iw_pending"] == 0 and s.loc["bloom-176b", "miss_pct"] == 50
    assert s.loc["ALL", "ih"] == 4.0
    monkeypatch.setattr(C, "run_end", lambda folder: 86400.0)
    assert "niw_late_true" not in C.score(tmp_path, trace).columns


def test_f1_overrides_only_change_the_router():
    f1 = R.VARIANTS["f1"]
    assert [o for o in f1 if not o.startswith("global_router")] == [o for o in R.PACED if not o.startswith("global_router")]
    assert "global_router=niw_admission" in f1 and "global_router.models=[bloom-176b,llama2-70b]" in f1
    assert R.overrides("f1", 3, 86400)[-2:] == ["seed=3", "end_time=86400"]


def _cache(tmp_path, policy, seed, ih=100.0, p95=2.0, miss=1.0, niw=(10, 20, 3, 4)):
    from experiments.peak_correction.hoang_an_niw import cham_bien_the as G
    rows = [dict(model=m, ih=ih, iw_count=1, niw_count=1, p95_s=p95, miss_pct=miss, iw_pending=1, niw_pending=n,
                 niw_elapsed_mean_s=1.0, run_end=93600.0, niw_late_true=0, niw_unfinished_end=0)
            for m, n in zip(C.MODELS, niw)]
    rows.append({**rows[0], "model": "ALL", "niw_pending": sum(niw)})
    d = tmp_path / "_phan_tich"
    d.mkdir(exist_ok=True)
    pd.DataFrame(rows).to_csv(d / f"diem_{policy}_seed{seed}.csv", index=False)
    return G


def test_grade_rules(tmp_path, monkeypatch):
    G = _cache(tmp_path, "original", 0, niw=(10, 20, 3, 4))
    monkeypatch.setattr(G, "ROOT", tmp_path)
    _cache(tmp_path, "paced", 0)
    w = G.tolerances()
    assert (w.loc["llama3.1-8b", "ih"], w.loc["llama2-70b", "ih"]) == (0.0, 5.75)
    _cache(tmp_path, "f", 0, niw=(10, 20, 3, 4))                       # = LT-UA gốc, = paced: đạt
    assert G.grade("f", [0])[0].dat.all()
    _cache(tmp_path, "f", 0, niw=(10, 21, 3, 4))                       # (a): tổng NIW tồn > LT-UA gốc
    r = G.grade("f", [0])[0].iloc[0]
    assert not r.a_niw_ton and r.b_ok and not r.dat
    _cache(tmp_path, "f", 0, ih=100 + 5.75 + 0.01)                     # (b): giờ máy vượt paced + w ở mọi mô hình
    r = G.grade("f", [0])[0].iloc[0]
    assert r.a_niw_ton and not r.b_ok and "llama2-70b giờ máy" in r.ly_do
    _cache(tmp_path, "f", 0, ih=100 + 5.75)                            # đúng bằng paced + w ở Llama-2 nhưng Llama-3 có w = 0
    r = G.grade("f", [0])[0].iloc[0]
    assert "llama3.1-8b giờ máy" in r.ly_do and "llama2-70b giờ máy" not in r.ly_do


def test_hybrid_overrides_only_change_admission_mode():
    h = R.VARIANTS["hybrid"]
    assert sorted(h) == sorted(o.replace("admission_mode=paced", "admission_mode=admit_paced_hybrid") for o in R.PACED)
    assert "global_router.admission_mode=admit_paced_hybrid" in h and "global_router=batch_admission" in h
