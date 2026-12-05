"""Check the lowest-cost seed-0 pass with NIW backlog at or below baseline on seed 1."""
from concurrent.futures import ThreadPoolExecutor

import pandas as pd

from experiments.peak_correction.peak_screen import OUT, ROOT, metrics, simulate


def main():
    summary = pd.read_csv(OUT / "summary.csv").set_index("policy")
    eligible = summary.loc[summary.passes_cost_and_iw.eq(True) &
                           summary.niw_pending.le(summary.loc["original", "niw_pending"])]
    if eligible.empty:
        raise ValueError("No policy passed with NIW backlog at or below baseline")
    winner = eligible.instance_hours.idxmin()
    root = ROOT / "seed1"
    root.mkdir(exist_ok=True)
    candidates = list(dict.fromkeys(("queue_pressure", winner)))
    with ThreadPoolExecutor(max_workers=2) as pool:
        jobs = [pool.submit(simulate, mode, root, 1) for mode in ("original", *candidates)
                if not (root / mode).exists()]
        for job in jobs:
            job.result()
    ref = metrics("original", root)
    records = [ref.assign(policy="original")]
    for mode in candidates:
        candidate = metrics(mode, root)
        delta = candidate - ref
        held = delta[["p95_s", "miss_pct"]].le(0).all(axis=1)
        passed = delta.ih.sum() < 0 and held.all()
        records.append(candidate.join(delta.add_prefix("delta_")).assign(policy=mode, quality_held=held, passed=passed))
        print(mode, "seed 1 delta IH", delta.ih.sum(), "quality held", int(held.sum()), "passes", passed)
    pd.concat(records).rename_axis("model").to_csv(OUT / "validation_seed1.csv")


if __name__ == "__main__":
    main()
