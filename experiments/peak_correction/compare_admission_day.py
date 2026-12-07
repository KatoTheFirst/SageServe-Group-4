"""Score the full Tuesday trace, including the first hour, for both admission modes."""
from pathlib import Path

import pandas as pd
import yaml

from analyze_s4 import ROUTING_DELAY
from experiments.peak_correction.run_holdout import TRACE


ROOT = Path("results/admission_day_seed0")
END = 86400


def hourly_logs(folder):
    if {p.stem for p in folder.glob("*.csv")} != {str(i) for i in range(24)}:
        raise ValueError(f"Missing hourly logs in {folder}")
    return [folder / f"{i}.csv" for i in range(24)]


def completed_niw_regions(folder, regions):
    parts = []
    for region in regions:
        for path in hourly_logs(folder / "region_routers" / region["region_name"]):
            rows = pd.read_csv(path, usecols=["request_id", "workload_type"])
            ids = rows.loc[rows.workload_type.eq("dev"), "request_id"]
            parts.append(pd.Series(region["region_id"], index=ids, name="served_region"))
    return pd.concat(parts, verify_integrity=True)


def score(folder, trace, regions):
    events = pd.read_csv(folder / "simulator.csv")
    if tuple(events[["time", "event"]].iloc[-1]) != (END, "end"):
        raise ValueError(f"Incomplete simulation in {folder}")
    peaks = []
    for path in hourly_logs(folder / "memory"):
        m = pd.read_csv(path, usecols=["time", "instance"]).query("0 <= time < @END")
        model = m.instance.str.split("_").str[1].rename("model")
        n = m.groupby([model, "time"]).instance.nunique().reset_index(name="count")
        peaks.append(n.groupby(["model", n.time // 900])["count"].max())
    bins = pd.concat(peaks).groupby(level=[0, 1]).max()
    assert bins.groupby(level=0).size().eq(96).all()
    ih = bins.groupby(level=0).sum() / 4
    cols = ["request_id", "completion_time", "ttft", "model_type", "workload_type"]
    finished = pd.concat(pd.read_csv(p, usecols=cols) for p in hourly_logs(folder / "global_router"))
    requests = trace.merge(finished, how="outer", on=["request_id", "model_type", "workload_type"],
                           validate="one_to_one", indicator=True)
    assert requests.request_id.is_unique and requests._merge.ne("right_only").all()
    requests["done"] = requests.completion_time.le(END)
    served = completed_niw_regions(folder, regions)
    requests["served_region"] = requests.request_id.map(served)
    assert requests.loc[requests.done & requests.workload_type.eq("dev"), "served_region"].notna().all()
    requests["elapsed"] = requests.completion_time.where(requests.done, END) - requests.arrival_timestamp
    assert requests.elapsed.ge(0).all()
    records = []
    for name, rows in [*requests.groupby("model_type"), ("ALL", requests)]:
        iw = rows.loc[rows.workload_type.eq("prod")]
        done = iw.loc[iw.done]
        niw = rows.loc[rows.workload_type.eq("dev")]
        records.append(dict(policy=folder.name, model=name, ih=ih.sum() if name == "ALL" else ih[name],
                            iw_count=len(iw), niw_count=len(niw), p95_s=done.ttft.quantile(.95),
                            miss_pct=100 * (done.ttft - ROUTING_DELAY > done.sla).mean(),
                            iw_pending=(~iw.done).sum(), niw_pending=(~niw.done).sum(),
                            niw_elapsed_mean_s=niw.elapsed.mean(),
                            niw_nonlocal_done=(niw.done & niw.served_region.ne(niw.origin)).sum()))
    return records


def main():
    trace = pd.read_csv(f"traces/{TRACE}.csv", dtype={"regions": str},
                        usecols=["request_id", "model_type", "workload_type", "arrival_timestamp", "sla", "regions"])
    trace["origin"] = trace.pop("regions").str[0].astype(int)
    trace = trace.loc[trace.arrival_timestamp.between(0, END, inclusive="left")]
    records = []
    configs = []
    for mode in ("paced", "universal"):
        folder = ROOT / mode
        cfg = yaml.safe_load((folder / ".hydra/config.yaml").read_text())
        assert cfg["global_router"].pop("admission_mode") == mode
        assert cfg["seed"] == 0 and cfg["end_time"] == END and cfg["trace"]["filename"] == TRACE
        cfg.pop("output_dir")
        configs.append(cfg)
        records.extend(score(folder, trace, cfg["controller"]["regions"]))
    assert configs[0] == configs[1]
    result = pd.DataFrame(records)
    result.to_csv(Path(__file__).with_name("admission_day_seed0.csv"), index=False)
    print(result.to_string(index=False))


if __name__ == "__main__":
    main()
