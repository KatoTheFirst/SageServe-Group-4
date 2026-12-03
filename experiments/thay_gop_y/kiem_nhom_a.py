"""Đối chiếu số trong NHOM_A.md với muc1.json, ltua.json (đầu ra du_kien_muc1.py, phan_tich_ltua.py) và vài số tính lại độc lập
từ dữ liệu thô (IH khối 15 phút từ memory/, đếm SCALE_EVENT bằng đọc dòng). Dung sai như doi_chieu.py: nửa đơn vị chữ số cuối.
Mỗi claim = (đoạn chữ nguyên văn, chuỗi số trong đoạn, giá trị). Mã thoát 1 nếu thiếu đoạn hoặc sai.
Dùng (cwd = repo): python kiem_nhom_a.py <NHOM_A.md> <thư mục nhom_a> <bài LT-UA> <bài Reactive>"""
import glob, json, re, sys
import pandas as pd

MD, O, UA, RE = sys.argv[1:5]
t = open(MD, encoding="utf-8").read()
a = json.load(open(f"{O}/muc1.json", encoding="utf-8"))
k = json.load(open(f"{O}/ltua.json", encoding="utf-8"))


def ih(run):  # tính lại độc lập: max số instance mỗi khối 15 phút, bỏ giờ 0
    m = pd.concat(pd.read_csv(f, usecols=["time", "instance"]) for f in glob.glob(f"{run}/memory/*.csv"))
    m = m[m.time >= 3600]
    m["mh"] = m.instance.str.split("_").str[1]
    n = m.groupby(["mh", "time"]).instance.nunique().reset_index()
    return (n.assign(b=n.time // 900).groupby(["mh", "b"]).instance.max().groupby("mh").sum() / 4).to_dict()


iu, ir = ih(UA), ih(RE)
se = Counter = {}
for line in open(f"{UA}/run.log", encoding="utf-8", errors="ignore"):
    if "SCALE_EVENT," in line:
        f = line.strip().split("SCALE_EVENT,", 1)[1].split(",")
        if float(f[0]) >= 3600:
            se[(f[2], f[3], f[4])] = se.get((f[2], f[3], f[4]), 0) + 1
L3 = "llama3.2-3b"
dc = k["doi_chung_lt_u"]
h6 = k["ih_6b"]
C = [
    # mục 1
    ("(315 + 945 = 1260 dòng", "315", a["so_dong_bloom-176b"][0]), ("(315 + 945 = 1260 dòng", "945", a["so_dong_llama2-70b"][0]),
    ("trùng 1260/1260", "1260", a["tong_dong_bloom_llama2"]), ("1256 dòng trùng từng byte", "1256", a["dong_trung_bloom_llama2"]),
    ("lệch tương đối ≤ 3e-16", "3e-16", max(a["lech_tuong_doi_max_bloom-176b"], a["lech_tuong_doi_max_llama2-70b"])),
    ("`prompt_time` × 0,25", "0,25", a["he_so_llama3.1-8b"]["prompt_time"][0]), ("`token_time` × 0,3;", "0,3", a["he_so_llama3.1-8b"]["token_time"][0]),
    ("3B: × 0,1 và × 0,15", "0,1", a["he_so_llama3.2-3b"]["prompt_time"][0]), ("3B: × 0,1 và × 0,15", "0,15", a["he_so_llama3.2-3b"]["token_time"][0]),
    ("`e2e_time` × 1)", "1", a["he_so_llama3.1-8b"]["e2e_time"][0]),
    ("(mỗi file 100 dòng", "100", min(v["so_dong"] for v in a["upstream_llama3"].values())),
    ("lớn nhất 0,33–0,69", "0,33", min(v["prompt_time_max"] for v in a["upstream_llama3"].values())),
    ("lớn nhất 0,33–0,69", "0,69", max(v["prompt_time_max"] for v in a["upstream_llama3"].values())),
    ("(lệch ≤ 0,03)", "0,03", max(v["e2e_bang_prompt_cong_token_s"] for v in a["upstream_llama3"].values())),
    ("cỡ 196 (Llama-2", "196", 196.2532191537321),
    ("(trang 15, §7.1)", "15", a["trang"]["7.1"][0]), ("[35] (trang 22)", "22", a["trang"]["[35] Splitwise"][0]),
    ("(trang 5, §2.1)", "5", a["trang"]["50–177"][0]), ("[25] (trang 22)", "22", a["trang"]["[25] Helix"][0]),
    # mục 2
    ("tổng 1950,75 so 1827,25", "1950,75", k["ih"]["tong"]["lt_ua"]), ("tổng 1950,75 so 1827,25", "1827,25", k["ih"]["tong"]["reactive"]),
    ("(+123,5 IH", "123,5", k["ih"]["tong"]["chenh"]), ("+6,76%)", "6,76", k["ih"]["tong"]["chenh_pct"]),
    ("304,25 so 139,5", "304,25", iu[L3]), ("304,25 so 139,5", "139,5", ir[L3]), ("(+164,75)", "164,75", iu[L3] - ir[L3]),
    ("Bloom −10,0", "10,0", -k["ih"]["bloom-176b"]["chenh"]), ("Llama-2 −31,25", "31,25", -k["ih"]["llama2-70b"]["chenh"]),
    ("Llama-3.1-8B 0.", "0", k["ih"]["llama3.1-8b"]["chenh"]),
    ("LT-UA 654 tăng", "654", k["su_kien"]["ltua_up"]["so_lan"]), ("+ 400 giảm", "400", k["su_kien"]["ltua_down"]["so_lan"]),
    ("và 387 lần giảm ở Llama", "387", k["su_kien_theo_mh"][f"{L3}|ltua_down"]), ("(Bloom 10 giảm", "10", k["su_kien_theo_mh"]["bloom-176b|ltua_down"]),
    ("Llama-2 3 giảm)", "3", k["su_kien_theo_mh"]["llama2-70b|ltua_down"]), ("40 lần tăng ở giờ 19", "40", k["ltua_theo_gio"]["19_up"]["so_lan"]),
    ("(`request`) 80 tăng", "80", sum(v for (m, tr, h), v in se.items() if tr == "request" and h == "up") - k["su_kien"]["ltua_up"]["so_lan"]),
    ("+ 318 giảm", "318", sum(v for (m, tr, h), v in se.items() if tr == "request" and h == "down") - k["su_kien"]["ltua_down"]["so_lan"]),
    ("Llama-3.2-3B 0 tăng", "0", k["su_kien_theo_mh"].get(f"{L3}|request_up", 0)), ("+ 262 giảm.", "262", k["su_kien_theo_mh"][f"{L3}|request_down"]),
    ("ghi 7256 `down`", "7256", k["ltua_dong"]["down"]), ("và 924 `up`", "924", k["ltua_dong"]["up"]),
    ("6856 `down`", "6856", k["ltua_dong_khong_doi_may"]["down"]), ("và 270 `up` không", "270", k["ltua_dong_khong_doi_may"]["up"]),
    ("IH 139,5 = Reactive", "139,5", dc["ih"][L3]),
    ("≤ 5 phút 302", "302", k["cap"]["5ph"]["up->down"]), ("+ 78 giảm→tăng", "78", k["cap"]["5ph"]["down->up"]),
    ("≤ 10 phút 467", "467", k["cap"]["10ph"]["up->down"]), ("467 + 20", "20", k["cap"]["10ph"]["down->up"]),
    ("≤ 20 phút 607", "607", k["cap"]["20ph"]["up->down"]), ("607 + 8.", "8", k["cap"]["20ph"]["down->up"]),
    ("607/615 cặp", "607", k["cap"]["20ph"]["theo_mh"][L3]), ("607/615 cặp", "615", k["cap"]["20ph"]["up->down"] + k["cap"]["20ph"]["down->up"]),
    ("LT-UA→LT-UA 387", "387", k["cap"]["20ph"]["theo_nguon"]["ltua->ltua"]), ("LT-UA→cơ sở 228", "228", k["cap"]["20ph"]["theo_nguon"]["ltua->request"]),
    ("≤ 5 phút: 332", "332", k["cap"]["5ph"]["theo_nguon"]["ltua->ltua"]), ("332 + 48;", "48", k["cap"]["5ph"]["theo_nguon"]["ltua->request"]),
    ("≤ 10 phút: 370", "370", k["cap"]["10ph"]["theo_nguon"]["ltua->ltua"]), ("370 + 117)", "117", k["cap"]["10ph"]["theo_nguon"]["ltua->request"]),
    ("(12238 dòng", "12238", k["ratio"]["so_dong"]), ("trung vị 0,42", "0,42", k["ratio"]["q"]["0.5"]), ("Q1 0,11", "0,11", k["ratio"]["q"]["0.25"]),
    ("Q3 0,93", "0,93", k["ratio"]["q"]["0.75"]), ("615 dòng `inf`", "615", k["ratio"]["inf"]), ("924 dòng ≥ 5×", "924", k["ratio"]["gt5"]),
    ("7260 dòng ≤ 0,5×", "7260", k["ratio"]["lt05"]), ("Bloom trung vị 0,99", "0,99", k["ratio_theo_mh"]["bloom-176b"]["trung_vi"]),
    ("Llama-2 1,00", "1,00", k["ratio_theo_mh"]["llama2-70b"]["trung_vi"]), ("Llama-3.1-8B 0,50", "0,50", k["ratio_theo_mh"]["llama3.1-8b"]["trung_vi"]),
    ("Llama-3.2-3B 0,18;", "0,18", k["ratio_theo_mh"][L3]["trung_vi"]), ("cả 615 dòng `inf`", "615", k["ratio_theo_mh"][L3]["inf"]),
    ("cả 924 dòng ≥ 5×", "924", k["ratio_theo_mh"][L3]["gt5"]), ("(615/924 lần `up`", "615", k["ltua_up_inf"]),
    ("(4902 phút-endpoint)", "4902", k["ratio"]["chuoi_phut"]["phut"]), ("291 phút > 5×", "291", k["ratio"]["chuoi_phut"]["phut_tren5"]),
    ("chỉ 19 lần", "19", k["ratio"]["chuoi_phut"]["tren5_1phut"]), ("811 phút < 0,5×", "811", k["ratio"]["chuoi_phut"]["phut_duoi05"]),
    ("220 lần dưới", "220", k["ratio"]["chuoi_phut"]["duoi05_1phut"]),
    ("≤ 20 phút: 59,95 IH", "59,95", k["ih_6a"]["tong"]), ("48,5% chênh tổng", "48,5", k["ty_le_giai_thich_6a_pct"]),
    ("LT-UA 141,80", "141,80", h6["tong"]["lt_ua"]["chenh"]), ("Reactive 58,36", "58,36", h6["tong"]["reactive"]["chenh"]),
    ("trong khối 83,44 IH", "83,44", h6["tong"]["phan_dao_dong"]), ("= 67,6% chênh tổng", "67,6", k["ty_le_giai_thich_6b_pct"]),
    ("108,47 so 1,5", "108,47", h6[L3]["lt_ua"]["chenh"]), ("108,47 so 1,5", "1,5", h6[L3]["reactive"]["chenh"]),
    ("→ 106,97 IH", "106,97", h6[L3]["phan_dao_dong"]), ("(64,9% phần dư", "64,9", 100 * h6[L3]["phan_dao_dong"] / k["ih"][L3]["chenh"]),
    ("(+57,78 IH", "57,78", h6[L3]["tb_chenh"]),
    ("lấy lại spot 705", "705", k["scaleup_waste"]["reclaim_spot"]), ("khởi động mới 29", "29", k["scaleup_waste"]["spin_up"]),
    ("(cả ngày 771)", "771", k["scaleup_waste_ca_ngay"]), ("(0/0)", "0", k["v21"]["scale_event"] + k["v21"]["ltua_ratio"]),
    ("v2.1 cả ngày 87", "87", k["v21"]["scaleup_waste_ca_ngay"]), ("lấy lại spot 56", "56", k["v21"]["scaleup_waste"]["reclaim_spot"]),
    ("khởi động 23)", "23", k["v21"]["scaleup_waste"]["spin_up"]), ("67,6% phần tốn thêm", "67,6", k["ty_le_giai_thich_6b_pct"]),
    ("387/615 cặp là", "387", k["cap"]["20ph"]["theo_nguon"]["ltua->ltua"]), ("228/615 là", "228", k["cap"]["20ph"]["theo_nguon"]["ltua->request"]),
    ("LT-UA giảm 400 lần", "400", k["su_kien"]["ltua_down"]["so_lan"]), ("đường cơ sở 318 lần.", "318", k["su_kien"]["request_down"]["so_lan"]),
    ("LT-UA dùng 1808,95 IH", "1808,95", h6["tong"]["lt_ua"]["tb_thoi_gian"]), ("Reactive 1768,89", "1768,89", h6["tong"]["reactive"]["tb_thoi_gian"]),
    ("(+40,06 IH", "40,06", h6["tong"]["tb_chenh"]), ("+2,26%)", "2,26", 100 * h6["tong"]["tb_chenh"] / h6["tong"]["reactive"]["tb_thoi_gian"]),
    ("gần như toàn bộ ở Llama-3.2-3B (607/615", "607", k["cap"]["20ph"]["theo_mh"][L3]),
    
    
    ("(615/924 dòng `up`", "615", k["ltua_up_inf"]),
    ("[41] (trang 22)", "22", a["trang"]["[41] Llama 2"][0]), ("[7] (trang 21)", "21", a["trang"]["[7] BLOOM"][0]),
]
assert a["trung_splitwise"] and a["sha_upstream"].startswith("dbbe505d") and a["sha_upstream"].endswith("bf41")
assert a["upstream_db_path"] == "data/perf_model_4_models.csv" and a["upstream_mo_hinh"] == ["bloom-176b", "llama2-70b"]
assert all(v["phan_cung"] == ["a100-80gb"] and v["cong_suat_0"] for v in a["upstream_llama3"].values())
assert a["cot_khac_bloom-176b"] == ["prompt_time"] and a["cot_khac_llama2-70b"] == ["prompt_time"]
assert all(abs(iu[m] - k["ih"][m]["lt_ua"]) < 1e-9 and abs(ir[m] - k["ih"][m]["reactive"]) < 1e-9 for m in iu)   # IH tính lại khớp analyze_s4
assert sum(v for (m, tr, h), v in se.items() if m == L3 and tr == "request") == k["su_kien_theo_mh"].get(f"{L3}|request_up", 0) + \
    k["su_kien_theo_mh"][f"{L3}|request_down"] + k["su_kien_theo_mh"][f"{L3}|ltua_up"] + k["su_kien_theo_mh"][f"{L3}|ltua_down"]
assert L3 not in dc["scale_event_theo_mh"]                                          # LT-U: 3B không có sự kiện
assert all(x.split("_")[0] != "" for x in k["ltua_theo_gio"]) and {int(x.split("_")[0]) for x in k["ltua_theo_gio"] if x.endswith("_up")} == set(range(1, 24))
assert max(v["so_lan"] for x, v in k["ltua_theo_gio"].items() if x.endswith("_up")) == k["ltua_theo_gio"]["19_up"]["so_lan"]
assert all(k["su_kien_theo_mh"].get(f"{m}|ltua_up", 0) == 0 for m in ("bloom-176b", "llama2-70b", "llama3.1-8b"))   # mọi lần tăng của luật tỉ lệ ở 3B
assert "request->request" not in k["cap"]["20ph"]["theo_nguon"] and "request->ltua" not in k["cap"]["20ph"]["theo_nguon"]
assert "llama3.1-8b" not in k["cap"]["20ph"]["theo_mh"] and k["ih_6a"].get("llama3.1-8b") is None   # 8B lệch tỉ lệ nhưng không bật tắt
assert not any(tr == "hourly" for (m, tr, h) in se)                               # không có sự kiện hourly sau giờ 0
assert k["ket_luan_tieu_chi_7"] == "đúng, giải thích phần lớn" and set(k["ih_6a"]) == {"tong", L3}

import os as _os; sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from _dem_lai import dem_lai
_d = dem_lai(f"{UA}/run.log")
assert {x: y for x, y in _d.items()} == {x: y for x, y in k["su_kien_theo_mh"].items()}, (_d, k["su_kien_theo_mh"])   # đếm lại độc lập khớp ltua.json
sai = 0
for frag, so, v in C:
    if frag not in t or so not in frag:
        print(f"KHÔNG THẤY {frag!r}"); sai += 1; continue
    if "e-" in so:
        m_, e = so.split("e-"); dp = len(m_.split(",")[1]) if "," in m_ else 0
        val, tol = float(m_.replace(",", ".")) * 10 ** -int(e), 0.5 * 10 ** -dp * 10 ** -int(e)
        ok = v <= val   # "≤ 3e-16": cận trên
    else:
        dp = len(so.split(",")[1]) if "," in so else 0
        val, tol = float(so.replace(",", ".")), 0.5 * 10 ** -dp
        ok = abs(val - v) <= tol + 1e-12
    sai += not ok
    print(f"{'ĐÚNG' if ok else 'SAI '} {frag[:45]!r}: chữ {so}, tính lại {v:.6g}")
print(f"{len(C)} số, {sai} sai/thiếu")
sys.exit(1 if sai else 0)
