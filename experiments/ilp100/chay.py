"""D43: chạy tuần tự 100 bài 20×20×5 (seed 1..100, lượt 1), rồi chạy lại 5 lần bài cũ (seed 0, lượt 10) và mọi bài mới > 33 s.
Mỗi lần giải một tiến trình (giai.py), giới hạn ngoài 360 s; chỉ khởi động khi RAM máy < 70%. Chạy lại được: bỏ lần đã có.
Dùng: python chay.py <repo worktree> <thư mục kết quả>"""
import json
import os
import subprocess
import sys
import time

import psutil

REPO, OUT = sys.argv[1], sys.argv[2]
HERE, PY, LIMIT, RAM_MAX, MOC = os.path.dirname(os.path.abspath(__file__)), sys.executable, 360, 70.0, 33.0
KQ = os.path.join(OUT, "ket_qua.jsonl")


def da_co():
    if not os.path.exists(KQ):
        return {}
    return {(r["seed"], r["luot"], r["lan"]): r for r in map(json.loads, open(KQ, encoding="utf-8"))}


def cho_ram():
    t0 = time.time()
    while psutil.virtual_memory().percent >= RAM_MAX:
        time.sleep(10)
    return round(time.time() - t0)


def giai(seed, luot, lan, xong):
    if (seed, luot, lan) in xong:
        return xong[(seed, luot, lan)]
    cho = cho_ram()
    ram = psutil.virtual_memory().percent
    p = subprocess.Popen([PY, os.path.join(HERE, "giai.py"), REPO, str(seed), str(luot)], cwd=REPO, stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT, text=True)
    t0 = time.time()
    try:
        out, _ = p.communicate(timeout=LIMIT)
        r = json.loads(out.strip().splitlines()[-1]) if p.returncode == 0 else {"seed": seed, "luot": luot, "tg": None, "status": f"lỗi {p.returncode}", "loi": out[-500:]}
    except subprocess.TimeoutExpired:
        for c in psutil.Process(p.pid).children(recursive=True):
            c.kill()
        p.kill()
        p.communicate()
        r = {"seed": seed, "luot": luot, "tg": None, "status": f"QUÁ {LIMIT} s"}
    r.update(lan=lan, tg_ngoai=round(time.time() - t0, 2), cho_ram_s=cho, ram_luc_chay=ram, luc=time.strftime("%F %T"))
    with open(KQ, "a", encoding="utf-8") as f:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(r["seed"], r["luot"], r["lan"], r["status"], r.get("tg"), flush=True)
    return r


os.makedirs(OUT, exist_ok=True)
xong = da_co()
dau = [giai(s, 1, 0, xong) for s in range(1, 101)]
lai = [(0, 10)] + [(r["seed"], 1) for r in dau if r.get("tg") is None or r["tg"] > MOC]
print("chạy lại 5 lần:", lai, flush=True)
for seed, luot in lai:
    for lan in range(1, 6):
        giai(seed, luot, lan, da_co())
print("XONG", flush=True)
