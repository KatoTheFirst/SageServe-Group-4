"""Đối chiếu số mới trong RESULTS (phụ lục "góp ý của thầy") và DECISIONS (D37, D37b, D41–D43) với nguồn:
ilp100/ket_qua.jsonl, bang_B.csv, theta_d42/day_du/{theta_d42.json, curve.csv}, data/theta_tps_v2.csv (θ repo).
Mỗi claim = (file, đoạn chữ nguyên văn chứa đúng 1 số cần kiểm, giá trị tính lại). Dung sai như doi_chieu.py: nửa đơn vị chữ số cuối.
Mã thoát 1 nếu đoạn không có trong file hoặc số sai. Dùng (cwd = repo): python kiem_phu_luc.py <repo> <gốc thay_gop_y>"""
import json, re, sys
import pandas as pd

REPO, R = sys.argv[1:3]
txt = {f: open(f"{REPO}/{f}", encoding="utf-8").read() for f in ("RESULTS.md", "DECISIONS.md")}
pl = txt["RESULTS.md"].split("## Phụ lục: góp ý của thầy")[1].split("\n## ")[0]
dec = txt["DECISIONS.md"]

# ---- A
j = pd.read_json(f"{R}/ilp100/ket_qua.jsonl", lines=True)
l0 = j[(j.lan == 0) & (j.seed >= 1)]
cham = {(r.seed, r.luot) for r in l0.itertuples() if r.tg > 33} | {(0, 10)}
jc = j[[(s, l) in cham for s, l in zip(j.seed, j.luot)]]
lai = jc[jc.lan >= 1]
tl = j.result.str.contains("time limit")
gap = (j.obj.astype(float) - j.bound.astype(float)).abs() / j.obj.astype(float).abs()
mm = [max(g.tg.tolist() + ([117.9] if k == (0, 10) else [])) / min(g.tg.tolist() + ([117.9] if k == (0, 10) else []))
      for k, g in jc.groupby(["seed", "luot"])]
het = {k for k, g in jc.groupby(["seed", "luot"]) if g.result.str.contains("time limit").all() and (k != (0, 10))}
con = jc[[(s, l) not in het for s, l in zip(jc.seed, jc.luot)]].tg.tolist() + [117.9]
cu = lai[(lai.seed == 0) & (lai.luot == 10)].tg
A = {"le33": (l0.tg <= 33).sum(), "pct": 100 * (l0.tg <= 33).mean(), "tv": l0.tg.median(), "p90": l0.tg.quantile(.9), "max": l0.tg.max(),
     "het0": tl[l0.index].sum(), "n_cham": len(cham), "n_moi_cham": len(cham) - 1, "mm_min": min(mm), "mm_max": max(mm),
     "gap_max": gap[tl].max(), "gap_min_het": gap[tl & j.index.isin(jc.index)].min(), "n_het": len(het), "n_con": len(cham) - len(het),
     "con_min": min(con), "con_max": max(con), "cu_min": cu.min(), "cu_max": cu.max(), "n_lan": len(j), "n_lai": len(lai)}
assert all(lai.lan.between(1, 5)) and len(lai) == 5 * len(cham)
assert all(lai.groupby(["seed", "luot"]).tg.min() > 33) and max(mm) <= 2   # điều kiện nhãn "bài khó" và không "nhiễu"

# ---- B
b = pd.read_csv(f"{R}/bang_B.csv")
L2, BL = "llama2-70b", "bloom-176b"
def bv(c, bai, m, col):
    return b[(b.dem == c) & (b.bai == bai) & (b.mo_hinh == m)][col].iloc[0]
def bloom(c, f):
    return f(b[(b.dem == c) & (b.mo_hinh == BL)].iw_miss)

# ---- C
th = json.load(open(f"{R}/theta_d42/day_du/theta_d42.json"))
cv = pd.read_csv(f"{R}/theta_d42/day_du/curve.csv").sort_values(["model", "level_tps"])
repo = pd.read_csv(f"{REPO}/data/theta_tps_v2.csv").set_index("model").theta_tps
top = cv.groupby("model").last()
tl_bloom = 100 * (th[BL]["theta_a"] / repo[BL] - 1)
tl_l2 = 100 * (th[L2]["theta_a"] / repo[L2] - 1)

C = []
for f, t in (("RESULTS.md", pl), ("DECISIONS.md", dec)):
    C += [(f, t, "80/100", A["le33"]), (f, t, "≤ 1,55e-4", A["gap_max"])]
for t, f in ((pl, "RESULTS.md"),):
    C += [(f, t, "trung vị 0,9 s", A["tv"]), (f, t, "P90 300,5 s", A["p90"]), (f, t, "max 301,3 s", A["max"]),
          (f, t, "13 bài hết 300 s", A["het0"]), (f, t, "21 bài chậm", A["n_cham"]), (f, t, "(20 bài mới", A["n_moi_cham"]),
          (f, t, "cả 21 là", A["n_cham"]), (f, t, "max/min 1,00", A["mm_min"]), (f, t, "–1,24,", A["mm_max"]), (f, t, "đạt ở 80%", A["pct"])]
D = "DECISIONS.md"
C += [(D, dec, "205 lần giải", A["n_lan"]), (D, dec, "105 lần lại", A["n_lai"]), (D, dec, "trung vị 0,9 s", A["tv"]),
      (D, dec, "P90 300,5 s", A["p90"]), (D, dec, "max 301,3 s; 13 bài", A["max"]), (D, dec, "13 bài hết timeLimit", A["het0"]),
      (D, dec, "21 bài chạy lại", A["n_cham"]), (D, dec, "(20 bài mới > 33 s và seed 0", A["n_moi_cham"]),
      (D, dec, "max/min 1,00", A["mm_min"]), (D, dec, "–1,24 (bài cũ", A["mm_max"]), (D, dec, "rồi 145,6", A["cu_min"]),
      (D, dec, "–146,5 s, 1,24)", A["cu_max"]), (D, dec, "13 bài hết 300 s cả 6", A["n_het"]), (D, dec, "gap lúc dừng 1,01e-4", A["gap_min_het"]),
      (D, dec, "8 bài còn lại", A["n_con"]), (D, dec, "trong 35,8", A["con_min"]), (D, dec, "–191,5 s", A["con_max"]),
      (D, dec, "21 bài chậm là \"bài khó\", không nhiễu, 13 bài", A["n_cham"])]
for f, t in (("RESULTS.md", pl), (D, dec)):
    for c in ("oracle", "prompt1", "pool"):
        k = f"`{c}` (mặc định, T48) | " if (f == "RESULTS.md" and c == "oracle") else f"`{c}` (prompt + 1, như v2.1) | " if f == "RESULTS.md" and c == "prompt1" else \
            f"`{c}` (sức chứa KV − đang chiếm) | " if f == "RESULTS.md" else f"`{c}` "
        sep = " | " if f == "RESULTS.md" else ", "
        start = t.index(k + ("" if f == "RESULTS.md" else "")) if f == "RESULTS.md" else t.index(k + f"{bv(c, 'lt_i', L2, 'tk_tong'):.2f}".replace(".", ","))
        seg = t[start:start + 160]
        vals = [bv(c, "lt_i", L2, "tk_tong"), bv(c, "lt_u", L2, "tk_tong"), bv(c, "lt_ua", L2, "tk_tong"), bv(c, "lt_i", L2, "tk_mo_hinh"),
                bv(c, "lt_i", L2, "ttft_p95"), bv(c, "lt_i", L2, "iw_miss")]
        so = re.findall(r"\d+,\d+", seg)[:6]
        for i, (s_, v) in enumerate(zip(so, vals)):
            C.append((f, seg, s_, v))
    C += [(f, t, "109,81 → 73,95" if f == "RESULTS.md" else "109,81 s", bv("oracle", "lt_i", L2, "ttft_p95"))]
C += [("RESULTS.md", pl, "→ 73,95", bv("prompt1", "lt_i", L2, "ttft_p95")), ("RESULTS.md", pl, "–74,68 s khi", bv("pool", "lt_i", L2, "ttft_p95")),
      (D, dec, "`oracle` 18,94", bloom("oracle", min)), (D, dec, "–20,15%", bloom("oracle", max)), (D, dec, "`prompt1` 16,85", bloom("prompt1", min)),
      (D, dec, "–18,02%", bloom("prompt1", max)), (D, dec, "`pool` 24,43", bloom("pool", min)), (D, dec, "–25,99%", bloom("pool", max)),
      (D, dec, "300 số, 0 sai", 300)]
assert (b[b.mo_hinh.str.startswith("llama3")].iw_miss == 0).all() and (b.niw_miss == 0).all()   # "Llama-3.x và NIW 0%"
assert (b.groupby(["bai", "mo_hinh"]).tk_tong.agg(lambda s: s.max() - s.min()) <= 1.5).all()   # "cách nhau ≤ 1,5 điểm"
assert bv("prompt1", "lt_i", L2, "ttft_p95") > 60 and bv("pool", "lt_i", L2, "ttft_p95") > 60                # "vẫn > 60 s"
for f, t in (("RESULTS.md", pl), (D, dec)):
    C += [(f, t, "Bloom 448,9", th[BL]["theta_a"]), (f, t, "Llama-2 981,1", th[L2]["theta_a"]), (f, t, "≥ 2273,7", th["llama3.1-8b"]["muc_cao_nhat"]),
          (f, t, "≥ 100", th["llama3.2-3b"]["muc_cao_nhat"]), (f, t, "+16,2%", tl_bloom), (f, t, "+0,5%", tl_l2)]
C += [("RESULTS.md", pl, "386,42, +16", repo[BL]), ("RESULTS.md", pl, "976,26, +0", repo[L2]),
      (D, dec, "0,30 s và", top.loc["llama3.1-8b"].ttft_p95_iwn), (D, dec, "và 0,11 s", top.loc["llama3.2-3b"].ttft_p95_iwn),
      (D, dec, "Llama-2 125,", th[L2]["theta_b"]), (D, dec, "Llama-3.2-3B 100;", th["llama3.2-3b"]["theta_b"])]
assert th[BL]["theta_b"] is None and th["llama3.1-8b"]["theta_b"] is None
assert all(top.loc[m].ttft_p95_iwn <= 60 for m in ("llama3.1-8b", "llama3.2-3b"))     # θ(a) 2 mô hình nhỏ không xác định
x = cv[cv.model == L2].set_index("level_tps").sat_ok
assert x[125.0] and not x[156.25] and x[244.140625]                                     # "đạt ở 125, trượt ở 156, đạt lại ở 244"

sai = 0
for f, t, frag, v in C:
    if frag not in t:
        print(f"KHÔNG THẤY [{f}] {frag!r}"); sai += 1; continue
    fr = re.sub(r"Llama-[\d.]+(?:-\d+B)?|P90|prompt1", "", frag)  # bỏ chữ số trong nhãn
    s_ = re.search(r"\d+(?:,\d+)?(?:e-\d+)?", fr.replace("≥ ", "").replace("–", " ").split("→")[-1] if "→" in fr else fr).group()
    if frag.startswith("109,81 →"):
        s_ = "109,81"
    if "e-" in s_:
        m, e = s_.split("e-"); dp = len(m.split(",")[1]) if "," in m else 0; tol = 0.5 * 10 ** -dp * 10 ** -int(e)
        val = float(m.replace(",", ".")) * 10 ** -int(e)
    else:
        dp = len(s_.split(",")[1]) if "," in s_ else 0; tol = 0.5 * 10 ** -dp; val = float(s_.replace(",", "."))
    ok = abs(val - v) <= tol + 1e-12
    sai += not ok
    print(f"{'ĐÚNG' if ok else 'SAI '} [{f}] {frag[:50]!r}: chữ {s_}, tính lại {v:.6g}")
print(f"{len(C)} số, {sai} sai/thiếu")
sys.exit(1 if sai else 0)
