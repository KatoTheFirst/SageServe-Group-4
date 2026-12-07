"""Chẩn đoán (chỉ đọc) NIW tồn cuối ngày của admit_paced so với LT-UA gốc, seed 0–3. Chạy từ gốc worktree.
Dùng: python -m experiments.peak_correction.hoang_an_niw.chan_doan_niw <thư mục kết quả> <thư mục ra> [chính_sách:seed ...]
Mỗi bài (chính sách, seed) cần ở <thư mục kết quả>/<chính_sách>_seed<k> (bài kéo dài quá 86.400 s cho phép đo trễ hạn thật).
Định nghĩa:
- NIW tồn = NIW đến trong [0, 86.400) mà completion_time > 86.400 hoặc chưa xong (như lead).
- NIW chờ ở Queue Manager của endpoint (mô hình, vùng) tại t = số NIW có đến ≤ t < lúc thả; lúc thả = completion_time −
  response_time; vùng = regions[0] (Queue Manager theo region_priority[0]; trong paced chỉ NIW Bloom bị chuyển vùng).
- Bộ nhớ endpoint = Σ memory / Σ max_memory các instance (mẫu 2 s), số instance = số instance có trong mẫu.
- Nguồn một lần đổi số máy: trigger 'hourly' = ILP; trigger 'request' mà bộ nhớ lúc đó ≥ 0,3 và là lần giảm = luật bộ nhớ
  của AdaptivePressure (ngưỡng LT-U để giảm chỉ là < 0,3); còn lại 'request' = luật bộ nhớ hoặc LT-U/LT-UA (không tách được)."""
import glob
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from experiments.peak_correction.hoang_an_niw import cham_niw as C

END = C.END
REG = C.REG


def parse_scale(run):
    rows = []
    with open(run / "run.log", encoding="utf-8", errors="replace") as f:
        for line in f:
            if "SCALE_EVENT," in line:
                p = line.strip().split("SCALE_EVENT,")[1].split(",")
                rows.append(dict(t=float(p[0]), region=p[1], model=p[2], trigger=p[3], action=p[4],
                                 before=int(p[5]) + int(p[6]), after=int(p[7]) + int(p[8])))
    return pd.DataFrame(rows, columns=["t", "region", "model", "trigger", "action", "before", "after"])


def niw_table(run, trace):
    g = pd.concat(pd.read_csv(f, usecols=["request_id", "completion_time", "response_time", "workload_type"])
                  for f in sorted(glob.glob(str(run / "global_router/*.csv"))))
    g = g[g.workload_type == "dev"].set_index("request_id")
    t = trace[trace.workload_type == "dev"].copy()
    t["region"] = t.origin.map(REG)
    t["completion"] = t.request_id.map(g.completion_time)
    t["release"] = t.request_id.map(g.completion_time - g.response_time).fillna(np.inf)
    t["tondong"] = t.completion.isna() | (t.completion > END)
    t["tre_that"] = t.completion > t.arrival_timestamp + END
    return t


def waiting_at(niw, model, region, times):
    x = niw[(niw.model_type == model) & (niw.region == region)]
    a, r = np.sort(x.arrival_timestamp.values), np.sort(x.release.values)
    times = np.asarray(times, dtype=float)
    return np.searchsorted(a, times, side="right") - np.searchsorted(r, times, side="right")


def memory_hour(run, hour):
    m = pd.read_csv(run / f"memory/{hour}.csv", usecols=["time", "instance", "memory", "max_memory", "pending_requests"])
    s = m.instance.str.split("_")
    m = m.assign(region=s.str[0], model=s.str[1])
    g = m.groupby(["region", "model", "time"]).agg(n=("instance", "nunique"), mem=("memory", "sum"),
                                                    cap=("max_memory", "sum"), pend=("pending_requests", "sum")).reset_index()
    g["util"] = g.mem / g.cap
    return g


def last_minutes(run, niw, ev, model, minutes=30):
    """Mỗi phút của `minutes` phút cuối: theo vùng, số máy, bộ nhớ, NIW chờ ở QM, request đang chờ trong instance."""
    mem = memory_hour(run, 23)
    rows = []
    for t in range(END - 60 * minutes, END + 1, 60):
        for reg in REG.values():
            m = mem[(mem.model == model) & (mem.region == reg) & (mem.time <= t)].tail(1)
            rows.append(dict(t=t, region=reg, may=int(m.n.iloc[0]) if len(m) else np.nan,
                             bo_nho=m.util.iloc[0] if len(m) else np.nan, pend_instance=m.pend.iloc[0] if len(m) else np.nan,
                             niw_cho_qm=int(waiting_at(niw, model, reg, [t])[0])))
    df = pd.DataFrame(rows)
    # vùng khác có bộ nhớ < 50% (đủ điều kiện nhận NIW chuyển vùng) ở mỗi thời điểm
    piv = df.pivot(index="t", columns="region", values="bo_nho")
    df["vung_khac_duoi_50"] = [int(sum(piv.loc[r.t, o] < 0.5 for o in piv.columns if o != r.region)) for r in df.itertuples()]
    return df


def classify(ev, mem_all):
    """Thêm cột bộ nhớ lúc đổi số máy và nguồn đoán."""
    out = []
    for x in ev.itertuples():
        m = mem_all[(mem_all.region == x.region) & (mem_all.model == x.model) & (mem_all.time <= x.t)].tail(1)
        u = m.util.iloc[0] if len(m) else np.nan
        if x.trigger == "hourly":
            src = "ILP"
        elif x.action == "down":
            src = "luat_bo_nho(>=0,3)" if u >= 0.3 else "LT-U(<0,3)"
        else:
            src = "request_up(luat_bo_nho/LT-U)"
        out.append((u, src))
    ev = ev.copy()
    ev["bo_nho"], ev["nguon"] = zip(*out) if out else ([], [])
    return ev


def run_one(res, policy, seed, trace, out, log):
    run = res / f"{policy}_seed{seed}"
    niw = niw_table(run, trace)
    tag = f"{policy}_seed{seed}"
    log(f"\n===== {tag}")
    tt = niw[niw.tondong]
    log("NIW tồn (completion > 86.400 hoặc chưa xong) theo mô hình × vùng đến:")
    log(tt.groupby(["model_type", "region"]).size().unstack(fill_value=0).to_string())
    bins = (tt.arrival_timestamp // 600).astype(int)
    last = tt.assign(bin10=bins).groupby(["model_type", "bin10"]).size().unstack(fill_value=0)
    last.to_csv(out / f"niw_ton_theo_10phut_{tag}.csv")
    for m in C.MODELS:
        x = tt[tt.model_type == m]
        if len(x):
            log(f"  {m}: {len(x)} tồn; đến trong 10 phút cuối {int((x.arrival_timestamp >= END - 600).sum())}, "
                f"30 phút cuối {int((x.arrival_timestamp >= END - 1800).sum())}, "
                f"60 phút cuối {int((x.arrival_timestamp >= END - 3600).sum())}; đến sớm nhất {x.arrival_timestamp.min():.0f} s")
    if "tre_that" in niw and niw.completion.notna().any() and run_end(run) > END:
        late = niw[niw.tre_that]
        log(f"NIW trễ hạn thật (completion > arrival + 86.400): {len(late)} "
            f"({late.groupby('model_type').size().to_dict()}); chưa xong khi bài kết thúc: {int(niw.completion.isna().sum())}")
        done_after = niw[niw.tondong & niw.completion.notna()]
        if len(done_after):
            q = (done_after.completion - END).quantile([.5, .9, .99, 1.0]).round(0).to_dict()
            log(f"  NIW tồn nhưng xong sau END: {len(done_after)}; thời gian xong sau END (s) {q}")
    mem_all = memory_hour(run, 23)
    ev = classify(parse_scale(run), pd.concat(memory_hour(run, h) for h in (21, 22, 23)))
    ev.to_csv(out / f"doi_so_may_{tag}.csv", index=False)
    ev30 = ev[(ev.model == "llama2-70b") & (ev.t >= END - 3600)]
    log("Llama-2, đổi số máy trong 60 phút cuối:")
    log(ev30.round(3).to_string(index=False) if len(ev30) else "  (không có)")
    df = last_minutes(run, niw, ev, "llama2-70b")
    df.to_csv(out / f"llama2_30phut_cuoi_{tag}.csv", index=False)
    pick = df[df.t.isin([END - 1800, END - 900, END - 600, END - 300, END - 60, END])]
    log("Llama-2, 30 phút cuối (số máy, bộ nhớ, NIW chờ ở QM, request chờ trong instance, số vùng khác < 50%):")
    log(pick.round(3).to_string(index=False))
    return ev


def run_end(run):
    return C.run_end(run)


def main():
    res, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    jobs = [a.split(":") for a in sys.argv[3:]] or [(p, s) for s in (2, 3, 0, 1) for p in ("original", "paced")]
    trace = C.load_trace()
    f = open(out / "chan_doan_niw.log", "w", encoding="utf-8")

    def log(s):
        print(s, flush=True)
        f.write(s + "\n")
    for policy, seed in jobs:
        run_one(res, policy, int(seed), trace, out, log)
    f.close()


if __name__ == "__main__":
    main()
