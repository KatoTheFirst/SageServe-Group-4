"""doi_chieu cho T48b: cùng công thức với experiments/t48/doi_chieu_t48.py (nạp CLAIMS, OVR, EXTRA, THAY_CHU, nums, spans, fmt của nó), trỏ phan_tich T48b.
viet: sinh chữ T48b từ chữ T48 (RESULTS/SENSITIVITY ở git 421cdcd): mỗi đoạn claim → thay từng số bằng giá trị T48b → ghi tệp + danh sách đoạn (.doan.json, .thaychu.json).
kiem: đoạn chữ lấy từ <tiền tố>.doan.json (đoạn T48b, sau sua_chu.py), giá trị tính trên T48b:
  (a) lỗi số (phải 0);
  (b) kết quả thay đổi: BOUND đặt cho T48 nay sai trên T48b – phải ĐÚNG bằng tập KQ_THAY_DOI (2 điều kiện), thừa hay thiếu đều là lỗi;
  (c) 7 điều kiện v2.1, (d) BOUND mô tả T48 – chỉ báo;
  (e) mọi cụm "D48, n seed, …" tính lại từ d48_nhieu.json; (f) phần đầu (trước dòng ---) sinh lại bằng dau_t48b.dung và phải trùng từng ký tự;
  (g) số đếm ở "Chạy" và "Kiểm tra cuối" tính lại từ INDEX.csv/log/bản ghi phép kiểm (kiem_dem_t48b.py), và không còn mẫu f-string chưa thế.
Dùng (cwd = repo):
  python experiments/t48b/doi_chieu_t48b.py viet <ra RESULTS> <ra SENSITIVITY>
  python experiments/t48b/doi_chieu_t48b.py kiem <RESULTS> <SENSITIVITY> [tiền tố json, mặc định = RESULTS] [--nhom_ra <json>]"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dau_t48b  # noqa: E402
import kiem_dem_t48b  # noqa: E402

REPO = os.getcwd()
P48, P48B = "E:/SageServe_results_t48m/phan_tich", "E:/SageServe_results_t48b/full/_phan_tich"
V48, VIEW48, VIEW48B = "E:/SageServe_results_t48m", "E:/SageServe_t48_view", "E:/SageServe_t48b_view"
SRC = open(f"{REPO}/experiments/t48/doi_chieu_t48.py", encoding="utf-8").read().rsplit('\nif MODE == "viet":', 1)[0]   # chuỗi xuất hiện 2 lần; cắt ở lần cuối (nhánh chính)
MODE, A, Bf = sys.argv[1:4]


def nap(p, view, res, sen):
    os.environ.update(DC_RES=res, DC_SEN=sen, DC_MAP=f"{REPO}/experiments/t48/doi_chieu_t48_map.json")
    argv = sys.argv
    sys.argv = ["doi_chieu_t48.py", "kiem", REPO, p, V48, view]
    ns = {"__name__": "nap", "__file__": f"{REPO}/experiments/t48/doi_chieu_t48.py"}
    exec(compile(SRC, "doi_chieu_t48.py", "exec"), ns)
    sys.argv = argv
    return ns


def cl_cua(ns, mp):
    """Danh sách (tệp, đoạn chữ, giá trị) như nhánh kiem của doi_chieu_t48."""
    out = []
    for f, s, vals in ns["CLAIMS"]:
        if s in ns["OVR"]:
            out.append((f, ns["OVR"][s][0] or mp[s], ns["OVR"][s][1](list(vals))))
        else:
            out.append((f, mp.get(s, s), vals))
    return out + list(ns["EXTRA"])


mp48 = json.load(open(f"{REPO}/experiments/t48/doi_chieu_t48_map.json", encoding="utf-8"))
RES, SEN = dau_t48b.goc("RESULTS.md"), dau_t48b.goc("SENSITIVITY.md")      # chữ T48 (git 421cdcd), không phải tệp đang có
KQ_THAY_DOI = {   # chốt 03/12/2026 (nháp T48b): BOUND của doi_chieu_t48 sai trên số T48b, giữ nguyên điều kiện, ghi "kết quả thay đổi"
    "Bloom ≤ +5% (max % lệch LT-U/LT-UA so Reactive, 6 chỉ số độ trễ + vi phạm IW)",
    "niw: xu hướng 9:1 > 1:1 không lặp lại (LT-UA 9:1 tiết kiệm ít hơn 1:1)",
}
if MODE == "viet":
    g48 = nap(P48, VIEW48, RES, SEN)
    g48b = nap(P48B, VIEW48B, RES, SEN)
    c48, c48b = cl_cua(g48, mp48), cl_cua(g48b, mp48)
    assert len(c48) == len(c48b) and all(a[0] == b[0] and a[1] == b[1] for a, b in zip(c48, c48b))   # cùng đoạn chữ T48, khác giá trị
    texts = {RES: open(RES, encoding="utf-8", newline="").read(), SEN: open(SEN, encoding="utf-8", newline="").read()}
    key_of = lambda f: RES if f == RES or f.endswith("RESULTS.md") else SEN if f == SEN or f.endswith("SENSITIVITY.md") else None
    spans, fmt = g48b["spans"], g48b["fmt"]
    doan, tay, so_doi = [], [], 0
    for (f, snip, v48), (_, _, v48b) in zip(c48, c48b):
        if f == "BOUND":
            doan.append(snip); continue
        key = key_of(f)
        if key is None or snip not in texts[key]:
            doan.append(snip)
            if key is not None:
                tay.append(f"không thấy đoạn T48: {snip[:90]}")
            continue
        sp = spans(snip)
        dd = [(x, y) for x, y in zip(v48, v48b) if x is not None and y is not None and float(x) * float(y) < 0]
        if dd:
            tay.append(f"đổi dấu T48→T48b {[(round(float(x), 3), round(float(y), 3)) for x, y in dd]}: {snip[:120]}")
        if len(sp) != len(v48b):
            tay.append(f"tách {len(sp)} số, có {len(v48b)} giá trị: {snip[:90]}"); doan.append(snip); continue
        new, last = [], 0
        for (a, b, sgn, n), val in zip(sp, v48b):
            new.append(snip[last:a])
            if val is None:
                new.append(snip[a:b])
            else:
                d = len(n.split(",")[1]) if "," in n else 0
                s, doi = fmt(float(val), d, sgn, None if snip[b:b + 1] == "%" else float(n.replace(",", ".")))
                if doi:
                    tay.append(f"đổi dấu ở số không dấu '{n}' → '{s}': {snip[:90]}")
                so_doi += s != snip[a:b]
                new.append(s)
            last = b
        new.append(snip[last:])
        ns_ = "".join(new)
        texts[key] = texts[key].replace(snip, ns_)
        doan.append(ns_)
    th48 = {a: b for a, b, _ in g48["THAY_CHU"]}
    for a, b, ok in g48b["THAY_CHU"]:
        if a in th48 and th48[a] != b:
            for k in texts:
                texts[k] = texts[k].replace(th48[a], b)
            doan = [x.replace(th48[a], b) for x in doan]                  # đoạn claim chứa số nghìn cũng mang số T48b
        if not ok:
            tay.append(f"điều kiện kèm THAY_CHU sai trên T48b: {a}")
    open(A, "w", encoding="utf-8", newline="").write(texts[RES])
    open(Bf, "w", encoding="utf-8", newline="").write(texts[SEN])
    json.dump(doan, open(A + ".doan.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    json.dump([b for _, b, _ in g48b["THAY_CHU"]], open(A + ".thaychu.json", "w", encoding="utf-8"), ensure_ascii=False)
    print(f"đã đổi {so_doi} số trong {sum(1 for x in c48 if x[0] != 'BOUND')} đoạn claim")
    print("CẦN XEM TAY:" if tay else "không có chỗ cần xem tay")
    for x in tay:
        print(" -", x)
else:
    g = nap(P48B, VIEW48B, A, Bf)
    c = cl_cua(g, mp48)
    P = sys.argv[4] if len(sys.argv) > 4 and not sys.argv[4].startswith("--") else A
    doan = json.load(open(P + ".doan.json", encoding="utf-8"))
    assert len(doan) == len(c)
    texts = {"RESULTS.md": open(A, encoding="utf-8").read(), "SENSITIVITY.md": open(Bf, encoding="utf-8").read()}
    nums, DOI = g["g"]["nums"], g["DOI"]       # nums nằm trong không gian tên của doi_chieu.py (doi_chieu_t48.py: g)
    sv = g["g"]["sv"]
    CLAIM_THAY = {   # đoạn claim đổi SỐ ở sua_chu.py (được duyệt): giá trị tính lại ở đây, không lấy từ chữ
        "dai_lt_arima": lambda: (lambda v: [max(v), min(v)])([sv("lt", s, "ARIMA") for s in ("lt_i", "lt_u", "lt_ua")]),
        # sửa sau đọc soát 03/12: dải TTFT P95 Llama-2 ARIMA `lt` lấy min–max thật của 3 LT (LT-UA 9,11 s thấp nhất); hiệu LT-UA − LT-U Fig. 16b lấy dòng tổng kết (trước: hiệu hai số đã làm tròn)
        "dai_ttft_lt": lambda: (lambda v: [min(v), max(v)])([g["g"]["ob"]("lt", s, "ARIMA", "ttft_p95_l2") for s in ("lt_i", "lt_u", "lt_ua")]),
        "dai_ttft_lt_r": lambda: (lambda v: [min(v), max(v), g["g"]["ob"]("lt", "reactive", "-", "ttft_p95_l2")])([g["g"]["ob"]("lt", s, "ARIMA", "ttft_p95_l2") for s in ("lt_i", "lt_u", "lt_ua")]),
        "hieu_f16b": lambda: [float(x) for k in ("ngày thường", "cuối tuần") for x in re.search(rf"LT-UA − LT-U {k}: P95 gộp ([-+\d.]+) s, trung vị khối 3 h ([-+\d.]+) s", open(f"{P48B}/week4_fig16b.txt", encoding="utf-8").read()).groups()],
    }
    p_thay = P + ".claim_thay.json"
    thay = {int(k): v for k, v in json.load(open(p_thay, encoding="utf-8")).items()} if os.path.exists(p_thay) else {}
    a_so, a_loi, b_doi, c_mt, kq_td = 0, [], [], [], []
    for n_, ((f, _, vals), snip) in enumerate(zip(c, doan)):
        if n_ in thay:
            vals = CLAIM_THAY[thay[n_]]()
            print(f"claim thay #{n_} ({thay[n_]}): {snip} ← {[round(x, 3) for x in vals]}")
        if f == "BOUND":
            if snip in KQ_THAY_DOI:
                kq_td.append((snip, vals))
            elif snip in DOI:
                b_doi.append((snip, vals))
            elif snip.startswith("[mô tả T48]"):
                c_mt.append((snip, vals))
            else:
                a_so += 1
                if not vals:
                    a_loi.append(("BOUND", snip, "điều kiện SAI"))
            continue
        k = "RESULTS.md" if f == A else "SENSITIVITY.md" if f == Bf else None   # ở kiem, đường dẫn claim = file nháp (DC_RES/DC_SEN)
        if k is None:
            if f.startswith("<SO_DOI"):
                bo_qua = locals().get("bo_qua", 0) + 1; continue          # như doi_chieu_t48: T48 không có bảng số đổi
            a_loi.append(("TỆP", f, "claim trỏ tới tệp không phải nháp")); continue
        if snip not in texts[k]:
            a_loi.append((k, snip[:90], "KHÔNG TÌM THẤY")); continue
        ns_ = nums(snip)
        if len(ns_) != len(vals):
            a_loi.append((k, snip[:90], f"tách {len(ns_)} số / {len(vals)} giá trị")); continue
        for (txt, shown, d), val in zip(ns_, vals):
            if val is None:
                continue
            a_so += 1
            if abs(shown - val) > 0.5 * 10 ** -d + 1e-6:
                a_loi.append((k, snip[:90], f"'{txt}' nhưng tính lại = {val:.4f}"))
    for b in json.load(open(P + ".thaychu.json", encoding="utf-8")):
        a_so += 1
        if not any(b in t for t in texts.values()):
            a_loi.append(("THAY_CHU", b, "không có trong nháp"))
    # (b) kết quả thay đổi: đúng tập KQ_THAY_DOI, mỗi điều kiện SAI trên T48b
    b_loi = [f"điều kiện kết quả thay đổi lại ĐÚNG trên T48b: {s}" for s, v in kq_td if v]
    b_loi += [f"thiếu điều kiện kết quả thay đổi: {s}" for s in KQ_THAY_DOI - {s for s, _ in kq_td}]
    # (e) cụm D48
    G = dau_t48b.nap_d48()
    n48, e_loi = 0, []
    for k, tx in texts.items():
        n, l_ = dau_t48b.kiem_d48(tx, G)
        n48 += n; e_loi += [f"{k}: {x}" for x in l_]
    # (f) phần đầu sinh lại
    f_loi, co_dau = [], all("\n\n---\n\n" in tx for tx in texts.values())
    nhom = {"thay_doi": [s for s, _ in kq_td], "v21": [("ĐÚNG" if v else "SAI ", s) for s, v in b_doi], "mo_ta": [("ĐÚNG" if v else "SAI ", s) for s, v in c_mt]}
    if "--nhom_ra" in sys.argv:
        json.dump(nhom, open(sys.argv[sys.argv.index("--nhom_ra") + 1], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if co_dau:
        hr, hs, _ = dau_t48b.dung(A, Bf, nhom["thay_doi"], nhom["v21"], nhom["mo_ta"])
        for k, h in (("RESULTS.md", hr), ("SENSITIVITY.md", hs)):
            cu = texts[k].split("\n\n---\n\n", 1)[0]
            if cu != h.rstrip("\n"):
                a, b = cu.splitlines(), h.rstrip("\n").splitlines()
                i = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
                f_loi.append(f"{k}: phần đầu khác bản sinh lại từ dòng {i + 1}: '{(a[i] if i < len(a) else '')[:120]}' ≠ '{(b[i] if i < len(b) else '')[:120]}'")
    print(f"(a) LỖI SỐ: {a_so} số và điều kiện kiểm, {len(a_loi)} sai")
    for x in a_loi:
        print("    -", " | ".join(map(str, x)))
    print(f"(b) KẾT QUẢ THAY ĐỔI (BOUND T48 sai trên T48b, giữ nguyên điều kiện): {len(kq_td)} – mong đợi đúng {len(KQ_THAY_DOI)}, {len(b_loi)} lỗi")
    for s, v in kq_td:
        print(f"    - {'ĐÚNG' if v else 'SAI '} | {s}")
    for x in b_loi:
        print("    - LỖI:", x)
    print(f"(c) 7 điều kiện của doi_chieu v2.1 trên T48b (chỉ báo): {sum(1 for _, v in b_doi if v)}/{len(b_doi)} đúng")
    for s, v in b_doi:
        print(f"    - {'ĐÚNG' if v else 'SAI '} | {s}")
    print(f"(d) BOUND mô tả (đặt cho T48) trên T48b (chỉ báo): {sum(1 for _, v in c_mt if v)}/{len(c_mt)} đúng")
    for s, v in c_mt:
        print(f"    - {'ĐÚNG' if v else 'SAI '} | {s}")
    print(f"(e) CỤM D48: {n48} cụm kiểm, {len(e_loi)} sai")
    for x in e_loi:
        print("    -", x)
    print(f"(f) PHẦN ĐẦU sinh lại: " + ("không có phần đầu (bỏ qua)" if not co_dau else f"{len(f_loi)} sai"))
    for x in f_loi:
        print("    -", x)
    # (g) số đếm "Chạy"/"Kiểm tra cuối" tính lại từ INDEX.csv, log, bản ghi phép kiểm (chỉ khi có phần đầu = bản cuối)
    g_loi = []
    if co_dau:
        n_g, g_loi = kiem_dem_t48b.kiem(texts["RESULTS.md"], {"a_so": a_so, "n_td": len(kq_td), "n48": n48,
                                       "v21": f"{sum(1 for _, v in b_doi if v)}/{len(b_doi)}", "mo_ta": f"{sum(1 for _, v in c_mt if v)}/{len(c_mt)}"})
        print(f"(g) SỐ ĐẾM Chạy/Kiểm tra cuối: {n_g} mục, {len(g_loi)} sai")
        for x in g_loi:
            print("    -", x)
    # bản mẫu f-string chưa thế (lỗi 03/12: thiếu tiền tố f)
    mau = [f"{k}: mẫu chưa thế: {m}" for k, tx in texts.items() for m in re.findall(r"\{[A-Za-z_]\w*\(.{0,40}", tx)]
    print(f"    mẫu f-string chưa thế: {len(mau)}")
    for x in mau:
        print("    -", x)
    g_loi += mau
    tong = len(a_loi) + len(b_loi) + len(e_loi) + len(f_loi) + len(g_loi)
    print("KẾT LUẬN:", f"0 lỗi số; kết quả thay đổi đúng {len(KQ_THAY_DOI)} BOUND" if not tong else f"{tong} lỗi")
    sys.exit(1 if tong else 0)
