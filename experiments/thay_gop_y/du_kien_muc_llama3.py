"""Nhóm A (lần 2) mục 2: đơn vị file đo Llama-3.x của repo gốc 635bcbd so với Llama-2 (perf_model.csv). Chỉ đọc, in JSON.
Bảng mô phỏng đọc theo ms và chia 1000 (`performance_model.py:87-88`); token_time là thời gian một vòng sinh (một token).
Dùng (cwd = repo): python du_kien_muc_llama3.py <file json ra>"""
import io, json, subprocess, sys
import numpy as np
import pandas as pd

OUT = sys.argv[1]
git = lambda p: pd.read_csv(io.BytesIO(subprocess.run(["git", "show", f"635bcbd:{p}"], capture_output=True, check=True).stdout))
U = git("data/perf_model.csv")
L2 = U[(U.model == "llama2-70b") & (U.hardware == "a100-80gb")]
K = ["prompt_size", "batch_size", "token_size"]
k = {}
b1 = L2[L2.batch_size == 1]
k["llama2_ms_e2e_bang_prompt_cong_n_token"] = float(((b1.e2e_time - (b1.prompt_time + b1.token_size * b1.token_time)).abs() / b1.e2e_time).median())
k["llama2_prompt_time_128_512_1"] = {int(tp): float(g.prompt_time.median()) for tp, g in L2[(L2.prompt_size == 512) & (L2.batch_size == 1)].groupby("tensor_parallel")}
k["llama2_tp"] = sorted(L2.tensor_parallel.unique().tolist())
O = pd.read_csv("data/perf_model_4models.csv")
for f in ("Llama-3.1-8B-tp-2", "Llama-3.1-8B-tp-4", "Llama-3.2-3B-tp-2", "Llama-3.2-3B-tp-4"):
    d = git(f"data/{f}.csv")
    x = {"so_dong": len(d), "prompt_time_trung_vi": float(d.prompt_time.median()), "token_time_trung_vi": float(d.token_time.median()),
         "e2e_bang_prompt_cong_token_lech_max": float((d.e2e_time - d.prompt_time - d.token_time).abs().max()),
         # nếu token_time là tổng thời gian sinh thì tỉ lệ thuận với token_size: hệ số tương quan log-log
         "tuong_quan_log_token_time_token_size": float(np.corrcoef(np.log(d.token_time), np.log(d.token_size))[0, 1])}
    d = d.assign(prompt_ms=d.prompt_time * 1000, token_ms_moi_token=d.token_time * 1000 / d.token_size)
    m = d.groupby(K)[["prompt_ms", "token_ms_moi_token"]].median().reset_index()
    for tp, g in L2.groupby("tensor_parallel"):
        j = m.merge(g.groupby(K)[["prompt_time", "token_time"]].median().reset_index(), on=K)
        x[f"so_khoa_chung_llama2_tp{tp}"] = len(j)
        if len(j):
            x[f"he_so_prompt_so_llama2_tp{tp}"] = float((j.prompt_ms / j.prompt_time).median())
            x[f"he_so_token_so_llama2_tp{tp}"] = float((j.token_ms_moi_token / j.token_time).median())
    k[f] = x
bt = lambda d: sorted(set((d.prompt_size * d.batch_size).astype(int).tolist()))
k["batch_tokens_llama2_a100_tp8"] = bt(L2[L2.tensor_parallel == 8])
for f in ("Llama-3.1-8B-tp-4", "Llama-3.2-3B-tp-4"):
    k[f]["batch_tokens"] = bt(git(f"data/{f}.csv"))
    k[f]["thieu_so_llama2_tp8"] = [x for x in k["batch_tokens_llama2_a100_tp8"] if x not in k[f]["batch_tokens"]]
# bí danh C/D trong bảng nhóm: trùng hệt llama3.1-8b / llama3.2-3b?
for ten, bd in (("llama3.1-8b", "C"), ("llama3.2-3b", "D")):
    x, y = O[O.model == ten].drop(columns="model").reset_index(drop=True), O[O.model == bd].drop(columns="model").reset_index(drop=True)
    k[f"bi_danh_{bd}"] = {"so_dong": [len(x), len(y)], "trung_het": bool(len(x) == len(y) and (x == y).all().all())}
k["he_so_nhom_dang_dung"] = {"llama3.1-8b": [0.25, 0.3], "llama3.2-3b": [0.1, 0.15]}
k["tp_bang_nhom"] = {m: sorted(O[(O.model == m) & (O.hardware == "a100-80gb")].tensor_parallel.unique().tolist()) for m in ("llama2-70b", "llama3.1-8b", "llama3.2-3b")}
json.dump(k, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(k, ensure_ascii=False, indent=1))
