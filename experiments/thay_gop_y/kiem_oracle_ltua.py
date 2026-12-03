"""Nhóm A mục 4: phép kiểm oracle cho tỉ lệ LT-UA (tiêu chí ghi trước ở NHOM_A.md mục 4). Chỉ đọc.
Dùng (cwd = repo, qua chay_phan_tich.py): python kiem_oracle_ltua.py <trace csv> <thư mục dự báo oracle> <bài LT-UA> <file json ra>"""
import glob, itertools, json, sys
import numpy as np
import pandas as pd

TRACE, FC, RUN, OUT = sys.argv[1:5]
MODELS = ["llama3.2-3b", "llama3.1-8b", "llama2-70b"]
kq = {}
t = pd.read_csv(TRACE, usecols=["request_id", "regions", "model_type", "workload_type", "arrival_timestamp", "prompt_size"], dtype={"regions": str})
t = t[t.model_type.isin(MODELS)]
t["r"] = t.regions.str[0].astype(int)
iw = t[t.workload_type == "prod"]
N = int(t.arrival_timestamp.max() // 60) + 1


def tpm(df):
    return {(m, r): g.groupby((g.arrival_timestamp // 60).astype(int)).prompt_size.sum().reindex(range(N), fill_value=0).to_numpy(float)
            for (m, r), g in df.groupby(["model_type", "r"])}


T = tpm(iw)
F = {(m, r): pd.read_csv(f"{FC}/final_{m}_prod_1minute_region{r}_arima.csv").set_index("Time").Predicted.reindex(60 * np.arange(N)).to_numpy(float)
     for m in MODELS for r in range(3)}

# K1: file = TPM tính lại từ trace
k1 = {f"{m}|{r}": float((np.abs(F[(m, r)] - T[(m, r)]) <= 0.01).mean()) for m, r in F}
kq["K1_ty_le_phut_khop"] = k1
kq["K1_dat"] = all(v >= 0.999 for v in k1.values())
if not kq["K1_dat"]:     # thử các phép biến đổi
    thu = {}
    for (m, r) in F:
        best = max(((k, float((np.abs(np.roll(T[(m, r)], k) - F[(m, r)]) <= 0.01).mean())) for k in list(range(-60, 61)) + [60 * h for h in range(-3, 4)]), key=lambda x: x[1])
        thu[f"{m}|{r}"] = {"lech_phut_tot_nhat": best[0], "khop": best[1],
                          "vung_khac": {r2: float((np.abs(T[(m, r2)] - F[(m, r)]) <= 0.01).mean()) for r2 in range(3)},
                          "he_so": {s: float((np.abs(T[(m, r)] * s - F[(m, r)]) <= 0.01).mean()) for s in (60, 1 / 60, 1000)}}
    kq["K1_thu"] = thu

# K2: tải endpoint thực nhận (IW đã xong trong global_router), theo phút lịch của thời điểm đến trong mô phỏng
g = pd.concat(pd.read_csv(f, usecols=["request_id", "completion_time", "response_time", "workload_type", "model_type"]) for f in glob.glob(f"{RUN}/global_router/*.csv"))
g = g[(g.workload_type == "prod") & g.model_type.isin(MODELS)].merge(iw[["request_id", "r", "arrival_timestamp", "prompt_size", "model_type"]], on=["request_id", "model_type"])
g["den"] = g.completion_time - g.response_time
kq["K2_lech_thoi_diem_den_max_s"] = float((g.den - g.arrival_timestamp).abs().max())
kq["K2_iw_xong_tren_iw_trace"] = {m: [int((g.model_type == m).sum()), int((iw.model_type == m).sum())] for m in MODELS}
G = tpm(g.assign(arrival_timestamp=g.den))
k2 = {}
for (m, r) in F:
    f_, o = F[(m, r)], G.get((m, r), np.zeros(N))
    ok = np.where(f_ > 0, np.abs(o - f_) <= 0.01 * f_, o == 0)
    k2[f"{m}|{r}"] = float(ok.mean())
kq["K2_ty_le_phut_khop_1pct"] = k2
kq["K2_dat"] = all(v >= 0.99 for v in k2.values())

# K3, K4: tái tạo tỉ lệ đã ghi tại từng dòng LTUA_RATIO
lt = []
for line in open(f"{RUN}/run.log", encoding="utf-8", errors="ignore"):
    if "LTUA_RATIO," in line:
        f = line.strip().split("LTUA_RATIO,", 1)[1].split(",")
        if f[2] in MODELS:
            lt.append((float(f[0]), f[1], f[2], float(f[4])))
lt = pd.DataFrame(lt, columns=["t", "vung", "mh", "ratio"])
arr = {(m, r): (g_.arrival_timestamp.to_numpy(), np.cumsum(np.r_[0, g_.prompt_size.to_numpy(float)]))
       for (m, r), g_ in iw.sort_values("arrival_timestamp").groupby(["model_type", "r"])}


def tong(m, r, a, b):        # Σ prompt của IW đến trong [a, b]
    x, c = arr[(m, r)]
    return c[np.searchsorted(x, b, side="right")] - c[np.searchsorted(x, a, side="left")]


def ti_le(o, p):
    return o / p if p > 0 else (np.inf if o > 0 else 1.0)


def tinh(map_):
    out = []
    for x in lt.itertuples():
        r = map_[x.vung]; ph = int(x.t // 60); p = F[(x.mh, r)][ph]
        out.append(ti_le(tong(x.mh, r, x.t - 60, x.t), p))
    return np.array(out)


vung = sorted(lt.vung.unique())
best = None
for perm in itertools.permutations(range(3)):
    mp = dict(zip(vung, perm)); rr = tinh(mp)
    khop = np.where(np.isinf(lt.ratio), np.isinf(rr), np.abs(rr - lt.ratio) <= 1e-6 * np.maximum(1, np.abs(lt.ratio)))
    if best is None or khop.mean() > best[1]:
        best = (mp, khop.mean(), rr, khop)
mp, k3, rr, khop = best
kq["K3_anh_xa_vung"] = mp
kq["K3_ty_le_dong_khop"] = float(k3)
kq["K3_dat"] = bool(k3 >= 0.99)
kq["K3_ty_le_khop_theo_mh"] = {m: float(khop[(lt.mh == m).to_numpy()].mean()) for m in MODELS}

# K4: các cách so khác tại cùng thời điểm
v = {"ghi_log": [], "phut_lich_den_t": [], "phut_lich_truoc_du": [], "du_bao_noi_suy_60s": []}
du_bao_0, goi_luc_iw = [], []
iw_t = {(m, r): set(np.round(x, 3)) for (m, r), (x, _) in arr.items()}
for x in lt.itertuples():
    r = mp[x.vung]; ph = int(x.t // 60); f_ = F[(x.mh, r)]
    v["phut_lich_den_t"].append(ti_le(tong(x.mh, r, 60 * ph, x.t), f_[ph]))
    v["phut_lich_truoc_du"].append(ti_le(tong(x.mh, r, 60 * (ph - 1), 60 * ph - 1e-9), f_[ph - 1]))
    w = (x.t % 60) / 60                                            # dự báo cho đúng cửa sổ [t−60, t]: phần phút trước + phần phút này
    v["du_bao_noi_suy_60s"].append(ti_le(tong(x.mh, r, x.t - 60, x.t), (1 - w) * f_[ph - 1] + w * f_[ph]))
    du_bao_0.append(f_[ph] == 0)
    goi_luc_iw.append(round(x.t, 3) in iw_t[(x.mh, r)])
v["ghi_log"] = lt.ratio.tolist()
du_bao_0, goi_luc_iw = np.array(du_bao_0), np.array(goi_luc_iw)
kq["K4"] = {}
for m in MODELS:
    s = (lt.mh == m).to_numpy()
    kq["K4"][m] = {"so_dong": int(s.sum()), **{f"trung_vi_{k}": float(np.median(np.array(a)[s][np.isfinite(np.array(a)[s])])) for k, a in v.items()},
                   **{f"inf_{k}": int(np.isinf(np.array(a)[s]).sum()) for k, a in v.items()},
                   "dong_du_bao_phut_bang_0": int(du_bao_0[s].sum()), "dong_goi_dung_luc_iw_cua_vung_den": int(goi_luc_iw[s].sum()),
                   "iw_tren_phut_co_iw_trung_vi": float(np.median([np.count_nonzero(T[(m, r)]) and (iw[(iw.model_type == m) & (iw.r == r)].shape[0] / np.count_nonzero(T[(m, r)])) for r in range(3)])),
                   "ty_le_phut_co_iw": float(np.mean([np.count_nonzero(T[(m, r)]) / N for r in range(3)]))}
# K4 (ghi trước): số dòng gọi do request NIW = t trùng thời điểm request NIW cùng mô hình tới global router
# (completion_time − response_time của global_router, `request.py:228-229`); kèm IW mọi vùng (thay cho phép đếm IW vùng gốc ở trên)
gd = pd.concat(pd.read_csv(f, usecols=["completion_time", "response_time", "workload_type", "model_type"]) for f in glob.glob(f"{RUN}/global_router/*.csv"))
gd = gd[gd.model_type.isin(MODELS)].assign(den=lambda d: (d.completion_time - d.response_time).round(6))
den = {(m, w): set(x.den) for (m, w), x in gd.groupby(["model_type", "workload_type"])}
for m in MODELS:
    tt = lt[lt.mh == m].t.round(6)
    kq["K4"][m]["dong_goi_luc_niw_toi"] = int(tt.isin(den.get((m, "dev"), set())).sum())
    kq["K4"][m]["dong_goi_luc_iw_toi_moi_vung"] = int(tt.isin(den.get((m, "prod"), set())).sum())
kq["ket_luan_tieu_chi_4"] = {m: bool(kq["K1_dat"] and kq["K2_dat"] and kq["K3_dat"] and not (0.9 <= kq["K4"][m]["trung_vi_ghi_log"] <= 1.1)
                                    and 0.9 <= kq["K4"][m]["trung_vi_phut_lich_truoc_du"] <= 1.1) for m in MODELS}
kq["doi_chung_llama2_trong_0_9_1_1"] = bool(0.9 <= kq["K4"]["llama2-70b"]["trung_vi_ghi_log"] <= 1.1)
json.dump(kq, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(kq, ensure_ascii=False, indent=1))
