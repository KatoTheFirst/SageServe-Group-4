"""Choose ILP peak margins on Sunday and Monday of the frozen week, before the Tuesday run.

Run from the repo root: python -m experiments.calibrate_ilp_peak
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from global_arbiter import MilpGlobalArbiter


WEEK = "composed_week_3regions_v2"
FIRST_HOUR, STOP_HOUR = 48, 96
MODELS = ("bloom-176b", "llama2-70b", "llama3.1-8b", "llama3.2-3b")
REGIONS = range(3)


def calibration_series(trace, forecast_dir, first_hour=FIRST_HOUR, stop_hour=STOP_HOUR):
    minutes = np.arange(first_hour * 60, stop_hour * 60)
    actual = np.zeros((len(minutes), len(MODELS), len(REGIONS)))
    predicted = np.empty_like(actual)
    columns = ["arrival_timestamp", "regions", "model_type", "workload_type", "prompt_size"]
    for chunk in pd.read_csv(trace, usecols=columns, dtype={"regions": str}, chunksize=150_000):
        iw = chunk.loc[chunk.arrival_timestamp.between(first_hour * 3600, stop_hour * 3600,
                                                      inclusive="left") & chunk.workload_type.eq("prod")]
        bins = (iw.arrival_timestamp // 60).astype(int) - minutes[0]
        regions = iw.regions.str.zfill(3).str[0].astype(int)
        models = iw.model_type.map({m: i for i, m in enumerate(MODELS)}).to_numpy(dtype=int)
        np.add.at(actual, (bins, models, regions), iw.prompt_size)
        if chunk.arrival_timestamp.iloc[-1] >= stop_hour * 3600:
            break
    for i, model in enumerate(MODELS):
        for r in REGIONS:
            file = forecast_dir / f"final_{model}_prod_1minute_region{r}_arima.csv"
            rows = pd.read_csv(file).set_index("Time").loc[60 * minutes]
            if not np.array_equal(rows.issue_time, minutes // 60 * 3600):
                raise ValueError(f"Unexpected forecast issue times in {file}")
            predicted[:, i, r] = rows.Predicted
    return actual, predicted


def candidates():
    yield {"peak_correction": "none"}
    for fraction in (0.1, 0.25, 0.5, 0.75, 1.0, 1.5, 2.0):
        yield {"peak_correction": "fixed", "peak_fixed_fraction": fraction}
    for hours in (6, 12, 24):
        for samples in (2, 4):
            for q in (0.75, 0.85, 0.90, 0.95):
                yield {"peak_correction": "quantile", "peak_history_hours": hours,
                       "peak_min_samples": samples, "peak_quantile": q}


def score(config, actual, predicted):
    rows = []
    for day in range(2):
        arbiter = MilpGlobalArbiter(".", 3600, "immediate", 86400, **config)
        arbiter.region_routers = REGIONS
        for hour in range(24):
            start = (day * 24 + hour) * 60
            forecast = predicted[start:start + 60]
            observed = actual[start:start + 60]
            for i, model in enumerate(MODELS):
                for region in (*REGIONS, None):
                    f = forecast[:, i, :].sum(axis=1) if region is None else forecast[:, i, region]
                    a = observed[:, i, :].sum(axis=1) if region is None else observed[:, i, region]
                    bound = arbiter._ilp_peak(hour * 60, model, region, f.max(), 0)
                    if hour:
                        rows.append((model, str(region), a.max(), bound))
            # Reveal observations only after every forecast for this hour is issued.
            for i, model in enumerate(MODELS):
                for region in REGIONS:
                    arbiter.observed[region, model].update(enumerate(observed[:, i, region], hour * 60))
    df = pd.DataFrame(rows, columns=["model", "region", "actual", "bound"])
    error = df.actual - df.bound
    df["loss"] = np.maximum(0.9 * error, -0.1 * error)
    sums = df.groupby(["model", "region"])[["loss", "actual"]].sum()
    if (sums.actual <= 0).any():
        raise ValueError("Cannot normalize a series with zero total peak load")
    return {"loss": (sums.loss / sums.actual).mean(), "coverage": (error <= 0).mean(),
            "covered": int((error <= 0).sum()), "observations": len(df)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("results/peak_section2"))
    args = parser.parse_args()
    actual, forecast = calibration_series(Path("traces") / f"{WEEK}.csv", Path("traces/forecasts") / WEEK)
    scores = [(config, score(config, actual, forecast)) for config in candidates()]
    winners = {}
    for mode in ("none", "fixed", "quantile"):
        eligible = [row for row in scores if row[0]["peak_correction"] == mode]
        winners[mode] = min(eligible, key=lambda row: row[1]["loss"])[0]
    args.out.mkdir(parents=True, exist_ok=True)
    table = pd.DataFrame([{**c, **s} for c, s in scores])
    table.to_csv(args.out / "calibration_scores.csv", index=False)
    (args.out / "locked_parameters.json").write_text(json.dumps(winners, indent=2) + "\n", encoding="utf-8")
    for c, s in scores:
        if c in winners.values():
            print(c, s)


if __name__ == "__main__":
    main()
