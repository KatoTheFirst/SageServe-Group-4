"""Bảng, chấm điểm và biểu đồ theo TIEU_CHI.md (mục 1–4) cho mọi phương án: bài mới ở E:/SageServe_results_caitien
và các dòng có sẵn trong CSV của lead.
Dùng (từ gốc worktree): python experiments/peak_correction/hoang_an/do_so.py <thư mục ra>"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

sys.path.insert(0, str(Path.cwd()))   # chạy từ gốc worktree
from analyze_s4 import MODELS, analyze, concat  # noqa: E402

ROOT = Path("E:/SageServe_results_caitien")
PC = Path("experiments/peak_correction")
DAYS = {"tuesday": "composed_day_3regions_v2", "wednesday": "composed_wednesday_3regions_v2",
        "thursday": "composed_thursday_3regions_v2"}
VI = {"tuesday": "Thứ Ba", "wednesday": "Thứ Tư", "thursday": "Thứ Năm"}
LEAD = {"tuesday": [PC / "holdout/holdout_models.csv", PC / "sustained_results/tuesday/holdout_models.csv"],
        "wednesday": [PC / "wednesday_results/holdout_models.csv"],
        "thursday": [PC / "sustained_results/thursday/holdout_models.csv"]}
NEW = ("sustained_l2", "rising")
COLS = ["instance_hours", "iw_ttft_p95", "iw_sla_miss_pct", "niw_done"]


def niw_arrivals(day):
    t = pd.read_csv(f"traces/{DAYS[day]}.csv", usecols=["model_type", "workload_type"])
    return t[t.workload_type == "dev"].model_type.value_counts()


def lead_rows(day):
    rows = []
    for f in LEAD[day]:
        d = pd.read_csv(f).rename(columns={"iw_sla_miss_%": "iw_sla_miss_pct"})
        rows.append(d[["mode", "model"] + COLS].assign(source=f.as_posix()))
    if day == "tuesday":
        a = pd.read_csv(PC / "adaptive_results/tuesday.csv").rename(columns={"iw_sla_miss_%": "iw_sla_miss_pct"})
        rows.append(a[["mode", "model"] + COLS].assign(source=(PC / "adaptive_results/tuesday.csv").as_posix()))
    return pd.concat(rows, ignore_index=True)


def my_rows(day):
    rows = []
    for d in sorted((ROOT / day).glob("*/simulator.csv")):
        run = d.parent
        last = pd.read_csv(d).iloc[-1]
        if last.event != "end" or last.time < 86400:
            raise ValueError(f"{run}: chưa chạy xong")
        res, _, _ = analyze(str(run), skip_hours=1)
        g = concat(str(run / "global_router/*.csv"))
        g["model_type"] = g.model_type.str.replace(r"-[pd]$", "", regex=True)
        on_time = g[(g.workload_type == "dev") & (g.completion_time <= 86400)].groupby("model_type").size()
        for m in MODELS:
            r = res.loc[m]
            assert on_time.get(m, 0) == r.niw_done, (run, m)   # mọi NIW hoàn tất đều trước 86.400 s
            rows.append(dict(mode=run.name, model=m, instance_hours=r.instance_hours, iw_ttft_p95=r.iw_ttft_p95,
                             iw_sla_miss_pct=r["iw_sla_miss_%"], niw_done=r.niw_done, source=run.as_posix()))
    return pd.DataFrame(rows)


def merge(day, checks):
    """Gộp số lead và số mới; một phương án có ở nhiều nguồn thì phải trùng (≤ 1e-9), giữ nguồn đầu."""
    allr = pd.concat([lead_rows(day), my_rows(day)], ignore_index=True)
    keep = []
    for mode, g in allr.groupby("mode", sort=False):
        srcs = list(dict.fromkeys(g.source))
        base = g[g.source == srcs[0]].set_index("model")[COLS]
        for s in srcs[1:]:
            other = g[g.source == s].set_index("model")[COLS]
            diff = float((base - other.loc[base.index]).abs().max().max())
            checks.append(dict(day=day, mode=mode, a=srcs[0], b=s, max_abs_diff=diff, trung=diff <= 1e-9))
        keep.append(g[g.source == srcs[0]])
    out = pd.concat(keep, ignore_index=True)
    arr = niw_arrivals(day)
    out["niw_pending"] = out.model.map(arr) - out.niw_done
    return out.assign(day=day)


def score(df, tol):
    rows = []
    for (day, mode), g in df.groupby(["day", "mode"], sort=False):
        ref = df[(df.day == day) & (df["mode"] == "reactive")].set_index("model")
        g = g.set_index("model")
        for m in MODELS:
            r, x, t = ref.loc[m], g.loc[m], tol.loc[m]
            lim = 1.10 * r.iw_ttft_p95
            rows.append(dict(day=day, mode=mode, model=m, instance_hours=x.instance_hours,
                             iw_ttft_p95=x.iw_ttft_p95, p95_limit=lim + t.delta,
                             iw_sla_miss_pct=x.iw_sla_miss_pct, miss_limit=r.iw_sla_miss_pct + t.d,
                             niw_pending=x.niw_pending, pending_limit=r.niw_pending + t.n,
                             ok_p95=x.iw_ttft_p95 <= lim + t.delta,
                             ok_miss=x.iw_sla_miss_pct <= r.iw_sla_miss_pct + t.d,
                             ok_pending=x.niw_pending <= r.niw_pending + t.n,
                             sat_nguong=abs(x.iw_ttft_p95 - lim) <= t.delta))
    s = pd.DataFrame(rows)
    s["ok"] = s.ok_p95 & s.ok_miss & s.ok_pending
    return s


def why(g):
    bad = []
    for _, r in g.iterrows():
        short = r.model.replace("bloom-176b", "Bloom").replace("llama2-70b", "L2").replace("llama3.1-8b", "L3.1") \
            .replace("llama3.2-3b", "L3.2")
        bad += [f"{short} {k}" for k, c in (("P95", r.ok_p95), ("SLA", r.ok_miss), ("NIW", r.ok_pending)) if not c]
    return ", ".join(bad)


def plot(day, tot, out):
    d = tot[tot.day == day]
    ref = d[d["mode"] == "reactive"].iloc[0]
    fig, ax = plt.subplots(figsize=(8, 5))
    lim = ref.p95_limit_llama2
    ytop = 1.12 * lim   # điểm vượt khung vẽ ở mép trên (tam giác) kèm số thật
    ax.axhline(lim, color="#888", lw=1, ls="--")
    ax.text(0.01, lim, "ngưỡng P95 Llama-2 (110% Reactive + δ)", va="bottom", fontsize=8, color="#555",
            transform=ax.get_yaxis_transform())
    offsets = [(0, 14), (0, -18), (0, 28), (0, -32)]
    n_over = 0
    for i, (_, r) in enumerate(d.sort_values("total_ih").iterrows()):
        y, over = min(r.p95_llama2, ytop), r.p95_llama2 > ytop
        if r["mode"] == "reactive":
            kw = dict(marker="s", s=70, color="#222")
        else:
            col = "#1f6fd1" if r["mode"] in NEW else "#8a8a8a"
            kw = dict(s=70, color=col) if r.dat else dict(s=70, facecolors="white", edgecolors=col, linewidths=2)
            kw["marker"] = "^" if over else "o"
        ax.scatter(r.total_ih, y, zorder=3, clip_on=False, **kw)
        lab = r["mode"] + ("" if r["mode"] == "reactive" else (" (đạt)" if r.dat else " (trượt)"))
        if over:
            lab += f"\nP95 {r.p95_llama2:.2f} s"
        if over:
            dx, dy, ha = (-8, -30, "right") if n_over % 2 == 0 else (8, -30, "left")
            n_over += 1
        else:
            (dx, dy), ha = offsets[i % 4], "center"
        ax.annotate(lab, (r.total_ih, y), xytext=(dx, dy), textcoords="offset points", fontsize=8, ha=ha,
                    va="center", arrowprops=dict(arrowstyle="-", color="#bbb", lw=.6))
    lo = min(d.p95_llama2.min(), lim)
    ax.set_ylim(lo - 0.12 * (ytop - lo) - 0.1, ytop)
    xs = d.total_ih
    ax.set_xlim(xs.min() - 0.08 * (xs.max() - xs.min()) - 5, xs.max() + 0.08 * (xs.max() - xs.min()) + 5)
    ax.set_xlabel("Tổng giờ máy (bỏ giờ khởi động)")
    ax.set_ylabel("TTFT P95 IW Llama-2 (s)")
    ax.set_title(f"{VI[day]}: giờ máy và P95 Llama-2, seed 0 (đặc = đạt cả 4 mô hình, rỗng = trượt;"
                 f"\nxanh = biến thể mới, xám = phương án lead, vuông = Reactive)", fontsize=9)
    ax.grid(alpha=.3)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    fig.tight_layout()
    fig.savefig(out / f"gio_may_p95_{day}.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    t = pd.read_csv(ROOT / "_phan_tich/d48_dao_dong.csv").query("strategy == 'reactive'").set_index("model")
    tol = pd.DataFrame({"delta": t.iw_ttft_p95_range, "d": t.iw_sla_miss_pct_range, "n": t.niw_pending_range})
    checks = []
    df = pd.concat([merge(day, checks) for day in DAYS], ignore_index=True)
    s = score(df, tol)
    s.to_csv(out / "cham_theo_mo_hinh.csv", index=False)
    tot = s.groupby(["day", "mode"], sort=False).apply(lambda g: pd.Series(dict(
        total_ih=g.instance_hours.sum(),
        p95_llama2=g.set_index("model").loc["llama2-70b", "iw_ttft_p95"],
        p95_limit_llama2=g.set_index("model").loc["llama2-70b", "p95_limit"],
        dat=bool(g.ok.all()), sat_nguong=", ".join(g.model[g.sat_nguong]), truot_vi=why(g)))).reset_index()
    tot.loc[tot["mode"] == "reactive", ["dat", "truot_vi"]] = [True, "(mốc)"]
    tot.to_csv(out / "bang_theo_ngay.csv", index=False)
    wide = tot.pivot(index="mode", columns="day", values="dat")
    ih = tot.pivot(index="mode", columns="day", values="total_ih")
    ung = pd.DataFrame({f"dat_{d}": wide.get(d) for d in DAYS}).join(
        pd.DataFrame({f"ih_{d}": ih.get(d) for d in DAYS}))
    ung["du_3_ngay"] = ung[[f"ih_{d}" for d in DAYS]].notna().all(axis=1)
    ung["ung_vien"] = ung.du_3_ngay & ung[[f"dat_{d}" for d in DAYS]].fillna(False).astype(bool).all(axis=1)
    ung.loc["reactive", "ung_vien"] = False
    ung["ih_3_ngay"] = ung[[f"ih_{d}" for d in DAYS]].sum(axis=1, min_count=3)
    ung.sort_values("ih_3_ngay").to_csv(out / "cham_ung_vien.csv")
    pd.DataFrame(checks).to_csv(out / "kiem_trung_nguon.csv", index=False)
    for day in DAYS:
        plot(day, tot, out)
    pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 80)
    print(pd.DataFrame(checks).to_string(index=False))
    print(tot.round(3).to_string(index=False))
    print(ung.sort_values("ih_3_ngay").to_string())
