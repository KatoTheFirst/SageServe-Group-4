"""Compare Bloom batch admission and matched controls on the peak window for two seeds."""
from concurrent.futures import ThreadPoolExecutor

import pandas as pd

from experiments.peak_correction.peak_screen import END, INPUT, OUT, ROOT, metrics, prepare, simulate


def niw_elapsed(arrivals, completions, end):
    """Count each NIW from arrival to completion or cutoff, including unfinished work."""
    finishes = arrivals.join(completions, on="request_id", validate="one_to_one")
    pending = finishes.completion_time.isna() | finishes.completion_time.gt(end)
    elapsed = finishes.completion_time.mask(pending, end) - finishes.arrival_timestamp
    if (elapsed < 0).any():
        raise ValueError("NIW completion precedes its trace arrival")
    return pd.DataFrame({
        "niw_elapsed_mean_s": elapsed.groupby(finishes.model_type).mean(),
        "niw_pending_60s": (pending & elapsed.ge(60)).groupby(finishes.model_type).sum(),
    })


def main():
    roots = [(0, ROOT), (1, ROOT / "seed1")]
    if not (INPUT / "peak.csv").is_file():
        prepare()
    modes = ("original", "queue_pressure", "queue_batch_scale", "admit_local", "admit_remote",
             "admit_observe", "admit_paced")
    missing = []
    for mode in modes:
        for seed, root in roots:
            root.mkdir(parents=True, exist_ok=True)
            folder = root / mode
            if not folder.exists():
                missing.append((mode, root, seed))
                continue
            events_file = folder / "simulator.csv"
            if events_file.is_file():
                events = pd.read_csv(events_file)
                if not events.empty and tuple(events[["time", "event"]].iloc[-1]) == (END, "end"):
                    continue
            raise ValueError(f"Unfinished run in {folder}; wait for it or move its files before retrying.")
    with ThreadPoolExecutor(max_workers=2) as pool:
        jobs = [pool.submit(simulate, *args) for args in missing]
        for job in jobs:
            job.result()
    trace = pd.read_csv(INPUT / "peak.csv", usecols=["request_id", "arrival_timestamp", "model_type", "workload_type"])
    arrivals = trace.loc[trace.workload_type.eq("dev") & trace.arrival_timestamp.between(3600, END, inclusive="left")]
    records = []
    for seed, root in roots:
        for mode in modes:
            files = sorted((root / mode / "global_router").glob("*.csv"))
            completions = pd.concat([pd.read_csv(f, usecols=["request_id", "completion_time", "workload_type"])
                                     for f in files])
            dev = completions.loc[completions.workload_type.eq("dev")].set_index("request_id")
            extra = niw_elapsed(arrivals, dev.completion_time, END)
            records.append(metrics(mode, root).join(extra).assign(seed=seed, policy=mode))
    result = pd.concat(records).rename_axis("model")
    OUT.mkdir(exist_ok=True)
    result.to_csv(OUT / "admission.csv")
    print(result.groupby(["seed", "policy"])[["ih", "iw_pending", "niw_pending"]].sum().to_string())


if __name__ == "__main__":
    main()
