"""Chạy các bài 24 giờ trên trace thứ Ba (composed_day_3regions_v2) cho việc giảm NIW tồn của admit_paced.
Lệnh mô phỏng dựng bằng run_holdout.run (như lead); override cuối cùng là seed và end_time.
- original : LT-UA gốc (run_holdout 'none': peak_correction=none), như results/peak_section3/none của lead.
- paced    : peak_screen.simulate('admit_paced') ngày đủ 24 giờ: queue_router + adaptive_pressure + batch_admission paced.
- biến thể : xem VARIANTS (mỗi biến thể mặc định tắt, chỉ bật khi chọn tên ở đây).
Dùng, từ gốc worktree:
  python -m experiments.peak_correction.hoang_an_niw.chay_niw run <chính_sách>:<seed>[:<end_time>] ... [--jobs 2] [--exp tên]
Mỗi bài chỉ khởi động khi RAM < 70% và ổ E còn ≥ 8 GB; một tiến trình ghi mỗi thư mục. Không xóa gì sau bài.
Kết quả: E:/SageServe_results_niw/<exp>/<chính_sách>_seed<k>; mỗi bài thêm 1 dòng vào <exp>/INDEX.csv."""
import argparse
import csv
import datetime
import shutil
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import psutil

from experiments.peak_correction import run_holdout

ROOT = Path("E:/SageServe_results_niw")
TRACE = "composed_day_3regions_v2"
DAY = 86400
RAM_MAX, DISK_MIN_GB = 70, 8
REGION = range(3)
QUEUE = [f"controller.regions.{r}.model_endpoints.{i}.model_endpoint_router=queue_router" for r in REGION for i in range(4)]
PRESSURE = [f"controller.regions.{r}.arbiter=adaptive_pressure" for r in REGION]
PACED = QUEUE + PRESSURE + ["global_router=batch_admission", "global_router.admission_mode=paced"]
# Mọi biến thể là override thêm lên PACED; thêm biến thể mới ở đây sau khi ghi lý do vào TIEU_CHI_NIW.md.
VARIANTS = {
    # F1 (TIEU_CHI_NIW.md mục 4): chuyển vùng NIW kiểu admit_paced cho cả Bloom và Llama-2, giới hạn tính riêng từng mô hình.
    "f1": QUEUE + PRESSURE + ["global_router=niw_admission", "global_router.models=[bloom-176b,llama2-70b]"],
    # admit_paced_hybrid của lead (TIEU_CHI_NIW.md mục 6): chỉ đổi admission_mode của PACED.
    "hybrid": [o.replace("admission_mode=paced", "admission_mode=admit_paced_hybrid") for o in PACED],
    # admit_universal của lead (peak_screen.simulate('admit_universal')): chỉ đổi admission_mode của PACED.
    "universal": [o.replace("admission_mode=paced", "admission_mode=universal") for o in PACED],
}
POLICIES = {"original": ({"peak_correction": "none"}, []), "paced": ({}, PACED)}
POLICIES.update({k: ({}, v) for k, v in VARIANTS.items()})
_lock = threading.Lock()


def overrides(policy, seed, end_time):
    return POLICIES[policy][1] + [f"seed={seed}", f"end_time={end_time}"]


def run_one(policy, seed, end_time, root):
    """Chạy đúng như run_holdout.run; trả thư mục kết quả."""
    name = f"{policy}_seed{seed}"
    conf = POLICIES[policy][0]
    run_holdout.run(name, root, {name: conf}, TRACE, overrides(policy, seed, end_time))
    return root / name


def _rss(run_dir, stop, out):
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
    policy, seed, end_time, root = job
    name = f"{policy}_seed{seed}"
    run_dir = root / name
    with _lock:
        while psutil.virtual_memory().percent >= RAM_MAX:
            time.sleep(30)
        free = shutil.disk_usage(root.anchor).free / 2**30
        if free < DISK_MIN_GB:
            print(f"BỎ {name}: ổ {root.anchor} còn {free:.1f} GB < {DISK_MIN_GB} GB", flush=True)
            return
        ram = psutil.virtual_memory().percent
        root.mkdir(parents=True, exist_ok=True)
        stop, rss = threading.Event(), [0]
        t = threading.Thread(target=_rss, args=(run_dir, stop, rss), daemon=True)
        t.start()
        start, t0 = time.monotonic(), datetime.datetime.now()
        done = threading.Event()
        status = ["ok"]

        def go():
            try:
                run_one(policy, seed, end_time, root)
            except Exception as e:   # ghi lỗi vào INDEX, không dừng bài khác
                status[0] = f"lỗi: {e!r}"[:200]
            done.set()
        threading.Thread(target=go, daemon=True).start()
        time.sleep(60)   # để bài vừa khởi động nạp trace trước khi xét bài sau
    done.wait()
    stop.set(); t.join()
    size = sum(f.stat().st_size for f in run_dir.rglob("*") if f.is_file()) / 2**20 if run_dir.exists() else 0
    row = dict(name=name, end_time=end_time, start=f"{t0:%d/%m %H:%M:%S}", elapsed_s=round(time.monotonic() - start),
               peak_rss_gb=round(rss[0] / 2**30, 2), ram_at_start_pct=ram, size_mb=round(size),
               disk_free_gb_at_start=round(free, 1), status=status[0])
    with _lock:
        new = not (root / "INDEX.csv").exists()
        with open(root / "INDEX.csv", "a", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(row))
            if new:
                w.writeheader()
            w.writerow(row)
    print(row, flush=True)


def parse(job, root):
    p = job.split(":")
    assert p[0] in POLICIES and p[1].isdigit(), job
    return p[0], int(p[1]), int(p[2]) if len(p) > 2 else DAY, root


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("action", choices=("run",))
    ap.add_argument("jobs", nargs="+")
    ap.add_argument("--jobs", dest="n", type=int, default=2)
    ap.add_argument("--exp", default="chan_doan")
    a = ap.parse_args()
    root = ROOT / a.exp
    jobs = [parse(j, root) for j in a.jobs]
    for policy, seed, _, r in jobs:
        if (r / f"{policy}_seed{seed}").exists():
            raise SystemExit(f"{r / f'{policy}_seed{seed}'} đã có")
    with ThreadPoolExecutor(max_workers=a.n) as pool:
        list(pool.map(one, jobs))
