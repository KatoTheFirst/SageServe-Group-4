"""Đối chiếu số NHOM_A.md mục 6 (phần thêm), 7, 8, 9 với nguồn: cap_3b.json, pham_vi.json, llama3.json, oracle_kiem.json,
các INDEX.csv của T48, dung_luong.txt, _hang_t48m.log. Dung sai như doi_chieu.py. Mã thoát 1 nếu thiếu/sai.
Dùng (cwd = repo): python kiem_muc7_9.py <thư mục nhom_a>"""
import glob, json, re, sys
import pandas as pd

O = sys.argv[1]
t = open("docs/bang_chung/NHOM_A.md", encoding="utf-8").read()
t6 = t.split("## 6. ")[1]
cp = json.load(open(f"{O}/cap_3b.json", encoding="utf-8"))
pv = json.load(open(f"{O}/pham_vi.json", encoding="utf-8"))
l3 = json.load(open(f"{O}/llama3.json", encoding="utf-8"))
q = json.load(open(f"{O}/oracle_kiem.json", encoding="utf-8"))
L3, L8 = "llama3.2-3b", "llama3.1-8b"
ih = lambda b, m, w="lt_ua": pv[b][w]["ih"][m]["ih"] if w == "lt_ua" else pv[b]["ref"]["ih"][m]["ih"]
# INDEX
idx = pd.concat(pd.read_csv(f) for f in glob.glob("D:/SageServe_results/t48m/*/INDEX.csv") + ["D:/SageServe_results/t48_d40/lt/INDEX.csv",
                "E:/SageServe_results_t48m/sens/INDEX.csv", "E:/SageServe_results_t48m/sens2/INDEX.csv"])
wk = pd.read_csv("D:/SageServe_results/t48m/week/INDEX.csv")
# dung lượng (KiB)
dl = open(f"{O}/dung_luong.txt", encoding="utf-8").read()
kb = {p: int(n) for n, p in re.findall(r"^(\d+)\s+(\S+)$", dl, re.M)}
free = {d: int(a) for d, a in re.findall(r"^([DE]):\s+\d+\s+\d+\s+(\d+)", dl, re.M)}
G = 1024 ** 2
tong = sum(kb.values()) / G
hang = open("D:/SageServe_results/t48m/_hang_t48m.log", encoding="utf-8").read()
a_ = pd.Timestamp(re.search(r"^(\S+ \S+) BẮT ĐẦU đợt week", hang, re.M).group(1)); b_ = pd.Timestamp(re.search(r"^(\S+ \S+) XONG đợt week", hang, re.M).group(1))
R_lt = 1827.25   # Reactive tổng lt (ltua.json ih.tong.reactive; RESULTS:23 nền)
kq_lt = json.load(open(f"{O}/ltua.json", encoding="utf-8"))["ih"]["tong"]["reactive"]
assert kq_lt == R_lt
R_wk, R_se = 11162.25, 196.00   # RESULTS:40, SENSITIVITY:16 (trích, chỉ dùng làm mẫu số)
du3 = lambda b: ih(b, L3) - ih(b, L3, "ref")
C = [
    (t6, "(`lt` 120 cặp", "120", cp["lt/lt_ua"][L3]["cap_20ph"]), (t6, "`week` 1288,", "1288", cp["week/lt_ua"][L3]["cap_20ph"]),
    (t6, "`nov2024` 15/30", "15", cp["nov2024/lt_ua"][L3]["cap_20ph"]), (t6, "`nov2024` 15/30", "30", cp["nov2024/lt_ua"][L3]["su_kien"]),
    (t6, "`sens/base` 13/31", "13", cp["sens/base/lt_ua"][L3]["cap_20ph"]), (t6, "`sens/base` 13/31", "31", cp["sens/base/lt_ua"][L3]["su_kien"]),
    (t6, "LT-U 1685,50 (−7,76%)", "1685,50", ih("lt/lt_ua", "tong", "ref")), (t6, "LT-U 1685,50 (−7,76%)", "7,76", 100 * (1 - ih("lt/lt_ua", "tong", "ref") / R_lt)),
    (t6, "LT-UA 1692,50 (−7,37%)", "1692,50", ih("lt/lt_ua", "tong")), (t6, "LT-UA 1692,50 (−7,37%)", "7,37", 100 * (1 - ih("lt/lt_ua", "tong") / R_lt)),
    (t6, "phần 3B dư 36,75 IH", "36,75", du3("lt/lt_ua")), (t6, "LT-UA 1655,75 (−9,39%)", "1655,75", ih("lt/lt_ua", "tong") - du3("lt/lt_ua")),
    (t6, "LT-UA 1655,75 (−9,39%)", "9,39", 100 * (1 - (ih("lt/lt_ua", "tong") - du3("lt/lt_ua")) / R_lt)),
    (t6, "LT-UA 9968,75 (−10,69%)", "9968,75", ih("week/lt_ua", "tong")), (t6, "LT-UA 9968,75 (−10,69%)", "10,69", 100 * (1 - ih("week/lt_ua", "tong") / R_wk)),
    (t6, "LT-U 10022,00 (−10,22%)", "10022,00", ih("week/lt_ua", "tong", "ref")), (t6, "LT-U 10022,00 (−10,22%)", "10,22", 100 * (1 - ih("week/lt_ua", "tong", "ref") / R_wk)),
    (t6, "3B dư 280,75 IH", "280,75", du3("week/lt_ua")), (t6, "LT-UA 9688,00 (−13,21%)", "9688,00", ih("week/lt_ua", "tong") - du3("week/lt_ua")),
    (t6, "LT-UA 9688,00 (−13,21%)", "13,21", 100 * (1 - (ih("week/lt_ua", "tong") - du3("week/lt_ua")) / R_wk)),
    (t6, "LT-UA 167,50 → 14,54%", "167,50", ih("sens/base/lt_ua", "tong")), (t6, "LT-UA 167,50 → 14,54%", "14,54", 100 * (1 - ih("sens/base/lt_ua", "tong") / R_se)),
    (t6, "3B dư 4,75 IH", "4,75", du3("sens/base/lt_ua")), (t6, "162,75 → 16,96%", "162,75", ih("sens/base/lt_ua", "tong") - du3("sens/base/lt_ua")),
    (t6, "162,75 → 16,96%", "16,96", 100 * (1 - (ih("sens/base/lt_ua", "tong") - du3("sens/base/lt_ua")) / R_se)),
    (t6, "Reactive gốc 196,00", "196,00", pv["sens/base/lt_ua"]["ref"]["ih"]["tong"]["ih"]),
    # §7
    (t6, "(0,43 / 0,97 / 1,00)", "0,43", q["K4"][L3]["trung_vi_du_bao_noi_suy_60s"]), (t6, "(0,43 / 0,97 / 1,00)", "0,97", q["K4"][L8]["trung_vi_du_bao_noi_suy_60s"]),
    (t6, "(0,43 / 0,97 / 1,00)", "1,00", q["K4"]["llama2-70b"]["trung_vi_du_bao_noi_suy_60s"]),
    (t6, "oracle 8B 0,97, Llama-2 1,00, nhưng 3B 0,43", "0,97", q["K4"][L8]["trung_vi_du_bao_noi_suy_60s"]),
    (t6, "≈ 1/√5 ≈ 45%", "45", 100 / 5 ** 0.5),
    # §8
    (t6, "8 mức `batch_tokens` 128–16384", "8", len(l3["Llama-3.1-8B-tp-4"]["batch_tokens"])),
    (t6, "8 mức `batch_tokens` 128–16384", "128", l3["Llama-3.1-8B-tp-4"]["batch_tokens"][0]),
    (t6, "8 mức `batch_tokens` 128–16384", "16384", l3["Llama-3.1-8B-tp-4"]["batch_tokens"][-1]),
    (t6, "có thêm 32768", "32768", l3["Llama-3.1-8B-tp-4"]["thieu_so_llama2_tp8"][0]),
    (t6, "(945 dòng mỗi cái", "945", l3["bi_danh_C"]["so_dong"][1]),
    (t6, "Hệ số 0,44 / 0,16", "0,44", l3["Llama-3.1-8B-tp-4"]["he_so_prompt_so_llama2_tp8"]), (t6, "Hệ số 0,44 / 0,16", "0,16", l3["Llama-3.1-8B-tp-4"]["he_so_token_so_llama2_tp8"]),
    # §9
    (t6, "toàn bộ T48: 91 bài", "91", len(idx)), (t6, "167.673 s", "167.673", round(idx.thoi_gian_s.sum())),
    (t6, "≈ 46,6 giờ tuần tự", "46,6", idx.thoi_gian_s.sum() / 3600),
    (t6, "mỗi bài 3,5–3,9 giờ", "3,5", wk.thoi_gian_s.min() / 3600), (t6, "mỗi bài 3,5–3,9 giờ", "3,9", wk.thoi_gian_s.max() / 3600),
    (t6, "RAM đỉnh 4,48 GB", "4,48", wk.ram_dinh_gb.max()), (t6, "≈ **15 giờ thực cho 4 bài**", "15", (b_ - a_).total_seconds() / 3600),
    (t6, "khoảng 57,2 GiB", "57,2", tong), (t6, "(`t48m` 48,4", "48,4", kb["/d/SageServe_results/t48m"] / G),
    (t6, "`t48_d40/lt` 5,5", "5,5", kb["/d/SageServe_results/t48_d40/lt"] / G), (t6, "`sens` 2,1", "2,1", kb["/e/SageServe_results_t48m/sens"] / G),
    (t6, "`sens2` 1,1;", "1,1", kb["/e/SageServe_results_t48m/sens2"] / G),
    (t6, "Ổ D còn 25,2 GiB", "25,2", free["D"] / G), (t6, "E còn 68,3 GiB", "68,3", free["E"] / G),
    (t6, "E còn khoảng 11,1 GiB", "11,1", free["E"] / G - tong),
    (t6, "(8B ×0,44 thay 0,25; 3B ×0,30 thay 0,10)", "0,44", l3["Llama-3.1-8B-tp-4"]["he_so_prompt_so_llama2_tp8"]),
    (t6, "(8B ×0,44 thay 0,25; 3B ×0,30 thay 0,10)", "0,30", l3["Llama-3.2-3B-tp-4"]["he_so_prompt_so_llama2_tp8"]),
]
assert l3["bi_danh_C"]["trung_het"] and l3["bi_danh_D"]["trung_het"]
assert wk.shape[0] == 4 and (b_ - a_).total_seconds() / 3600 > 14.5
sai = 0
for tx, frag, so, v in C:
    if frag not in tx or so not in frag:
        print("KHÔNG THẤY", repr(frag)); sai += 1; continue
    dp = len(so.split(",")[1]) if "," in so else 0
    val = float(so.replace(".", "").replace(",", ".")) if "." in so and "," not in so else float(so.replace(",", "."))
    ok = abs(val - v) <= 0.5 * 10 ** -dp + 1e-9
    sai += not ok
    print(f"{'ĐÚNG' if ok else 'SAI '} {frag[:45]!r}: chữ {so}, tính lại {v:.6g}")
print(f"{len(C)} số, {sai} sai/thiếu")
sys.exit(1 if sai else 0)
