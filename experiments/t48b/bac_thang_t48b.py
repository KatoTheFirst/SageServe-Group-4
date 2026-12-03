"""T48b bậc thang (D47) trên lt 1 ngày: bậc 0 = T48 (t48_d40/lt), bậc 1 = + router prompt1 (thay_gop_y/router_prompt1), bậc 2 = + D45 E (t48b_bac2).
Bảng theo mô hình (analyze_s4, bỏ giờ 0) + số sự kiện co giãn do luật tỉ lệ LT-UA; chấm dự đoán D47 (ghi trước) cho bậc 2.
Dùng (cwd = repo, qua experiments/chay_phan_tich.py): python experiments/t48b/bac_thang_t48b.py <json ra> <md ra>"""
import json, re, subprocess, sys
import pandas as pd

OUT, MD = sys.argv[1:3]
sys.path.insert(0, ".")
from analyze_s4 import analyze, MODELS  # noqa: E402

BAC = {0: "D:/SageServe_results/t48_d40/lt", 1: "D:/SageServe_results/thay_gop_y/router_prompt1", 2: "E:/SageServe_results_t48b/t48b_bac2"}
CL = ["reactive", "lt_i", "lt_u", "lt_ua"]


def su_kien_ltua(run):
    ev, khoa = [], set()
    for line in open(f"{run}/run.log", encoding="utf-8", errors="ignore"):
        if "SCALE_EVENT," in line:
            f = line.strip().split("SCALE_EVENT,", 1)[1].split(",")
            if float(f[0]) >= 3600:
                ev.append((f[0], f[1], f[2]))
        elif "LTUA_RATIO," in line:
            f = line.strip().split("LTUA_RATIO,", 1)[1].split(",")
            if f[-1] in ("up", "down"):
                khoa.add((f[0], f[1], f[2]))
    out = {m: 0 for m in MODELS}
    for e in ev:
        if e in khoa:
            out[e[2]] += 1
    return out


rows, ev = [], {}
for b, g in BAC.items():
    for c in CL:
        r = analyze(f"{g}/{c}/seed0", skip_hours=1)[0]
        for m in MODELS:
            x = r.loc[m]
            rows.append({"bac": b, "cl": c, "mh": m, "ih": float(x.instance_hours), "ttft_p95": float(x.iw_ttft_p95), "iw_miss": float(x["iw_sla_miss_%"])})
    ev[b] = su_kien_ltua(f"{g}/lt_ua/seed0")
d = pd.DataFrame(rows)
v = lambda b, c, m, k: float(d[(d.bac == b) & (d.cl == c) & (d.mh == m)][k].iloc[0])
B1, B2 = BAC[1], BAC[2]
cmp = {}
for c in ("reactive", "lt_i", "lt_u"):
    t = subprocess.run([sys.executable, "experiments/compare_runs.py", f"{B2}/{c}/seed0", f"{B1}/{c}/seed0"], capture_output=True, text=True, encoding="utf-8", errors="ignore").stdout
    cmp[c] = {"dong_dau": t.splitlines()[0] if t else "", "ket_luan": (re.search(r"KẾT LUẬN: (.*)", t) or [None, "?"])[1], "khac_so_0": bool(re.search(r" 0 khác biệt", t))}
L3 = "llama3.2-3b"
du = {
    "P1 Reactive, LT-I, LT-U TRÙNG bậc 1 (0 khác biệt số)": all(x["khac_so_0"] for x in cmp.values()),
    "P2 sự kiện LT-UA 3B giảm ≥ 80% so bậc 1": ev[1][L3] > 0 and ev[2][L3] <= 0.2 * ev[1][L3],
    "P3 IH 3B LT-UA bậc 2 cách IH 3B LT-U bậc 1 ≤ 5": abs(v(2, "lt_ua", L3, "ih") - v(1, "lt_u", L3, "ih")) <= 5,
    "P4 Bloom, Llama-2 LT-UA |ΔIH| ≤ 1% và TTFT P95 ±5% so bậc 1": all(abs(v(2, "lt_ua", m, "ih") / v(1, "lt_ua", m, "ih") - 1) <= 0.01 and abs(v(2, "lt_ua", m, "ttft_p95") / v(1, "lt_ua", m, "ttft_p95") - 1) <= 0.05
                                                                for m in ("bloom-176b", "llama2-70b")),
}
kq = {"bang": rows, "su_kien_ltua": ev, "compare_bac2_bac1": cmp, "du_doan_bac2": du}
json.dump(kq, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
f1, f2 = (lambda x: f"{x:.2f}".replace(".", ",")), (lambda x: f"{x:.1f}".replace(".", ","))
L = ["| Chiến lược | Mô hình | IH b0 / b1 / b2 | TTFT P95 (s) b0 / b1 / b2 | Vi phạm SLA IW (%) b0 / b1 / b2 |", "|---|---|---|---|---|"]
for c in CL:
    for m in MODELS:
        L.append(f"| {c} | {m} | " + " / ".join(f2(v(b, c, m, 'ih')) for b in BAC) + " | " + " / ".join(f1(v(b, c, m, 'ttft_p95')) for b in BAC)
                 + " | " + " / ".join(f1(v(b, c, m, 'iw_miss')) for b in BAC) + " |")
L += ["", "| | b0 | b1 | b2 |", "|---|---|---|---|", "| IH tổng LT-UA | " + " | ".join(f2(sum(v(b, 'lt_ua', m, 'ih') for m in MODELS)) for b in BAC) + " |",
      "| Sự kiện do luật tỉ lệ LT-UA (3B) | " + " | ".join(str(ev[b][L3]) for b in BAC) + " |"]
L += ["", "Dự đoán bậc 2 (D47): " + "; ".join(f"{k}: {'ĐÚNG' if x else 'SAI'}" for k, x in du.items()),
      "compare bậc 2 ↔ bậc 1: " + "; ".join(f"{c}: {x['dong_dau']} → {x['ket_luan']}" for c, x in cmp.items())]
open(MD, "w", encoding="utf-8").write("\n".join(L) + "\n")
print("\n".join(L))
