"""Nhóm A mục 1: dữ kiện về nguồn bảng hiệu năng (tính lại, không chép). In JSON.
Dùng (cwd = repo): python du_kien_muc1.py <splitwise perf_model.csv tải về> <file json ra>"""
import hashlib, io, json, subprocess, sys
import pandas as pd
import pypdf

SW, OUT = sys.argv[1:3]


def git(path, rev="635bcbd"):
    return subprocess.run(["git", "show", f"{rev}:{path}"], capture_output=True, check=True).stdout


k = {}
up = git("data/perf_model.csv")
k["sha_upstream"] = hashlib.sha256(up).hexdigest()
k["sha_splitwise"] = hashlib.sha256(open(SW, "rb").read()).hexdigest()
k["trung_splitwise"] = k["sha_upstream"] == k["sha_splitwise"]
U = pd.read_csv(io.BytesIO(up))
k["upstream_mo_hinh"] = sorted(U.model.unique())
O = pd.read_csv("data/perf_model_4models.csv")
KEY = ["model", "hardware", "prompt_size", "batch_size", "token_size"]
for m in ("bloom-176b", "llama2-70b"):
    a, b = O[O.model == m].reset_index(drop=True), U[U.model == m].reset_index(drop=True)
    k[f"so_dong_{m}"] = [len(a), len(b)]
    k[f"dong_trung_{m}"] = int((a == b).all(axis=1).sum()) if len(a) == len(b) else None
    k[f"dong_khac_chi_cot_cong_suat_{m}"] = int(((a != b).any(axis=1) & (a.drop(columns=["peak_power", "average_power"]) == b.drop(columns=["peak_power", "average_power"])).all(axis=1)).sum()) if len(a) == len(b) else None
    num = ["peak_power", "average_power", "prompt_time", "token_time", "e2e_time"]
    k[f"lech_tuong_doi_max_{m}"] = float(((a[num] - b[num]).abs() / b[num].abs().clip(lower=1e-300)).max().max())
    k[f"cot_khac_{m}"] = sorted({c for c in a.columns if (a[c] != b[c]).any()})
k["dong_trung_bloom_llama2"] = k["dong_trung_bloom-176b"] + k["dong_trung_llama2-70b"]
k["tong_dong_bloom_llama2"] = k["so_dong_bloom-176b"][0] + k["so_dong_llama2-70b"][0]
L2 = O[O.model == "llama2-70b"].reset_index(drop=True)
for m in ("llama3.1-8b", "llama3.2-3b"):
    x = O[O.model == m].reset_index(drop=True)
    assert (x[["hardware", "prompt_size", "batch_size", "token_size"]] == L2[["hardware", "prompt_size", "batch_size", "token_size"]]).all().all()
    k[f"he_so_{m}"] = {c: sorted({round(v, 9) for v in (x[c] / L2[c])}) for c in ("prompt_time", "token_time", "e2e_time")}
k["upstream_llama3"] = {}
for f in ("Llama-3.1-8B-tp-2", "Llama-3.1-8B-tp-4", "Llama-3.2-3B-tp-2", "Llama-3.2-3B-tp-4"):
    d = pd.read_csv(io.BytesIO(git(f"data/{f}.csv")))
    k["upstream_llama3"][f] = {"so_dong": len(d), "phan_cung": sorted(d.hardware.unique()), "tp": sorted(d.tensor_parallel.unique().tolist()),
                               "cong_suat_0": bool((d.peak_power == 0).all()), "prompt_time_max": float(d.prompt_time.max()),
                               "e2e_bang_prompt_cong_token_s": float((d.e2e_time - d.prompt_time - d.token_time).abs().max())}
k["upstream_db_path"] = git("configs/performance_model/db.yaml").decode().split("db_path:")[1].split()[0]
r = pypdf.PdfReader("2502.14617v3.pdf")
pg = {i + 1: p.extract_text() for i, p in enumerate(r.pages)}
tim = lambda s: [i for i, t in pg.items() if s in t]
k["trang"] = {"50–177": tim("50–177 TPS"), "target latency [ 25]": tim("target latency [ 25]"), "7.1": tim("7.1 Implementation and Simulating"),
              "H100-80GB VMs": tim("on H100-80GB VMs"), "[25] Helix": tim("[25] Yixuan Mei"), "[35] Splitwise": tim("[35] Pratyush Patel"), "[7] BLOOM": tim("[7] BigScience"), "[41] Llama 2": tim("[41] P. Schmid")}
json.dump(k, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(k, ensure_ascii=False, indent=1))
