"""Screen policies on the three busiest consecutive hours of the released Tuesday trace."""
from concurrent.futures import ThreadPoolExecutor
import argparse
from pathlib import Path

import pandas as pd

from analyze_s4 import ROUTING_DELAY, analyze, concat, sla_of
from experiments.peak_correction.run_holdout import TRACE, run


ROOT = Path("results/peak_screen").resolve()
INPUT = ROOT / "inputs"
OUT = Path(__file__).with_name("peak_screen_results")
MODES = ("original", "queue", "pool", "queue_pressure", "queue_bloom", "deadline_trend", "queue_backlog", "queue_inflight")
END = 4 * 3600


def prepare():
    day = pd.read_csv(f"traces/{TRACE}.csv", dtype={"regions": str})
    iw = day.loc[day.workload_type == "prod"]
    hourly = iw.groupby(iw.arrival_timestamp.astype(int) // 3600).prompt_size.sum().reindex(range(24), fill_value=0)
    last = int(hourly.rolling(3).sum().iloc[3:].idxmax())
    start = (last - 3) * 3600
    INPUT.mkdir(parents=True, exist_ok=True)
    frame = day.loc[day.arrival_timestamp.between(start, start + END, inclusive="left")].copy()
    frame.arrival_timestamp -= start
    frame["request_id"] = range(len(frame))
    frame.to_csv(INPUT / "peak.csv", index=False)
    for path in (Path("traces/forecasts") / TRACE).glob("final*.csv"):
        f = pd.read_csv(path)
        col = "Time" if "issue_time" in f else "arrival_timestamp"
        f = f.loc[f[col].between(start, start + END, inclusive="left")].copy()
        f[col] -= start
        if "issue_time" in f:
            f["issue_time"] -= start
        f.to_csv(INPUT / path.name, index=False)
    print(f"Warmup at {start//3600}:00, scoring hours {last-2} through {last} inclusive", flush=True)


def simulate(mode, root=ROOT, seed=0):
    extra = [f"seed={seed}", f"end_time={END}", f"trace.dir={INPUT.as_posix()}", f"global_arbiter.arima_traces={INPUT.as_posix()}"]
    admission = mode in ("admit_local", "admit_remote", "admit_paced", "admit_universal", "admit_observe")
    if admission or mode in ("queue", "queue_pressure", "queue_bloom", "queue_backlog", "queue_inflight",
                             "queue_retention", "queue_batch_scale"):
        extra += [f"controller.regions.{r}.model_endpoints.{i}.model_endpoint_router=queue_router"
                  for r in range(3) for i in range(4)]
    if mode == "pool":
        extra.append("router.token_count=pool")
    if mode == "queue_pressure" or admission:
        extra += [f"controller.regions.{r}.arbiter=adaptive_pressure" for r in range(3)]
    if admission:
        extra += ["global_router=batch_admission", f"global_router.admission_mode={mode.removeprefix('admit_')}"]
    if mode == "queue_bloom":
        extra += [f"controller.regions.{r}.arbiter=bloom_capacity" for r in range(3)]
    if mode == "queue_backlog":
        extra += [f"controller.regions.{r}.arbiter=backlog_capacity" for r in range(3)]
    if mode == "queue_inflight":
        extra += [f"controller.regions.{r}.arbiter=pending_capacity" for r in range(3)]
    if mode == "queue_retention":
        extra += [f"controller.regions.{r}.arbiter=backlog_retention" for r in range(3)]
    if mode == "queue_batch_scale":
        extra += [f"controller.regions.{r}.arbiter=backlog_scale_up" for r in range(3)]
    if mode == "deadline_trend":
        extra += ["queue_policy=dpa", "global_arbiter=milp_adaptive"]
    run(mode, root, {mode: {}}, "peak", extra)


def metrics(mode, root=ROOT):
    folder = root / mode
    events = pd.read_csv(folder / "simulator.csv")
    if events.empty or tuple(events[["time", "event"]].iloc[-1]) != (END, "end"):
        raise ValueError(f"Incomplete run: {mode}")
    for kind in ("memory", "global_router", "summary"):
        if {p.stem for p in (folder / kind).glob("*.csv")} != {"0", "1", "2", "3"}:
            raise ValueError(f"Incomplete {kind} logs: {mode}")
    _, bins, _ = analyze(folder, skip_hours=1)
    cost = bins.loc[bins.bin < END // 900].groupby("model").instance.sum() / 4
    trace = pd.read_csv(INPUT / "peak.csv", usecols=["request_id", "arrival_timestamp", "model_type", "workload_type"])
    arrivals = trace.loc[trace.arrival_timestamp >= 3600]
    done = concat(str(folder / "global_router/*.csv")).set_index("request_id")
    if not done.index.is_unique:
        raise ValueError(f"Duplicate completion IDs: {mode}")
    requests = arrivals.join(done[["completion_time", "ttft", "sla"]], on="request_id")
    iw = requests.loc[requests.workload_type == "prod"]
    finished = iw.loc[iw.completion_time <= END].copy()
    finished["miss"] = finished.ttft - ROUTING_DELAY > sla_of(finished)
    g = finished.groupby("model_type")
    result = pd.DataFrame({"ih": cost, "p95_s": g.ttft.quantile(.95), "miss_pct": g.miss.mean()*100,
                           "iw_pending": iw.groupby("model_type").size()-g.size()})
    niw = requests.loc[requests.workload_type == "dev"]
    result["niw_pending"] = (~niw.completion_time.le(END)).groupby(niw.model_type).sum()
    if len(result) != 4 or result.isna().any().any():
        raise ValueError(f"Missing model data: {mode}")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--resume", action="store_true", help="Reuse completed runs from this screen")
    parser.add_argument("--explore", action="store_true", help="Evaluate every variant even after a pass")
    args = parser.parse_args()
    if not args.resume:
        prepare()
        with ThreadPoolExecutor(max_workers=2) as pool:
            list(pool.map(simulate, MODES[:2]))
    ref = metrics("original")
    records = [ref.assign(policy="original")]
    totals = [{"policy": "original", "instance_hours": ref.ih.sum(), "delta_ih": 0.0,
               "iw_pending": ref.iw_pending.sum(), "niw_pending": ref.niw_pending.sum()}]
    OUT.mkdir(exist_ok=True)
    found = False
    for mode in MODES[1:]:
        if not (ROOT / mode).exists():
            if found and len(records) >= 3 and not args.explore:
                continue
            simulate(mode)
        m = metrics(mode)
        delta = m - ref
        held = delta[["p95_s", "miss_pct"]].le(0).all(axis=1)
        passed = delta.ih.sum() < 0 and held.all()
        records.append(m.join(delta.add_prefix("delta_")).assign(policy=mode, quality_held=held, passed=passed))
        pd.concat(records).rename_axis("model").to_csv(OUT / "comparison.csv")
        totals.append({"policy": mode, "instance_hours": m.ih.sum(), "delta_ih": delta.ih.sum(),
                       "iw_quality_held_models": int(held.sum()), "passes_cost_and_iw": passed,
                       "iw_pending": m.iw_pending.sum(), "niw_pending": m.niw_pending.sum()})
        pd.DataFrame(totals).to_csv(OUT / "summary.csv", index=False)
        print(mode, "delta IH", delta.ih.sum(), "models held", int(held.sum()), "passes", passed, flush=True)
        found = found or passed


if __name__ == "__main__":
    main()
