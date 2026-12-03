"""Chỉ đọc: vì sao LT-UA và LT-U (bậc 2 = T48b lt) khác nhau ở Llama-2 khi luật tỉ lệ không kích hoạt ở Llama-2.
So chuỗi SCALE_EVENT (mọi mô hình và riêng Llama-2), dòng LTUA_RATIO up/down, và mục tiêu ILP theo giờ (global_ariber_logs.csv):
tìm điểm khác đầu tiên và nhánh gây ra. Dùng (cwd = repo): python experiments/t48b/lech_ltua_ltu.py <bài lt_u> <bài lt_ua> <json ra> [<nhãn>]"""
import json, sys
import pandas as pd

U, A, OUT = sys.argv[1:4]
NH = sys.argv[4] if len(sys.argv) > 4 else ""


def doc(run):
    ev, lt = [], []
    for line in open(f"{run}/run.log", encoding="utf-8", errors="ignore"):
        if "SCALE_EVENT," in line:
            f = line.strip().split("SCALE_EVENT,", 1)[1].split(",")
            ev.append((float(f[0]), f[1], f[2], f[3], f[4], tuple(f[5:9])))
        elif "LTUA_RATIO," in line:
            f = line.strip().split("LTUA_RATIO,", 1)[1].split(",")
            lt.append((float(f[0]), f[1], f[2], f[5]))
    return ev, lt


eu, _ = doc(U)
ea, la = doc(A)
khoa = {(t, v, m) for t, v, m, h in la if h in ("up", "down")}
kq = {"nhan": NH}


def dau_khac(x, y):
    for i, (p, q) in enumerate(zip(x, y)):
        if p != q:
            return i, p, q
    return (min(len(x), len(y)), x[len(y)] if len(x) > len(y) else None, y[len(x)] if len(y) > len(x) else None) if len(x) != len(y) else None


for ten, loc in (("moi_mo_hinh", lambda e: True), ("llama2", lambda e: e[2] == "llama2-70b")):
    x, y = [e for e in eu if loc(e)], [e for e in ea if loc(e)]
    d = dau_khac(x, y)
    if d is None:
        kq[ten] = {"giong_het": True, "so_su_kien": len(x)}
        continue
    i, p, q = d
    def mo_ta(e):
        if e is None:
            return None
        return {"t": e[0], "vung": e[1], "mh": e[2], "trigger": e[3], "huong": e[4], "truoc_sau": e[5], "do_luat_ti_le": (e[0], e[1], e[2]) in khoa}
    kq[ten] = {"giong_het": False, "chi_so": i, "lt_u": mo_ta(p), "lt_ua": mo_ta(q), "so_su_kien_lt_u": len(x), "so_su_kien_lt_ua": len(y),
               "giong_truoc_do": i}
# sự kiện do luật tỉ lệ (mọi mô hình), theo thời gian
kq["su_kien_luat_ti_le"] = [{"t": e[0], "vung": e[1], "mh": e[2], "huong": e[4]} for e in ea if (e[0], e[1], e[2]) in khoa]
# mục tiêu ILP theo giờ
gu, ga = pd.read_csv(f"{U}/global_ariber_logs.csv"), pd.read_csv(f"{A}/global_ariber_logs.csv")
kq["ilp_cot"] = list(gu.columns)
same = gu.shape == ga.shape and (gu.values == ga.values).all()
kq["ilp_giong_het"] = bool(same)
if not same and gu.shape == ga.shape:
    diff = (gu.values != ga.values).any(axis=1)
    j = int(diff.argmax())
    kq["ilp_dong_khac_dau"] = {"dong": j, "lt_u": gu.iloc[j].to_dict(), "lt_ua": ga.iloc[j].to_dict()}
json.dump(kq, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
print(json.dumps({k: v for k, v in kq.items() if k != "ilp_cot"}, ensure_ascii=False, indent=1, default=str)[:4000])
