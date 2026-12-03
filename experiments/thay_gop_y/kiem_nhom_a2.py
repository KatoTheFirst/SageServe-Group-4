"""Đối chiếu số mới (01/12, lần 2): NHOM_A.md mục 4–5, DECISIONS D44 và câu bổ sung D42, C_theta.md (1260/1260)
với oracle_kiem.json, llama3.json, ltua.json, muc1.json. Dung sai như doi_chieu.py. Mã thoát 1 nếu thiếu đoạn hoặc sai.
Dùng (cwd = repo): python kiem_nhom_a2.py <thư mục nhom_a>"""
import json, re, sys

O = sys.argv[1]
W = "docs/bang_chung"
na = open(f"{W}/NHOM_A.md", encoding="utf-8").read()
na4 = na.split("### Kết quả mục 4")[1]
de = [l for l in open("DECISIONS.md", encoding="utf-8").read().splitlines() if l.startswith("| D44 |")][0]
d42 = [l for l in open("DECISIONS.md", encoding="utf-8").read().splitlines() if l.startswith("| D42 |")][0]
ct = open(f"{W}/C_theta.md", encoding="utf-8").read()
q = json.load(open(f"{O}/oracle_kiem.json", encoding="utf-8"))
l3 = json.load(open(f"{O}/llama3.json", encoding="utf-8"))
k = json.load(open(f"{O}/ltua.json", encoding="utf-8"))
a = json.load(open(f"{O}/muc1.json", encoding="utf-8"))
K4 = q["K4"]
L3, L8, L2 = "llama3.2-3b", "llama3.1-8b", "llama2-70b"
k2min = min(q["K2_ty_le_phut_khop_1pct"].values())
C = [
    (na4, "≤ 7,3e-12 s", "7,3e-12", q["K2_lech_thoi_diem_den_max_s"]),
    (na4, "Llama-3.2-3B 7490/7491", "7490", q["K2_iw_xong_tren_iw_trace"][L3][0]), (na4, "7490/7491", "7491", q["K2_iw_xong_tren_iw_trace"][L3][1]),
    (na4, "Llama-3.1-8B 102331/102339", "102331", q["K2_iw_xong_tren_iw_trace"][L8][0]), (na4, "102331/102339", "102339", q["K2_iw_xong_tren_iw_trace"][L8][1]),
    (na4, "Llama-2 496563/496777", "496563", q["K2_iw_xong_tren_iw_trace"][L2][0]), (na4, "496563/496777", "496777", q["K2_iw_xong_tren_iw_trace"][L2][1]),
    (na4, "99,58–100%", "99,58", 100 * k2min), (na4, "(7828 + 2727 + 1173)", "7828", K4[L3]["so_dong"]),
    (na4, "(7828 + 2727 + 1173)", "2727", K4[L8]["so_dong"]), (na4, "(7828 + 2727 + 1173)", "1173", K4[L2]["so_dong"]),
    (na4, "| Llama-3.2-3B | 2,15 |", "2,15", K4[L3]["iw_tren_phut_co_iw_trung_vi"]), (na4, "| 2,15 | 77,2% |", "77,2", 100 * K4[L3]["ty_le_phut_co_iw"]),
    (na4, "| 77,2% | 0,16 |", "0,16", K4[L3]["trung_vi_ghi_log"]), (na4, "| 0,16 | 1,00 |", "1,00", K4[L3]["trung_vi_phut_lich_truoc_du"]),
    (na4, "| 1,00 | 0,43 |", "0,43", K4[L3]["trung_vi_du_bao_noi_suy_60s"]), (na4, "| 0,43 | 649 |", "649", K4[L3]["inf_ghi_log"]),
    (na4, "| 649 | 765 |", "765", K4[L3]["dong_du_bao_phut_bang_0"]),
    (na4, "| Llama-3.1-8B | 21,1 |", "21,1", K4[L8]["iw_tren_phut_co_iw_trung_vi"]), (na4, "| 21,1 | 100% | 0,50 |", "0,50", K4[L8]["trung_vi_ghi_log"]),
    (na4, "| 0,50 | 1,00 | 0,97 |", "0,97", K4[L8]["trung_vi_du_bao_noi_suy_60s"]), (na4, "| 21,1 | 100% |", "100", 100 * K4[L8]["ty_le_phut_co_iw"]),
    (na4, "| Llama-2-70B (đối chứng) | 117,9 |", "117,9", K4[L2]["iw_tren_phut_co_iw_trung_vi"]),
    (na4, "| 117,9 | 100% | 1,00 |", "1,00", K4[L2]["trung_vi_ghi_log"]), (na4, "| 117,9 | 100% | 1,00 | 1,00 | 1,00 |", "1,00", K4[L2]["trung_vi_du_bao_noi_suy_60s"]),
    (na4, "tỉ lệ về 0,97", "0,97", K4[L8]["trung_vi_du_bao_noi_suy_60s"]), (na4, "22,8% số phút", "22,8", 100 * (1 - K4[L3]["ty_le_phut_co_iw"])),
    (na4, "vẫn 0,43 dù", "0,43", K4[L3]["trung_vi_du_bao_noi_suy_60s"]), (na4, "và 765 lần gọi", "765", K4[L3]["dong_du_bao_phut_bang_0"]),
    (na4, "(649 thành `inf`", "649", K4[L3]["inf_ghi_log"]),
    (na4, "(tổng +6,8%)", "6,8", k["ih"]["tong"]["chenh_pct"]),
    (na4, "trung vị 0 / 0,03 / 0", "0,03", K4[L8]["trung_vi_phut_lich_den_t"]),
    (na4, "trung vị 0 / 0,03 / 0 (Llama", "0", K4[L3]["trung_vi_phut_lich_den_t"] + K4[L2]["trung_vi_phut_lich_den_t"]),
    (na4, "3506/7828, 636/2727, 64/1173", "3506", K4[L3]["dong_goi_luc_niw_toi"]), (na4, "3506/7828, 636/2727", "636", K4[L8]["dong_goi_luc_niw_toi"]),
    (na4, "636/2727, 64/1173", "64", K4[L2]["dong_goi_luc_niw_toi"]),
    (na4, "(0 / 4 / 10)", "4", K4[L8]["dong_goi_dung_luc_iw_cua_vung_den"]), (na4, "(0 / 4 / 10)", "10", K4[L2]["dong_goi_dung_luc_iw_cua_vung_den"]),
    (na4, "(0 / 14 / 22)", "14", K4[L8]["dong_goi_luc_iw_toi_moi_vung"]), (na4, "(0 / 14 / 22)", "22", K4[L2]["dong_goi_luc_iw_toi_moi_vung"]),
    (na4, "IH bằng Reactive 139,5", "139,5", k["ih"][L8]["reactive"]),
    (de, "3506/7828 dòng", "3506", K4[L3]["dong_goi_luc_niw_toi"]), (de, "3506/7828 dòng", "7828", K4[L3]["so_dong"]),
    # mục 5
    (na4, "(lệch tương đối trung vị 0,7%)", "0,7", 100 * l3["llama2_ms_e2e_bang_prompt_cong_n_token"]),
    (na4, "195,5 / 127,0 / 93,0 ms", "195,5", l3["llama2_prompt_time_128_512_1"]["2"]), (na4, "195,5 / 127,0 / 93,0 ms", "127,0", l3["llama2_prompt_time_128_512_1"]["4"]),
    (na4, "195,5 / 127,0 / 93,0 ms", "93,0", l3["llama2_prompt_time_128_512_1"]["8"]),
    (na4, "(lệch ≤ 0,03 s)", "0,03", max(l3[f][ "e2e_bang_prompt_cong_token_lech_max"] for f in l3 if f.startswith("Llama-3"))),
    (na4, "(tương quan log-log 0,96–0,99)", "0,96", min(l3[f]["tuong_quan_log_token_time_token_size"] for f in l3 if f.startswith("Llama-3"))),
    (na4, "(tương quan log-log 0,96–0,99)", "0,99", max(l3[f]["tuong_quan_log_token_time_token_size"] for f in l3 if f.startswith("Llama-3"))),
    (na4, "trung vị 0,023–0,042", "0,023", min(l3[f]["prompt_time_trung_vi"] for f in l3 if f.startswith("Llama-3"))),
    (na4, "trung vị 0,023–0,042", "0,042", max(l3[f]["prompt_time_trung_vi"] for f in l3 if f.startswith("Llama-3"))),
    (na4, "trên 18 khóa chung", "18", l3["Llama-3.1-8B-tp-4"]["so_khoa_chung_llama2_tp8"]),
    (na4, "Llama-3.1-8B prompt × 0,44", "0,44", l3["Llama-3.1-8B-tp-4"]["he_so_prompt_so_llama2_tp8"]),
    (na4, "decode × 0,16** (nhóm đang dùng", "0,16", l3["Llama-3.1-8B-tp-4"]["he_so_token_so_llama2_tp8"]),
    (na4, "Llama-3.2-3B prompt × 0,30", "0,30", l3["Llama-3.2-3B-tp-4"]["he_so_prompt_so_llama2_tp8"]),
    (na4, "decode × 0,13** (nhóm dùng", "0,13", l3["Llama-3.2-3B-tp-4"]["he_so_token_so_llama2_tp8"]),
    (na4, "8B prompt 0,15–0,44", "0,15", min(v for f in ("Llama-3.1-8B-tp-2", "Llama-3.1-8B-tp-4") for kk, v in l3[f].items() if kk.startswith("he_so_prompt"))),
    (na4, "decode 0,13–0,20; 3B", "0,13", min(v for f in ("Llama-3.1-8B-tp-2", "Llama-3.1-8B-tp-4") for kk, v in l3[f].items() if kk.startswith("he_so_token"))),
    (na4, "decode 0,13–0,20; 3B", "0,20", max(v for f in ("Llama-3.1-8B-tp-2", "Llama-3.1-8B-tp-4") for kk, v in l3[f].items() if kk.startswith("he_so_token"))),
    (na4, "3B prompt 0,10–0,30", "0,10", min(v for f in ("Llama-3.2-3B-tp-2", "Llama-3.2-3B-tp-4") for kk, v in l3[f].items() if kk.startswith("he_so_prompt"))),
    (na4, "decode 0,10–0,13. Mỗi", "0,10", min(v for f in ("Llama-3.2-3B-tp-2", "Llama-3.2-3B-tp-4") for kk, v in l3[f].items() if kk.startswith("he_so_token"))),
    (na4, "decode 0,10–0,13. Mỗi", "0,13", max(v for f in ("Llama-3.2-3B-tp-2", "Llama-3.2-3B-tp-4") for kk, v in l3[f].items() if kk.startswith("he_so_token"))),
    (na4, "Mỗi file chỉ 100 dòng", "100", min(l3[f]["so_dong"] for f in l3 if f.startswith("Llama-3"))),
    # D44
    (de, "IH tổng +123,5", "123,5", k["ih"]["tong"]["chenh"]), (de, "(+6,76%)", "6,76", k["ih"]["tong"]["chenh_pct"]),
    (de, "(304,25 so 139,5)", "304,25", k["ih"][L3]["lt_ua"]), (de, "(304,25 so 139,5)", "139,5", k["ih"][L3]["reactive"]),
    (de, "Bloom −10,0", "10,0", -k["ih"]["bloom-176b"]["chenh"]), (de, "Llama-2 −31,25", "31,25", -k["ih"][L2]["chenh"]),
    (de, "83,44 IH = 67,6%", "83,44", k["ih_6b"]["tong"]["phan_dao_dong"]), (de, "83,44 IH = 67,6%", "67,6", k["ty_le_giai_thich_6b_pct"]),
    (de, "+40,06 IH", "40,06", k["ih_6b"]["tong"]["tb_chenh"]), (de, "(+2,26%)", "2,26", 100 * k["ih_6b"]["tong"]["tb_chenh"] / k["ih_6b"]["tong"]["reactive"]["tb_thoi_gian"]),
    (de, "607/615 cặp", "607", k["cap"]["20ph"]["theo_mh"][L3]), (de, "607/615 cặp", "615", k["cap"]["20ph"]["up->down"] + k["cap"]["20ph"]["down->up"]),
    (de, "615/615 cặp có luật", "615", k["cap"]["20ph"]["co_ltua"]), (de, "– 387 cặp luật", "387", k["cap"]["20ph"]["theo_nguon"]["ltua->ltua"]),
    (de, "228 cặp luật", "228", k["cap"]["20ph"]["theo_nguon"]["ltua->request"]), (de, "luật tỉ lệ 654 tăng", "654", k["su_kien_theo_mh"][f"{L3}|ltua_up"]),
    (de, "+ 387 giảm, đường", "387", k["su_kien_theo_mh"][f"{L3}|ltua_down"]), (de, "đường cơ sở 0 tăng", "0", k["su_kien_theo_mh"].get(f"{L3}|request_up", 0)),
    (de, "+ 262 giảm →", "262", k["su_kien_theo_mh"][f"{L3}|request_down"]),
    (de, "0 sự kiện, IH 139,5", "139,5", k["doi_chung_lt_u"]["ih"][L3]),
    (de, "(Llama-3.2-3B trung vị 0,18", "0,18", k["ratio_theo_mh"][L3]["trung_vi"]), (de, "Llama-3.1-8B 0,50, Llama-2 1,00)", "0,50", k["ratio_theo_mh"][L8]["trung_vi"]),
    (de, "Llama-3.1-8B 0,50, Llama-2 1,00)", "1,00", k["ratio_theo_mh"][L2]["trung_vi"]),
    (de, "khớp trace 100% số phút (9/9", "100", 100 * min(q["K1_ty_le_phut_khop"].values())), (de, "(9/9 cặp", "9", sum(v >= 0.999 for v in q["K1_ty_le_phut_khop"].values())),
    (de, "(≥ 99,58% số phút", "99,58", 100 * k2min), (de, "log tái tạo 100%", "100", 100 * q["K3_ty_le_dong_khop"]),
    (de, "Llama-3.2-3B 0,16, Llama", "0,16", K4[L3]["trung_vi_ghi_log"]), (de, "Llama-3.1-8B 0,50, Llama-2 (đối", "0,50", K4[L8]["trung_vi_ghi_log"]),
    (de, "(đối chứng) 1,00;", "1,00", K4[L2]["trung_vi_ghi_log"]), (de, "đầu): 0,43 /", "0,43", K4[L3]["trung_vi_du_bao_noi_suy_60s"]),
    (de, "0,43 / 0,97 /", "0,97", K4[L8]["trung_vi_du_bao_noi_suy_60s"]), (de, "0,97 / 1,00.", "1,00", K4[L2]["trung_vi_du_bao_noi_suy_60s"]),
    (de, "765 lần gọi", "765", K4[L3]["dong_du_bao_phut_bang_0"]), (de, "\"tổng +6,8 đến", "6,8", k["ih"]["tong"]["chenh_pct"]),
    # C_theta
    (ct, "trùng 1260/1260 dòng (1256", "1260", a["tong_dong_bloom_llama2"]), (ct, "dòng (1256 dòng trùng", "1256", a["dong_trung_bloom_llama2"]),
    (ct, "lệch tương đối ≤ 3e-16", "3e-16", max(a["lech_tuong_doi_max_bloom-176b"], a["lech_tuong_doi_max_llama2-70b"])),
]
assert q["K1_dat"] and q["K2_dat"] and q["K3_dat"] and q["doi_chung_llama2_trong_0_9_1_1"]
assert q["ket_luan_tieu_chi_4"] == {L3: True, L8: True, L2: False}
assert q["K3_anh_xa_vung"] == {"westus": 0, "centralus": 1, "eastus": 2}
assert K4[L3]["inf_ghi_log"] + 0 <= K4[L3]["dong_du_bao_phut_bang_0"]
assert all(l3[f]["so_dong"] == 100 for f in l3 if f.startswith("Llama-3"))
assert "Bổ sung 01/12: repo gốc (`635bcbd`) có file đo Llama-3.x riêng" in d42 and "đã đo 28/11" in d42
assert K4[L3]["dong_goi_dung_luc_iw_cua_vung_den"] == 0 and K4[L3]["dong_goi_luc_iw_toi_moi_vung"] == 0
assert k["ih"][L8]["chenh"] == 0 and not any(x.startswith(L8) for x in k["su_kien_theo_mh"])
assert re.search(r"\(Chốt \d{2}/\d{2}/\d{4}", de) and "(Nháp)" not in de.split("**")[1] and "1616/1620 dòng trùng hệt" not in ct  # D44 đã chốt 03/12 (trước: "(Nháp)")
sai = 0
for t, frag, so, v in C:
    if frag not in t or so not in frag:
        print(f"KHÔNG THẤY {frag!r}"); sai += 1; continue
    if "e-" in so:
        m_, e = so.split("e-"); val = float(m_.replace(",", ".")) * 10 ** -int(e)
        dp = len(m_.split(",")[1]) if "," in m_ else 0
        ok = v <= val + 0.5 * 10 ** -dp * 10 ** -int(e) if frag.startswith("≤") or "≤" in frag else abs(v - val) <= 0.5 * 10 ** -dp * 10 ** -int(e)
    else:
        dp = len(so.split(",")[1]) if "," in so else 0
        ok = abs(float(so.replace(",", ".")) - v) <= 0.5 * 10 ** -dp + 1e-12
    sai += not ok
    print(f"{'ĐÚNG' if ok else 'SAI '} {frag[:45]!r}: chữ {so}, tính lại {v:.6g}")
print(f"{len(C)} số, {sai} sai/thiếu")
sys.exit(1 if sai else 0)
