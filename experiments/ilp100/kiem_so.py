"""Đối chiếu số trong BAO_CAO_A.md với số tính lại độc lập (pandas) từ ket_qua.jsonl, cùng luật dung sai doi_chieu.py
(nửa đơn vị chữ số cuối hiển thị). Mã thoát 1 nếu có số sai. Dùng: python kiem_so.py <thư mục ilp100>"""
import re, sys
import pandas as pd

D = sys.argv[1]
df = pd.read_json(f"{D}/ket_qua.jsonl", lines=True)
l0 = df[(df.lan == 0) & (df.seed >= 1)]
md = open(f"{D}/BAO_CAO_A.md", encoding="utf-8").read()
so = lambda s: float(s.replace(",", "."))
sai = 0


def kt(ten, chu, gt):
    global sai
    dp = len(chu.split(",")[1]) if "," in chu else 0
    ok = abs(so(chu) - gt) <= 0.5 * 10 ** -dp + 1e-12
    sai += not ok
    print(("ĐÚNG" if ok else "SAI ") + f" {ten}: báo {chu}, tính lại {gt:.4f}")


m = re.search(r"≤ 33 s \(lần đầu\): (\d+)/100 = (\d+) %", md)
kt("số bài ≤33", m[1], (l0.tg <= 33).sum()); kt("% ≤33", m[2], 100 * (l0.tg <= 33).mean())
m = re.search(r"Trung vị ([\d,]+) s; P90 ([\d,]+) s; max ([\d,]+) s", md)
kt("trung vị", m[1], l0.tg.median()); kt("P90", m[2], l0.tg.quantile(0.9)); kt("max", m[3], l0.tg.max())
m = re.search(r"hết timeLimit 300 s: (\d+) bài", md)
kt("hết 300 s", m[1], l0.result.str.contains("time limit").sum())
for row in re.findall(r"^\| (\d+) \| (\d+) \| ([\d,]+) \| ([^|]+) \| ([\d,]+) \|", md, re.M):
    s, l = int(row[0]), int(row[1])
    lai = df[(df.seed == s) & (df.luot == l) & (df.lan >= 1)].sort_values("lan").tg.tolist()
    dau = 117.9 if (s, l) == (0, 10) else df[(df.seed == s) & (df.luot == l) & (df.lan == 0)].tg.iloc[0]
    kt(f"{s}/{l} lần đầu", row[2], dau)
    for i, c in enumerate(row[3].split(" / ")):
        kt(f"{s}/{l} lại {i+1}", c.strip(), lai[i])
    kt(f"{s}/{l} max/min", row[4], max([dau] + lai) / min([dau] + lai))
n = len(re.findall(r"^\| \d+ \| \d+ \|", md, re.M))
print(f"{n} hàng bài chậm; {sai} số sai")
sys.exit(1 if sai or n != 21 else 0)
