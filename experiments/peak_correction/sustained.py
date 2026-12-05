"""Compare peak calibration over the VM startup interval with the one-minute policy."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path

import numpy as np
import pandas as pd

from experiments.calibrate_ilp_peak import MODELS, REGIONS, calibration_series
from experiments.peak_correction.analyze_holdout import summarize
from experiments.peak_correction.pilot import prepare
from experiments.peak_correction.run_holdout import TRACE as TUESDAY, run


THURSDAY = "composed_thursday_3regions_v2"
MODES = ("reactive", "none", "bloom_half", "sustained")


def compare_with_original(out):
    models = pd.read_csv(out / "holdout_models.csv")
    original = models.loc[models["mode"] == "none"].set_index("model")
    candidate = models.loc[models["mode"] == "sustained"].set_index("model")
    metrics = ["instance_hours", "iw_ttft_p95", "iw_sla_miss_%"]
    deltas = candidate[metrics] - original[metrics]
    quality_ok = deltas[metrics[1:]].le(0).all(axis=1)
    total_saving = -deltas.instance_hours.sum()
    deltas.assign(quality_held=quality_ok).to_csv(out / "vs_original.csv")
    print(f"LT-UA original comparison: savings {total_saving:.2f} instance-hours, "
          f"quality held for {quality_ok.sum()}/{len(quality_ok)} models, "
          f"passes={total_saving > 0 and quality_ok.all()}")


def verify_margins(root, trace):
    """Reconstruct every sustained decision from the frozen trace and issued forecasts."""
    actual, predicted = calibration_series(Path("traces") / f"{trace}.csv",
                                           Path("traces/forecasts") / trace, 0, 24)
    keys = ["model", "region", "hour"]
    logs = [pd.read_csv(root / mode / "ilp_peak_log.csv").query("0 <= hour < 24")
            .set_index(keys).sort_index() for mode in ("sustained", "bloom_half")]
    candidate, previous = logs
    pd.testing.assert_index_equal(candidate.index, previous.index)
    assert len(candidate) == 384 and candidate.index.is_unique
    np.testing.assert_allclose(candidate.niw_buffer_tpm, previous.niw_buffer_tpm, rtol=0, atol=1e-6)
    for i, model in enumerate(MODELS):
        for region in (*REGIONS, "global"):
            def hourly(values):
                series = values[:, i]
                return (series.sum(axis=1) if region == "global" else series[:, region]).reshape(24, 60)

            observed = hourly(actual)
            raw = hourly(predicted).max(axis=1)
            sustained = np.lib.stride_tricks.sliding_window_view(observed, 10, axis=1).mean(axis=-1).max(axis=1)
            errors = sustained - raw
            margins = np.zeros(24)
            for hour in range(3, 24):
                margins[hour] = max(0, np.quantile(errors[1:hour], 0.95))
            if model == "bloom-176b":
                margins *= 0.5
            rows = candidate.loc[(model, str(region))].reindex(range(24))
            for measured, expected in [(rows.raw_iw_peak_tpm, raw), (rows.actual_iw_peak_tpm, observed.max(axis=1)),
                                       (rows.margin_tpm, margins), (rows.ilp_demand_tpm, raw + margins + rows.niw_buffer_tpm)]:
                np.testing.assert_allclose(measured, expected, rtol=0, atol=1e-6)
    print(f"Verified all {len(candidate)} regional and global ILP targets.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare", "run", "compare"))
    parser.add_argument("--day", choices=("tuesday", "thursday"), default="thursday")
    parser.add_argument("--only", nargs="+", choices=MODES)
    parser.add_argument("--jobs", type=int, default=1)
    args = parser.parse_args()
    tuesday = args.day == "tuesday"
    trace = TUESDAY if tuesday else THURSDAY
    root = Path("results", "peak_section3" if tuesday else "peak_thursday").resolve()
    if args.action == "prepare":
        if tuesday:
            parser.error("Tuesday uses the released day trace.")
        prepare(Path("traces/forecasts") / trace, 144, 24, Path("traces") / f"{trace}.csv")
    elif args.action == "run":
        root.mkdir(parents=True, exist_ok=True)
        configs = json.loads(Path(__file__).with_name("locked_parameters.json").read_text())
        configs["bloom_half"] = configs["quantile"]
        configs["sustained"] = {}
        overrides = {"bloom_half": ["+global_arbiter.peak_margin_scale.bloom-176b=0.5"],
                     "sustained": ["global_arbiter=milp_sustained"]}
        with ThreadPoolExecutor(max_workers=args.jobs) as pool:
            jobs = []
            for mode in args.only or (("sustained",) if tuesday else MODES):
                jobs.append(pool.submit(run, mode, root, configs, trace, overrides.get(mode, ())))
            for job in jobs:
                job.result()
    else:
        verify_margins(root, trace)
        out = Path(__file__).with_name("sustained_results") / args.day
        summarize(root, out, trace, MODES)
        compare_with_original(out)


if __name__ == "__main__":
    main()
