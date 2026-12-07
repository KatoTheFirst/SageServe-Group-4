"""Repeat the seed-0 paced or original configuration on the full trace."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess
import sys

import pandas as pd
import yaml

from experiments.peak_correction.compare_admission_day import END, ROOT, TRACE, score


def simulate(seed, overrides, folder):
    if folder.exists():
        events = pd.read_csv(folder / "simulator.csv")
        if tuple(events[["time", "event"]].iloc[-1]) == (END, "end"):
            return
        raise ValueError(f"Incomplete run in {folder}")
    folder.parent.mkdir(parents=True, exist_ok=True)
    print(f"Starting seed {seed}", flush=True)
    with (folder.parent / f"{folder.name}.stdout").open("w", encoding="utf-8") as log:
        subprocess.run([sys.executable, "run.py", *overrides, f"seed={seed}",
                        f"output_dir={folder.resolve().as_posix()}"],
                       stdout=log, stderr=subprocess.STDOUT, check=True)
    print(f"Finished seed {seed}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--original", action="store_true", help="Repeat the original LT-UA control")
    args = parser.parse_args()
    mode = "original" if args.original else "paced"
    initial = Path("results/peak_section3/none") if args.original else ROOT / mode
    overrides = yaml.safe_load((initial / ".hydra/overrides.yaml").read_text())
    overrides = [v for v in overrides if not v.startswith(("seed=", "output_dir="))]
    runs = {0: initial, **{seed: ROOT.with_name(f"admission_day_seed{seed}") / mode
                         for seed in (1, 2, 3)}}
    with ThreadPoolExecutor(max_workers=2) as pool:
        jobs = [pool.submit(simulate, seed, overrides, folder) for seed, folder in runs.items() if seed]
        for job in jobs:
            job.result()
    trace = pd.read_csv(f"traces/{TRACE}.csv", dtype={"regions": str},
                        usecols=["request_id", "model_type", "workload_type", "arrival_timestamp", "sla", "regions"])
    trace["origin"] = trace.pop("regions").str[0].astype(int)
    trace = trace.loc[trace.arrival_timestamp.between(0, END, inclusive="left")]
    reference = {}
    records = []
    for seed, folder in runs.items():
        cfg = yaml.safe_load((folder / ".hydra/config.yaml").read_text())
        assert cfg.pop("seed") == seed
        cfg.pop("output_dir")
        if seed == 0:
            reference = cfg
        if args.original:
            # The older control config predates these optional, inactive forecast settings.
            for key, default in (("peak_target_minutes", 1), ("peak_margin_scale", {})):
                cfg["global_arbiter"].setdefault(key, default)
        assert cfg == reference
        for row in score(folder, trace, cfg["controller"]["regions"]):
            records.append(dict(seed=seed, **{**row, "policy": mode}))
    result = pd.DataFrame(records)
    output = Path(__file__).with_name("ltua_original_24h_seeds.csv" if args.original else "admit_paced_24h_seeds.csv")
    result.to_csv(output, index=False)
    print(result.to_string(index=False))
    if args.original:
        paced = pd.read_csv(output.with_name("admit_paced_24h_seeds.csv")).set_index(["seed", "model"])
        original = result.set_index(["seed", "model"])
        assert original.index.equals(paced.index)
        metrics = ["ih", "p95_s", "miss_pct", "iw_pending", "niw_pending", "niw_elapsed_mean_s"]
        delta = paced[metrics] - original[metrics]
        percent = delta.div(original[metrics].where(original[metrics].ne(0))) * 100
        comparison = original[metrics].add_suffix("_original").join(paced[metrics].add_suffix("_paced"))
        comparison = comparison.join(delta.add_suffix("_delta")).join(percent.add_suffix("_change_pct"))
        comparison.to_csv(output.with_name("admit_paced_vs_ltua_24h.csv"))
        print(percent.xs("ALL", level="model").round(2).to_string())


if __name__ == "__main__":
    main()
