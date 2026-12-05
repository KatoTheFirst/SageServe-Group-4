"""Run the four Tuesday comparisons from the parameters locked in section 2."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import sys
import time


TRACE = "composed_day_3regions_v2"
MODES = ("reactive", "none", "fixed", "quantile")


def run(mode, root, configs, trace=TRACE, overrides=()):
    run_dir = root / mode
    if run_dir.exists():
        raise FileExistsError(f"{run_dir} already exists; choose a fresh --out or select another --only")
    cmd = [sys.executable, "run.py", "seed=0", "end_time=86400", "trace=random_trace",
           f"trace.filename={trace}", "controller=us3-4models",
           "performance_model.db_path=data/perf_model_4models.csv",
           f"global_arbiter.arima_traces=traces/forecasts/{trace}",
           "global_arbiter.theta_file=data/theta_tps_v2.csv", "router.token_count=prompt1",
           "ltua.ratio_mode=e", f"output_dir={run_dir.as_posix()}"]
    if mode == "reactive":
        cmd.append("long_term_scaling=False")
    else:
        cmd.append("long_term_scaling=True")
        cmd.extend(f"controller.regions.{r}.arbiter=global_arbiter_ARIMA_checking" for r in range(3))
        cmd.extend(f"global_arbiter.{k}={v}" for k, v in configs[mode].items())
    cmd.extend(overrides)
    start = time.monotonic()
    print(f"Starting {mode}", flush=True)
    with (root / f"{mode}.stdout").open("w", encoding="utf-8") as log:
        subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT,
                       env={**os.environ, "PYTHONIOENCODING": "utf-8"}, check=True)
    print(f"Finished {mode} in {time.monotonic() - start:.0f} s", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("results/peak_section3"))
    parser.add_argument("--jobs", type=int, default=1)
    parser.add_argument("--only", nargs="+", choices=MODES, default=MODES)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    configs = json.loads(Path(__file__).with_name("locked_parameters.json").read_text())
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        futures = [pool.submit(run, m, args.out.resolve(), configs) for m in args.only]
        for f in futures:
            f.result()
