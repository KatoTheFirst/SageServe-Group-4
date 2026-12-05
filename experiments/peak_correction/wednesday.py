"""Validate the preselected half margin for Bloom against full P95 and Reactive on Wednesday."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path

import numpy as np
import pandas as pd

from experiments.peak_correction.analyze_holdout import summarize
from experiments.peak_correction.pilot import prepare
from experiments.peak_correction.run_holdout import TRACE as TUESDAY_TRACE, run


TRACE = "composed_wednesday_3regions_v2"
MODES = ("reactive", "bloom_half", "quantile")
ROOT = Path("results/peak_wednesday").resolve()


def compare(root, trace, out):
    # A scaling decision at the terminal tick can log a forecast for a 25th, unsimulated hour.
    full, half = [pd.read_csv(root / m / "ilp_peak_log.csv").query("0 <= hour < 24")
                  .set_index(["model", "region", "hour"]).sort_index()
                  for m in ("quantile", "bloom_half")]
    pd.testing.assert_index_equal(full.index, half.index)
    assert len(full) == 384 and full.index.is_unique
    factors = np.where(full.index.get_level_values("model") == "bloom-176b", 0.5, 1.0)
    np.testing.assert_allclose(half.margin_tpm, full.margin_tpm * factors, atol=1e-6, rtol=0)
    np.testing.assert_allclose(half.niw_buffer_tpm, full.niw_buffer_tpm, atol=1e-6, rtol=0)
    summarize(root, out, trace, MODES)
    models = pd.read_csv(out / "holdout_models.csv").set_index("model")
    metrics = ["instance_hours", "iw_ttft_p95", "iw_sla_miss_%"]
    ref = models.loc[models["mode"] == "reactive", metrics].add_suffix("_reactive")
    variants = models.loc[models["mode"] != "reactive", ["mode", *metrics]].join(ref)
    variants["ih_change"] = variants.instance_hours - variants.instance_hours_reactive
    variants["p95_change_pct"] = 100 * (variants.iw_ttft_p95 / variants.iw_ttft_p95_reactive - 1)
    variants["meets_both_for_model"] = (variants.ih_change < 0) & (variants.p95_change_pct <= 10)
    variants.to_csv(out / "model_comparison.csv")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["prepare", "run", "compare"])
    parser.add_argument("--jobs", type=int, default=2)
    parser.add_argument("--only", nargs="+", choices=MODES)
    parser.add_argument("--replay-tuesday", action="store_true", help="Reuse section 3 controls on the design day")
    args = parser.parse_args()
    root = Path("results/peak_section3").resolve() if args.replay_tuesday else ROOT
    trace = TUESDAY_TRACE if args.replay_tuesday else TRACE
    if args.action == "prepare":
        if args.replay_tuesday:
            parser.error("Tuesday uses the released section 3 trace and forecasts")
        # Week starts Friday. Wednesday occupies hours [120, 144).
        prepare(Path("traces/forecasts") / TRACE, 120, 24, Path("traces") / f"{TRACE}.csv")
    elif args.action == "run":
        root.mkdir(exist_ok=True, parents=True)
        configs = json.loads(Path(__file__).with_name("locked_parameters.json").read_text())
        configs["bloom_half"] = configs["quantile"]
        with ThreadPoolExecutor(max_workers=args.jobs) as pool:
            jobs = []
            for mode in args.only or (("bloom_half",) if args.replay_tuesday else MODES):
                extra = ["+global_arbiter.peak_margin_scale.bloom-176b=0.5"] if mode == "bloom_half" else []
                jobs.append(pool.submit(run, mode, root, configs, trace, extra))
            for job in jobs:
                job.result()
    else:
        out = Path(__file__).with_name("tuesday_replay" if args.replay_tuesday else "wednesday_results")
        compare(root, trace, out)
