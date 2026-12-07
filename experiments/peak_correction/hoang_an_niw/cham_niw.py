"""Chấm một bài 24 giờ (hoặc bài kéo dài quá 86.400 s) cùng cách như lead (compare_admission_day.score), chỉ khác:
đọc mọi file nhật ký theo giờ (bài kéo dài có hơn 24 file) và cắt tại END; thêm số NIW trễ hạn thật (phép đo phụ).
Số trên cửa sổ [0, 86.400): giờ máy (đỉnh số máy mỗi ô 15 phút, 96 ô, /4), TTFT P95 và vi phạm SLA của IW hoàn tất
trước hoặc đúng END, IW và NIW chưa xong tại END, thời gian NIW trung bình (đến → xong hoặc END).
Phép đo phụ (chỉ khi bài chạy quá END): NIW trễ hạn thật = completion_time > arrival + 86.400; NIW chưa xong khi
bài kết thúc cũng được đếm riêng. Chạy từ gốc worktree."""
import glob
from pathlib import Path

import pandas as pd

from analyze_s4 import ROUTING_DELAY

TRACE = "composed_day_3regions_v2"
END = 86400
MODELS = ["bloom-176b", "llama2-70b", "llama3.1-8b", "llama3.2-3b"]
REG = {0: "westus", 1: "centralus", 2: "eastus"}


def load_trace():
    t = pd.read_csv(f"traces/{TRACE}.csv", dtype={"regions": str},
                    usecols=["request_id", "model_type", "workload_type", "arrival_timestamp", "sla", "regions"])
    assert (t.regions.str.len() == 3).all()
    t["origin"] = t.pop("regions").str[0].astype(int)
    return t.loc[t.arrival_timestamp.between(0, END, inclusive="left")].reset_index(drop=True)


def run_end(folder):
    ev = pd.read_csv(folder / "simulator.csv")
    assert ev.event.iloc[-1] == "end", f"{folder}: chưa chạy xong"
    return float(ev.time.iloc[-1])


def instance_hours(folder):
    peaks = []
    for f in glob.glob(str(folder / "memory/*.csv")):
        m = pd.read_csv(f, usecols=["time", "instance"]).query("0 <= time < @END")
        if m.empty:
            continue
        model = m.instance.str.split("_").str[1].rename("model")
        n = m.groupby([model, "time"]).instance.nunique().reset_index(name="count")
        peaks.append(n.groupby(["model", n.time // 900])["count"].max())
    bins = pd.concat(peaks).groupby(level=[0, 1]).max()
    assert bins.groupby(level=0).size().eq(96).all()
    return bins.groupby(level=0).sum() / 4


def finished(folder):
    cols = ["request_id", "completion_time", "ttft", "model_type", "workload_type"]
    return pd.concat(pd.read_csv(p, usecols=cols) for p in sorted(glob.glob(str(folder / "global_router/*.csv"))))


def requests_table(folder, trace):
    r = trace.merge(finished(folder), how="outer", on=["request_id", "model_type", "workload_type"],
                    validate="one_to_one", indicator=True)
    assert r._merge.ne("right_only").all()
    r["done"] = r.completion_time.le(END)
    r["elapsed"] = r.completion_time.where(r.done, END) - r.arrival_timestamp
    assert r.elapsed.ge(0).all()
    return r.drop(columns="_merge")


def score(folder, trace=None):
    """Trả DataFrame: mỗi mô hình và ALL; cột như lead cộng niw_late_true, niw_unfinished_end (NaN nếu bài dừng ở END)."""
    folder = Path(folder)
    trace = load_trace() if trace is None else trace
    end = run_end(folder)
    ih = instance_hours(folder)
    r = requests_table(folder, trace)
    extended = end > END
    rows = []
    for name, x in [*r.groupby("model_type"), ("ALL", r)]:
        iw, niw = x[x.workload_type.eq("prod")], x[x.workload_type.eq("dev")]
        done = iw[iw.done]
        row = dict(model=name, ih=ih.sum() if name == "ALL" else ih[name], iw_count=len(iw), niw_count=len(niw),
                   p95_s=done.ttft.quantile(.95), miss_pct=100 * (done.ttft - ROUTING_DELAY > done.sla).mean(),
                   iw_pending=int((~iw.done).sum()), niw_pending=int((~niw.done).sum()),
                   niw_elapsed_mean_s=niw.elapsed.mean(), run_end=end)
        if extended:
            row["niw_late_true"] = int((niw.completion_time > niw.arrival_timestamp + END).sum())
            row["niw_unfinished_end"] = int(niw.completion_time.isna().sum())
        rows.append(row)
    return pd.DataFrame(rows)
