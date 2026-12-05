"""Dao động giữa 5 seed D48 (thứ Ba) cho chỉ số GĐ2: vi phạm SLA IW theo tầng (IW-F, IW-N) của Bloom và số NIW xong
tới cuối ngày theo mô hình. Chỉ đọc kết quả đã có. Ra: E:/SageServe_results_caitien/_phan_tich/d48_tang*.csv"""
import glob
import sys
from pathlib import Path

import pandas as pd

WT = Path("E:/SageServe_wt_caitien")
sys.path.insert(0, str(WT))
from analyze_s4 import MODELS, ROUTING_DELAY, sla_of  # noqa: E402

DIRS = {s: {0: Path(f"E:/SageServe_results_t48b/t48b_bac2/{s}/seed0"),
            **{k: Path(f"D:/SageServe_results/t48b_seed_nhieu/t48b_bac2/{s}/seed{k}") for k in (1, 2, 3, 4)}}
        for s in ("reactive", "lt_ua")}
OUT = Path("E:/SageServe_results_caitien/_phan_tich")

sc = pd.read_csv(WT / "traces/composed_day_3regions_v2.csv", usecols=["request_id", "scenario"]).set_index(
    "request_id", verify_integrity=True).scenario
rows = []
for strat, seeds in DIRS.items():
    for seed, d in seeds.items():
        g = pd.concat(pd.read_csv(f) for f in glob.glob(str(d / "global_router/*.csv")))
        g["model"] = g.model_type.str.replace(r"-[pd]$", "", regex=True)
        iw = g[(g.workload_type == "prod") & (g.model == "bloom-176b")]
        tier = iw.request_id.map(sc)
        miss = (iw.ttft - ROUTING_DELAY) > sla_of(iw)
        r = dict(strategy=strat, seed=seed,
                 bloom_iwf_miss_pct=100 * miss[tier == "IW-F"].mean(), bloom_iwn_miss_pct=100 * miss[tier == "IW-N"].mean())
        niw = g[(g.workload_type == "dev") & (g.completion_time <= 86400) & (g.response_time <= 86400)]
        for m in MODELS:
            r[f"niw_on_time_{m}"] = int((niw.model == m).sum())
        rows.append(r)
df = pd.DataFrame(rows)
df.to_csv(OUT / "d48_tang_theo_seed.csv", index=False)
g = df.drop(columns="seed").groupby("strategy")
spread = pd.concat({"min": g.min(), "max": g.max(), "range": g.max() - g.min()}, axis=1)
spread.to_csv(OUT / "d48_tang_dao_dong.csv")
pd.set_option("display.width", 250)
print(df.round(4).to_string(index=False))
print(spread.T.round(4).to_string())
