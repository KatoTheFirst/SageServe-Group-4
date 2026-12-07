"""GĐ3 (TIEU_CHI_GD3.md): cắt 2 lát 48 giờ từ trace tuần v2 và chạy P1 / Reactive / LT-UA gốc với nhiều seed.
Lệnh mô phỏng giống run_holdout.run, chỉ đổi seed, end_time=172800, tên trace và output_dir. Code P1 không đổi.
Dùng, từ gốc worktree:
  python -m experiments.peak_correction.hoang_an.chay_gd3 prepare <đường dẫn trace tuần gốc> <thư mục dự báo tuần gốc>
  python -m experiments.peak_correction.hoang_an.chay_gd3 run <lát>:<phương án>:<seed> ... [--jobs 2]
Mỗi bài chỉ khởi động khi RAM < 70% và ổ E còn ≥ 8 GB trống (không đủ thì bỏ các bài còn lại, không xóa gì).
Kết quả: <ROOT>/<lát>/<phương án>_seed<k>; 1 dòng INDEX.csv mỗi bài."""
import argparse
import csv
import datetime
import os
import shutil
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import psutil

from experiments.calibrate_ilp_peak import WEEK
from experiments.peak_correction.hoang_an.chay import DROP, MODES, peak_rss, sha256, size_mb
from experiments.peak_correction.pilot import prepare

ROOT = Path("E:/SageServe_results_caitien/gd3")
WEEK_SHA = "fd328d7e232695bd8548751ca55dda3bfd2f907f4080b08e922db3bfc8b2c33f"   # traces/SHA256SUMS_v2
SLICES = {"A": ("composed_week_v2_h072_48h", 72), "B": ("composed_week_v2_h000_48h", 0)}
GD3_MODES = ("reactive", "p1", "none", "admit_paced")   # none = LT-UA gốc (chỉ để vẽ)
ADMIT_WT = Path("E:/SageServe_wt_admit")
EXTRA_MODES = {
    "admit_paced": (
        {},
        [f"controller.regions.{r}.model_endpoints.{i}.model_endpoint_router=queue_router"
         for r in range(3) for i in range(4)]
        + [f"controller.regions.{r}.arbiter=adaptive_pressure" for r in range(3)]
        + ["global_router=batch_admission", "global_router.admission_mode=paced"],
    ),
}
WORKTREES = {"admit_paced": ADMIT_WT}
END_TIME = 172800
RAM_MAX, DISK_MIN_GB = 70, 8
_lock = threading.Lock()
_stop_all = threading.Event()


def command(mode, trace, seed, run_dir):
    """Như run_holdout.run, khác: seed, end_time."""
    conf, overrides = EXTRA_MODES[mode] if mode in EXTRA_MODES else MODES[mode]
    cmd = [sys.executable, "run.py", f"seed={seed}", f"end_time={END_TIME}", "trace=random_trace",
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
        cmd.extend(f"global_arbiter.{k}={v}" for k, v in conf.items())
    return cmd + list(overrides)


def do_prepare(week_src, fc_src):
    """Chép trace tuần + dự báo tuần vào worktree, cắt 2 lát, kiểm sha trước/sau, xóa bản chép."""
    week_src, fc_src = Path(week_src), Path(fc_src)
    if sha256(week_src) != WEEK_SHA:
        raise SystemExit(f"{week_src}: sha khác SHA256SUMS_v2")
    week, fc = Path(f"traces/{WEEK}.csv"), Path(f"traces/forecasts/{WEEK}")
    if week.exists() or fc.exists():
        raise SystemExit(f"{week} hoặc {fc} đã có trong worktree")
    shutil.copyfile(week_src, week)
    shutil.copytree(fc_src, fc)
    try:
        assert sha256(week) == WEEK_SHA
        for name, first_hour in SLICES.values():
            out = Path(f"traces/{name}.csv")
            if out.exists():
                raise SystemExit(f"{out} đã có")
            prepare(Path("traces/forecasts") / name, first_hour, 48, out)
            print(name, first_hour, sha256(out), flush=True)
        assert sha256(week) == WEEK_SHA and sha256(week_src) == WEEK_SHA
        print("sha trace tuần (bản gốc và bản chép) không đổi", flush=True)
    finally:
        week.unlink()
        shutil.rmtree(fc)


def one(job):
    sl, mode, seed = job.split(":")
    trace = SLICES[sl][0]
    name = f"{mode}_seed{seed}"
    root = ROOT / sl
    run_dir = root / name
    with _lock:   # khởi động lần lượt
        while psutil.virtual_memory().percent >= RAM_MAX:
            time.sleep(30)
        free = shutil.disk_usage(ROOT.anchor).free / 2**30
        if _stop_all.is_set() or free < DISK_MIN_GB:
            _stop_all.set()
            print(f"BỎ {job}: ổ {ROOT.anchor} còn {free:.1f} GB < {DISK_MIN_GB} GB", flush=True)
            return
        ram_at_start = psutil.virtual_memory().percent
        root.mkdir(parents=True, exist_ok=True)
        stdout = root / f"{name}.stdout"
        p = subprocess.Popen(command(mode, trace, seed, run_dir), cwd=WORKTREES.get(mode),
                             stdout=stdout.open("w", encoding="utf-8"),
                             stderr=subprocess.STDOUT, env={**os.environ, "PYTHONIOENCODING": "utf-8"})
        time.sleep(60)   # để bài vừa khởi động nạp trace trước khi xét bài sau
    stop, rss = threading.Event(), [0]
    watcher = threading.Thread(target=peak_rss, args=(run_dir, stop, rss), daemon=True)
    watcher.start()
    start, t0 = time.monotonic(), datetime.datetime.now()
    code = p.wait()
    elapsed = time.monotonic() - start + 60
    stop.set(); watcher.join()
    status = "ok" if code == 0 else f"lỗi: mã {code}"
    before = size_mb(run_dir) if run_dir.exists() else 0
    if status == "ok":
        for d in DROP:
            x = run_dir / d
            if x.is_dir():
                shutil.rmtree(x)
            elif x.exists():
                x.unlink()
        stdout.unlink()   # run.log đủ để đếm MEMRULE
    row = dict(slice=sl, mode=mode, seed=seed, start=f"{t0:%d/%m %H:%M:%S}", elapsed_s=round(elapsed),
               peak_rss_gb=round(rss[0] / 2**30, 2), ram_at_start_pct=ram_at_start,
               size_mb_full=round(before), size_mb_kept=round(size_mb(run_dir) if run_dir.exists() else 0),
               disk_free_gb_at_start=round(free, 1), status=status)
    with _lock:
        new = not (ROOT / "INDEX.csv").exists()
        with open(ROOT / "INDEX.csv", "a", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(row))
            if new:
                w.writeheader()
            w.writerow(row)
    print(row, flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("action", choices=("prepare", "run"))
    ap.add_argument("args", nargs="*")
    ap.add_argument("--jobs", dest="n", type=int, default=2)
    a = ap.parse_args()
    if a.action == "prepare":
        do_prepare(*a.args)
    else:
        for j in a.args:
            sl, mode, seed = j.split(":")
            assert sl in SLICES and mode in GD3_MODES and seed.isdigit(), j
            assert (WORKTREES.get(mode, Path(".")) / f"traces/{SLICES[sl][0]}.csv").exists(), j
            if (ROOT / sl / f"{mode}_seed{seed}").exists():
                raise SystemExit(f"{ROOT / sl / f'{mode}_seed{seed}'} đã có")
        with ThreadPoolExecutor(max_workers=a.n) as pool:
            list(pool.map(one, a.args))
