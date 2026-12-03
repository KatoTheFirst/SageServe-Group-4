"""Cặp đảo chiều (tăng→giảm, giảm→tăng) ≤ 5/20 phút của Llama-3.2-3B và Llama-3.1-8B trên mọi bài LT-UA T48 (chỉ đọc run.log).
Ghép 1–1 với sự kiện ngược chiều gần nhất trước đó chưa ghép (luật 5), trên cùng vùng; bỏ giờ 0.
Dùng: python cap_3b.py <gốc view T48> <file json ra>"""
import glob, json, os, sys

V, OUT = sys.argv[1:3]
MH = ("llama3.2-3b", "llama3.1-8b")


def cap(ev, nguong):
    n = 0
    for vung in {e[1] for e in ev}:
        con = []
        for e in (x for x in ev if x[1] == vung):
            j = next((k for k in range(len(con) - 1, -1, -1) if con[k][2] != e[2]), None)
            if j is not None and e[0] - con[j][0] <= nguong:
                con.pop(j); n += 1
            else:
                con.append(e)
    return n


kq = {}
for p in sorted(glob.glob(f"{V}/**/lt_ua*/run.log", recursive=True)):
    b = os.path.relpath(os.path.dirname(p), V).replace("\\", "/")
    ev = {m: [] for m in MH}
    for line in open(p, encoding="utf-8", errors="ignore"):
        if "SCALE_EVENT," in line:
            f = line.strip().split("SCALE_EVENT,", 1)[1].split(",")
            if float(f[0]) >= 3600 and f[2] in ev:
                ev[f[2]].append((float(f[0]), f[1], f[4]))
    kq[b] = {m: {"su_kien": len(ev[m]), "cap_5ph": cap(sorted(ev[m]), 300), "cap_20ph": cap(sorted(ev[m]), 1200)} for m in MH}
    print(b, kq[b], flush=True)
json.dump(kq, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
