"""Kiểm SENSITIVITY.csv (analyze_sensitivity.py) khớp bảng chính của SENSITIVITY.md: mọi ô số làm tròn theo số chữ số thập phân hiển thị.
Dùng (cwd = repo): python experiments/t48b/kiem_sens_csv.py SENSITIVITY.csv SENSITIVITY.md"""
import csv, re, sys

C = {r["yếu tố"]: r for r in csv.DictReader(open(sys.argv[1], encoding="utf-8"))}
HANG = {("Gốc", ""): "base", ("d) θ", "−30%"): "thm30", ("d) θ", "+30%"): "thp30", ("a) Dao động phút", "phẳng"): "flat",
        ("a) Dao động phút", "gai 1,77×"): "spike", ("b) Khởi động", "300 s"): "su300", ("b) Khởi động", "1200 s"): "su1200",
        ("c) Cooldown Reactive", "chờ instance sẵn sàng"): "wait", ("d) ε", "0,63"): "eps70", ("d) ε", "1,0"): "eps100",
        ("d) β", "7% / 13%"): ("b7", "b13"), ("e) Mức tải", "×0,5"): "r50", ("e) Mức tải", "×1,5"): "r150"}
f = lambda s: float(s.replace("**", "").replace("%", "").replace("−", "-").replace("+", "").replace(",", "."))
dp = lambda s: len(s.split(",")[1].rstrip("%*")) if "," in s else 0
n, loi, thay = 0, [], set()
for l in open(sys.argv[2], encoding="utf-8"):
    o = [x.strip() for x in l.strip().strip("|").split("|")]
    if len(o) != 8 or (o[0], o[1]) not in HANG:
        continue
    thay.add((o[0], o[1]))
    for y in (HANG[(o[0], o[1])] if isinstance(HANG[(o[0], o[1])], tuple) else (HANG[(o[0], o[1])],)):
        r, b = C[y], C["base"]
        ua = r["LT-UA IH"] if r["LT-UA IH"] != "" else b["LT-UA IH"]           # wait: chỉ Reactive, LT-UA = gốc
        gap = 100 * (1 - float(ua) / float(r["Reactive IH"]))
        cot = [(o[2], float(r["Reactive IH"])), (o[3], float(ua)), (o[4], gap)]
        if o[5] != "–":
            cot += [(o[5], float(r["khoảng cách Llama-2 %"])), (o[6], float(r["khoảng cách Bloom %"]))]
        w = re.match(r"([\d,]+) → ([\d,]+)(?: \(([−+][\d,]+)%\))?", o[7])
        if w:
            lp_ua = float(r["LT-UA lãng phí"] or b["LT-UA lãng phí"])
            cot += [(w.group(1), float(r["Reactive lãng phí"])), (w.group(2), lp_ua)]
            if w.group(3):
                cot.append((w.group(3), -float(r["giảm lãng phí %"])))
        for s, v in cot:
            n += 1
            if abs(f(s) - v) > 0.5 * 10 ** -dp(s) + 1e-9:
                loi.append(f"{o[0]} {o[1]} ({y}): '{s}' nhưng CSV = {v:.4f}")
loi += [f"thiếu hàng {k}" for k in HANG if k not in thay]
print(f"{n} ô so, {len(loi)} sai" + "".join(f"\n  - {x}" for x in loi))
sys.exit(1 if loi else 0)
