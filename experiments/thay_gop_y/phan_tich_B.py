"""B (D41): so 3 cách đếm token của TokenJSQ trên 4 bài lt. oracle = T48 (t48_d40/lt), prompt1/pool = thay_gop_y/router_<c>.
Dùng analyze_s4.analyze (định nghĩa v2.1, bỏ giờ 0). Tiết kiệm = 1 − IH(bài)/IH(reactive) trong CÙNG cách đếm.
Ghi bang_B.csv (dạng dài) + BAO_CAO_B.md. Dùng: python phan_tich_B.py <repo> <gốc t48_d40> <gốc thay_gop_y> (qua chay_phan_tich.py)"""
import sys
import pandas as pd

REPO, T48, R = sys.argv[1:4]
sys.path.insert(0, REPO)
from analyze_s4 import analyze, MODELS  # noqa: E402

GOC = {"oracle": f"{T48}/lt", "prompt1": f"{R}/router_prompt1", "pool": f"{R}/router_pool"}
BAI = ["reactive", "lt_i", "lt_u", "lt_ua"]
rows = []
for c, g in GOC.items():
    for b in BAI:
        res, _, _ = analyze(f"{g}/{b}/seed0", skip_hours=1)
        for m in MODELS:
            x = res.loc[m]
            rows.append({"dem": c, "bai": b, "mo_hinh": m, "ih": x.instance_hours, "ttft_p95": x.iw_ttft_p95,
                         "iw_miss": x["iw_sla_miss_%"], "niw_miss": x["niw_sla_miss_%"]})
d = pd.DataFrame(rows)
tong = d.groupby(["dem", "bai"]).ih.sum().rename("ih_tong").reset_index()
d = d.merge(tong, on=["dem", "bai"])
re_m = d[d.bai == "reactive"].set_index(["dem", "mo_hinh"]).ih
re_t = tong[tong.bai == "reactive"].set_index("dem").ih_tong
d["tk_mo_hinh"] = [100 * (1 - r.ih / re_m[(r.dem, r.mo_hinh)]) for r in d.itertuples()]
d["tk_tong"] = [100 * (1 - r.ih_tong / re_t[r.dem]) for r in d.itertuples()]
d.to_csv(f"{R}/bang_B.csv", index=False)

f1, f2 = (lambda v: f"{v:.1f}".replace(".", ",")), (lambda v: f"{v:.2f}".replace(".", ","))
L2 = "llama2-70b"
L = ["# B – 3 cách đếm token TokenJSQ (D41), 4 bài lt, bỏ giờ 0", "",
     "## Tổng hợp (tiết kiệm so Reactive cùng cách đếm)", "",
     "| đếm | bài | IH tổng | tiết kiệm tổng (%) | IH Llama-2 | tiết kiệm Llama-2 (%) | TTFT P95 Llama-2 (s) |", "|---|---|---|---|---|---|---|"]
for c in GOC:
    for b in BAI:
        x = d[(d.dem == c) & (d.bai == b) & (d.mo_hinh == L2)].iloc[0]
        L.append(f"| {c} | {b} | {f1(x.ih_tong)} | {f2(x.tk_tong)} | {f1(x.ih)} | {f2(x.tk_mo_hinh)} | {f2(x.ttft_p95)} |")
L += ["", "## Theo mô hình", "", "| đếm | bài | mô hình | IH | tiết kiệm (%) | IW TTFT P95 (s) | IW vi phạm SLA (%) | NIW vi phạm (%) |",
      "|---|---|---|---|---|---|---|---|"]
for r in d.itertuples():
    L.append(f"| {r.dem} | {r.bai} | {r.mo_hinh} | {f1(r.ih)} | {f2(r.tk_mo_hinh)} | {f2(r.ttft_p95)} | {f2(r.iw_miss)} | {f2(r.niw_miss)} |")
open(f"{R}/BAO_CAO_B.md", "w", encoding="utf-8").write("\n".join(L) + "\n")
print("\n".join(L))
