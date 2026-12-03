"""Mỗi vòng lặp, performance_model.get_iteration_duration in "(model, hardware, tensor_parallel, batch_tokens): thời gian" ra stdout
(performance_model.py:257) → *.out của runner chứa mọi lần tra bảng. Đếm cho Llama-2 và Bloom trên mọi bài T48: batch_tokens lớn nhất,
số vòng lặp theo TP, và số vòng lặp rơi vào khoảng của các dòng vượt trần (Llama-2 A100 TP 2, batch_tokens 32768; Bloom: không có dòng vượt),
cùng số vòng lặp có batch_tokens > 16384 (đoạn nội suy cuối của TP 8, giữa 16384 và 32768) và > 32768 (ngoại suy).
Dùng: python tra_bang_batch.py <json ra> <file .out ...>"""
import json, re, sys
from collections import Counter, defaultdict

OUT, FILES = sys.argv[1], sys.argv[2:]
pat = re.compile(r"^\('([^']+)', '([^']+)', (\d+), (\d+)\): ")
MH = ("llama2-70b", "bloom-176b")
kq = {"so_file": len(FILES), "theo_file": {}}
tong = {m: Counter() for m in MH}
for f in FILES:
    c = {m: Counter() for m in MH}
    for line in open(f, encoding="utf-8", errors="ignore"):
        if line[:2] != "('":
            continue
        g = pat.match(line)
        if not g or g[1] not in c:
            continue
        m, hw, tp, bt = g[1], g[2], int(g[3]), int(g[4])
        c[m]["vong"] += 1
        c[m][f"tp{tp}"] += 1
        c[m][f"hw_{hw}"] += 1
        c[m]["max_bt"] = max(c[m]["max_bt"], bt)
        if bt > 16384:
            c[m]["bt_gt_16384"] += 1
        if bt > 32768:
            c[m]["bt_gt_32768"] += 1
        if tp == 2 and bt == 32768 and hw == "a100-80gb" and m == "llama2-70b":
            c[m]["trung_dong_vuot_tran"] += 1
    kq["theo_file"][f] = {m: dict(v) for m, v in c.items()}
    for m in MH:
        for k, v in c[m].items():
            tong[m][k] = max(tong[m][k], v) if k == "max_bt" else tong[m][k] + v
kq["tong"] = {m: dict(v) for m, v in tong.items()}
json.dump(kq, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for m in MH:
    v = tong[m]
    print(m, "vòng lặp", v["vong"], "| batch_tokens lớn nhất", v["max_bt"], "| TP:", {k: n for k, n in v.items() if k.startswith("tp")},
          "| > 16384:", v["bt_gt_16384"], "| > 32768:", v["bt_gt_32768"], "| trùng dòng vượt trần:", v["trung_dong_vuot_tran"])
