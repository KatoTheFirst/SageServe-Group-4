"""Prepare the Sunday slice or verify the four-hour simulator log against the original inputs."""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from experiments.calibrate_ilp_peak import FIRST_HOUR, MODELS, WEEK, calibration_series


def prepare(inputs, first_hour=FIRST_HOUR, hours=6, trace_file=None):
    inputs.mkdir(parents=True, exist_ok=True)
    start = first_hour * 3600
    stop = start + hours * 3600
    parts = []
    for chunk in pd.read_csv(f"traces/{WEEK}.csv", dtype={"regions": str}, chunksize=150_000):
        parts.append(chunk[chunk.arrival_timestamp.between(start, stop, inclusive="left")].copy())
        if chunk.arrival_timestamp.iloc[-1] >= stop:
            break
    trace = pd.concat(parts, ignore_index=True)
    trace["arrival_timestamp"] -= start
    trace["request_id"] = range(len(trace))
    trace.to_csv(trace_file or inputs / "sunday_6h.csv", index=False)
    for file in (Path("traces/forecasts") / WEEK).glob("final*.csv"):
        frame = pd.read_csv(file)
        col = "Time" if "issue_time" in frame else "arrival_timestamp"
        frame = frame[frame[col].between(start, stop, inclusive="left")].copy()
        frame[col] -= start
        if "issue_time" in frame:
            frame["issue_time"] -= start
        frame.to_csv(inputs / file.name, index=False)


def check(out):
    configs = json.loads(Path(__file__).with_name("locked_parameters.json").read_text())
    conf = configs["quantile"]
    inputs = out / "pilot_input"
    actual, predicted = calibration_series(inputs / "sunday_6h.csv", inputs, 0, 4)
    log = pd.read_csv(out / "pilot/ilp_peak_log.csv").set_index(["model", "region", "hour"])
    assert len(log) == 4 * 4 * 4 and log.index.is_unique
    for i, model in enumerate(MODELS):
        for region in ("0", "1", "2", "global"):
            def peaks(values):
                v = values[:, i, :]
                series = v.sum(axis=1) if region == "global" else v[:, int(region)]
                return series.reshape(4, 60).max(axis=1)
            raw, truth = peaks(predicted), peaks(actual)
            for hour in range(4):
                row = log.loc[(model, region, hour)]
                past = slice(max(1, hour - conf["peak_history_hours"]), hour)
                residuals = (truth - raw)[past]
                margin = max(0, np.quantile(residuals, conf["peak_quantile"])) if len(residuals) >= conf["peak_min_samples"] else 0
                assert row.correction == "quantile" and row.history_samples == len(residuals)
                np.testing.assert_allclose(
                    [row.actual_iw_peak_tpm, row.raw_iw_peak_tpm, row.margin_tpm, row.corrected_iw_peak_tpm, row.ilp_demand_tpm],
                    [truth[hour], raw[hour], margin, raw[hour] + margin, raw[hour] + margin + row.niw_buffer_tpm],
                    rtol=0, atol=1e-6,
                )
    print(f"{len(log)} verified rows, {(log.margin_tpm > 0).sum()} positive margins")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["prepare", "check"])
    parser.add_argument("--out", type=Path, default=Path("results/peak_section2"))
    args = parser.parse_args()
    if args.action == "prepare":
        prepare(args.out / "pilot_input")
    else:
        check(args.out)
