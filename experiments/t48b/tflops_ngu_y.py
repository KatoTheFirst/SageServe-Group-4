"""D46 kiểm 1: TFLOPS ngụ ý của prefill trong file đo Llama-3.x (repo gốc 635bcbd) và Llama-2 (đối chứng, perf_model.csv).
FLOP prefill ≈ 2 × số tham số × prompt_size × batch_size (chỉ phần nhân ma trận trọng số, bỏ attention – cận dưới của FLOP thật).
Trần = 312 TFLOPS (A100 bf16 dày, mỗi GPU) × số GPU (cột tensor_parallel của file). Số tham số: Llama-3.1-8B 8,03e9, Llama-3.2-3B 3,21e9,
Llama-2-70B 70e9 (số tham số theo thẻ mô hình Meta/Hugging Face). Đơn vị prompt_time: file Llama-3.x giây, perf_model.csv ms.
Dùng (cwd = repo): python tflops_ngu_y.py <json ra>"""
import io, json, subprocess, sys
import pandas as pd

git = lambda p: pd.read_csv(io.BytesIO(subprocess.run(["git", "show", f"635bcbd:{p}"], capture_output=True, check=True).stdout))
P = {"Llama-3.1-8B": 8.03e9, "Llama-3.2-3B": 3.21e9, "llama2-70b": 70e9}
TRAN = 312e12
kq = {}


def xet(d, ten, giay):
    t = d.prompt_time if giay else d.prompt_time / 1000
    tf = 2 * P[ten] * d.prompt_size * d.batch_size / t
    tran = TRAN * d.tensor_parallel
    v = tf > tran
    return {"so_dong": int(len(d)), "vuot_tran": int(v.sum()), "ty_le_tran_max": float((tf / tran).max()), "ty_le_tran_trung_vi": float((tf / tran).median()),
            "tflops_max": float(tf.max() / 1e12), "dong_vuot_max": d.loc[(tf / tran).idxmax(), ["prompt_size", "batch_size", "prompt_time", "tensor_parallel"]].astype(float).to_dict(),
            "theo_batch_vuot": {int(b): int(x) for b, x in v.groupby(d.batch_size).sum().items()}}


for f in ("Llama-3.1-8B-tp-2", "Llama-3.1-8B-tp-4", "Llama-3.2-3B-tp-2", "Llama-3.2-3B-tp-4"):
    kq[f] = xet(git(f"data/{f}.csv").reset_index(drop=True), f.rsplit("-tp", 1)[0], True)
L2 = git("data/perf_model.csv")
L2 = L2[(L2.model == "llama2-70b") & (L2.hardware == "a100-80gb")].reset_index(drop=True)
kq["llama2-70b_a100"] = xet(L2, "llama2-70b", False)
json.dump(kq, open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for k, v in kq.items():
    print(k, f"{v['vuot_tran']}/{v['so_dong']} dòng vượt trần; max {v['ty_le_tran_max']:.2f}× trần ({v['tflops_max']:.0f} TFLOPS); trung vị {v['ty_le_tran_trung_vi']:.2f}×;",
          "vượt theo batch", v["theo_batch_vuot"], "dòng max", v["dong_vuot_max"])
