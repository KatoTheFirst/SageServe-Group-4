"""Phân tích ILP 100 bài theo D43 (tiêu chí ghi trước). Đọc ket_qua.jsonl, ghi tong.json + bang_cham.csv + BAO_CAO_A.md.
Dùng: python phan_tich.py <thư mục ilp100>   (chạy qua experiments/chay_phan_tich.py)"""
import csv, json, statistics, sys

D = sys.argv[1]
r = [json.loads(l) for l in open(f"{D}/ket_qua.jsonl", encoding="utf-8")]
NGUONG, CU = 33.0, 117.9  # §5 trang 13; bài cũ seed 0 lượt 10 (D37)
lan0 = sorted((x for x in r if x["lan"] == 0 and x["seed"] >= 1), key=lambda x: x["seed"])
assert len(lan0) == 100 and len({x["seed"] for x in lan0}) == 100
assert all(x["status"] == "Optimal" for x in r), "có lần giải không ra nghiệm"
tg0 = [x["tg"] for x in lan0]


def p90(v):  # nội suy tuyến tính (numpy 'linear')
    s = sorted(v); k = 0.9 * (len(s) - 1); i = int(k)
    return s[i] + (s[min(i + 1, len(s) - 1)] - s[i]) * (k - i)


def gap(x):
    return abs(float(x["obj"]) - float(x["bound"])) / abs(float(x["obj"]))


tong = {"so_bai": 100, "so_bai_le_33": sum(t <= NGUONG for t in tg0), "trung_vi_s": statistics.median(tg0),
        "p90_s": p90(tg0), "max_s": max(tg0), "so_bai_het_timelimit_lan_dau": sum("time limit" in x["result"] for x in lan0)}
tong["pct_le_33"] = tong["so_bai_le_33"]
hang = []
cham = [(x["seed"], x["luot"], x["tg"]) for x in lan0 if x["tg"] > NGUONG] + [(0, 10, CU)]
for s, l, t_dau in cham:
    lai = sorted((x for x in r if x["seed"] == s and x["luot"] == l and x["lan"] >= 1), key=lambda x: x["lan"])
    assert [x["lan"] for x in lai] == [1, 2, 3, 4, 5], (s, l)
    t_lai = [x["tg"] for x in lai]
    tat_ca = [t_dau] + t_lai
    ty = max(tat_ca) / min(tat_ca)
    nhieu = ty > 2 or any(t <= NGUONG for t in tat_ca)
    kho = all(t > NGUONG for t in t_lai)
    nhan = "khó, dao động > 2×" if (nhieu and kho) else "bài khó" if kho else "nhiễu" if nhieu else "không xếp được"
    objs = {x["obj"] for x in lai}
    hang.append({"seed": s, "luot": l, "lan_dau_s": t_dau, **{f"lai{i+1}_s": t for i, t in enumerate(t_lai)},
                 "max_min": ty, "so_lan_het_timelimit_lai": sum("time limit" in x["result"] for x in lai),
                 "gap_max_lai": f"{max(gap(x) for x in lai):.2e}", "obj_giong_nhau_5_lan": len(objs) == 1, "nhan": nhan})
nhom = {}
for h in hang:
    nhom[h["nhan"]] = nhom.get(h["nhan"], 0) + 1
tong["phan_loai"] = nhom
json.dump(tong, open(f"{D}/tong.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
with open(f"{D}/bang_cham.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(hang[0])); w.writeheader(); w.writerows(hang)

v = lambda x: f"{x:.1f}".replace(".", ",")
L = ["# A – ILP 100 bài 20×20×5 (D43)", "",
     f"- Bài ≤ 33 s (lần đầu): {tong['so_bai_le_33']}/100 = {tong['pct_le_33']} %",
     f"- Trung vị {v(tong['trung_vi_s'])} s; P90 {v(tong['p90_s'])} s; max {v(tong['max_s'])} s",
     f"- Lần đầu hết timeLimit 300 s: {tong['so_bai_het_timelimit_lan_dau']} bài",
     "- Phân loại: " + "; ".join(f"{k}: {n}" for k, n in sorted(nhom.items())), "",
     "| seed | lượt | lần đầu (s) | 5 lần lại (s) | max/min | hết 300 s (lại) | gap max | obj giống | nhãn |",
     "|---|---|---|---|---|---|---|---|---|"]
for h in hang:
    lai = " / ".join(v(h[f"lai{i}_s"]) for i in range(1, 6))
    L.append(f"| {h['seed']} | {h['luot']} | {v(h['lan_dau_s'])} | {lai} | {h['max_min']:.2f}".replace(".", ",")
             + f" | {h['so_lan_het_timelimit_lai']}/5 | {h['gap_max_lai']} | {'có' if h['obj_giong_nhau_5_lan'] else 'không'} | {h['nhan']} |")
open(f"{D}/BAO_CAO_A.md", "w", encoding="utf-8").write("\n".join(L) + "\n")
print("\n".join(L))
