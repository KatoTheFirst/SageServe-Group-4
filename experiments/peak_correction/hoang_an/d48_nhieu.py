"""Độ dao động giữa 5 seed của D48 (thứ Ba, T48b), theo từng mô hình: đọc kết quả đã có, không chạy mô phỏng mới.
Ra: <out>/d48_theo_seed.csv (mỗi chiến lược x seed x mô hình) và <out>/d48_dao_dong.csv (max - min giữa 5 seed).
Dùng (từ gốc worktree): python experiments/peak_correction/hoang_an/d48_nhieu.py <out>"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from analyze_s4 import MODELS, analyze  # noqa: E402

DIRS = {s: {0: Path(f"E:/SageServe_results_t48b/t48b_bac2/{s}/seed0"),
            **{k: Path(f"D:/SageServe_results/t48b_seed_nhieu/t48b_bac2/{s}/seed{k}") for k in (1, 2, 3, 4)}}
        for s in ("reactive", "lt_ua")}
TRACE = Path("traces/composed_day_3regions_v2.csv")


def niw_arrivals(trace):
    t = pd.read_csv(trace, usecols=["model_type", "workload_type"])
    return t[t.workload_type == "dev"].model_type.value_counts()


if __name__ == "__main__":
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    arr = niw_arrivals(TRACE)
    rows = []
    for strat, seeds in DIRS.items():
        for seed, d in seeds.items():
            res, _, _ = analyze(str(d), skip_hours=1)
            for m in MODELS:
                r = res.loc[m]
                pending = int(arr[m] - r.niw_done)
                assert pending >= 0, (strat, seed, m)
                rows.append(dict(strategy=strat, seed=seed, model=m, instance_hours=r.instance_hours,
                                 iw_ttft_p95=r.iw_ttft_p95, iw_sla_miss_pct=r["iw_sla_miss_%"],
                                 niw_arrivals=int(arr[m]), niw_done=int(r.niw_done), niw_pending=pending))
    df = pd.DataFrame(rows)
    df.to_csv(out / "d48_theo_seed.csv", index=False)
    cols = ["iw_ttft_p95", "iw_sla_miss_pct", "niw_pending", "instance_hours"]
    g = df.groupby(["strategy", "model"])[cols]
    spread = (g.max() - g.min()).add_suffix("_range").join(g.min().add_suffix("_min")).join(g.max().add_suffix("_max"))
    spread.to_csv(out / "d48_dao_dong.csv")
    pd.set_option("display.width", 250)
    print(df.to_string(index=False)); print(spread.to_string())
