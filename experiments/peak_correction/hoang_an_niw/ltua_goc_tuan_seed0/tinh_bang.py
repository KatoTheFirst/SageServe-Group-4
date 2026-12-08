"""Bảng LT-UA gốc seed 0 trên trace tuần (T48b), định dạng nhóm trưởng. Dùng: python tinh_bang.py <thư mục bài> <thư mục ra>
Giờ máy: như analyze_week.py (bỏ giờ 0, ô 15 phút lấy số instance lớn nhất, chia 4). Còn lại tính tại END = 604.800 s.
Theo ngày: gộp theo ngày đến (arrival // 86400); P95/SLA IW trên IW đến trong ngày và xong ≤ END; tồn của ngày = đến trong ngày
mà chưa xong tại cuối ngày đó (completion > (d+1)*86400 hoặc chưa xong); thời gian NIW TB tính tới min(completion, cuối ngày)."""
import glob
import os
import sys

import numpy as np
import pandas as pd

D, OUT = sys.argv[1], sys.argv[2]
END = 7 * 86400
ROUTING_DELAY = 0.05
sys.path.insert(0, "."); from analyze_s4 import ROUTING_DELAY  # noqa: E402,F811
DAYS = ["T6", "T7", "CN", "T2", "T3", "T4", "T5"]   # trace bắt đầu thứ Sáu (analyze_week --day0 4: T2.. → ngày 0 = T6)

# giờ máy
rows = []
for i in range(168):
    m = pd.read_csv(f"{D}/memory/{i}.csv", usecols=["time", "instance"])
    m = m[(m.time >= 3600) & (m.time < END)]
    m["model"] = m.instance.str.split("_").str[1]
    c = m.groupby(["model", "time"]).instance.nunique().reset_index()
    c["bin"] = c.time // 900
    rows.append(c.groupby(["model", "bin"]).instance.max().reset_index())
b = pd.concat(rows).groupby(["model", "bin"]).instance.max().reset_index()
b["day"] = b.bin // 96
ih_md = (b.groupby(["model", "day"]).instance.sum() / 4).unstack()    # model × day

# request
cols = ["request_id", "completion_time", "ttft", "model_type", "workload_type"]
fin = pd.concat(pd.read_csv(f, usecols=cols) for f in glob.glob(f"{D}/global_router/*.csv"))
tr = pd.read_csv("traces/composed_week_3regions_v2.csv", usecols=["request_id", "model_type", "workload_type", "arrival_timestamp", "sla"])
r = tr.merge(fin, how="outer", on=["request_id", "model_type", "workload_type"], validate="one_to_one", indicator=True)
assert r._merge.ne("right_only").all() and r.request_id.is_unique
r["done"] = r.completion_time.le(END)
r["day"] = (r.arrival_timestamp // 86400).astype(int)
dend = (r.day + 1) * 86400
r["done_d"] = r.completion_time.le(dend)
r["el_week"] = r.completion_time.where(r.done, END) - r.arrival_timestamp
r["el_day"] = np.minimum(r.completion_time.fillna(np.inf), dend) - r.arrival_timestamp


def row(x, ih, day=False):
    iw, niw = x[x.workload_type == "prod"], x[x.workload_type == "dev"]
    d = iw[iw.done]
    dn = "done_d" if day else "done"
    return dict(ih=ih, iw_n=len(iw), niw_n=len(niw), p95_iw_s=d.ttft.quantile(.95),
                sla_iw_pct=100 * (d.ttft - ROUTING_DELAY > d.sla).mean(), iw_ton=int((~iw[dn]).sum()),
                niw_ton=int((~niw[dn]).sum()), niw_tb_phut=(niw.el_day if day else niw.el_week).mean() / 60)


out = []
for m in ["ALL", "bloom-176b", "llama2-70b", "llama3.1-8b", "llama3.2-3b"]:
    xm = r if m == "ALL" else r[r.model_type == m]
    ih = lambda days: (ih_md.sum() if m == "ALL" else ih_md.loc[m])[days].sum()
    out.append(dict(pham_vi="tuan", ngay="cả tuần", model=m, **row(xm, ih(list(range(7))))))
    for d in range(7):
        out.append(dict(pham_vi="ngay", ngay=DAYS[d], model=m, **row(xm[xm.day == d], ih([d]), True)))
res = pd.DataFrame(out)
os.makedirs(OUT, exist_ok=True)
res.to_csv(f"{OUT}/bang_ltua_goc_tuan_seed0.csv", index=False)
print(res.round(4).to_string(index=False))
print("\nRESULTS.md:223 cần: tổng 9834,25; Llama-2 1860,25 (T48b có bỏ giờ 0)")
print("ih tổng", ih_md.sum().sum(), "llama2", ih_md.loc["llama2-70b"].sum())
