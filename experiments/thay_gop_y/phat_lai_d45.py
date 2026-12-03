"""D45: phát lại ngoại tuyến 4 phương án so tải thực/dự báo của LT-UA trên log bài oracle T48 (tiêu chí và làm rõ ghi trước ở DECISIONS D45).
Thời điểm = mọi dòng LTUA_RATIO của oracle/lt/lt_ua (4 mô hình, kể cả giờ 0). Tải = Σ prompt IW cùng mô hình, cùng vùng gốc (trace).
Tiêu chí 1 (mỗi mô hình, trên lần đánh giá): trung vị ∈ [0,9; 1,1] và tỉ lệ đánh giá ≥ 5× hoặc ≤ 0,5× ≤ 1%. Chọn A < B < D < C.
Dùng (cwd = repo, qua chay_phan_tich.py): python phat_lai_d45.py <trace> <thư mục dự báo oracle> <bài LT-UA oracle> <json ra>"""
import json, sys
import numpy as np
import pandas as pd

TRACE, FC, RUN, OUT = sys.argv[1:5]
MODELS = ["bloom-176b", "llama2-70b", "llama3.1-8b", "llama3.2-3b"]
VUNG = {"westus": 0, "centralus": 1, "eastus": 2}             # kiểm ở NHOM_A mục 4 (K3: 100% dòng khớp)
K = 5
t = pd.read_csv(TRACE, usecols=["regions", "model_type", "workload_type", "arrival_timestamp", "prompt_size"], dtype={"regions": str})
iw = t[t.workload_type == "prod"].assign(r=lambda d: d.regions.str[0].astype(int)).sort_values("arrival_timestamp", kind="stable")
N = int(t.arrival_timestamp.max() // 60) + 2
F = {(m, r): pd.read_csv(f"{FC}/final_{m}_prod_1minute_region{r}_arima.csv").set_index("Time").Predicted.reindex(60 * np.arange(N), fill_value=0).to_numpy(float)
     for m in MODELS for r in range(3)}
A = {}
for (m, r), g in iw.groupby(["model_type", "r"]):
    x = g.arrival_timestamp.to_numpy(); p = g.prompt_size.to_numpy(float)
    A[(m, r)] = (x, np.r_[0, np.cumsum(p)])


def dem(m, r, a, b):                    # (số request, Σ prompt) IW đến trong [a, b]
    x, c = A[(m, r)]
    i, j = np.searchsorted(x, a, side="left"), np.searchsorted(x, b, side="right")
    return j - i, c[j] - c[i]


def tb_prompt(m, r, tt):                # trung bình prompt IW đến ≤ t (thông tin biết lúc quyết định)
    x, c = A[(m, r)]
    j = np.searchsorted(x, tt, side="right")
    return c[j] / j if j else None


def ti_le(o, p):
    return o / p if p > 0 else (np.inf if o > 0 else 1.0)


lt = []
for line in open(f"{RUN}/run.log", encoding="utf-8", errors="ignore"):
    if "LTUA_RATIO," in line:
        f = line.strip().split("LTUA_RATIO,", 1)[1].split(",")
        lt.append((float(f[0]), VUNG[f[1]], f[2], float(f[4])))
kq = {"so_dong": len(lt), "phuong_an": {}}
ra = {pa: {m: [] for m in MODELS} for pa in "ABCD"}
cu = {m: [] for m in MODELS}
for tt, r, m, ghi in lt:
    ph = int(tt // 60); w = (tt % 60) / 60; f_ = F[(m, r)]
    n60, o60 = dem(m, r, tt - 60, tt)
    cu[m].append(ti_le(o60, f_[ph]) - ghi if np.isfinite(ghi) else (0.0 if np.isinf(ti_le(o60, f_[ph])) else 1.0))   # tái tạo công thức cũ
    pw = (1 - w) * f_[ph - 1] + w * f_[ph]
    ra["A"][m].append(ti_le(o60, pw))
    if pw > 0:
        ra["B"][m].append(o60 / pw)
    s0 = 3600 * (tt // 3600) + 2400
    if tt - s0 >= 60:
        pc = f_[int(s0 // 60):ph].sum() + w * f_[ph]
        if pc > 0:
            ra["C"][m].append(dem(m, r, s0, tt)[1] / pc)
    mp = tb_prompt(m, r, tt)
    if pw > 0 and mp and n60 >= K and pw / mp >= K:
        ra["D"][m].append(o60 / pw)
kq["tai_tao_cong_thuc_cu_lech_max"] = {m: float(np.max(np.abs(cu[m]))) for m in MODELS}
for pa in "ABCD":
    x = {}
    for m in MODELS:
        v = np.array(ra[pa][m], float)
        ext = float(np.mean((v >= 5) | (v <= 0.5))) if len(v) else None
        med = float(np.median(v)) if len(v) else None
        x[m] = {"so_lan_danh_gia": int(len(v)), "so_dong": sum(1 for z in lt if z[2] == m), "trung_vi": med, "ty_le_cuc_tri": ext, "inf": int(np.isinf(v).sum()),
                "dat": bool(len(v) and 0.9 <= med <= 1.1 and ext <= 0.01)}
    kq["phuong_an"][pa] = {"theo_mo_hinh": x, "dat_tieu_chi_1": all(v["dat"] for v in x.values())}
kq["chon"] = next((pa for pa in "ABDC" if kq["phuong_an"][pa]["dat_tieu_chi_1"]), None)
json.dump(kq, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for pa in "ABCD":
    print(pa, kq["phuong_an"][pa]["dat_tieu_chi_1"], {m: (v["so_lan_danh_gia"], None if v["trung_vi"] is None else round(v["trung_vi"], 3),
                                                          None if v["ty_le_cuc_tri"] is None else round(100 * v["ty_le_cuc_tri"], 2)) for m, v in kq["phuong_an"][pa]["theo_mo_hinh"].items()})
print("tái tạo cũ (lệch max):", kq["tai_tao_cong_thuc_cu_lech_max"]); print("CHỌN:", kq["chon"])
