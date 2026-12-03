"""Phạm vi lỗi phép so LT-UA (D44) trên mọi bài LT-UA của T48: Llama-3.2-3B, Llama-3.1-8B (và tổng) so LT-U cùng họ
(không có LT-U thì so Reactive cùng họ). Chỉ đọc. Bỏ giờ 0. IH = max số instance ready mỗi khối 15 phút (như analyze_s4.py:43-46).
Dùng (cwd = repo, qua chay_phan_tich.py): python pham_vi_ltua.py <gốc view T48> <file json ra>"""
import glob, json, os, sys
import numpy as np
import pandas as pd

V, OUT = sys.argv[1:3]
NHO = ["llama3.2-3b", "llama3.1-8b"]
SKIP = 3600


def ih(run):
    """IH khối-max và IH trung bình thời gian theo mô hình; đọc từng file memory để tiết kiệm RAM."""
    parts = []
    for f in sorted(glob.glob(f"{run}/memory/*.csv")):
        m = pd.read_csv(f, usecols=["time", "instance"])
        m = m[m.time >= SKIP]
        m["mh"] = m.instance.str.split("_").str[1].str.replace(r"-[pd]$", "", regex=True)
        parts.append(m.groupby(["mh", "time"]).instance.nunique().reset_index())
    n = pd.concat(parts).groupby(["mh", "time"]).instance.sum().reset_index()      # một thời điểm có thể nằm ở 2 file
    out = {}
    for mh, d in n.groupby("mh"):
        d = d.sort_values("time")
        bmax = float(d.assign(b=d.time // 900).groupby("b").instance.max().sum() / 4)
        tb = float((d.instance.to_numpy()[:-1] * np.diff(d.time.to_numpy())).sum() / 3600)
        out[mh] = {"ih": bmax, "ih_tb": tb}
    out["tong"] = {k: sum(v[k] for v in out.values()) for k in ("ih", "ih_tb")}
    return out


def log(run):
    ev, lt = [], []
    for line in open(f"{run}/run.log", encoding="utf-8", errors="ignore"):
        if "SCALE_EVENT," in line:
            f = line.strip().split("SCALE_EVENT,", 1)[1].split(",")
            if float(f[0]) >= SKIP:
                ev.append((f[0], f[1], f[2], f[3], f[4]))
        elif "LTUA_RATIO," in line:
            f = line.strip().split("LTUA_RATIO,", 1)[1].split(",")
            if float(f[0]) >= SKIP:
                lt.append((f[0], f[1], f[2], float(f[4]), f[5]))
    ev = pd.DataFrame(ev, columns=["t", "vung", "mh", "trigger", "huong"])
    lt = pd.DataFrame(lt, columns=["t", "vung", "mh", "ratio", "hd"])
    _ud = lt[lt.hd.isin(["up", "down"])] if len(lt) else lt
    khoa = set(zip(_ud.t, _ud.vung, _ud.mh)) if len(lt) else set()   # sửa 01/12: trước đây lệch hàng
    ev["ltua"] = [(a, b, c) in khoa for a, b, c in zip(ev.t, ev.vung, ev.mh)] if len(ev) else []
    out = {}
    for mh in NHO:
        e, l = ev[ev.mh == mh], lt[lt.mh == mh] if len(lt) else lt
        out[mh] = {"su_kien": int(len(e)), "su_kien_ltua": int(e.ltua.sum()) if len(e) else 0,
                   "dong_ltua": int(len(l)), "inf": int(np.isinf(l.ratio).sum()) if len(l) else 0,
                   "trung_vi_ratio": float(l.ratio[np.isfinite(l.ratio)].median()) if len(l) else None}
    out["tong_su_kien"] = int(len(ev))
    return out


bai = sorted(os.path.relpath(os.path.dirname(p), V).replace("\\", "/") for p in glob.glob(f"{V}/**/lt_ua*/run.log", recursive=True))
kq = {}
for b in bai:
    ua = f"{V}/{b}"
    nhom = os.path.dirname(ua)
    ref = "lt_u" if os.path.exists(f"{nhom}/lt_u/run.log") else "reactive" if os.path.exists(f"{nhom}/reactive/run.log") else None
    r = {"doi_chung": ref, "lt_ua": {"log": log(ua), "ih": ih(ua)}}
    if ref:
        r["ref"] = {"log": log(f"{nhom}/{ref}"), "ih": ih(f"{nhom}/{ref}")}
    kq[b] = r
    print(b, ref, {m: (r["lt_ua"]["log"][m]["su_kien"], r["lt_ua"]["log"][m]["inf"], round(r["lt_ua"]["ih"].get(m, {}).get("ih", 0), 2),
                       round(r["ref"]["ih"].get(m, {}).get("ih", 0), 2) if ref else None) for m in NHO}, flush=True)
json.dump(kq, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
