"""D46: dựng lại dòng Llama-3.1-8B / 3.2-3B (và bí danh C / D) của data/perf_model_4models.csv từ số đo của repo gốc 635bcbd.
Quy đổi: prompt_time (s) × 1000 → ms; token_time (s, tổng thời gian sinh) × 1000 / token_size → ms mỗi token; e2e_time × 1000.
A100: TP 8 = file tp-4, TP 4 = file tp-2 (giả định notebook gốc, nhóm chấp nhận); TP 2 bỏ (không có số đo, mô phỏng dùng TP 8).
H100 / H100-pcap: hệ số biến thiên (độ lệch chuẩn / trung bình qua các mức batch_tokens của A100 TP 8) của tỉ số trung vị Llama-3.x/Llama-2
ở từng mức, tính riêng prompt và token; cả hai ≤ 20% → (b) Llama-2 H100 × trung vị tỉ số; không thì (a) giữ dòng H100 cũ.
Bloom, Llama-2 (và A, B) giữ nguyên. Cột công suất ghi 0 (power model là constant, configs/config.yaml:19).
Dùng (cwd = repo): python experiments/lam_bang_d46.py <bảng cũ> <bảng mới ra> <json ra>"""
import io, json, subprocess, sys
import numpy as np
import pandas as pd

CU, MOI, OUT = sys.argv[1:4]
git = lambda p: pd.read_csv(io.BytesIO(subprocess.run(["git", "show", f"635bcbd:{p}"], capture_output=True, check=True).stdout))
O = pd.read_csv(CU)
COLS = list(O.columns)
NGUON = {"llama3.1-8b": ("Llama-3.1-8B", "C"), "llama3.2-3b": ("Llama-3.2-3B", "D")}
bt = lambda d: d.prompt_size * d.batch_size
L2 = O[O.model == "llama2-70b"]
kq, moi = {}, []


def quy_doi(d, tp):
    x = d.copy()
    x["prompt_time"] = d.prompt_time * 1000
    x["token_time"] = d.token_time * 1000 / d.token_size
    x["e2e_time"] = d.e2e_time * 1000
    x["tensor_parallel"] = tp
    x["peak_power"] = x["average_power"] = 0.0
    return x


for ten, (tep, bd) in NGUON.items():
    a8, a4 = quy_doi(git(f"data/{tep}-tp-4.csv"), 8), quy_doi(git(f"data/{tep}-tp-2.csv"), 4)
    a = pd.concat([a8, a4])
    a["model"], a["hardware"] = ten, "a100-80gb"
    lech = ((a.e2e_time - (a.prompt_time + a.token_size * a.token_time)).abs() / a.e2e_time)
    # hệ số theo mức batch_tokens, A100 TP 8
    l2 = L2[(L2.hardware == "a100-80gb") & (L2.tensor_parallel == 8)]
    m3 = a8.assign(b=bt(a8)).groupby("b")[["prompt_time", "token_time"]].median()
    m2 = l2.assign(b=bt(l2)).groupby("b")[["prompt_time", "token_time"]].median()
    r = (m3 / m2).dropna()
    cv = {c: float(r[c].std(ddof=0) / r[c].mean()) for c in ("prompt_time", "token_time")}
    he_so = {c: float(r[c].median()) for c in ("prompt_time", "token_time")}
    chon_b = all(v <= 0.20 for v in cv.values())
    if chon_b:
        h = L2[L2.hardware.isin(["h100-80gb", "h100-80gb-pcap"])].copy()
        h["prompt_time"] *= he_so["prompt_time"]; h["token_time"] *= he_so["token_time"]
        h["e2e_time"] = h.prompt_time + h.token_size * h.token_time
        h["model"] = ten
    else:
        h = O[(O.model == ten) & O.hardware.isin(["h100-80gb", "h100-80gb-pcap"])].copy()
    rows = pd.concat([a, h])[COLS]
    moi += [rows, rows.assign(model=bd)]
    kq[ten] = {"so_dong_a100": len(a), "so_dong_h100": len(h), "e2e_lech_tuong_doi_max": float(lech.max()), "e2e_lech_trung_vi": float(lech.median()),
               "muc_batch_tokens": [int(x) for x in r.index], "ty_so_theo_muc": {c: [float(v) for v in r[c]] for c in r},
               "he_so_bien_thien": cv, "he_so_trung_vi": he_so, "h100": "b" if chon_b else "a",
               "batch_tokens_ngoai_suy": sorted(set(int(x) for x in bt(l2)) - set(int(x) for x in m3.index))}
giu = O[~O.model.isin(list(NGUON) + [v[1] for v in NGUON.values()])]
N = pd.concat([giu] + moi)[COLS]
assert (N[N.model.isin(["bloom-176b", "llama2-70b", "A", "B"])].reset_index(drop=True) == giu.reset_index(drop=True)).all().all()
for ten, (_, bd) in NGUON.items():
    x, y = N[N.model == ten].drop(columns="model").reset_index(drop=True), N[N.model == bd].drop(columns="model").reset_index(drop=True)
    assert (x == y).all().all()
    assert (N[N.model == ten][["prompt_time", "token_time", "e2e_time"]] > 0).all().all()
N.to_csv(MOI, index=False)
kq["so_dong"] = {"cu": len(O), "moi": len(N)}
json.dump(kq, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(kq, ensure_ascii=False, indent=1))
