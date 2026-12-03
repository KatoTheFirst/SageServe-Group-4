"""Đối chiếu mọi số trong BAO_CAO_B.md với số tính lại thẳng từ CSV thô (memory/, global_router/), không qua analyze_s4,
cùng luật dung sai doi_chieu.py (nửa đơn vị chữ số cuối). Mã thoát 1 nếu có số sai hoặc thiếu hàng.
Dùng: python kiem_so_B.py <gốc t48_d40> <gốc thay_gop_y>"""
import glob, re, sys
import pandas as pd

T48, R = sys.argv[1:3]
GOC = {"oracle": f"{T48}/lt", "prompt1": f"{R}/router_prompt1", "pool": f"{R}/router_pool"}
cache = {}


def chi_so(c, b):
    if (c, b) not in cache:
        d = f"{GOC[c]}/{b}/seed0"
        mem = pd.concat(pd.read_csv(f, usecols=["time", "instance"]) for f in glob.glob(f"{d}/memory/*.csv"))
        mem = mem[mem.time >= 3600]
        mem["m"] = mem.instance.str.split("_").str[1].str.replace(r"-[pd]$", "", regex=True)
        n = mem.groupby(["m", "time"]).instance.nunique().reset_index()
        ih = n.assign(b=n.time // 900).groupby(["m", "b"]).instance.max().groupby("m").sum() / 4
        g = pd.concat(pd.read_csv(f) for f in glob.glob(f"{d}/global_router/*.csv"))
        g["m"] = g.model_type.str.replace(r"-[pd]$", "", regex=True)
        iw, niw = g[g.workload_type == "prod"], g[g.workload_type == "dev"]
        cache[(c, b)] = {m: {"ih": ih[m], "ttft": iw[iw.m == m].ttft.quantile(.95),
                             "iw": 100 * ((iw[iw.m == m].ttft - 1) > iw[iw.m == m].sla).mean(),
                             "niw": 100 * (niw[niw.m == m].response_time > 86400).mean()} for m in ih.index}
    return cache[(c, b)]


sai = n = 0


def kt(ten, chu, gt):
    global sai, n
    dp = len(chu.split(",")[1]) if "," in chu else 0
    ok = abs(float(chu.replace(",", ".")) - gt) <= 0.5 * 10 ** -dp + 1e-9
    sai += not ok; n += 1
    if not ok:
        print(f"SAI {ten}: báo {chu}, tính lại {gt:.4f}")


md = open(f"{R}/BAO_CAO_B.md", encoding="utf-8").read()
L2 = "llama2-70b"
h1 = re.findall(r"^\| (oracle|prompt1|pool) \| (\w+) \| ([\d,]+) \| (-?[\d,]+) \| ([\d,]+) \| (-?[\d,]+) \| ([\d,]+) \|$", md, re.M)
for c, b, iht, tkt, ih2, tk2, tt in h1:
    x, re_ = chi_so(c, b), chi_so(c, "reactive")
    tong, tong_re = sum(v["ih"] for v in x.values()), sum(v["ih"] for v in re_.values())
    kt(f"{c}/{b} IH tổng", iht, tong); kt(f"{c}/{b} tk tổng", tkt, 100 * (1 - tong / tong_re))
    kt(f"{c}/{b} IH L2", ih2, x[L2]["ih"]); kt(f"{c}/{b} tk L2", tk2, 100 * (1 - x[L2]["ih"] / re_[L2]["ih"]))
    kt(f"{c}/{b} TTFT L2", tt, x[L2]["ttft"])
h2 = re.findall(r"^\| (oracle|prompt1|pool) \| (\w+) \| ([\w.\-]+) \| ([\d,]+) \| (-?[\d,]+) \| ([\d,]+) \| ([\d,]+) \| ([\d,]+) \|$", md, re.M)
for c, b, m, ih, tk, tt, iw, niw in h2:
    x, re_ = chi_so(c, b)[m], chi_so(c, "reactive")[m]
    kt(f"{c}/{b}/{m} IH", ih, x["ih"]); kt(f"{c}/{b}/{m} tk", tk, 100 * (1 - x["ih"] / re_["ih"]))
    kt(f"{c}/{b}/{m} TTFT", tt, x["ttft"]); kt(f"{c}/{b}/{m} IW", iw, x["iw"]); kt(f"{c}/{b}/{m} NIW", niw, x["niw"])
print(f"{len(h1)} hàng tổng hợp, {len(h2)} hàng theo mô hình, {n} số, {sai} sai")
sys.exit(1 if sai or len(h1) != 12 or len(h2) != 48 else 0)
