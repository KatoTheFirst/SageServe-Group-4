"""Chấm GĐ3 theo TIEU_CHI_GD3.md mục 3–4. Chỉ đọc kết quả thô ở chay_gd3.ROOT.
Dùng (từ gốc worktree): python experiments/peak_correction/hoang_an/cham_gd3.py <thư mục ra>
Ra: so_lieu.csv (mỗi bài × mô hình), cham_cap.csv (6 cặp × 4 ràng buộc), cham_chi_tiet.csv, k_gd3.csv,
trung_binh.csv (giờ máy và P95 Llama-2 trung bình 3 seed), gd3_gio_may_p95.png."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path.cwd()))   # chạy từ gốc worktree
from analyze_s4 import MODELS, ROUTING_DELAY, concat, sla_of  # noqa: E402

ROOT = Path("E:/SageServe_results_caitien/gd3")
TOL_DIR = Path("E:/SageServe_results_caitien/_phan_tich")
SLICES = {"A": "composed_week_v2_h072_48h", "B": "composed_week_v2_h000_48h"}
VI = {"A": "Lát A: thứ Hai (giờ 72–96 của tuần)", "B": "Lát B: thứ Sáu (giờ 0–24 của tuần)"}
DAY, END = 86400, 172800
SEEDS = (0, 1, 2)


def tolerances():
    """δ, d, k GĐ2: cùng công thức bang_gd2.tolerances (TIEU_CHI_GD2 mục 7), số không làm tròn."""
    t = pd.read_csv(TOL_DIR / "d48_dao_dong.csv").set_index(["strategy", "model"])
    s = pd.read_csv(TOL_DIR / "d48_tang_theo_seed.csv").query("strategy == 'lt_ua'")
    tol = pd.DataFrame(index=MODELS)
    tol["delta"] = [t.loc[("reactive", m), "iw_ttft_p95_range"] for m in MODELS]
    tol["d"] = [t.loc[("lt_ua", m), "iw_sla_miss_pct_range"] for m in MODELS]
    tol.loc["bloom-176b", "d"] = s.bloom_iwn_miss_pct.max() - s.bloom_iwn_miss_pct.min()
    tol["k_gd2"] = [s[f"niw_on_time_{m}"].max() - s[f"niw_on_time_{m}"].min() for m in MODELS]
    return tol


def instance_hours(mem, lo, hi):
    """Cách analyze_s4: số instance lớn nhất mỗi 15 phút, cộng lại, chia 4; chỉ mẫu có lo ≤ time < hi."""
    m = mem[(mem.time >= lo) & (mem.time < hi)]
    count = m.groupby(["model", "time"]).instance.nunique().reset_index()
    count["bin"] = count.time // 900
    return count.groupby(["model", "bin"]).instance.max().groupby("model").sum().reindex(MODELS, fill_value=0) / 4


def day1_metrics(trace, g):
    """trace: request_id, arrival_timestamp, workload_type, model_type, scenario. g: global_router (đã bỏ -p/-d)."""
    t = trace[trace.arrival_timestamp < DAY]
    gi = g.set_index("request_id", verify_integrity=True)
    iw = t[t.workload_type == "prod"].join(gi[["ttft", "response_time", "completion_time", "sla"]]
                                          if "sla" in gi else gi[["ttft", "response_time", "completion_time"]],
                                          on="request_id")
    done = iw.ttft.notna()
    # giờ đến trong global_router (completion − response) phải trùng trace
    assert np.allclose((iw.completion_time - iw.response_time)[done], iw.arrival_timestamp[done], atol=1e-6)
    miss = (iw.ttft - ROUTING_DELAY) > sla_of(iw)
    niw = t[t.workload_type == "dev"].join(gi[["completion_time"]], on="request_id")
    late = niw.completion_time.isna() | (niw.completion_time > niw.arrival_timestamp + DAY)
    rows = []
    for m in MODELS:
        mm, nm = iw.model_type == m, niw.model_type == m
        tier = (iw.scenario == "IW-N") if m == "bloom-176b" else True
        sel = mm & tier & done
        rows.append(dict(model=m, iw_n=int(mm.sum()), iw_not_done=int((mm & ~done).sum()),
                         p95=iw.ttft[mm & done].quantile(.95), miss_pct=100 * miss[sel].mean(),
                         niw_n=int(nm.sum()), niw_late=int((nm & late).sum())))
    return pd.DataFrame(rows).set_index("model")


def niw_wait_max(trace, g):
    """NIW chờ ở Queue Manager lớn nhất trong ngày đầu, mỗi mô hình (mẫu mỗi 60 s): đến ≤ t < lúc thả."""
    niw = trace[trace.workload_type == "dev"].join(
        g.set_index("request_id").eval("release = completion_time - response_time")[["release"]], on="request_id")
    niw["release"] = niw.release.fillna(np.inf)
    ts = np.arange(0, DAY, 60)
    out = {}
    for m in MODELS:
        x = niw[niw.model_type == m]
        w = np.searchsorted(np.sort(x.arrival_timestamp.values), ts, side="right") - \
            np.searchsorted(np.sort(x.release.values), ts, side="right")
        out[m] = int(w.max())
    return pd.Series(out)


def memrule_day1(run):
    n = {m: 0 for m in MODELS}
    with open(run / "run.log", encoding="utf-8", errors="replace") as f:
        for line in f:
            if "MEMRULE," in line:
                p = line.strip().split("MEMRULE,")[1].split(",")
                if float(p[0]) < DAY and p[3] in ("up", "down"):
                    n[p[2]] += 1
    return pd.Series(n)


def load_trace(sl):
    return pd.read_csv(f"traces/{SLICES[sl]}.csv", usecols=["request_id", "arrival_timestamp", "workload_type",
                                                            "model_type", "scenario"])


def one_run(run, trace):
    last = pd.read_csv(run / "simulator.csv").iloc[-1]
    if last.event != "end" or last.time < END:
        raise ValueError(f"{run}: chưa chạy xong")
    mem = concat(str(run / "memory/*.csv"))
    mem = mem[["time", "instance"]].assign(
        model=mem.instance.str.split("_").str[1].str.replace(r"-[pd]$", "", regex=True))
    g = concat(str(run / "global_router/*.csv"))
    g["model_type"] = g.model_type.str.replace(r"-[pd]$", "", regex=True)
    r = day1_metrics(trace, g)
    r["ih_day1"] = instance_hours(mem, 3600, DAY)
    r["ih_day2"] = instance_hours(mem, DAY, END)
    r["niw_wait_max"] = niw_wait_max(trace, g)
    r["memrule_day1"] = memrule_day1(run)
    return r


def score(df, tol):
    """df: so_lieu (slice, mode, seed, model, …). Trả (k theo lát, chi tiết từng mô hình, bảng cặp)."""
    R = df[df["mode"] == "reactive"]
    rng = R.groupby(["slice", "model"]).niw_late.agg(lambda s: s.max() - s.min()).rename("reactive_range")
    k = rng.reset_index()
    k["k_gd2"] = k.model.map(tol.k_gd2)
    k["k"] = k[["k_gd2", "reactive_range"]].max(axis=1)
    k["quyet_dinh"] = np.where(k.reactive_range > k.k_gd2, "dao động Reactive", "k GĐ2")
    k = k.set_index(["slice", "model"])
    det, pairs = [], []
    for sl in SLICES:
        for s in SEEDS:
            x = df[(df.slice == sl) & (df["mode"] == "p1") & (df.seed == s)].set_index("model")
            r = R[(R.slice == sl) & (R.seed == s)].set_index("model")
            if x.empty or r.empty:
                continue
            ok_ih = x.ih_day1.sum() < r.ih_day1.sum()
            for m in MODELS:
                t, kk = tol.loc[m], k.loc[(sl, m), "k"]
                det.append(dict(slice=sl, seed=s, model=m,
                                p95=x.p95[m], p95_lim=1.10 * r.p95[m] + t.delta, ok_p95=x.p95[m] <= 1.10 * r.p95[m] + t.delta,
                                miss=x.miss_pct[m], miss_lim=r.miss_pct[m] + t.d, ok_miss=x.miss_pct[m] <= r.miss_pct[m] + t.d,
                                niw_late=x.niw_late[m], niw_lim=r.niw_late[m] + kk, ok_niw=x.niw_late[m] <= r.niw_late[m] + kk))
            d = pd.DataFrame(det[-len(MODELS):])
            fails = [f"{row.model} {c}" for row in d.itertuples()
                     for c, ok in (("P95", row.ok_p95), ("vi phạm", row.ok_miss), ("NIW", row.ok_niw)) if not ok]
            pairs.append(dict(slice=sl, seed=s, ih_p1=x.ih_day1.sum(), ih_reactive=r.ih_day1.sum(),
                              tiet_kiem_pct=100 * (1 - x.ih_day1.sum() / r.ih_day1.sum()),
                              c1_gio_may=ok_ih, c2_p95=bool(d.ok_p95.all()), c3_vi_pham=bool(d.ok_miss.all()),
                              c4_niw=bool(d.ok_niw.all()), truot=", ".join(fails)))
    p = pd.DataFrame(pairs)
    if len(p):
        p["dat"] = p.c1_gio_may & p.c2_p95 & p.c3_vi_pham & p.c4_niw
    return k, pd.DataFrame(det), p


def plot(df, out, pairs=None):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    tot = df.groupby(["slice", "mode", "seed"]).agg(ih=("ih_day1", "sum")).join(
        df[df.model == "llama2-70b"].set_index(["slice", "mode", "seed"]).p95).reset_index()
    style = {"reactive": ("Reactive", "s", "#222222"), "p1": ("P1", "o", "#1f6fd1"),
             "none": ("LT-UA gốc, seed 0 (không chấm)", "^", "#8a8a8a")}
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.6))
    for ax, sl in zip(axes, SLICES):
        d = tot[tot.slice == sl]
        for mode, (lab, mk, col) in style.items():
            e = d[d["mode"] == mode]
            if e.empty:
                continue
            kw = dict(facecolors="white", edgecolors=col, linewidths=2) if mode == "none" else dict(color=col)
            ax.scatter(e.ih, e.p95, marker=mk, s=60, label=lab, zorder=3, **kw)
            for i, r in enumerate(e.sort_values("p95").itertuples()):
                txt = f"s{r.seed}"
                if mode == "p1" and pairs is not None:
                    pr = pairs[(pairs.slice == sl) & (pairs.seed == r.seed)].iloc[0]
                    if not pr.dat:   # vòng đỏ + lý do trượt
                        ax.scatter(r.ih, r.p95, s=220, facecolors="none", edgecolors="#c0392b", linewidths=1.6, zorder=4)
                        txt += f" trượt: {pr.truot.replace('bloom-176b vi phạm', 'Bloom vi phạm IW-N')}"
                ax.annotate(txt, (r.ih, r.p95), xytext=(8, -10 + 9 * i), textcoords="offset points", fontsize=7,
                            color="#c0392b" if "trượt" in txt else "#555")
        ax.set_title(VI[sl], fontsize=10)
        ax.set_xlabel("Giờ máy ngày đầu (bỏ giờ khởi động)")
        ax.grid(alpha=.3)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
    axes[0].set_ylabel("TTFT P95 IW Llama-2 (s)")
    axes[0].legend(fontsize=8, frameon=False)
    n = "" if pairs is None else f"; P1 đạt {int(pairs.dat.sum())}/{len(pairs)} cặp (cần 6/6)"
    fig.suptitle(f"GĐ3: P1 và Reactive, 3 seed (s0–s2), chấm ngày đầu mỗi lát{n}", fontsize=11)
    fig.tight_layout()
    fig.savefig(out / "gd3_gio_may_p95.png", dpi=160)


def main(out):
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for sl in SLICES:
        trace = load_trace(sl)
        for run in sorted((ROOT / sl).glob("*_seed*")):
            if not run.is_dir():
                continue
            mode, seed = run.name.rsplit("_seed", 1)
            r = one_run(run, trace).reset_index()
            rows.append(r.assign(slice=sl, mode=mode, seed=int(seed)))
            print(sl, run.name, "xong", flush=True)
    df = pd.concat(rows, ignore_index=True)
    df.to_csv(out / "so_lieu.csv", index=False)
    tol = tolerances()
    tol.to_csv(out / "dung_sai.csv")
    k, det, pairs = score(df, tol)
    k.to_csv(out / "k_gd3.csv")
    det.to_csv(out / "cham_chi_tiet.csv", index=False)
    pairs.to_csv(out / "cham_cap.csv", index=False)
    tot = df.groupby(["slice", "mode", "seed"]).agg(ih_day1=("ih_day1", "sum"), ih_day2=("ih_day2", "sum")).join(
        df[df.model == "llama2-70b"].set_index(["slice", "mode", "seed"]).p95.rename("p95_llama2")).reset_index()
    mean = tot.groupby(["slice", "mode"]).agg(n_seed=("seed", "size"), ih_day1=("ih_day1", "mean"),
                                              p95_llama2=("p95_llama2", "mean"), ih_day2=("ih_day2", "mean"))
    mean.to_csv(out / "trung_binh.csv")
    pd.set_option("display.width", 250)
    print(tol.to_string(), k.to_string(), pairs.to_string(index=False), mean.to_string(), sep="\n\n")
    if len(pairs):
        print(f"\nP1 {'ĐẠT' if len(pairs) == 6 and pairs.dat.all() else 'KHÔNG ĐẠT'} GĐ3 "
              f"({int(pairs.dat.sum())}/{len(pairs)} cặp đạt; cần 6/6)")
    plot(df, out, pairs)


if __name__ == "__main__":
    if sys.argv[2:] == ["--chi-ve"]:   # vẽ lại từ CSV đã chấm
        o = Path(sys.argv[1])
        plot(pd.read_csv(o / "so_lieu.csv"), o, pd.read_csv(o / "cham_cap.csv"))
    else:
        main(Path(sys.argv[1]))
