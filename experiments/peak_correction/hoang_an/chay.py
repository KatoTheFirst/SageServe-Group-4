"""Chạy các bài của hoang_an theo TIEU_CHI.md mục 5–7, dùng đúng lệnh của run_holdout.run.
Dùng, từ gốc worktree:
  python -m experiments.peak_correction.hoang_an.chay prepare
  python -m experiments.peak_correction.hoang_an.chay run <ngày>:<phương án> ... [--jobs 2]
Chỉ khởi động một bài khi RAM < 70%. Sau mỗi bài xóa các thư mục phân tích không dùng.
Mỗi bài ghi 1 dòng vào <ROOT>/INDEX.csv: thời gian chạy, RSS đỉnh, dung lượng trước/sau khi xóa."""
import argparse
import csv
import datetime
import hashlib
import shutil
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import psutil

from experiments.peak_correction.pilot import prepare
from experiments.peak_correction.run_holdout import run

ROOT = Path("E:/SageServe_results_caitien")
DAYS = {"tuesday": ("composed_day_3regions_v2", None),
        "wednesday": ("composed_wednesday_3regions_v2", 120),
        "thursday": ("composed_thursday_3regions_v2", 144)}
THURSDAY_SHA = "776dced75d43cf4d58b0c1061d7bc352da27745b957c889d6b4ecfb410654216"   # sustained_results/README.md
REGION = [f"controller.regions.{r}.arbiter=" for r in range(3)]
MODES = {   # tên: (cấu hình global_arbiter.k=v, override thêm)
    "reactive": ({}, []),
    "none": ({"peak_correction": "none"}, []),
    "sustained": ({}, ["global_arbiter=milp_sustained"]),
    "trend_pressure": ({}, ["global_arbiter=milp_adaptive"] + [p + "adaptive_pressure" for p in REGION]),
    "sustained_l2": ({}, ["global_arbiter=milp_sustained_l2"] + [p + "pressure_release" for p in REGION]),
    "rising": ({}, ["global_arbiter=milp_rising"]),
    # GĐ2 (TIEU_CHI_GD2.md mục 5)
    "p1": ({"peak_correction": "none"}, [p + "memory_rules" for p in REGION]),
    "p2": ({}, ["global_arbiter=milp_sustained_l2"] + [p + "memory_rules" for p in REGION]),
}
DROP = ("arbiters", "region_routers", "request_nodes", "schedulers", "server.csv")
RAM_MAX, DISK_MIN_GB = 70, 15.5 * 1.2
_lock = threading.Lock()


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def size_mb(path):
    return sum(f.stat().st_size for f in path.rglob("*") if f.is_file()) / 2**20


def do_prepare():
    for day, (trace, first_hour) in DAYS.items():
        csv_file = Path("traces") / f"{trace}.csv"
        if first_hour is not None and not csv_file.exists():
            prepare(Path("traces/forecasts") / trace, first_hour, 24, csv_file)
        print(day, csv_file, sha256(csv_file))
    got = sha256(Path("traces") / f"{DAYS['thursday'][0]}.csv")
    if got != THURSDAY_SHA:
        raise SystemExit(f"Trace thứ Năm khác lead: {got}")
    print("Trace thứ Năm trùng SHA-256 của lead.")


def peak_rss(run_dir, stop, out):
    key = f"output_dir={run_dir.as_posix()}"
    while not stop.is_set():
        for p in psutil.process_iter(["cmdline"]):
            try:
                if key in (p.info["cmdline"] or []):
                    out[0] = max(out[0], p.memory_info().rss)
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
        stop.wait(5)


def one(job):
    day, mode = job.split(":")
    trace = DAYS[day][0]
    root = ROOT / day
    root.mkdir(parents=True, exist_ok=True)
    with _lock:   # khởi động lần lượt, mỗi bài chờ RAM < 70%
        while psutil.virtual_memory().percent >= RAM_MAX:
            time.sleep(30)
        ram_at_start = psutil.virtual_memory().percent
        time.sleep(60)   # để bài vừa khởi động nạp trace trước khi xét bài sau
    conf, overrides = MODES[mode]
    run_dir = root / mode
    stop, rss = threading.Event(), [0]
    watcher = threading.Thread(target=peak_rss, args=(run_dir, stop, rss), daemon=True)
    watcher.start()
    start, status = time.monotonic(), "ok"
    t0 = datetime.datetime.now()
    try:
        run(mode, root, {mode: conf}, trace, overrides)
    except Exception as e:  # ghi lỗi vào INDEX, không dừng bài khác
        status = f"lỗi: {e!r}"[:200]
    elapsed = time.monotonic() - start
    stop.set(); watcher.join()
    before = size_mb(run_dir) if run_dir.exists() else 0
    if status == "ok":
        for name in DROP:
            p = run_dir / name
            if p.is_dir():
                shutil.rmtree(p)
            elif p.exists():
                p.unlink()
    after = size_mb(run_dir) if run_dir.exists() else 0
    row = dict(day=day, mode=mode, start=f"{t0:%d/%m %H:%M:%S}", elapsed_s=round(elapsed),
               peak_rss_gb=round(rss[0] / 2**30, 2), ram_at_start_pct=ram_at_start,
               size_mb_full=round(before), size_mb_kept=round(after), status=status)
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
    ap.add_argument("jobs", nargs="*")
    ap.add_argument("--jobs", dest="n", type=int, default=2)
    a = ap.parse_args()
    if a.action == "prepare":
        do_prepare()
    else:
        for j in a.jobs:
            day, mode = j.split(":")
            assert day in DAYS and mode in MODES, j
            if (ROOT / day / mode).exists():
                raise SystemExit(f"{ROOT / day / mode} đã có")
        free = shutil.disk_usage(ROOT.anchor).free / 2**30
        need = 1.4 * len(a.jobs) * 1.2
        if free < need:
            raise SystemExit(f"Ổ {ROOT.anchor} còn {free:.1f} GB < cần {need:.1f} GB (1,4 GB/bài + 20%)")
        print(f"Ổ {ROOT.anchor} còn {free:.1f} GB, cần {need:.1f} GB", flush=True)
        with ThreadPoolExecutor(max_workers=a.n) as pool:
            list(pool.map(one, a.jobs))
