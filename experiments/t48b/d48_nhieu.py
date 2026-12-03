"""D48: nhiễu theo seed (lt 1 ngày, 4 chiến lược, seed 0 = T48b lt bậc 2 (E:/SageServe_results_t48b/t48b_bac2/<chiến lược>/seed0), seed 1–4 = D:/SageServe_results/t48b_seed_nhieu).
Theo tiêu chí ghi trước ở D48: trung bình, min–max theo seed của IH Llama-2, IH tổng, TTFT P95 Llama-2 (analyze_s4, bỏ giờ 0);
thứ tự giữa hai chiến lược chỉ viết khi khoảng min–max KHÔNG chồng nhau, ngược lại "tương đương trong mức nhiễu".
Dùng (cwd = repo): python experiments/t48b/d48_nhieu.py [json ra, mặc định E:/SageServe_results_t48b/full/_phan_tich/d48_nhieu.json] [--cho_thieu]   (--cho_thieu: chạy thử với seed đang có)"""
import itertools, json, os, sys
sys.path.insert(0, ".")
from analyze_s4 import analyze  # noqa: E402

S0, SN = "E:/SageServe_results_t48b/t48b_bac2", "D:/SageServe_results/t48b_seed_nhieu/t48b_bac2"
ST, L2 = ["reactive", "lt_i", "lt_u", "lt_ua"], "llama2-70b"
thu = "--cho_thieu" in sys.argv


def chong(a, b):           # hai khoảng [min, max] có giao nhau không
    return a[0] <= b[1] and b[0] <= a[1]


assert chong((1, 2), (2, 3)) and not chong((1, 2), (2.1, 3))
so = {}
for s in ST:
    for seed in range(5):
        d = f"{S0}/{s}/seed0" if seed == 0 else f"{SN}/{s}/seed{seed}"
        if not os.path.isfile(f"{d}/summary/23.csv"):
            if thu:
                continue
            raise SystemExit(f"thiếu bài: {d}")
        r = analyze(d, 1)[0]
        so.setdefault(s, {})[seed] = {"ih_llama2": float(r.instance_hours[L2]), "ih_tong": float(r.instance_hours.sum()),
                                     "ttft_p95_llama2": float(r.loc[L2, "iw_ttft_p95"])}
CS = ["ih_llama2", "ih_tong", "ttft_p95_llama2"]
tom = {s: {c: {"tb": sum(v[c] for v in so[s].values()) / len(so[s]), "min": min(v[c] for v in so[s].values()),
               "max": max(v[c] for v in so[s].values()), "n": len(so[s])} for c in CS} for s in so}
cap = {}
for a, b in itertools.combinations(so, 2):
    for c in CS:
        x, y = tom[a][c], tom[b][c]
        cap[f"{a}|{b}|{c}"] = "tương đương trong mức nhiễu" if chong((x["min"], x["max"]), (y["min"], y["max"])) else \
            (f"{a} < {b}" if x["max"] < y["min"] else f"{b} < {a}")
json.dump({"so": so, "tom": tom, "cap": cap}, open(next((a for a in sys.argv[1:] if not a.startswith("--")), "E:/SageServe_results_t48b/full/_phan_tich/d48_nhieu.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for s in tom:
    print(s, " | ".join(f"{c} tb {t['tb']:.2f} [{t['min']:.2f}–{t['max']:.2f}] n={t['n']}" for c, t in tom[s].items()))
for k, v in cap.items():
    print(k, "→", v)
