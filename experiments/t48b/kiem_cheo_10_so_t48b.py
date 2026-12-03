"""Kiểm chéo độc lập 10 số chính của nháp T48b. Danh sách 10 số chốt TRƯỚC khi tính (03/12/2026).
Không dùng analyze_s4 / doi_chieu / sinh_phan_tich / pandas: đọc thẳng memory/*.csv và global_router/*.csv bằng module csv.
IH = Σ theo khối 15 phút của (số instance khác nhau lớn nhất tại một thời điểm trong khối) / 4, bỏ giờ đầu khi skip=1 (định nghĩa §5 của nhóm).
Dùng (cwd = repo): python kiem_cheo_t48b.py <bản nhìn T48b> <RESULTS nháp>"""
import csv, glob, re, sys
from collections import defaultdict
import numpy as np

V, NHAP = sys.argv[1], sys.argv[2]
L2 = "llama2-70b"


def ih(run, skip):
    at = defaultdict(set)                                   # (mô hình, thời điểm) -> tập instance
    for f in glob.glob(f"{run}/memory/*.csv"):
        with open(f, newline="") as fh:
            for row in csv.DictReader(fh):
                t = float(row["time"])
                if t >= 3600 * skip:
                    m = re.sub(r"-[pd]$", "", row["instance"].split("_")[1])
                    at[(m, t)].add(row["instance"])
    blk = defaultdict(int)
    for (m, t), s in at.items():
        k = (m, int(t // 900))
        blk[k] = max(blk[k], len(s))
    out = defaultdict(float)
    for (m, _), n in blk.items():
        out[m] += n / 4
    return out


def ttft_p95(run, model):
    """TTFT P95 request IW (ttft ghi trong log, chưa trừ trễ router – đúng đại lượng bảng in)."""
    x = []
    for f in glob.glob(f"{run}/global_router/*.csv"):
        with open(f, newline="") as fh:
            for row in csv.DictReader(fh):
                if row["workload_type"] == "prod" and re.sub(r"-[pd]$", "", row["model_type"]) == model:
                    x.append(float(row["ttft"]))
    return float(np.percentile(x, 95))


pct = lambda a, b: 100 * (a / b - 1)
C = {}
cache = lambda r, s: C.setdefault((r, s), ih(f"{V}/{r}", s))
tong = lambda d: sum(d.values())
rows = [  # (tên, giá trị độc lập, số in trong nháp, số chữ số thập phân)
    ("§4 IH Unified (không bỏ giờ)", tong(cache("s4/unified", 0)), "405,00"),
    ("§4 IH Siloed (không bỏ giờ)", tong(cache("s4/siloed", 0)), "584,25"),
]
R = cache("lt/reactive", 1)[L2]
for s, nh in (("lt_i", "20,79"), ("lt_u", "20,34"), ("lt_ua", "19,49")):
    rows.append((f"lt tiết kiệm Llama-2 {s} (%)", -pct(cache(f"lt/{s}", 1)[L2], R), nh))
rows.append(("lt TTFT P95 Llama-2 lt_ua (s)", ttft_p95(f"{V}/lt/lt_ua", L2), "9,11"))
rows.append(("week tổng lt_ua so Reactive (%)", pct(tong(cache("week/lt_ua", 1)), tong(cache("week/reactive", 1))), "−11,2"))
rows.append(("oracle lt tổng lt_ua so Reactive (%)", pct(tong(cache("oracle/lt/lt_ua", 1)), tong(cache("lt/reactive", 1))), "−0,6"))   # oracle không có bài reactive; mốc chung lt/reactive như can_thiep.py
rows.append(("Nov ARIMA Llama-2 lt_ua so Reactive (%)", pct(cache("nov2024/lt_ua", 1)[L2], cache("nov2024/reactive", 1)[L2]), "−33,3"))
rows.append(("niw9 Llama-2 lt_ua so Reactive (%)", pct(cache("niw9/lt_ua", 1)[L2], cache("niw9/reactive", 1)[L2]), "−18,5"))
txt = open(NHAP, encoding="utf-8").read()
loi = 0
for ten, v, nh in rows:
    d = len(nh.split(",")[1])
    shown = float(nh.replace("−", "-").replace(",", "."))
    ok = abs(round(v, d) - shown) <= 0.5 * 10 ** -d + 1e-9 and nh in txt
    loi += not ok
    print(f"{ten:42s} | độc lập {v:12.4f} | nháp {nh:>8s} | {'KHỚP' if ok else 'LỆCH'}{'' if nh in txt else ' (không thấy chuỗi trong nháp)'}")
print(f"{len(rows) - loi}/{len(rows)} khớp")
sys.exit(1 if loi else 0)
