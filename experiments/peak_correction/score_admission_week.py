"""Score an admission run from its hourly logs and the released CSV trace."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import yaml


def hourly_logs(folder, hours):
    files = {file.stem for file in folder.glob("*.csv")}
    if files != {str(hour) for hour in range(hours)}:
        raise ValueError(f"Expected {hours} hourly logs in {folder}")
    return (folder / f"{hour}.csv" for hour in range(hours))


def load_arrivals(path, end, models):
    columns = ["request_id", "arrival_timestamp", "model_type", "workload_type", "sla", "regions"]
    types = {"model_type": pd.CategoricalDtype(models), "regions": str}
    frames = []
    offset = 0
    for frame in pd.read_csv(path, usecols=columns, dtype=types, chunksize=250_000):
        ids = frame.pop("request_id").to_numpy()
        if not np.array_equal(ids, np.arange(offset, offset + len(frame))):
            raise ValueError("Expected consecutive trace request IDs starting from zero")
        offset += len(frame)
        if frame["model_type"].isna().any() or not frame["workload_type"].isin(["prod", "dev"]).all():
            raise ValueError("Unknown model or workload in trace")
        frame["niw"] = frame.pop("workload_type").eq("dev")
        frame["origin"] = frame.pop("regions").str[0].astype("int8")
        frames.append(frame)
    arrivals = pd.concat(frames, ignore_index=True)
    if not arrivals["arrival_timestamp"].between(0, end, inclusive="left").all():
        raise ValueError("Expected the complete trace to fit inside the scoring window")
    return arrivals


def instance_hours(folder, hours, end, models):
    peaks = []
    for log in hourly_logs(folder / "memory", hours):
        samples = pd.read_csv(log, usecols=["time", "instance"]).query("0 <= time < @end")
        model = samples["instance"].str.split("_").str[1].rename("model")
        count = samples.groupby([model, "time"])["instance"].nunique().reset_index(name="count")
        peaks.append(count.groupby(["model", count["time"] // 900])["count"].max())
    bins = pd.concat(peaks).groupby(level=[0, 1]).max()
    if set(bins.index) != {(model, b) for model in models for b in range(end // 900)}:
        raise ValueError("Incomplete 15-minute instance counts")
    return bins.groupby(level=0).sum() / 4


def read_completions(folder, arrivals, regions, hours, end):
    n = len(arrivals)
    done = np.zeros(n, dtype=bool)
    seen = np.zeros(n, dtype=bool)
    completion = np.full(n, end, dtype=float)
    ttft = np.full(n, np.nan)
    arrival_time = arrivals["arrival_timestamp"].to_numpy()
    models = arrivals["model_type"].to_numpy()
    niw = arrivals["niw"].to_numpy()
    columns = ["request_id", "completion_time", "ttft", "model_type", "workload_type"]
    for log in hourly_logs(folder / "global_router", hours):
        rows = pd.read_csv(log, usecols=columns)
        ids = rows["request_id"].to_numpy(dtype=int)
        times = rows["completion_time"].to_numpy(dtype=float)
        if np.any((ids < 0) | (ids >= n)) or len(np.unique(ids)) != len(ids) or seen[ids].any():
            raise ValueError(f"Unknown or duplicate completion IDs in {log}")
        if not np.array_equal(rows["model_type"], models[ids]) or not np.array_equal(rows["workload_type"].eq("dev"), niw[ids]):
            raise ValueError(f"Completion differs from the trace in {log}")
        if not np.all(np.isfinite(times) & (times >= arrival_time[ids])):
            raise ValueError(f"Invalid completion time in {log}")
        seen[ids] = True
        inside = times <= end
        done[ids[inside]] = True
        completion[ids[inside]] = times[inside]
        ttft[ids[inside]] = rows["ttft"].to_numpy(dtype=float)[inside]

    served = np.full(n, -1, dtype="int8")
    for region in regions:
        logs = folder / "region_routers" / region["region_name"]
        for log in hourly_logs(logs, hours):
            rows = pd.read_csv(log, usecols=["request_id", "workload_type"])
            ids = rows.loc[rows["workload_type"].eq("dev"), "request_id"].to_numpy(dtype=int)
            if (np.any((ids < 0) | (ids >= n)) or not niw[ids].all()
                    or len(np.unique(ids)) != len(ids) or np.any(served[ids] != -1)):
                raise ValueError(f"Unexpected NIW completion IDs in {log}")
            served[ids] = region["region_id"]
    if np.any(done & niw & (served < 0)):
        raise ValueError("Some completed NIW are missing their serving region")
    if not np.isfinite(ttft[done & ~niw]).all():
        raise ValueError("Some completed IW are missing TTFT")
    return done, completion, ttft, served


def score(folder, trace, cfg):
    end = cfg["end_time"]
    if end <= 0 or end % 3600:
        raise ValueError("Scoring requires a positive, whole-hour simulation duration")
    events = pd.read_csv(folder / "simulator.csv")
    if events.empty or tuple(events[["time", "event"]].iloc[-1]) != (end, "end"):
        raise ValueError(f"Incomplete simulation in {folder}")
    hours = end // 3600
    regions = cfg["controller"]["regions"]
    models = sorted({ep["model_name"] for r in regions for ep in r["model_endpoints"]})
    arrivals = load_arrivals(trace, end, models)
    cost = instance_hours(folder, hours, end, models)
    done, completion, ttft, served = read_completions(folder, arrivals, regions, hours, end)
    elapsed = completion - arrivals["arrival_timestamp"].to_numpy()
    niw = arrivals["niw"].to_numpy()
    misses = ttft - cfg["global_router"]["overheads"]["routing_delay"] > arrivals["sla"].to_numpy()
    nonlocal_niw = done & niw & (served != arrivals["origin"].to_numpy())
    model_codes = arrivals["model_type"].cat.codes.to_numpy()
    records = []
    for code, model in enumerate([*models, "ALL"]):
        selected = np.ones(len(arrivals), dtype=bool) if model == "ALL" else model_codes == code
        iw = selected & ~niw
        finished_iw = iw & done
        selected_niw = selected & niw
        records.append({
            "seed": cfg["seed"],
            "policy": folder.name,
            "model": model,
            "ih": cost.sum() if model == "ALL" else cost[model],
            "iw_count": iw.sum(),
            "niw_count": selected_niw.sum(),
            "p95_s": np.quantile(ttft[finished_iw], 0.95),
            "miss_pct": 100 * misses[finished_iw].mean(),
            "iw_pending": (iw & ~done).sum(),
            "niw_pending": (selected_niw & ~done).sum(),
            "niw_elapsed_mean_s": elapsed[selected_niw].mean(),
            "niw_nonlocal_done": (selected & nonlocal_niw).sum(),
        })
    return pd.DataFrame.from_records(records)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    parser.add_argument("trace", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    cfg = yaml.safe_load((args.run / ".hydra/config.yaml").read_text(encoding="utf-8"))
    result = score(args.run, args.trace, cfg)
    with args.out.open("x", encoding="utf-8", newline="") as output:
        result.to_csv(output, index=False)
    print(result.to_string(index=False))


if __name__ == "__main__":
    main()
