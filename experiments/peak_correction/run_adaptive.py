"""Run or evaluate the two adaptive policies on the released 24-hour Tuesday trace."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

from analyze_s4 import analyze
from experiments.peak_correction.run_holdout import run


ROOT = Path("results/adaptive_tuesday").resolve()
OUT = Path(__file__).with_name("adaptive_results")
METRICS = ["instance_hours", "iw_ttft_p95", "iw_sla_miss_%"]
MODES = ("trend", "trend_pressure")


def simulate(mode):
    if mode == "none":
        run(mode, ROOT, {mode: {"peak_correction": "none"}})
        return
    overrides = ["global_arbiter=milp_adaptive"]
    if mode == "trend_pressure":
        overrides.extend(f"controller.regions.{r}.arbiter=adaptive_pressure" for r in range(3))
    run(mode, ROOT, {mode: {}}, overrides=overrides)


def read_metrics(mode):
    path = ROOT / mode
    events = pd.read_csv(path / "simulator.csv")
    if events.empty or tuple(events[["time", "event"]].iloc[-1]) != (86400, "end"):
        raise ValueError(f"Incomplete simulation: {mode}")
    for kind in ("global_router", "memory", "summary"):
        if {f.stem for f in (path / kind).glob("*.csv")} != {str(h) for h in range(24)}:
            raise ValueError(f"Incomplete {kind} logs: {mode}")
    return analyze(path, skip_hours=1)[0][[*METRICS, "iw_done", "niw_done"]].rename_axis("model")


def compare():
    original = read_metrics("none")
    rows = []
    for mode in MODES:
        current = read_metrics(mode)
        pd.testing.assert_index_equal(original.index, current.index, check_names=False)
        if current.isna().any().any() or original.isna().any().any():
            raise ValueError("Missing per-model metrics")
        diff = current - original
        quality = diff[METRICS[1:]].le(0).all(axis=1)
        passed = diff.instance_hours.sum() < 0 and quality.all()
        rows.append(original.add_suffix("_original").join(current).join(diff.add_prefix("delta_"))
                    .assign(mode=mode, quality_held=quality, passes=passed))
        print(mode, "delta IH", diff.instance_hours.sum(), "quality held", int(quality.sum()), "passes", passed)
    OUT.mkdir(exist_ok=True)
    pd.concat(rows).to_csv(OUT / "tuesday.csv")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("run", "compare"))
    args = parser.parse_args()
    if args.action == "run":
        ROOT.mkdir(parents=True, exist_ok=True)
        with ThreadPoolExecutor(max_workers=2) as pool:
            list(pool.map(simulate, ("none", *MODES)))
    else:
        compare()
