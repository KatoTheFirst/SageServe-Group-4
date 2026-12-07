"""Chấm một biến thể theo TIEU_CHI_NIW.md mục 3 và lập bảng % so LT-UA gốc như bảng của lead.
Dùng (từ gốc worktree): python -m experiments.peak_correction.hoang_an_niw.cham_bien_the <biến thể> <seed ...> [--ra <thư mục>]
Bài của một (chính sách, seed) được tìm lần lượt ở: <ROOT>/<biến thể>, <ROOT>/chan_doan (seed 0–3), <ROOT>/xacnhan (seed 4, 5).
Điểm từng bài lưu ở <ROOT>/_phan_tich/diem_<chính sách>_seed<k>.csv (bài đã xong không đổi nên dùng lại).
(a) tổng NIW tồn của V ≤ LT-UA gốc cùng seed. (b) từng mô hình, ih/P95/vi phạm SLA IW của V ≤ admit_paced cùng seed + w,
w = lớn nhất − nhỏ nhất của chính admit_paced qua seed 0–3 (số của lead, admit_paced_24h_seeds.csv)."""
import sys
from pathlib import Path

import pandas as pd

from experiments.peak_correction.hoang_an_niw import cham_niw as C
from experiments.peak_correction.hoang_an_niw.chay_niw import ROOT

LEAD_PACED = Path("experiments/peak_correction/admit_paced_24h_seeds.csv")
METRICS = ["ih", "p95_s", "miss_pct", "iw_pending", "niw_pending", "niw_elapsed_mean_s"]
GRADED = {"ih": "giờ máy", "p95_s": "TTFT P95 IW", "miss_pct": "vi phạm SLA IW"}


def tolerances():
    p = pd.read_csv(LEAD_PACED)
    p = p[p.seed.isin(range(4))]
    return p.groupby("model")[list(GRADED)].agg(lambda s: s.max() - s.min())


def find(policy, seed, variant):
    for d in (variant, "chan_doan", "xacnhan"):
        f = ROOT / d / f"{policy}_seed{seed}"
        if f.exists():
            return f
    raise FileNotFoundError(f"{policy}_seed{seed}")


_trace = None


def points(policy, seed, variant):
    global _trace
    cache = ROOT / "_phan_tich" / f"diem_{policy}_seed{seed}.csv"
    if cache.exists():
        return pd.read_csv(cache).set_index("model")
    _trace = C.load_trace() if _trace is None else _trace
    x = C.score(find(policy, seed, variant), _trace)
    x.assign(policy=policy, seed=seed).to_csv(cache, index=False)
    return x.set_index("model")


def grade(variant, seeds):
    w = tolerances()
    rows, comp = [], []
    for s in seeds:
        v, p, o = (points(pol, s, variant) for pol in (variant, "paced", "original"))
        a_ok = bool(v.loc["ALL", "niw_pending"] <= o.loc["ALL", "niw_pending"])
        bad = [] if a_ok else [f"(a) NIW tồn {int(v.loc['ALL', 'niw_pending'])} > LT-UA gốc {int(o.loc['ALL', 'niw_pending'])}"]
        for m in C.MODELS:
            for col, vi in GRADED.items():
                if v.loc[m, col] > p.loc[m, col] + w.loc[m, col]:
                    bad.append(f"(b) {m} {vi} {v.loc[m, col]:.6g} > {p.loc[m, col]:.6g} + {w.loc[m, col]:.6g}")
        rows.append(dict(seed=s, a_niw_ton=a_ok, b_ok=not any(b.startswith("(b)") for b in bad), dat=not bad,
                         niw_ton_variant=int(v.loc["ALL", "niw_pending"]), niw_ton_paced=int(p.loc["ALL", "niw_pending"]),
                         niw_ton_ltua=int(o.loc["ALL", "niw_pending"]),
                         llama2_variant=int(v.loc["llama2-70b", "niw_pending"]), llama2_paced=int(p.loc["llama2-70b", "niw_pending"]),
                         llama2_ltua=int(o.loc["llama2-70b", "niw_pending"]),
                         late_true_variant=v.loc["ALL", "niw_late_true"] if "niw_late_true" in v else None,
                         ly_do="; ".join(bad)))
        for pol, d in ((variant, v), ("paced", p)):
            for m in [*C.MODELS, "ALL"]:
                r = dict(seed=s, policy=pol, model=m)
                for col in METRICS:
                    base, new = o.loc[m, col], d.loc[m, col]
                    r.update({f"{col}_ltua": base, f"{col}_moi": new, f"{col}_delta": new - base,
                              f"{col}_pct": 100 * (new - base) / base if base else float("nan")})
                comp.append(r)
    return pd.DataFrame(rows), pd.DataFrame(comp), w


def main():
    variant, seeds = sys.argv[1], [int(a) for a in sys.argv[2:] if a.isdigit()]
    out = Path(sys.argv[sys.argv.index("--ra") + 1]) if "--ra" in sys.argv else ROOT / "_phan_tich" / variant
    out.mkdir(parents=True, exist_ok=True)
    g, comp, w = grade(variant, seeds)
    tag = "_".join(map(str, seeds))
    g.to_csv(out / f"cham_{variant}_seed{tag}.csv", index=False)
    comp.to_csv(out / f"so_sanh_{variant}_seed{tag}.csv", index=False)
    pd.set_option("display.width", 250)
    pd.set_option("display.max_colwidth", 200)
    print("w (dung sai, từ 4 seed admit_paced của lead):\n", w.to_string())
    print("\nChấm:\n", g.to_string(index=False))
    show = comp[comp.model == "ALL"][["seed", "policy"] + [f"{c}_pct" for c in METRICS]]
    print("\n% so LT-UA gốc cùng seed (ALL):\n", show.round(2).to_string(index=False))
    print(f"\n{variant}: {'ĐẠT' if g.dat.all() else 'KHÔNG ĐẠT'} ({int(g.dat.sum())}/{len(g)} seed đạt)")


if __name__ == "__main__":
    main()
