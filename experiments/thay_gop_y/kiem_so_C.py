"""Đối chiếu theta_d42.json với số tính lại độc lập từ curve.csv (không gọi benchmark_theta.py) và chấm tiêu chí (2) của D42.
θ(a): nội suy log giữa mức cuối còn ≤ 60 s và mức đầu > 60 s; không có mức > 60 s thì "≥ mức cao nhất" (chưa xác định).
θ(b): mức lớn nhất còn sat_ok trước mức trượt đầu tiên. Dùng: python kiem_so_C.py <thư mục day_du>"""
import json, math, sys
import pandas as pd

D = sys.argv[1]
c = pd.read_csv(f"{D}/curve.csv").sort_values(["model", "level_tps"])
j = json.load(open(f"{D}/theta_d42.json"))
sai, xac_dinh = 0, {}
for m, x in c.groupby("model"):
    L, P, S = x.level_tps.tolist(), x.ttft_p95_iwn.tolist(), x.sat_ok.tolist()
    k = next((i for i, p in enumerate(P) if p > 60), None)
    if k is None:
        a, xac_dinh[m] = L[-1], False
    elif k == 0:
        a, xac_dinh[m] = None, False
    else:
        f = (math.log(60) - math.log(P[k - 1])) / (math.log(P[k]) - math.log(P[k - 1]))
        a, xac_dinh[m] = math.exp(math.log(L[k - 1]) + f * math.log(L[k] / L[k - 1])), True
    b = None
    for l, s in zip(L, S):
        if not s:
            break
        b = l
    for ten, mine, theirs in [("theta_a", a, j[m]["theta_a"]), ("theta_b", b, j[m]["theta_b"]), ("muc_cao_nhat", L[-1], j[m]["muc_cao_nhat"])]:
        ok = (mine is None and theirs is None) or (mine is not None and theirs is not None and abs(mine - theirs) < 1e-6)
        sai += not ok
        print(f"{'ĐÚNG' if ok else 'SAI '} {m} {ten}: json {theirs}, tính lại {mine}")
    print(f"     {m}: {len(L)} mức; θ(a) {'xác định' if xac_dinh[m] else 'KHÔNG xác định (không mức nào > 60 s, chỉ biết ≥ trần thang)'}")
print("Tiêu chí (2) D42 – θ(a) xác định cho cả 4 mô hình:", "ĐẠT" if all(xac_dinh.values()) and len(xac_dinh) == 4 else "TRƯỢT")
print(f"{sai} số sai")
sys.exit(1 if sai else 0)
