"""Sinh phần đầu RESULTS/SENSITIVITY T48b (mục 1–9). Mọi số lấy từ nguồn đã kiểm, không gõ tay:
  - ô bảng chấm: T48 = RESULTS.md ở git 421cdcd (doi_chieu_t48 0 lỗi); T48b = thân bảng chấm của tệp T48b (doi_chieu_t48b 0 lỗi số), theo vị trí số trong ô;
  - chấm: cham_lai.cham (tái tạo 25/25 chấm T48);
  - tệp phân tích T48/T48b (smooth_nov.txt, s4load.txt), bảng SENSITIVITY, BAC_THANG.md, ltua_moi_ho.json, dem_doc_lap_t48b.json, d48_nhieu.json.
Dùng như thư viện (doi_chieu_t48b.py kiem gọi dung() để sinh lại và so với phần đầu trong tệp) hoặc
  python experiments/t48b/dau_t48b.py <RES T48b> <SEN T48b> <nhóm điều kiện json (doi_chieu_t48b kiem --nhom_ra)> <ra đầu RES> <ra đầu SEN>"""
import json, os, re, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cham_lai import cham  # noqa: E402

GOC = "421cdcd"                                       # T48 (RESULTS/SENSITIVITY trước khi áp T48b)
PT = "E:/SageServe_results_t48b/full/_phan_tich"
SO = r"[−+-]?\d{1,3}(?:\.\d{3})+(?:,\d+)?|[−+-]?\d+(?:,\d+)?"
f2 = lambda s: float(s.replace("−", "-").replace(".", "").replace(",", "."))
vn = lambda x, d=1: f"{x:+.{d}f}".replace("-", "−").replace(".", ",")
vn0 = lambda x, d=2: f"{x:.{d}f}".replace("-", "−").replace(".", ",")
NHIEU = "tương đương trong mức nhiễu (D48: min–max chồng nhau ở cả 3 chỉ số)"
TEN = {"reactive": "Reactive", "lt_i": "LT-I", "lt_u": "LT-U", "lt_ua": "LT-UA"}
CS = {"TTFT P95 Llama-2": "ttft_p95_llama2", "IH Llama-2": "ih_llama2", "IH tổng": "ih_tong"}
RX_D48 = re.compile(r"D48, (\d+) seed, (TTFT P95 Llama-2|IH Llama-2|IH tổng) trung bình \[min–max\]: "
                    r"((?:Reactive|LT-I|LT-U|LT-UA) [\d,]+ \[[\d,]+–[\d,]+\](?:, (?:Reactive|LT-I|LT-U|LT-UA) [\d,]+ \[[\d,]+–[\d,]+\])*)")


def goc(ten):
    """Tệp `ten` ở commit GOC (T48), ghi ra thư mục tạm."""
    p = os.path.join(tempfile.gettempdir(), f"t48_{GOC}_{ten}")
    open(p, "wb").write(subprocess.check_output(["git", "show", f"{GOC}:{ten}"]))
    return p


def nap_d48(p=f"{PT}/d48_nhieu.json"):
    return json.load(open(p, encoding="utf-8"))


def d48_chu(G, cs, sts):
    """Cụm số D48 chuẩn (kiểm bằng RX_D48 trong doi_chieu_t48b): trung bình [min–max] theo seed; 2 chữ số thập phân khi trung bình < 20, ngược lại 1."""
    k = CS[cs]
    n = min(G["tom"][s][k]["n"] for s in sts)
    d = lambda s: 2 if G["tom"][s][k]["tb"] < 20 else 1
    return f"D48, {n} seed, {cs} trung bình [min–max]: " + ", ".join(
        f"{TEN[s]} {vn0(G['tom'][s][k]['tb'], d(s))} [{vn0(G['tom'][s][k]['min'], d(s))}–{vn0(G['tom'][s][k]['max'], d(s))}]" for s in sts)


def kiem_d48(text, G):
    """Mọi cụm D48 trong text phải đúng bằng d48_chu dựng lại từ json. Trả (số cụm, lỗi)."""
    loi, n = [], 0
    for m in RX_D48.finditer(text):
        n += 1
        sts = [next(k for k, v in TEN.items() if v == x.split(" ")[0]) for x in m.group(3).split(", ")]
        dung = d48_chu(G, m.group(2), sts)
        if m.group(0) != dung or int(m.group(1)) != G["tom"][sts[0]][CS[m.group(2)]]["n"]:
            loi.append(f"D48: '{m.group(0)}' ≠ '{dung}'")
    return n, loi


assert RX_D48.fullmatch("D48, 5 seed, IH tổng trung bình [min–max]: LT-I 1,0 [0,5–2,0], LT-UA 3,0 [2,0–4,0]")


def dung(RB, SB, ma, mb, mc):
    """ma: điều kiện BOUND 'kết quả thay đổi' (sai trên T48b); mb, mc: [(\"ĐÚNG\"|\"SAI \", điều kiện)] của 7 điều kiện v2.1 và BOUND mô tả T48."""
    o48, k48 = cham(goc("RESULTS.md"))
    ob, kb = cham(RB)
    tk = lambda o, i: re.findall(SO, o[i][3])
    G = nap_d48()
    L4 = ["reactive", "lt_i", "lt_u", "lt_ua"]

    def o_(o, i, fm):
        tt = tk(o, i)
        return re.sub(r"\{(\d+)\}", lambda m: tt[int(m.group(1))], fm)

    BANG = [  # (tuyên bố, dòng, mẫu, bài báo)
        ("§4 IH Unified / Siloed", 20, "{0} / {1} ({2}%)", "350,8 / 538,4 (−34,8%)"),
        ("§4 Table 1 TTFT P95 Unified Bloom / Llama-2", 21, "{0} / {4} s", "12,9 / 34,5 s"),
        ("§7.2.1 tiết kiệm Llama-2 LT-I / LT-U / LT-UA (ARIMA)", 23, "{5} / {6} / {7}%", "−24,2 / −19,7 / −23,4%"),
        ("… tiết kiệm tổng 4 mô hình", 23, "{11} / {12} / {13}%", "–"),
        ("§7.2.2 TTFT P95 Llama-2 Reactive → LT-I / LT-U / LT-UA", 22, "{22} → {19} / {20} / {21} s", "Q3 gần bằng Reactive", 25),
        ("Dòng chính: số cấu hình đạt cả hai vế", 22, "{2}/{3}", "–"),
        ("Dòng chính – oracle trace chính: tiết kiệm Llama-2 / tổng", 22, "{25} / {28} / {29}%; tổng {32} / {33} / {34}%", "–"),
        ("§7.2.3 Chiron IH Llama-2 so Reactive", 28, "{3}x", "3,16x"),
        ("§7.2.4 lãng phí scale-up Reactive → LT-U / LT-UA", 31, "{0} → {2} / {5} IH ({3} / {6}%)", "≈ −70%"),
        ("§7.2.7 burst: vi phạm IW Llama-2 LT-UA so LT-U / LT-I", 38, "{2} so với {3} / {4}%", "LT-UA tốt hơn"),
        ("§7.2.7 burst: tiết kiệm Llama-2", 39, "{5} / {6} / {7}%", "–"),
        ("§7.2.7 cả tuần: tiết kiệm Llama-2; tổng", 40, "{5} / {6} / {7}%; {12} / {13} / {14}%", "\"also apply\""),
        ("§7.2.7 tuần: LT-U / LT-UA ngày thường; cuối tuần", 41, "{0} / {1}%; {3} / {4}%", "≈ ngày thường, khác cuối tuần"),
        ("§7.2.7 Nov ARIMA: tiết kiệm Llama-2", 43, "{5} / {6} / {7}%", "−24,8 / −17,9 / −22,8%"),
        ("Nov oracle: tiết kiệm Llama-2", 43, "{15} / {16} / {17}%", "–"),
        ("Nov TTFT P95 Llama-2 Reactive → LT", 44, "{2} → {3} / {4} / {5} s", "–"),
        ("Phụ lục A: LT-UA Llama-2 A100 / H100", 45, "{2} / {6}%", "A100 −28,2% (hơn H100)"),
        ("Phụ lục A: LT-UA Llama-2 IW:NIW 9:1 / 1:1", 46, "{9} / {18}%", "−26,3 / −22%"),
        ("§7.2.6 FCFS vi phạm IW-F / IW-N", 33, "{0} / {1}%", "~45 / ~25%"),
    ]
    L = []
    w = L.append
    w("# RESULTS – chấm từng tuyên bố của bài báo (T48b, main `421cdcd`, chấm 03/12/2026)")
    w("")
    w("**Phạm vi (D47):** T48b = router `prompt1` (D41: “token còn lại” = prompt + 1, chỉ dùng thông tin biết lúc quyết định) + LT-UA phương án E (D45: so token cộng dồn từ đầu cửa sổ 20 phút, chỉ khi đã ≥ 60 s và ≥ 5 request IW); KHÔNG D46 (bảng hiệu năng, θ giữ như T48). Code main `421cdcd`, mô phỏng trùng `ff29fe6` nên `lt` = 4 bài bậc 2; các họ khác chạy mới vào `E:/SageServe_results_t48b/full/` (bản nhìn `E:/SageServe_t48b_view`). Luật chấm ✔/½/✘ giữ như T48 (Pha 1).")
    w("")
    w("**Chạy lại phần tái hiện:** checkout tag `t48b-ket-qua` (= `421cdcd`, code đã chạy T48b): `git checkout t48b-ket-qua`, rồi chạy theo lệnh ở từng dòng bên dưới. Bộ kiểm `experiments/t48b/` và các tài liệu sau đó nằm trên `main`.")
    w("")
    w("**Cách đọc:** mục 1–9 là phần mới của T48b. Sau đường kẻ là bảng chấm và phân tích đầy đủ, số T48b: chữ của RESULTS T48 với mọi số trong các đoạn claim của `doi_chieu_t48` thay bằng số T48b (`experiments/t48b/doi_chieu_t48b.py viet`), cộng các chỗ sửa chữ ở câu không còn đúng (`experiments/t48b/sua_chu.py`; trong đoạn claim chỉ đổi chữ, dãy số giữ nguyên trừ một dải được duyệt). Các mục lịch sử (“Khác biệt v2.1 → T48”, “Phụ lục: góp ý của thầy”, các mục cũ của “Kiểm tra cuối”) giữ như T48; “Phụ lục: θ theo cận trên bài báo” mang số T48b. Cột “v2.1” giữ để so như ở T48; RESULTS T48 đầy đủ ở git `421cdcd`. Trên `lt` (1 ngày, ARIMA), đuôi độ trễ ghi kèm D48 (trung bình [min–max] theo 5 seed) bên cạnh số seed 0.")
    w("")
    w("## 1. Bảng chính: bài báo | T48 | T48b")
    w("")
    w("| Tuyên bố | Bài báo | T48 | T48b | Chấm T48 → T48b |")
    w("|---|---|---|---|---|")
    for ten, i, fm, bb, *gc in BANG:
        j = gc[0] if gc else i                     # dòng lấy chấm (vd. §7.2.2 lấy số ở dòng chính, chấm ở dòng §7.2.2)
        c = f"{k48[j][0]} → {kb[j][0]}" + (" **(đổi chấm)**" if k48[j][0] != kb[j][0] else "")
        w(f"| {ten} | {bb} | {o_(o48, i, fm)} | {o_(ob, i, fm)} | {c} |")
    w("")
    w("Số lấy theo vị trí trong ô “Kết quả nhóm” của hai bảng (T48: `RESULTS.md` ở git `421cdcd`; T48b: bảng chấm bên dưới), cả hai đã qua `doi_chieu`. Tiết kiệm: % so Reactive cùng phiên, Llama-2 bỏ giờ 0. Thứ tự trong một ô: LT-I / LT-U / LT-UA trừ khi ghi khác.")
    w("")
    w(f"Trên `lt` (ARIMA, 1 ngày; số trong bảng là seed 0), LT-U và LT-UA {NHIEU}; LT-I tách được khỏi LT-UA ở cả 3 chỉ số. Đuôi độ trễ: {d48_chu(G, 'TTFT P95 Llama-2', L4)} s.")
    w("")
    doi = [i for i in kb if kb[i][0] != k48[i][0]]
    w("## 2. Dòng đổi chấm")
    w("")
    w(f"Chấm lại cả {len(kb)} dòng có chấm bằng `cham_lai.py` (mã hóa luật cũ theo từng dòng; chạy trên ô T48 tái tạo đúng {len(k48)}/{len(k48)} chấm đã ghi). Đổi: {len(doi)} dòng.")
    w("")
    for i in doi:
        w(f"- **{ob[i][0]}**: {k48[i][0]} → {kb[i][0]}. Luật (giữ như T48): ✔ nếu cả hai điều kiện, ½ nếu một, ✘ nếu không điều kiện nào. T48: {k48[i][1]}. T48b: {kb[i][1]}. Số: {o_(o48, i, 'T48 ngày thường LT-U {0} / LT-UA {1}%, cuối tuần {3} / {4}%')}; {o_(ob, i, 'T48b ngày thường {0} / {1}% (cách {2} điểm), cuối tuần {3} / {4}% (cách {5} điểm)')}. Giữ ✘ theo luật; khoảng cách {vn0(min(f2(tk(ob, i)[2]), f2(tk(ob, i)[5])), 1)}–{vn0(max(f2(tk(ob, i)[2]), f2(tk(ob, i)[5])), 1)} điểm, có thể nằm trong mức nhiễu một seed (D48 đo nhiễu trên `lt` 1 ngày; `week` chưa đo nhiễu).")
    w("")
    w("Các dòng còn lại giữ chấm; chỗ chữ trong ô đổi theo số (vd. §7.2.4 nay LT-U và LT-UA đều đạt biên độ, burst: LT-UA thắng LT-U ở burst 3) không đổi chấm theo luật cũ.")
    w("")
    # ---- 3. kết quả thay đổi
    t25b = tk(ob, 25)
    t41a, t41b, t24a, t24b, t46a, t46b = tk(o48, 41), tk(ob, 41), tk(o48, 24), tk(ob, 24), tk(o48, 46), tk(ob, 46)


    def gio_thieu(p):
        return dict(re.findall(r"^  (lt_i|lt_u|lt_ua): giờ thiếu máy (\d+/24)", open(p, encoding="utf-8").read(), re.M))


    def bloom_s4load(p):
        return float(re.search(r"unified:iw_ttft_p95\s+([\d.]+)", open(p, encoding="utf-8").read()).group(1))


    P48, P48B = "E:/SageServe_results_t48m/phan_tich", "E:/SageServe_results_t48b/full/_phan_tich"
    gA, gB = gio_thieu(f"{P48}/smooth_nov.txt"), gio_thieu(f"{P48B}/smooth_nov.txt")
    sA, sB = bloom_s4load(f"{P48}/s4load.txt"), bloom_s4load(f"{P48B}/s4load.txt")


    def hang_sens(p):
        rows = [l.split("|")[1:-1] for l in open(p, encoding="utf-8").read().split("## Khoảng cách Reactive − LT-UA")[1].split("\n\n")[1].splitlines()[2:]]
        gap = {}
        for r in rows:
            f = r[0].strip() if r[0].strip() != "Gốc" else "gốc"           # "d) θ", "d) ε", "d) β" là ba yếu tố riêng
            gap.setdefault(f, []).append(f2(r[4].strip().strip("*").rstrip("%")))
        g0 = gap.pop("gốc")[0]
        rng = {f: max(v + [g0]) - min(v + [g0]) for f, v in gap.items()}
        return sorted(rng.items(), key=lambda x: -x[1])


    hA, hB = hang_sens(goc("SENSITIVITY.md")), hang_sens(SB)
    w("## 3. Kết quả thay đổi (điều kiện đã kiểm ở T48 không còn đúng trên T48b; giữ nguyên điều kiện, ghi lại, chấm lại theo luật)")
    w("")
    w(f"**Điều kiện BOUND của doi_chieu T48 (dùng cho chữ):** {len(ma)} điều kiện sai trên T48b:")
    for m in ma:
        w(f"- `{m}`")
    w(f"  - Bloom: TTFT P95 Reactive → LT-U / LT-UA {t25b[2]} → {t25b[3]} / {t25b[4]} s ({vn(100 * (f2(t25b[3]) / f2(t25b[2]) - 1))}%), vượt +5%. Dòng §7.2.2 vốn ✘ vì Llama-2; chấm không đổi.")
    w(f"  - IW:NIW: LT-UA Llama-2 9:1 / 1:1 T48 {t46a[9]} / {t46a[18]}% → T48b {t46b[9]} / {t46b[18]}%: xu hướng 9:1 > 1:1 của bài báo nay lặp lại; dòng Phụ lục A giữ ✔ (tiêu chí dòng là “vẫn tiết kiệm” + biên độ).")
    w("")
    w(f"**Điều kiện mô tả T48 (không dùng để chấm):** {sum(s == 'SAI ' for s, _ in mc)}/{len(mc)} sai trên T48b:")
    for s, m in mc:
        if s == "SAI ":
            w(f"- {m}")
    w(f"  - thứ tự ARIMA trace chính: Llama-2 vẫn LT-I {t24b[1]} > LT-U {t24b[2]} > LT-UA {t24b[3]}%, nhưng tổng nay LT-I {t24b[6]} > LT-UA {t24b[8]} > LT-U {t24b[7]}% (T48: {t24a[6]} / {t24a[7]} / {t24a[8]}). Theo D48, phần LT-UA/LT-U trên `lt` {NHIEU} ở cả IH Llama-2 lẫn IH tổng, nên đảo thứ tự này không phân biệt được với nhiễu.")
    w(f"  - smooth_nov: giờ thiếu máy LT-I / LT-U / LT-UA T48 {gA.get('lt_i')} / {gA.get('lt_u')} / {gA.get('lt_ua')} → T48b {gB.get('lt_i')} / {gB.get('lt_u')} / {gB.get('lt_ua')}.")
    w(f"  - week: T48 ngày thường LT-U {t41a[0]} / LT-UA {t41a[1]}%, cuối tuần {t41a[3]} / {t41a[4]}% → T48b {t41b[0]} / {t41b[1]}%, {t41b[3]} / {t41b[4]}%: cách ngày thường nay lớn hơn cuối tuần (đổi chấm dòng §7.2.7, mục 2).")
    w(f"  - s4load: Bloom TTFT P95 Unified T48 {vn0(sA, 0)} s → T48b {vn0(sB, 0)} s (vẫn ≥ 6,45 s, Llama-2 vẫn < 17,25 s): loại D không đổi, điều kiện sai chỉ vì ghim đúng số T48.")
    w(f"  - sens: thứ tự yếu tố theo độ rộng khoảng cách (điểm) T48: {', '.join(f'{a} {vn0(b, 1)}' for a, b in hA)}; T48b: {', '.join(f'{a} {vn0(b, 1)}' for a, b in hB)}. Mức tải không còn đứng thứ hai; θ vẫn chi phối.")
    w(f"- Điều kiện mô tả “thứ tự LT-I ≥ LT-UA ≥ LT-U (tiết kiệm Llama-2) đúng ở 4/6 cấu hình” vẫn đúng trên T48b. Một trong 2 cấu hình trượt là trace chính ARIMA (`lt`): ở đó phần LT-UA/LT-U {NHIEU}. Các cấu hình khác chưa đo nhiễu.")
    w("")
    nb = sum(s == "ĐÚNG" for s, _ in mb)
    w(f"**7 điều kiện của doi_chieu v2.1:** T48 0/7 đúng; T48b {nb}/7 đúng – đúng trở lại: " + "; ".join(f"`{m}`" for s, m in mb if s == "ĐÚNG") + ". Câu chữ các dòng liên quan đã sửa (sua_chu).")
    w("")
    # ---- 4. khác biệt T48 -> T48b
    bt = open("E:/SageServe_results_t48b/BAC_THANG.md", encoding="utf-8").read().split("\n\n")
    w("## 4. Khác biệt T48 → T48b (bậc thang trên `lt`, D47)")
    w("")
    w("Bậc 0 = T48 (`t48_d40/lt`), bậc 1 = + router `prompt1`, bậc 2 = + LT-UA E (= T48b `lt`). Bloom và Llama-2 (đầy đủ: `E:/SageServe_results_t48b/BAC_THANG.md`, script `experiments/t48b/bac_thang_t48b.py`):")
    w("")
    w("\n".join(l for l in bt[0].splitlines() if not re.search(r"llama3\.[12]", l) or "lt_ua | llama3.2" in l))
    w("")
    w(bt[1])
    w("")
    w(f"Dự đoán ghi trước (D47): P1 Reactive, LT-I, LT-U TRÙNG bậc 1 – đúng; P2 sự kiện LT-UA 3B giảm ≥ 80% – đúng; P3 IH 3B LT-UA cách LT-U ≤ 5 IH – đúng; P4 Bloom, Llama-2 LT-UA |ΔIH| ≤ 1% và TTFT P95 ±5% – **sai** ở Llama-2 (cơ chế: mục 6). Để so, nhiễu theo seed của chính bậc 2 (D48; bậc 1 chỉ có một seed): {d48_chu(G, 'IH Llama-2', ['lt_ua'])}; {d48_chu(G, 'TTFT P95 Llama-2', ['lt_ua'])} s. P4 vẫn ghi sai theo luật ghi trước.")
    w("")
    w("**Các họ khác (không có bậc thang riêng, suy ra):** với `lt`, `prompt1` đổi Reactive, LT-I, LT-U và LT-UA; E chỉ đổi LT-UA. Suy rộng: ở mọi họ, khác biệt T48 → T48b của Reactive, LT-I, LT-U là do `prompt1`; của LT-UA là do `prompt1` + E. Chưa đo riêng từng họ.")
    w("")
    # ---- 5. LT-UA E trên mọi họ
    J = json.load(open(f"{PT}/ltua_moi_ho.json", encoding="utf-8"))
    D = json.load(open(f"{PT}/dem_doc_lap_t48b.json", encoding="utf-8"))
    MH = [("bloom-176b", "Bloom"), ("llama2-70b", "Llama-2"), ("llama3.1-8b", "8B"), ("llama3.2-3b", "3B"), ("llama4-sub", "mô hình 5")]
    w("## 5. LT-UA (E) trên mọi họ")
    w("")
    w("Sự kiện co giãn do luật tỉ lệ LT-UA (sau giờ 0, tăng + giảm; `experiments/t48b/dem_lai.py`, qua `ltua_moi_ho.py`), T48 → T48b, và IH LT-UA − LT-U (Llama-2; tổng; bỏ giờ 0, `analyze_s4`). Cột “đếm độc lập” = `experiments/t48b/dem_doc_lap.py` (đi theo dòng LTUA_RATIO, regex) trên T48b.")
    w("")
    w("| Họ | Sự kiện T48 → T48b (Bloom / Llama-2 / 8B / 3B / mô hình 5) | Đếm độc lập T48b | IH LT-UA − LT-U Llama-2 T48 → T48b | IH LT-UA − LT-U tổng T48 → T48b |")
    w("|---|---|---|---|---|")
    lech = []
    for k in [k for k in J if k.startswith("T48b|")]:
        ho = k.split("|", 1)[1]
        a, b = J.get(f"T48|{ho}", {}), J[k]
        sk = lambda r: " / ".join(str(r.get("su_kien", {}).get(m, 0)) for m, _ in MH) if "su_kien" in r else "–"
        dl = D.get(ho)
        if dl is not None:
            dd = " / ".join(str(dl["su_kien"].get(m, 0)) for m, _ in MH)
            if dd != sk(b):
                lech.append(ho)
        else:
            dd = "–"
        ihd = lambda r, c: vn(r["ih"]["lt_ua"][c] - r["ih"]["lt_u"][c], 2) if "ih" in r else "–"
        w(f"| {ho} | {sk(a)} → {sk(b)} | {dd} | {ihd(a, 'llama2')} → {ihd(b, 'llama2')} | {ihd(a, 'tong')} → {ihd(b, 'tong')} |")
    w("")
    w(f"Đếm độc lập: {len(D)} họ, " + ("khớp hết với `dem_lai`." if not lech else f"LỆCH ở {lech}."))
    w("")
    # ---- 6. LT-UA so LT-U
    w("## 6. LT-UA so LT-U ở Llama-2 khi luật tỉ lệ không quyết định (chỉ đọc; chi tiết `docs/LTUA_VS_LTU.md`)")
    w("")
    w("- Trên `lt` T48b, luật tỉ lệ E chỉ tạo 3 sự kiện, đều ở Llama-3.2-3B; Llama-2 không có sự kiện nào, nhưng IH và TTFT P95 Llama-2 của LT-UA vẫn khác LT-U (bảng mục 4).")
    w("- Code: khi luật tỉ lệ không ra quyết định ở một endpoint, `GlobalArbiterARIMAChecking.scale()` gọi đúng `super().scale()` của LT-U (`arbiter.py:330-351`); không nơi nào khác rẽ nhánh theo chiến lược → **không phải lỗi** (không xếp loại B).")
    w("- Khác biệt Llama-2 là lan truyền gián tiếp từ 3 lần tăng máy 3B: (a) bộ sinh `random` dùng chung cho thời gian lấy lại spot (`allocator.py:25`) và chọn máy spot bị lấy lại (`region_cluster.py:107`) – hai lần lấy lại spot của 3B nhận đúng hai thời gian vốn thuộc về Llama-2 ở LT-U; (b) đầu vào ILP giờ kế tiếp khác ở ô 3B; (c) một đường lan vài giây chưa xác định từ log.")
    w("- Ở `week`, khác biệt Llama-2 còn do chính luật tỉ lệ (Llama-2 có sự kiện, mục 5).")
    w("")
    # ---- 7. D48
    w("## 7. Nhiễu theo seed (D48)")
    w("")
    if True:
        n = min(t["n"] for s in G["tom"].values() for t in s.values())
        w(f"`lt` 1 ngày, 4 chiến lược, seed 0 (= T48b `lt`) và seed 1–4 (`D:/SageServe_results/t48b_seed_nhieu`, code `421cdcd`); {n} seed mỗi chiến lược; trung bình [min–max] (`experiments/t48b/d48_nhieu.py`, analyze_s4, bỏ giờ 0).")
        w("")
        w("| Chiến lược | IH Llama-2 | IH tổng | TTFT P95 Llama-2 (s) |")
        w("|---|---|---|---|")
        for s, t in G["tom"].items():
            w(f"| {s} | " + " | ".join(f"{vn0(t[c]['tb'])} [{vn0(t[c]['min'])}–{vn0(t[c]['max'])}]" for c in ("ih_llama2", "ih_tong", "ttft_p95_llama2")) + " |")
        w("")
        w("Theo tiêu chí D48 (thứ tự chỉ khi min–max không chồng nhau):")
        for k, v in G["cap"].items():
            a, b, c = k.split("|")
            w(f"- {a} so {b}, {c}: {v}")
        w("")
        w(f"**Kết luận theo tiêu chí ghi trước:** mọi chiến lược LT tách khỏi Reactive ở cả 3 chỉ số; **LT-U ≈ LT-UA trên cả 3 chỉ số** (tương đương trong mức nhiễu), nên không viết thứ tự LT-UA/LT-U trên `lt`; LT-I tách khỏi LT-UA ở cả 3 chỉ số, khỏi LT-U ở IH tổng và TTFT P95 (IH Llama-2 tương đương). TTFT P95 đuôi dao động mạnh theo seed: LT-I {vn0(G['tom']['lt_i']['ttft_p95_llama2']['min'], 1)}–{vn0(G['tom']['lt_i']['ttft_p95_llama2']['max'], 1)} s, LT-U {vn0(G['tom']['lt_u']['ttft_p95_llama2']['min'])}–{vn0(G['tom']['lt_u']['ttft_p95_llama2']['max'])} s (Reactive {vn0(G['tom']['reactive']['ttft_p95_llama2']['min'])}–{vn0(G['tom']['reactive']['ttft_p95_llama2']['max'])} s).")
    w("")
    # ---- 8. hạn chế
    w("## 8. Hạn chế bổ sung của T48b")
    w("")
    w("1. **Bộ sinh số ngẫu nhiên dùng chung giữa các mô hình** (`allocator.py:25`, `region_cluster.py:107`): một thay đổi nhỏ ở một mô hình (vd. 3 sự kiện LT-UA ở 3B) lan sang mọi mô hình; với một seed, chênh vài phần trăm giữa LT-UA và LT-U có thể là nhiễu. Đề xuất: tách dãy ngẫu nhiên theo mô hình (chưa làm, không sửa code). Độ nhiễu chỉ đo trên `lt` (mục 7); các họ khác một seed.")
    w("2. **Một seed ngoài `lt`:** mọi họ khác (oracle, oracle_smooth, Nov, week, burst, niw, h100, scale5, sched, sens, sens2…) chạy một seed; thứ tự giữa các chiến lược LT ở các họ đó chưa đo nhiễu. Dòng đổi chấm §7.2.7 tuần dựa trên chênh 0,4–1,8 điểm của một seed.")
    w("3. **Bảng hiệu năng Llama-3.x không đo:** D46 không áp dụng (quyết định nhóm; 50/400 dòng prefill của file đo vượt trần A100, chưa rõ `prompt_time` đo gì), nên hệ số Llama-3.x vẫn suy từ Llama-2 như T48.")
    w("4. **θ Llama-3.2-3B:** nguồn không xác định (θ 8B xác định ở `3e75138`); giữ số cũ (D9, D46).")
    w("")
    w("## 9. Kiểm tra")
    w("")
    w("`python experiments/t48b/doi_chieu_t48b.py kiem RESULTS.md SENSITIVITY.md experiments/t48b/RESULTS_t48b` (cwd = repo): số trong bảng chấm tính lại từ `E:/SageServe_results_t48b/full/_phan_tich`; cụm D48 tính lại từ `d48_nhieu.json`; phần đầu này (mục 1–9) sinh lại từ nguồn và phải trùng từng ký tự. Kết quả: mục “Kiểm tra cuối”.")
    S = ["# SENSITIVITY – Pha 3 (T48b, main `421cdcd`, 03/12/2026)", "",
         "Số T48b: bản cắt `sens`, `sens2` chạy lại trên `421cdcd` (`E:/SageServe_results_t48b/full/sens`, `.../sens2`); chữ của SENSITIVITY T48 với số T48b, câu không còn đúng đã sửa chữ (cách làm như RESULTS T48b). SENSITIVITY T48 đầy đủ ở git `421cdcd`. `SENSITIVITY.csv`, `SENSITIVITY.png` sinh lại từ số T48b (03/12/2026): `python experiments/analyze_sensitivity.py E:/SageServe_t48b_view/sens --out SENSITIVITY.csv` (bản nhìn junction tới `full/sens`), rồi `plot_sensitivity.py`.", "",
         f"**Kết quả thay đổi:** thứ tự yếu tố (độ rộng khoảng cách, điểm) T48: {', '.join(f'{a} {vn0(b, 1)}' for a, b in hA)}; T48b: {', '.join(f'{a} {vn0(b, 1)}' for a, b in hB)}. θ vẫn chi phối; mức tải không còn đứng thứ hai. sens2: ngoài cửa sổ LT-UA lại trùng LT-U, tắt luật giảm không đổi kết quả (điều kiện v2.1 đúng trở lại). Bản cắt H100 vẫn hơn A100."]
    return "\n".join(L) + "\n", "\n".join(S) + "\n", {"doi": doi, "lech": lech}


if __name__ == "__main__":
    RB, SB, NH, OR, OS_ = sys.argv[1:6]
    nh = json.load(open(NH, encoding="utf-8"))
    hr, hs, info = dung(RB, SB, nh["thay_doi"], nh["v21"], nh["mo_ta"])
    open(OR, "w", encoding="utf-8").write(hr)
    open(OS_, "w", encoding="utf-8").write(hs)
    print("đổi chấm:", info["doi"], "| BOUND thay đổi:", len(nh["thay_doi"]), "| lệch đếm:", info["lech"])
