"""Nhóm (g) của doi_chieu_t48b kiem: số đếm ở "Chạy" và "Kiểm tra cuối" của RESULTS.md tính lại từ INDEX.csv, log hàng đợi,
runner_log.txt và bản ghi các phép kiểm (E:/SageServe_results_t48b/kiem/*.txt). Mỗi mục: chuỗi dựng từ dữ liệu phải có trong RESULTS.md.
Dùng: kiem(text_RESULTS, dc) với dc = số của doi_chieu (a_so, n_td, v21, mo_ta, n48); trả danh sách lỗi."""
import csv, glob, json, re

G = "E:/SageServe_results_t48b"
K = f"{G}/kiem"


def index_rows(pat):
    return [r for f in sorted(glob.glob(pat)) for r in csv.DictReader(open(f, encoding="utf-8"))]


def kiem(R, dc):
    loi, mong = [], []
    moi = index_rows(f"{G}/full/*/INDEX.csv")
    dl = index_rows(f"{G}/t48b_bac2/INDEX.csv")
    ktl = index_rows(f"{G}/kiem_tai_lap/*/INDEX.csv")
    xong = ("xong", "đã có")
    for ten, rows, cm in (("mới", moi, "421cdcd"), ("dùng lại", dl, "ff29fe6"), ("kiểm tái lập", ktl, "421cdcd")):
        loi += [f"INDEX {ten}: {r['bai']} trạng thái {r['trang_thai']} / commit {r['code_commit'][:7]}" for r in rows
                if r["trang_thai"] not in xong or not r["code_commit"].startswith(cm)]
    log = open(f"{G}/full/_hang_t48b.log", encoding="utf-8").read().splitlines()
    tg = lambda l: f"{l[8:10]}/{l[5:7]} {l[11:16]}"                     # "2026-12-01 22:55:06" → "01/12 22:55"
    dot = [re.search(r"BẮT ĐẦU đợt (\S+);", l).group(1) for l in log if "BẮT ĐẦU đợt" in l]
    n_dot, n_ho = len(set(dot)), len({r["thu_muc"].split("/full/")[1].split("/")[0] for r in moi})
    n_kdot = len({d for d in dot if d.startswith("kiem_")})
    het = [l for l in log if "HẾT T48b" in l]
    mong.append(f"chạy tuần tự theo {n_dot} đợt ({n_ho} họ mới, `lt` dùng lại, {n_kdot} đợt kiểm tái lập) trên worktree ghim `421cdcd`: "
                f"{len(moi)} bài mới, {len(dl)} bài `lt` dùng lại bậc 2, {len(ktl)} bài kiểm tái lập; {tg(log[0])} → {tg(het[-1])};")
    # đợt oracle: giờ XONG đầu/cuối trong runner_log; lần kiểm báo nhầm (0/12) và lần quét lại (12/12, thời gian trống = không chạy lại)
    rl = [l for l in open(f"{G}/full/oracle/runner_log.txt", encoding="utf-8").read().splitlines() if " XONG " in l]
    o = [l for l in log if "đợt oracle" in l or ("runner mã" in l and "oracle/lt/lt_i=" in l)]
    chay = [l for l in o if "runner mã" in l]
    m0, m2 = re.search(r"(\d+)/(\d+) bài xong", chay[1]), re.search(r"(\d+)/(\d+) bài xong", chay[2])
    assert m0.group(1) == "0" and m2.group(1) == m2.group(2) and "=," in chay[2] and "=1" in chay[0]
    mong.append(f"đợt oracle: {len(rl)} bài ghi xong kết quả {rl[0][:11]} → {rl[-1][:11]}; lần kiểm lúc {chay[1][11:16]} {tg(chay[1])[:5]} "
                f"báo nhầm {m0.group(2)} bài chưa xong, lần quét lại {chay[2][11:16]} ghi {m2.group(1)}/{m2.group(2)} “đã có”, không chạy lại")
    # kiểm tái lập: dòng so của log hàng đợi
    tl = {k: re.search(r"(\d+) file chung; so từng dòng: (\d+) khác biệt; cấu hình khác ở: (.*?) \| \['KẾT LUẬN: (\S+)'\]", l).groups()
          for l in log for k in ("lt_ua", "s4_unified") if f"kiem_tai_lap_{k}:" in l}
    a, b = tl["lt_ua"], tl["s4_unified"]
    assert a[3] == b[3] == "TRÙNG" and a[1] == b[1] == "0" and a[2] == "['CODE_COMMIT']", (a, b)
    mong.append(f"cho TRÙNG cả 2 bài ({a[0]} và {b[0]} file, 0 khác biệt; `lt_ua` khác cấu hình chỉ ở `CODE_COMMIT`)")
    # số của chính doi_chieu (a–e)
    mong += [f"(a) lỗi số: {dc['a_so']} số và điều kiện, 0 sai", f"đúng {dc['n_td']} điều kiện BOUND",
             f"(c) 7 điều kiện v2.1: {dc['v21']} đúng", f"(d) 9 điều kiện mô tả T48: {dc['mo_ta']} đúng", f"(e) cụm D48: {dc['n48']} cụm, 0 sai"]
    # bản ghi phép kiểm
    kc = re.findall(r"^(\d+)/(\d+) khớp$", open(f"{K}/kiem_cheo_10_so.txt", encoding="utf-8").read(), re.M)[-1]
    mong.append(f"{kc[0]}/{kc[1]} khớp.")
    cl = open(f"{K}/cham_lai.txt", encoding="utf-8").read()
    t48 = re.search(r"T48: tái tạo (\d+)/(\d+) chấm", cl).groups()
    doi = json.loads(re.search(r"đổi chấm: (\[.*\])", cl).group(1))
    mong.append(f"tái tạo đúng {t48[0]}/{t48[1]} chấm; trên T48b chỉ đổi dòng §7.2.7 tuần" if len(doi) == 1 else "cham_lai: đổi khác 1 dòng")
    P = f"{G}/full/_phan_tich"
    A, B = json.load(open(f"{P}/ltua_moi_ho.json", encoding="utf-8")), json.load(open(f"{P}/dem_doc_lap_t48b.json", encoding="utf-8"))
    khop = sum(1 for h, v in B.items() if {m: n for m, n in A[f"T48b|{h}"]["su_kien"].items() if n} == v["su_kien"] and not v["khoa_scale_event_trung"])
    mong.append(f"khớp `dem_lai.py` ở {khop}/{len(B)} họ")
    ch = re.search(r"TỔNG: (\d+) bài .*; sai: (\d+)", open(f"{K}/kiem_cau_hinh.txt", encoding="utf-8").read()).groups()
    mong.append(f"{int(ch[0]) - int(ch[1])}/{ch[0]} bài đúng")
    pt = re.search(r"^(\d+) passed in", open(f"{K}/pytest_421cdcd.txt", encoding="utf-8").read(), re.M)
    pf = re.search(r"failed|error", open(f"{K}/pytest_421cdcd.txt", encoding="utf-8").read(), re.I)
    mong.append(f"{pt.group(1)} passed, 0 lỗi" if pt and not pf else "pytest: không đạt hết")
    # s4load Bloom TTFT P95 (chữ ở cột phân tích, ngoài đoạn claim): định dạng nghìn kiểu VN "20.753 s"
    bl = float(re.search(r"^unified:iw_ttft_p95\s+([\d.]+)", open(f"{P}/s4load.txt", encoding="utf-8").read(), re.M).group(1))
    mong.append(f"cho Bloom {round(bl):,} s (T48: 21.486 s)".replace(",", "."))
    loi += [f"không thấy trong RESULTS.md: {m}" for m in mong if m not in R]
    return len(mong), loi


assert "01/12 22:55" == (lambda l: f"{l[8:10]}/{l[5:7]} {l[11:16]}")("2026-12-01 22:55:06 BẮT ĐẦU")
