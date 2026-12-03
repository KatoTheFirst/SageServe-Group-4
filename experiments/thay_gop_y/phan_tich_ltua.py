"""Nhóm A mục 2: LT-UA oracle T48 tốn hơn Reactive – có phải bật tắt liên tục? Phương pháp ghi trước ở NHOM_A.md mục 2.
Dùng (cwd = repo, qua chay_phan_tich.py): python phan_tich_ltua.py <repo> <bài LT-UA> <bài Reactive> <run.log v2.1> <file json ra>"""
import glob, json, sys
from collections import Counter, defaultdict
import numpy as np
import pandas as pd

REPO, UA, RE, V21, OUT = sys.argv[1:6]
sys.path.insert(0, REPO)
from analyze_s4 import analyze  # noqa: E402

SKIP = 3600
kq = {}

# 1. IH theo mô hình (định nghĩa v2.1, bỏ giờ 0)
ih_ua, ih_re = analyze(UA, skip_hours=1)[0].instance_hours, analyze(RE, skip_hours=1)[0].instance_hours
kq["ih"] = {m: {"lt_ua": float(ih_ua[m]), "reactive": float(ih_re[m]), "chenh": float(ih_ua[m] - ih_re[m])} for m in ih_ua.index}
kq["ih"]["tong"] = {"lt_ua": float(ih_ua.sum()), "reactive": float(ih_re.sum()), "chenh": float(ih_ua.sum() - ih_re.sum()),
                    "chenh_pct": float(100 * (ih_ua.sum() / ih_re.sum() - 1))}


# 2. Log
def doc_log(path):
    ev, lt, ws = [], [], []
    for line in open(path, encoding="utf-8", errors="ignore"):
        if "SCALE_EVENT," in line:
            f = line.strip().split("SCALE_EVENT,", 1)[1].split(",")
            ev.append({"t_s": f[0], "t": float(f[0]), "vung": f[1], "mh": f[2], "trigger": f[3], "huong": f[4],
                       "doi": int(f[7]) + int(f[8]) - int(f[5]) - int(f[6])})
        elif "LTUA_RATIO," in line:
            f = line.strip().split("LTUA_RATIO,", 1)[1].split(",")
            lt.append({"t_s": f[0], "t": float(f[0]), "vung": f[1], "mh": f[2], "ratio": float(f[4]), "hd": f[5]})
        elif "SCALEUP_WASTE," in line:
            f = line.strip().split("SCALEUP_WASTE,", 1)[1].split(",")
            ws.append({"t": float(f[0]), "kind": f[2]})
    return pd.DataFrame(ev), pd.DataFrame(lt), pd.DataFrame(ws)


ev, lt, ws = doc_log(f"{UA}/run.log")
assert ((ev.huong == "up") == (ev.doi > 0)).all() and (ev.doi != 0).all()
_ud = lt[lt.hd.isin(["up", "down"])]
khoa_ltua = set(zip(_ud.t_s, _ud.vung, _ud.mh))   # sửa 01/12: trước đây ghép t đã lọc với vùng/mô hình chưa lọc (lệch hàng)
ev["ltua"] = [(a, b, c) in khoa_ltua for a, b, c in zip(ev.t_s, ev.vung, ev.mh)]
ev = ev[ev.t >= SKIP].sort_values("t", kind="stable").reset_index(drop=True)
ev["nguon"] = np.where(ev.ltua, "ltua", ev.trigger)
kq["su_kien"] = {f"{n}_{h}": {"so_lan": int(len(g)), "instance": int(g.doi.abs().sum())} for (n, h), g in ev.groupby(["nguon", "huong"])}
kq["su_kien_theo_mh"] = {f"{m}|{n}_{h}": int(len(g)) for (m, n, h), g in ev.groupby(["mh", "nguon", "huong"])}
lt_hd = lt[lt.t >= SKIP].hd.value_counts()
kq["ltua_dong"] = {k: int(v) for k, v in lt_hd.items()}
kq["ltua_dong_khong_doi_may"] = {h: int((lt[(lt.t >= SKIP) & (lt.hd == h)].shape[0]) - kq["su_kien"].get(f"ltua_{h}", {"so_lan": 0})["so_lan"]) for h in ("up", "down")}

# 3. Theo giờ
g = ev[ev.ltua].assign(gio=lambda d: (d.t // 3600).astype(int)).groupby(["gio", "huong"]).doi.agg(["size", lambda s: int(s.abs().sum())])
g.columns = ["so_lan", "instance"]
kq["ltua_theo_gio"] = {f"{int(h)}_{d}": {"so_lan": int(r.so_lan), "instance": int(r.instance)} for (h, d), r in g.iterrows()}


# 4. Cặp đảo chiều, ghép 1–1 với sự kiện ngược chiều gần nhất trước đó chưa ghép
def cap(df, nguong_s):
    out = []
    for _, d in df.groupby(["vung", "mh"]):
        d = d.sort_values("t", kind="stable").to_dict("records")
        con = []                                                   # sự kiện chưa ghép, theo thứ tự thời gian
        for e in d:
            j = next((k for k in range(len(con) - 1, -1, -1) if con[k]["huong"] != e["huong"]), None)
            if j is not None and e["t"] - con[j]["t"] <= nguong_s:
                a = con.pop(j)
                out.append({"loai": f"{a['huong']}->{e['huong']}", "gap": e["t"] - a["t"], "mh": e["mh"],
                            "n": min(abs(a["doi"]), abs(e["doi"])), "co_ltua": bool(a["ltua"] or e["ltua"]),
                            "nguon": f"{a['nguon']}->{e['nguon']}"})
            else:
                con.append(e)
    return pd.DataFrame(out, columns=["loai", "gap", "mh", "n", "co_ltua", "nguon"])


kq["cap"] = {}
for p in (5, 10, 20):
    c = cap(ev, 60 * p)
    kq["cap"][f"{p}ph"] = {"up->down": int((c.loai == "up->down").sum()), "down->up": int((c.loai == "down->up").sum()),
                          "co_ltua": int(c.co_ltua.sum()), "instance_up_down": int(c[c.loai == "up->down"].n.sum())}
    kq["cap"][f"{p}ph"]["theo_mh"] = {m: int(len(x)) for m, x in c.groupby("mh")}
    kq["cap"][f"{p}ph"]["theo_nguon"] = {k: int(v) for k, v in c.nguon.value_counts().items()}
    if p == 20:
        c20 = c
# 6a. IH thời gian thực của máy thêm-rồi-bớt (cặp tăng→giảm ≤ 20 phút)
ud = c20[c20.loai == "up->down"]
kq["ih_6a"] = {"tong": float((ud.n * ud.gap).sum() / 3600), **{m: float((x.n * x.gap).sum() / 3600) for m, x in ud.groupby("mh")}}

# 5. Tỉ lệ thực/dự báo
r = lt[lt.t >= SKIP]
fin = r.ratio[np.isfinite(r.ratio)]
kq["ratio"] = {"so_dong": int(len(r)), "inf": int((~np.isfinite(r.ratio)).sum()), "q": {str(q): float(fin.quantile(q)) for q in (0.05, 0.25, 0.5, 0.75, 0.95)},
               "gt5": int((r.ratio >= 5).sum()), "lt05": int((r.ratio <= 0.5).sum())}
kq["ratio_theo_mh"] = {m: {"so_dong": int(len(x)), "inf": int((~np.isfinite(x.ratio)).sum()), "gt5": int((x.ratio >= 5).sum()),
                          "lt05": int((x.ratio <= 0.5).sum()), "up": int((x.hd == "up").sum()), "trung_vi": float(x.ratio[np.isfinite(x.ratio)].median())}
                      for m, x in r.groupby("mh")}
kq["ltua_up_inf"] = int(((r.hd == "up") & ~np.isfinite(r.ratio)).sum())
nhay = Counter()
for (v, m), d in r.assign(ph=(r.t // 60).astype(int)).groupby(["vung", "mh"]):
    s = d.groupby("ph").ratio.last()
    for ph, x in s.items():
        if ph - 1 in s.index and ph + 1 in s.index and 0.5 <= s[ph - 1] <= 5 and 0.5 <= s[ph + 1] <= 5:
            if x > 5:
                nhay["tren5_1phut"] += 1
            elif x < 0.5:
                nhay["duoi05_1phut"] += 1
    nhay["phut_tren5"] += int((s > 5).sum()); nhay["phut_duoi05"] += int((s < 0.5).sum()); nhay["phut"] += len(s)
kq["ratio"]["chuoi_phut"] = dict(nhay)


# 6b. IH khối-max − IH trung bình theo thời gian (cùng memory/, chỉ instance ready)
def ih_hai_cach(run):
    mem = pd.concat(pd.read_csv(f, usecols=["time", "instance"]) for f in glob.glob(f"{run}/memory/*.csv"))
    mem["mh"] = mem.instance.str.split("_").str[1].str.replace(r"-[pd]$", "", regex=True)
    n = mem[mem.time >= SKIP].groupby(["mh", "time"]).instance.nunique().reset_index()
    out = {}
    for m, d in n.groupby("mh"):
        d = d.sort_values("time")
        bmax = d.assign(b=d.time // 900).groupby("b").instance.max().sum() / 4
        t = d.time.to_numpy()
        tb = float((d.instance.to_numpy()[:-1] * np.diff(t)).sum() / 3600)
        out[m] = {"khoi_max": float(bmax), "tb_thoi_gian": tb, "chenh": float(bmax - tb)}
    out["tong"] = {k: sum(v[k] for v in out.values()) for k in ("khoi_max", "tb_thoi_gian", "chenh")}
    return out


h_ua, h_re = ih_hai_cach(UA), ih_hai_cach(RE)
kq["ih_6b"] = {m: {"lt_ua": h_ua[m], "reactive": h_re[m], "phan_dao_dong": h_ua[m]["chenh"] - h_re[m]["chenh"],
                   "tb_chenh": h_ua[m]["tb_thoi_gian"] - h_re[m]["tb_thoi_gian"]} for m in h_ua}
for m in h_ua:
    assert abs(h_ua[m]["khoi_max"] - (kq["ih"][m]["lt_ua"] if m != "tong" else kq["ih"]["tong"]["lt_ua"])) < 1e-6, m
d6 = kq["ih_6b"]["tong"]["phan_dao_dong"]
kq["ty_le_giai_thich_6b_pct"] = float(100 * d6 / kq["ih"]["tong"]["chenh"])
kq["ty_le_giai_thich_6a_pct"] = float(100 * kq["ih_6a"]["tong"] / kq["ih"]["tong"]["chenh"])
kq["ket_luan_tieu_chi_7"] = "đúng, giải thích phần lớn" if kq["ty_le_giai_thich_6b_pct"] >= 50 else \
    "một phần" if kq["ty_le_giai_thich_6b_pct"] >= 20 else "không phải nguyên nhân chính"

# SCALEUP_WASTE và v2.1
kq["scaleup_waste"] = {k: int(v) for k, v in ws[ws.t >= SKIP].kind.value_counts().items()}
kq["scaleup_waste_ca_ngay"] = int(len(ws))
ev2, lt2, ws2 = doc_log(V21)
kq["v21"] = {"scale_event": int(len(ev2)), "ltua_ratio": int(len(lt2)), "scaleup_waste_ca_ngay": int(len(ws2)),
             "scaleup_waste": {k: int(v) for k, v in ws2[ws2.t >= SKIP].kind.value_counts().items()} if len(ws2) else {}}
# Đối chứng: LT-U oracle (cùng đường co giãn cơ sở, không có luật tỉ lệ của LT-UA), cùng họ thư mục
LTU = UA.replace("/lt_ua/", "/lt_u/")
ih_u = analyze(LTU, skip_hours=1)[0].instance_hours
ev_u = doc_log(f"{LTU}/run.log")[0]
ev_u = ev_u[ev_u.t >= SKIP]
h_u = ih_hai_cach(LTU)
kq["doi_chung_lt_u"] = {"thu_muc": LTU, "ih": {m: float(v) for m, v in ih_u.items()}, "ih_tong": float(ih_u.sum()),
                        "scale_event_theo_mh": {m: int(len(x)) for m, x in ev_u.groupby("mh")},
                        "khoi_max_tru_tb": {m: v["chenh"] for m, v in h_u.items()},
                        "cap_20ph_theo_mh": {m: int(len(x)) for m, x in cap(ev_u.assign(ltua=False, nguon=ev_u.trigger), 1200).groupby("mh")}}
json.dump(kq, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(kq, ensure_ascii=False, indent=1))
