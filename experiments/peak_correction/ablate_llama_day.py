"""Compare nested changes on seed 3 and check Llama local admission on seed 2."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import pandas as pd
import yaml

from experiments.peak_correction.admission_day_seeds import simulate
from experiments.peak_correction.compare_admission_day import TRACE, score


def east_us_tail(folder, trace):
    """Trace arrivals and actual East US completions over the last hour."""
    arrivals = trace.loc[trace.model_type.eq("llama2-70b") & trace.workload_type.eq("dev")
                         & trace.origin.eq(2)].set_index("request_id")
    path = folder / "global_router" / "23.csv"
    done = pd.read_csv(path, usecols=["request_id", "completion_time"])
    last_hour = done.loc[done.request_id.isin(arrivals.index) & done.completion_time.between(82800, 86400)]
    memory = pd.read_csv(folder / "memory" / "23.csv")
    endpoint = memory.loc[memory.instance.str.startswith("eastus_llama2-70b_") & memory.time.ge(85800)]
    samples = endpoint.groupby("time").agg(used=("memory", "sum"), capacity=("max_memory", "sum"),
                                           instances=("instance", "nunique"))
    return dict(niw_arrivals_last_hour=arrivals.arrival_timestamp.ge(82800).sum(),
                niw_done_last_hour=len(last_hour),
                under_60_pct=100 * (samples.used / samples.capacity < 0.60).mean(),
                min_ready=samples.instances.min(), max_ready=samples.instances.max())


def main():
    root = Path("results/llama_day_ablation")
    base = Path("results/admission_day_seed3/paced/.hydra/overrides.yaml")
    full = [v for v in yaml.safe_load(base.read_text()) if not v.startswith(("seed=", "output_dir="))]
    pressure = [v for v in full if not v.startswith(("global_router=", "global_router."))]
    queue = [v for v in pressure if not v.endswith("=adaptive_pressure")]
    observed = [v.replace("admission_mode=paced", "admission_mode=observe") for v in full]
    fix = [v.replace("admission_mode=paced", "admission_mode=admit_paced_hybrid") for v in full]
    cases = [(3, "queue", queue), (3, "admit_paced_hybrid", fix), (3, "pressure", pressure),
             (3, "observe", observed), (2, "admit_paced_hybrid", fix)]
    with ThreadPoolExecutor(2) as pool:
        jobs = [pool.submit(simulate, seed, opts, root / str(seed) / policy) for seed, policy, opts in cases]
        for job in jobs:
            job.result()
    trace = pd.read_csv(f"traces/{TRACE}.csv", dtype={"regions": str},
                        usecols=["request_id", "model_type", "workload_type", "arrival_timestamp", "sla", "regions"])
    trace["origin"] = trace.pop("regions").str[0].astype(int)
    records = []
    for seed, policy, _ in cases:
        folder = root / str(seed) / policy
        cfg = yaml.safe_load((folder / ".hydra/config.yaml").read_text())
        assert cfg["seed"] == seed and cfg["end_time"] == 86400 and cfg["trace"]["filename"] == TRACE
        records.extend(dict(seed=seed, **row) for row in score(folder, trace, cfg["controller"]["regions"]))
    frames = [pd.DataFrame(records)]
    for filename in ("admit_paced_24h_seeds.csv", "ltua_original_24h_seeds.csv"):
        prior = pd.read_csv(Path(__file__).with_name(filename))
        frames.append(prior[prior.seed.isin((2, 3))])
    result = pd.concat(frames, ignore_index=True)
    result.to_csv(Path(__file__).with_name("llama_day_ablation.csv"), index=False)
    print(result.query("model == 'ALL'").to_string(index=False))
    tail = []
    for seed, policy in result[["seed", "policy"]].drop_duplicates().itertuples(index=False):
        folder = (Path(f"results/admission_day_seed{seed}") / policy if policy in ("original", "paced")
                  else root / str(seed) / policy)
        tail.append(dict(seed=seed, policy=policy, **east_us_tail(folder, trace)))
    pd.DataFrame(tail).to_csv(Path(__file__).with_name("llama_day_east_us.csv"), index=False)


if __name__ == "__main__":
    main()
