"""D45 vòng 2 (DECISIONS D45, commit db45dad): phát lại (E) = (C) + chỉ đánh giá khi đoạn cộng dồn có ≥ 5 request IW và dự báo đoạn ÷ trung bình prompt ≥ 5.
Cùng dữ liệu, thời điểm, tiêu chí như vòng 1 (phat_lai_d45.py). Kèm (C) để báo phút trong cửa sổ của các lần cực trị (mô tả, không chấm).
Dùng: python phat_lai_d45_v2.py <trace> <thư mục dự báo oracle> <bài LT-UA oracle> <json ra>"""
import json, sys
from collections import Counter
import numpy as np
import pandas as pd

TRACE, FC, RUN, OUT = sys.argv[1:5]
MODELS = ["bloom-176b", "llama2-70b", "llama3.1-8b", "llama3.2-3b"]
VUNG = {"westus": 0, "centralus": 1, "eastus": 2}
K = 5
t = pd.read_csv(TRACE, usecols=["regions", "model_type", "workload_type", "arrival_timestamp", "prompt_size"], dtype={"regions": str})
iw = t[t.workload_type == "prod"].assign(r=lambda d: d.regions.str[0].astype(int)).sort_values("arrival_timestamp", kind="stable")
N = int(t.arrival_timestamp.max() // 60) + 2
F = {(m, r): pd.read_csv(f"{FC}/final_{m}_prod_1minute_region{r}_arima.csv").set_index("Time").Predicted.reindex(60 * np.arange(N), fill_value=0).to_numpy(float)
     for m in MODELS for r in range(3)}
A = {(m, r): (g.arrival_timestamp.to_numpy(), np.r_[0, np.cumsum(g.prompt_size.to_numpy(float))]) for (m, r), g in iw.groupby(["model_type", "r"])}


def dem(m, r, a, b):
    x, c = A[(m, r)]
    i, j = np.searchsorted(x, a, side="left"), np.searchsorted(x, b, side="right")
    return j - i, c[j] - c[i]


def tb_prompt(m, r, tt):
    x, c = A[(m, r)]
    j = np.searchsorted(x, tt, side="right")
    return c[j] / j if j else None


lt = []
for line in open(f"{RUN}/run.log", encoding="utf-8", errors="ignore"):
    if "LTUA_RATIO," in line:
        f = line.strip().split("LTUA_RATIO,", 1)[1].split(",")
        lt.append((float(f[0]), VUNG[f[1]], f[2]))
ra = {pa: {m: [] for m in MODELS} for pa in "CE"}
for tt, r, m in lt:
    ph = int(tt // 60); w = (tt % 60) / 60; f_ = F[(m, r)]
    s0 = 3600 * (tt // 3600) + 2400
    if tt - s0 < 60:
        continue
    pc = f_[int(s0 // 60):ph].sum() + w * f_[ph]
    if pc <= 0:
        continue
    n, o = dem(m, r, s0, tt)
    phut = int((tt - s0) // 60)
    ra["C"][m].append((o / pc, phut))
    mp = tb_prompt(m, r, tt)
    if mp and n >= K and pc / mp >= K:
        ra["E"][m].append((o / pc, phut))
kq = {"so_dong": len(lt)}
for pa in "CE":
    x = {}
    for m in MODELS:
        v = np.array([a for a, _ in ra[pa][m]], float)
        cuc = [(a, ph) for a, ph in ra[pa][m] if a >= 5 or a <= 0.5]
        med = float(np.median(v)) if len(v) else None
        ext = len(cuc) / len(v) if len(v) else None
        x[m] = {"so_lan_danh_gia": int(len(v)), "trung_vi": med, "ty_le_cuc_tri": ext, "so_cuc_tri": len(cuc),
                "cuc_tri_tren5": sum(a >= 5 for a, _ in cuc), "cuc_tri_duoi05": sum(a <= 0.5 for a, _ in cuc),
                "cuc_tri_theo_phut_cua_so": dict(sorted(Counter(ph for _, ph in cuc).items())),
                "dat": bool(len(v) and 0.9 <= med <= 1.1 and ext <= 0.01)}
    kq[pa] = {"theo_mo_hinh": x, "dat_tieu_chi_1": all(v["dat"] for v in x.values())}
# (C) ở đây phải trùng vòng 1 (cùng định nghĩa) – kiểm chéo
v1 = json.load(open(OUT.replace("phat_lai_d45_v2.json", "phat_lai_d45.json"), encoding="utf-8"))["phuong_an"]["C"]["theo_mo_hinh"]
assert all(v1[m]["so_lan_danh_gia"] == kq["C"]["theo_mo_hinh"][m]["so_lan_danh_gia"] and abs(v1[m]["trung_vi"] - kq["C"]["theo_mo_hinh"][m]["trung_vi"]) < 1e-12 for m in MODELS)
kq["E_dat"] = kq["E"]["dat_tieu_chi_1"]
json.dump(kq, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=int)
for pa in "CE":
    for m, v in kq[pa]["theo_mo_hinh"].items():
        print(pa, m, v["so_lan_danh_gia"], None if v["trung_vi"] is None else round(v["trung_vi"], 3), None if v["ty_le_cuc_tri"] is None else round(100 * v["ty_le_cuc_tri"], 2),
              f"cực trị {v['so_cuc_tri']} (≥5: {v['cuc_tri_tren5']}, ≤0,5: {v['cuc_tri_duoi05']}) theo phút {v['cuc_tri_theo_phut_cua_so']}")
print("E đạt tiêu chí 1:", kq["E_dat"])
