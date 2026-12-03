"""Chấm lại ✔/½/✘ theo luật cũ (Pha 1: BẮT BUỘC hướng/thứ tự; MONG MUỐN biên độ 0,5x–2x) cho từng dòng bảng RESULTS.
Mỗi dòng: hàm trên danh sách số của ô "Kết quả nhóm" (đúng thứ tự xuất hiện; nháp T48b giữ cấu trúc ô T48 nên cùng chỉ số).
Bước 1: chạy trên RESULTS.md (T48) – phải tái tạo đúng chấm đã ghi; bước 2: chạy trên nháp T48b.
Dùng: python cham_lai.py <RESULTS.md T48> <RESULTS nháp T48b>"""
import re, sys

SO = r"[−+-]?\d{1,3}(?:\.\d{3})+(?:,\d+)?|[−+-]?\d+(?:,\d+)?"


def so(cell):
    return [float(x.replace("−", "-").replace(".", "").replace(",", ".")) for x in re.findall(SO, cell)]


def bd(x, paper):            # biên độ 0,5x–2x
    return 0.5 <= abs(x) / abs(paper) <= 2


def g(huong, bien=True):
    return "✔" if huong and bien else "½" if huong else "✘"


def r22(n):                  # dòng chính: chấm giữ theo D23 (½); kiểm lại các số đếm đạt/18
    lt10 = lambda v, ref: v <= 1.10 * ref
    arima = sum(n[15 + i] < 0 and lt10(n[19 + i], n[22]) for i in range(3))
    orc = sum(n[k] < 0 and lt10(n[36 + i], n[22]) for i, k in enumerate((25, 28, 29)))
    smo = sum(n[42 + i] < 0 and n[52 + i] <= 10 and n[56 + i] <= 10 for i in range(3))
    narima = sum(n[68 + i] < 0 and lt10(n[72 + i], n[65]) for i in range(3))
    norc = sum(n[77 + i] < 0 and n[87 + i] <= 10 and n[91] <= 10 for i in range(3))
    nsmo = sum(n[96 + i] < 0 and n[100 + i] <= 10 for i in range(3))
    dem = [arima, orc, smo, narima, norc, nsmo]
    hien = [n[12], n[23], n[39], n[66], n[75], n[94]]
    assert dem == hien and sum(dem) == n[2], (dem, hien, n[2])
    return "½", f"{sum(dem)}/18 đạt theo Llama-2 (đếm lại khớp số in)"


def r24(n):
    cau_hinh = {"ARIMA chính": n[1] >= n[3] >= n[2], "oracle_smooth chính": n[9] >= n[10] >= n[11],
                "oracle chính": n[14] >= n[12] >= n[13], "Nov ARIMA": n[17] >= n[18] >= n[19],
                "Nov oracle_smooth": n[20] >= n[21] >= n[22], "Nov oracle": n[23] >= n[24] >= n[25]}
    k = sum(cau_hinh.values())
    return ("✔" if k == 6 else "✘" if k == 0 else "½"), f"{k}/6 cấu hình đúng thứ tự; trượt: {[c for c, v in cau_hinh.items() if not v]}"


def r31(n):
    huong = n[2] < n[0] and n[5] < n[0] and n[8] < n[0]
    dat = {"LT-U": bd(n[3], 70), "LT-UA": bd(n[6], 70), "LT-I": bd(n[9], 70)}
    return g(huong, all(dat.values())), f"đạt biên độ: {[k for k, v in dat.items() if v]}"


def r35_36(n35, n33, n34, n36):
    iwf = {"FCFS": n33[0], "EDF": n34[1], "PF": n35[0], "DPA": n36[0]}
    iwn = {"FCFS": n33[1], "EDF": n34[3], "PF": n35[1], "DPA": n36[1]}
    pf_a, pf_b = iwf["PF"] < min(v for k, v in iwf.items() if k != "PF"), iwn["PF"] > max(v for k, v in iwn.items() if k != "PF")
    giua = lambda d: sorted(d.values()).index(d["DPA"]) in (1, 2)
    return (g(pf_a or pf_b, pf_a and pf_b and bd(iwn["PF"], 60)), f"PF IW-F thấp nhất {pf_a}, IW-N cao nhất {pf_b}"), \
           (("✔" if giua(iwf) and giua(iwn) else "½" if giua(iwf) or giua(iwn) else "✘"), f"DPA ở giữa: IW-F {giua(iwf)}, IW-N {giua(iwn)}")


def r38(n):
    tot = {"vi phạm": n[2] < min(n[3], n[4]), "TTFT Q3": n[6] < min(n[7], n[8]), "TTFT P95": n[10] < min(n[11], n[12]),
           "hồi burst 2": n[23] < min(n[24], n[25]), "hồi burst 3": n[27] < min(n[28], n[29])}
    k = sum(tot.values())
    return ("✔" if k == len(tot) else "✘" if k == 0 else "½"), f"LT-UA tốt nhất ở: {[a for a, v in tot.items() if v]}"


def r41(n):
    c1 = abs(n[0] - n[1]) < abs(n[3] - n[4])          # cách ngày thường nhỏ hơn cuối tuần (cách đọc v2)
    c2 = n[4] < n[3]                                   # cuối tuần LT-UA tiết kiệm hơn LT-U (lý giải §7.2.7)
    return ("✔" if c1 and c2 else "½" if c1 or c2 else "✘"), f"cách ngày thường < cuối tuần: {c1}; cuối tuần LT-UA hơn: {c2}"


LUAT = {
    20: lambda n: (g(n[0] < n[1], bd(n[3], 1)), f"{n[0]} < {n[1]}, {n[3]}x"),
    21: lambda n: (g(n[0] <= n[1] and n[4] <= n[5], bd(n[6], 1) and bd(n[7], 1)), f"biên độ {n[6]}x, {n[7]}x"),
    22: r22,
    23: lambda n: ("½" if all(x < 0 for x in n[5:8]) else "✘", f"hướng {n[5:8]}; biên độ {n[8:11]} (hạ theo dòng chính)"),
    24: r24,
    25: lambda n: ("✘" if max(n[7], n[8]) > 10 or max(n[19], n[20]) > 1.1 * n[18] else "✔", f"Q3 +{n[7]}/+{n[8]}%, P95 {n[18]} → {n[19]}/{n[20]}"),
    26: lambda n: (g(n[3] > n[2] or n[6] > n[5]), f"Q3 {n[2]} → {n[3]}, P95 {n[5]} → {n[6]}"),
    28: lambda n: (g(n[1] > n[2], bd(n[4], 1)), f"{n[4]}x tỉ số bài báo"),
    29: lambda n: ("½" if (n[1] > n[2]) != (n[12] > n[13]) else "✔" if n[1] >= n[2] else "✘", f"Bloom {n[1]} vs {n[2]}, Llama-2 {n[12]} vs {n[13]}"),
    30: lambda n: (g(n[2] < n[3] and n[4] < n[5]), ""),
    31: r31,
    32: lambda n: (("½" if max(n[14:17]) > 1.1 * n[13] else "✔") if all(x < 0 for x in n[6:9]) else "✘", ""),
    33: lambda n: (g(n[0] > n[1], bd(n[0], 45) and bd(n[1], 25)), ""),
    34: lambda n: (g(n[1] < n[0] and n[3] > n[2], bd(n[1], 31) and bd(n[3], 34)), ""),
    38: r38,
    39: lambda n: (g(all(x < 0 for x in n[5:8])), ""),
    40: lambda n: (g(all(x < 0 for x in n[5:8] + n[12:15])), ""),
    41: r41,
    42: lambda n: ("✘" if n[2] < min(n[3:6]) else "✔" if n[2] > max(n[3:6]) else "½", f"Reactive {n[2]} vs {n[3:6]}"),
    43: lambda n: ("½" if all(x < 0 for x in n[5:8]) else "✘", "hạ theo dòng chính"),
    44: lambda n: ("✘" if max(n[3:6]) > 1.1 * n[2] else "✔", ""),
    45: lambda n: (g(n[2] < n[6], bd(n[2], 28.2)), f"A100 {n[2]}% vs H100 {n[6]}%"),
    46: lambda n: (g(n[9] < 0 and n[18] < 0, bd(n[19], 1) and bd(n[20], 1)), f"9:1 {n[9]}%, 1:1 {n[18]}% → xu hướng 9:1 > 1:1: {n[9] < n[18]}"),
}


def cham(path):
    L = open(path, encoding="utf-8").read().splitlines()
    h = next(k for k, x in enumerate(L) if x.startswith("| Mục / hình |"))      # dòng 20 của RESULTS.md = h + 3 (1-based)
    o = {i: [c.strip() for c in L[h + i - 18].split("|")[1:-1]] for i in range(20, 47)}
    assert o[20][0].startswith("§4, Fig. 8a") and o[46][0].startswith("Phụ lục A: IW:NIW"), "bảng lệch"
    n = {i: so(o[i][3]) for i in o}
    kq = {i: f(n[i]) for i, f in LUAT.items()}
    kq[35], kq[36] = r35_36(n[35], n[33], n[34], n[36])
    return o, kq


if __name__ == "__main__":
    o48, k48 = cham(sys.argv[1])
    sai = [i for i in k48 if not o48[i][4].startswith(k48[i][0])]
    print(f"T48: tái tạo {len(k48) - len(sai)}/{len(k48)} chấm" + (f"; LỆCH ở dòng {sai}" for _ in [0]).__next__() * bool(sai))
    for i in sai:
        print(f"  dòng {i}: ghi '{o48[i][4]}', luật cho {k48[i]}")
    if sai:
        sys.exit(1)
    ob, kb = cham(sys.argv[2])
    print("T48b:")
    for i in sorted(kb):
        doi = kb[i][0] != k48[i][0]
        print(f"  dòng {i} {'**ĐỔI** ' if doi else ''}{k48[i][0]} → {kb[i][0]} | {ob[i][0][:60]} | {kb[i][1]}")
    print("đổi chấm:", [i for i in kb if kb[i][0] != k48[i][0]])
