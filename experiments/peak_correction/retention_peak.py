"""Compare Bloom scale-down protection on both peak-screen seeds."""
import argparse
from concurrent.futures import ThreadPoolExecutor

import pandas as pd

from experiments.peak_correction.peak_screen import OUT, ROOT, metrics, simulate


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--compare-only", action="store_true")
    args = parser.parse_args()
    roots = [(0, ROOT), (1, ROOT / "seed1")]
    variants = ("queue_retention", "queue_batch_scale")
    if not args.compare_only:
        with ThreadPoolExecutor(max_workers=2) as pool:
            jobs = [pool.submit(simulate, mode, root, seed) for mode in variants for seed, root in roots
                    if not (root / mode).exists()]
            for job in jobs:
                job.result()
    records = [metrics(mode, root).assign(seed=seed, policy=mode)
               for seed, root in roots for mode in ("original", "queue_pressure", *variants)]
    results = pd.concat(records).rename_axis("model")
    OUT.mkdir(exist_ok=True)
    results.to_csv(OUT / "retention.csv")
    print(results.groupby(["seed", "policy"])[["ih", "iw_pending", "niw_pending"]].sum().to_string())


if __name__ == "__main__":
    main()
