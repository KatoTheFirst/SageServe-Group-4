"""Sửa CHỮ của bản số T48b (đầu ra doi_chieu_t48b.py viet) ở những câu không còn đúng trên số T48b, rồi gắn phần đầu (dau_t48b).
Luật (để doi_chieu_t48b vẫn kiểm được bản cuối):
  - mỗi chỗ sửa khớp đúng 1 lần trong tệp;
  - nếu chỗ sửa nằm trong một đoạn claim (.doan.json) thì dãy số trước/sau phải TRÙNG HỆT (chỉ đổi chữ; số theo cách tách của
    doi_chieu: số dính sau chữ cái như "D48", "T48b", "Llama-2" không tính), đoạn claim được sửa theo; trừ khi có tên claim
    (CLAIM_THAY trong doi_chieu_t48b, được duyệt);
  - không chỗ sửa nào cắt ngang một đoạn claim hay chuỗi THAY_CHU (giao một phần) → dừng;
  - kiểu "+" (chèn sau mốc): chỉ chèn, điểm chèn không được nằm trong đoạn claim; cụm D48 chèn vào được kiểm ở doi_chieu_t48b (e).
Dùng (cwd = thư mục chứa bản số): python sua_chu.py <RES số> <SEN số> <RES ra> <SEN ra> <đầu RES.md> <đầu SEN.md>"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dau_t48b import NHIEU, d48_chu, nap_d48  # noqa: E402

RS, SS, RO, SO_, HR, HS = sys.argv[1:7]
SO = r"(?<![\w.,−+-])(?:[−+-]?\d{1,3}(?:\.\d{3})+(?:,\d+)?|[−+-]?\d+(?:,\d+)?)"
so = lambda s: re.findall(SO, s)
assert so("D48 T48b Llama-2 cả 3 chỉ số, −1,5%") == ["3", "−1,5"]
G = nap_d48()
T3 = lambda sts: d48_chu(G, "TTFT P95 Llama-2", sts) + " s"
A4, A3, AUUA, AI, ARU = T3(["reactive", "lt_i", "lt_u", "lt_ua"]), T3(["lt_i", "lt_u", "lt_ua"]), T3(["reactive", "lt_u", "lt_ua"]), T3(["lt_i"]), T3(["reactive", "lt_u"])
KIEM_CUOI = """- **Kiểm tái lập T48b (03/12/2026):** chạy lại `lt/lt_ua` (trên `421cdcd`, so với bài bậc 2 chạy trên `ff29fe6`) và `s4/unified` cùng override, chỉ đổi `output_dir`. `compare_runs.py` cho TRÙNG cả 2 bài (2040 và 696 file, 0 khác biệt; `lt_ua` khác cấu hình chỉ ở `CODE_COMMIT`).
- **Đối chiếu số tự động T48b:** `python experiments/t48b/doi_chieu_t48b.py kiem RESULTS.md SENSITIVITY.md experiments/t48b/RESULTS_t48b` (bảng phân tích `E:/SageServe_results_t48b/full/_phan_tich`, sinh bằng `experiments/t48/sinh_phan_tich.py`) in: (a) lỗi số: 755 số và điều kiện, 0 sai; (b) kết quả thay đổi: đúng 2 điều kiện BOUND của doi_chieu T48 sai trên T48b (Bloom ≤ +5%; niw: xu hướng 9:1 > 1:1 không lặp lại), giữ nguyên điều kiện, chữ hai dòng liên quan ghi rõ; (c) 7 điều kiện v2.1: 3/7 đúng (chỉ báo); (d) 9 điều kiện mô tả T48: 4/9 đúng (chỉ báo, mục 3 đầu file); (e) cụm D48: 10 cụm, 0 sai; (f) phần đầu (mục 1–9) sinh lại trùng từng ký tự.
- **Kiểm chéo độc lập T48b:** 10 số chính chốt trước khi tính, tính lại chỉ bằng module `csv` và numpy (`experiments/t48b/kiem_cheo_10_so_t48b.py`, không dùng analyze_s4, doi_chieu, pandas): 10/10 khớp.
- **Chấm lại T48b:** `experiments/t48b/cham_lai.py` mã hóa luật chấm cũ theo từng dòng; trên ô T48 tái tạo đúng 25/25 chấm; trên T48b chỉ đổi dòng §7.2.7 tuần (½ → ✘).
- **Đếm lại sự kiện LT-UA:** `experiments/t48b/dem_doc_lap.py` (regex theo dòng LTUA_RATIO) khớp `dem_lai.py` ở 29/29 họ.
- **pytest T48b:** `pytest` toàn bộ trên worktree `E:/SageServe_wt_t48b` (`421cdcd`, cây sạch, 03/12/2026): 197 passed, 0 lỗi (bản ghi `E:/SageServe_results_t48b/kiem/pytest_421cdcd.txt`).
- **Cấu hình hiệu lực mọi bài T48b:** `experiments/t48b/kiem_cau_hinh_t48b.py` đọc `.hydra/config.yaml` và `sage_env.txt`: 93/93 bài đúng `router.token_count = prompt1`, `ltua.ratio_mode = e` (bài LT-UA), `CODE_COMMIT` `421cdcd` (4 bài `lt` dùng lại: `ff29fe6`), 0 sai.
- **Số đếm ở mục này và mục "Chạy":** `doi_chieu_t48b.py kiem` nhóm (g) tính lại từ `INDEX.csv`, `_hang_t48b.log`, `runner_log.txt` và bản ghi các phép kiểm ở `E:/SageServe_results_t48b/kiem/`.
"""

RW = [
    # --- RESULTS: bảng chấm ---
    ("R", "Kết quả thay đổi so với v2.1: TTFT P95 Nov oracle của ba chiến lược không còn bằng nhau (v2.1 cùng 3,02 s).",
          "Kết quả so với v2.1: TTFT P95 Nov oracle của ba chiến lược lại bằng nhau (v2.1 cùng 3,02 s), nhưng mức giảm so với Reactive vẫn khác điều kiện cũ."),
    ("R", "tổng LT-I 12,9 ≥ LT-U 7,1 ≥ LT-UA 7,2%.",
          "tổng LT-I 12,9, LT-U 7,1, LT-UA 7,2% (tổng: LT-I tách được khỏi nhiễu; LT-UA và LT-U tương đương trong mức nhiễu, xem cuối ô)."),
    # D48 (người dùng duyệt 03/12): thứ tự LT-U/LT-UA trên lt → tương đương trong mức nhiễu; đuôi độ trễ lt kèm D48
    ("R", "(LT-UA và LT-U đảo chỗ, cách 0,84 điểm; cả ba cách nhau ≤ 1,30 điểm)",
          "(LT-UA và LT-U đảo chỗ, cách 0,84 điểm, nhưng tương đương trong mức nhiễu, xem cuối ô; cả ba cách nhau ≤ 1,30 điểm)"),
    ("R", "½ (oracle trace chính ngược; ARIMA trace chính LT-UA/LT-U đảo)", "½ (oracle trace chính ngược; ARIMA trace chính LT-UA/LT-U đảo, nhưng tương đương trong mức nhiễu theo D48)"),
    ("R", "Nov oracle −2,2 / −4,4 / −3,6%)", f". Trên `lt` ARIMA (số ở trên là seed 0), LT-U và LT-UA {NHIEU}; {A3}", "+"),
    ("R", "(v2: Reactive 356,25, tiết kiệm −14,0 / −13,8 / −14,0%; v2.1 ở cột v2.1)", f". Đuôi độ trễ trên `lt` (số ở trên là seed 0): {A3}", "+"),
    ("R", "**TTFT P95 2,60 → 10,16 / 9,11 s**", f"; LT-U và LT-UA {NHIEU}; {AUUA}", "+"),
    ("R", "đuôi tăng từ PR #8, xem mục \"Khác biệt v2.1 → T48\")", f"; seed 0 ở trên, {AI}", "+"),
    ("R", "tổng 1797,25 (−0,6%)", f"; TTFT P95 ở trên là seed 0, {ARU}", "+"),
    ("R", "độ trễ xấu đi (TTFT P95 10,2–74 s, so với 2,60 s)", f"; trên `lt`, LT-U và LT-UA {NHIEU}, LT-I tách khỏi LT-UA; {A4}", "+"),
    # câu "Riêng LT-UA …" chứa trọn một đoạn claim bắt đầu ở "LT-UA giảm giữa giờ": sửa trước / trong / sau đoạn claim
    ("R", ". Riêng ", ". Nay LT-UA trùng LT-U: "),
    ("R", "tổng IH cao hơn Reactive −0,6%", "tổng IH so với Reactive −0,6%"),
    ("R", "): khả dĩ do D38 (tăng thêm giữa giờ khi tải vượt xa dự báo, rồi luật giảm bớt lại); suy theo bậc thang `lt` (1 → 1b chỉ LT-UA đổi), chưa đo riêng trên oracle.",
          "). Phần tốn hơn Reactive của bản trước (khả dĩ do D38: tăng thêm giữa giờ khi tải vượt xa dự báo, rồi luật giảm bớt lại; suy theo bậc thang `lt` 1 → 1b) không còn, vì với cách so E luật tỉ lệ không tạo sự kiện nào trên oracle trace chính (mục LT-UA (E) ở đầu file)."),
    # đổi SỐ trong đoạn claim (người dùng duyệt 03/12): dải tiết kiệm Llama-2 ARIMA LT-I/LT-U/LT-UA; kiem tính lại từ sv() (CLAIM_THAY trong viet_t48b.py)
    ("R", "LT tiết kiệm Llama-2 −20 đến −21% trên trace chính", "LT tiết kiệm Llama-2 −19,5 đến −20,8% trên trace chính", "dai_lt_arima"),
    ("R", "T48: thứ tự của bài báo đúng ở", "T48b: thứ tự của bài báo đúng ở"),
    ("R", "nhưng đổi chỗ: trace chính ARIMA nay trượt (LT-UA và LT-U đảo), Nov oracle nay đạt",
          f"nhưng đổi chỗ: trace chính ARIMA nay tính là trượt vì LT-UA và LT-U đảo, song phần LT-UA/LT-U trên `lt` {NHIEU}, nên lần trượt này không phân biệt được với nhiễu (các cấu hình khác chưa đo nhiễu); Nov oracle nay đạt"),
    # §7.2.6 sched (sửa 03/12 sau khi rà chữ): T48b EDF IW-F 34,0 < PF 34,1, IW-N PF 3,3 > EDF 3,2 → như v2.1
    ("R", "EDF không còn thấp nhất ở IW-F (v2.1 thấp nhất; T48 PF thấp nhất)", "EDF lại thấp nhất ở IW-F (như v2.1; T48: PF thấp nhất)"),
    ("R", "IW-F 34,1% (thấp nhất); IW-N 3,3% (cao hơn FCFS 2,5% và DPA 2,0%, thấp hơn EDF 3,2%)",
          "IW-F 34,1% (không thấp nhất, EDF thấp hơn); IW-N 3,3% (cao hơn FCFS 2,5%, DPA 2,0% và EDF 3,2%)"),
    ("R", "Kết quả thay đổi so với v2.1: v2.1 EDF thấp nhất ở IW-F và PF cao nhất ở IW-N; T48 PF thấp nhất ở IW-F, EDF cao nhất ở IW-N",
          "Kết quả so với v2.1: như v2.1, EDF thấp nhất ở IW-F và PF cao nhất ở IW-N (T48: PF thấp nhất ở IW-F, EDF cao nhất ở IW-N)"),
    # --- meta T48 → T48b (bản áp vào RESULTS.md)
    ("R", '**T48 (25/11/2026):** số trong bảng là số T48; cột "v2.1" giữ chấm, loại và số chính của RESULTS v2.1 (8–11/11/2026) để so (bản v2.1 đầy đủ trong git history). Dòng đổi chấm ghi **(đổi chấm)**; câu ghi "kết quả thay đổi so với v2.1" là chỗ một điều kiện đã kiểm ở v2.1 không còn đúng trên T48. Giải thích khác biệt theo bậc thang: mục "Khác biệt v2.1 → T48".',
          '**T48b (03/12/2026):** số trong bảng là số T48b; cột "v2.1" giữ chấm, loại và số chính của RESULTS v2.1 (8–11/11/2026) để so như ở T48 (bản v2.1 đầy đủ trong git history); số T48 để so ở bảng chính đầu file, RESULTS T48 đầy đủ ở git `421cdcd`. Dòng đổi chấm ghi **(đổi chấm)**; câu ghi "kết quả thay đổi so với v2.1" là chỗ một điều kiện đã kiểm ở v2.1 không còn đúng trên T48b. Giải thích khác biệt: mục 4 đầu file (T48 → T48b) và mục "Khác biệt v2.1 → T48".'),
    ("R", "(máy nhóm, T48: `D:/SageServe_results/t48m`; bài `lt` dùng lại `D:/SageServe_results/t48_d40` (cc0659d, code mô phỏng trùng a5d1967); `sens`, `sens2` và `kiem_s4` ở `E:/SageServe_results_t48m…`; phân tích đọc qua bản nhìn junction `E:/SageServe_t48_view` theo bố cục v2.1)",
          "(máy nhóm, T48b: `E:/SageServe_results_t48b/full`; bài `lt` dùng lại 4 bài bậc 2 `E:/SageServe_results_t48b/t48b_bac2` (D47); D48 seed 1–4 ở `D:/SageServe_results/t48b_seed_nhieu`; phân tích đọc qua bản nhìn junction `E:/SageServe_t48b_view` theo bố cục v2.1, dựng bằng `experiments/t48b/dung_view.py`. T48: `D:/SageServe_results/t48m`, bản nhìn `E:/SageServe_t48_view`)"),
    ("R", "**T48:** mọi số chạy lại trên main `a5d1967`",
          "**T48b:** mọi số chạy lại trên main `421cdcd` (code mô phỏng trùng `ff29fe6`; `CODE_COMMIT` trong `sage_env.txt` của từng bài), tức T48 cộng router `prompt1` (D41) và LT-UA phương án E (D45); không áp D46. **T48** chạy trên main `a5d1967`"),
    ("R", "Mỗi thí nghiệm chạy một lần, mô phỏng tất định", "Mỗi thí nghiệm chạy một lần (một seed; riêng `lt` có thêm seed 1–4 ở D48), mô phỏng tất định"),
    ("R", "(điều phối `t48m_hang.py`, worktree ghim a5d1967). T48 chạy trên laptop 12 nhân",
          "(T48b: chạy tuần tự theo 17 đợt (14 họ mới, `lt` dùng lại, 2 đợt kiểm tái lập) trên worktree ghim `421cdcd`: 87 bài mới, 4 bài `lt` dùng lại bậc 2, 2 bài kiểm tái lập; 01/12 22:55 → 03/12 07:31; đợt oracle: 12 bài ghi xong kết quả 01/12 23:29 → 02/12 01:21; lần kiểm lúc 06:30 02/12 báo nhầm 12 bài chưa xong, lần quét lại 06:40 ghi 12/12 “đã có”, không chạy lại. T48: điều phối `t48m_hang.py`, worktree ghim a5d1967). T48 chạy trên laptop 12 nhân"),
    ("R", "đặt `R=E:/SageServe_t48_view` (bản nhìn T48 theo bố cục v2.1), `O=$R`; mọi bảng sinh lại bằng `experiments/t48/sinh_phan_tich.py`",
          "đặt `R=E:/SageServe_t48b_view` (bản nhìn T48b theo bố cục v2.1), `O=$R`; mọi bảng sinh lại bằng `experiments/t48/sinh_phan_tich.py` (T48b: ra `E:/SageServe_results_t48b/full/_phan_tich`)"),
    ("R", "| Kết quả nhóm (T48) |", "| Kết quả nhóm (T48b) |"),
    ("R", "**T48, đủ 18 cấu hình:", "**T48b, đủ 18 cấu hình:"),
    ("R", "Kiểm mức tải bên phải chạy lại ở T48 (`s4load`)", "Kiểm mức tải bên phải chạy lại ở T48, và lại ở bản này (`s4load`)"),
    ("R", "(nguyên nhân khả dĩ, không khẳng định; số T48):**", "(nguyên nhân khả dĩ, không khẳng định; số T48b):**"),
    ("R", "T48, Reactive / LT-I / LT-U / LT-UA: ", "T48b, Reactive / LT-I / LT-U / LT-UA: "),
    ("R", "(`S4 niw1`, `niw_done`; số T48)", "(`S4 niw1`, `niw_done`; số T48b)"),
    ("R", "**Chưa chạy lại ở T48:** β, `reactive_literal` (Table 1 theo mức tải §4 đã chạy lại ở T48)", "**Chưa chạy lại ở T48, T48b:** β, `reactive_literal` (Table 1 theo mức tải §4 đã chạy lại ở T48 và T48b)"),
    ("R", "(D18, D23; chạy lại ở T48, kết luận như số v2)", "(D18, D23; chạy lại ở T48 và T48b, kết luận như số v2)"),
    ("R", "(Table 1 chạy lại ở T48; β là số v2", "(Table 1 chạy lại ở T48 và T48b; β là số v2"),
    ("R", "(ARIMA-60, bỏ giờ 0, code main `a5d1967`)", "(ARIMA-60, bỏ giờ 0, code main `421cdcd`)"),
    ("R", "- Reactive không dùng θ: `compare_runs.py $R/lt/reactive $R/theta177/reactive` cho TRÙNG (2040 file, 0 khác biệt; cấu hình khác `global_arbiter.theta_file` và `CODE_COMMIT`: bài `lt` chạy trên cc0659d, cùng code mô phỏng).",
          f"- Hàng θ repo là `lt` T48b (seed 0); {A4}.\n- Reactive không dùng θ: ở T48b, `summary/` của `$R/lt/reactive` và `$R/theta177/reactive` trùng 24/24 tệp (so từng byte); `detailed/` của bài theta177 đã xóa khi làm gọn dung lượng nên `compare_runs.py` báo KHÁC vì thiếu tệp; cấu hình hiệu lực khác `global_arbiter.theta_file` và `CODE_COMMIT` (bài `lt` chạy trên `ff29fe6`, cùng code mô phỏng). T48: `compare_runs.py` cho TRÙNG (2040 file, 0 khác biệt)."),
    ("R", "Bloom ≤ +5% ở mọi chỉ số", "Bloom không còn ≤ +5% ở mọi chỉ số (kết quả thay đổi)"),
    ("R", "Cả ba đúng hướng; chỉ LT-U đạt biên độ.", "Cả ba đúng hướng; LT-U và LT-UA đạt biên độ, LT-I không."),
    ("R", "(LT-UA thua LT-U ở burst 3, như v2; v2.1 thắng)", "(LT-UA thắng LT-U ở burst 3; v2 thua, v2.1 thắng)"),
    ("R", "ngoài cửa sổ LT-UA không còn trùng LT-U mà kém hơn (66,72% so với 66,72%; v2.1 trùng)",
          "ngoài cửa sổ LT-UA lại trùng LT-U (66,72% so với 66,72%; v2.1 trùng)"),
    ("R", "½ **(đổi chấm, v2.1 ✘)**", "✘ **(đổi chấm: T48 ½; v2.1 ✘)**; khoảng cách 0,4–1,8 điểm, có thể nằm trong mức nhiễu một seed (D48 đo nhiễu trên `lt` 1 ngày; `week` chưa đo nhiễu)"),
    ("R", "Đọc như v2 (khoảng cách ngày thường nhỏ hơn cuối tuần) thì T48 đúng trở lại (v2.1 ngược).",
          "Đọc như v2 (khoảng cách ngày thường nhỏ hơn cuối tuần) thì T48b lại ngược (v2.1 ngược)."),
    ("R", "T48 ngược chiều đó: chỉ đạt một phần.", "T48b ngược chiều đó, và khoảng cách cũng ngược: không đạt."),
    ("R", "(LT-UA hơn LT-U 0,00 điểm)", "(LT-UA bằng LT-U, cách 0,00 điểm)"),
    ("R", "v2.1 LT-U = LT-UA 30,47%, T48 khác nhau", "v2.1 LT-U = LT-UA 30,47%, T48 khác nhau; nay bằng nhau trở lại"),
    ("R", "Bản cắt A100 16,8% nay cao hơn H100 19,1% một chút (v2.1: 17,3% so với 18,6%)",
          "Bản cắt A100 16,8% nay thấp hơn H100 19,1% (như v2.1: 17,3% so với 18,6%)"),
    ("R", "Xu hướng 9:1 > 1:1 của bài báo không lặp lại ", "Xu hướng 9:1 > 1:1 của bài báo nay lặp lại (kết quả thay đổi) "),
    ("R", "(LT-UA 9:1 tiết kiệm ít hơn 1:1 khoảng −2,4 điểm)", "(LT-UA 9:1 tiết kiệm nhiều hơn 1:1; chênh có dấu −2,4 điểm)"),
    # --- RESULTS: phần chữ ---
    ("R", "## Kiểm tra cuối\n\n", KIEM_CUOI, "+"),
    ("R", "12/24 giờ thiếu máy so với oracle cùng chiến lược (như nhau ở cả ba chiến lược)",
          "12/24 giờ thiếu máy so với oracle cùng chiến lược (LT-U và LT-UA; LT-I khác, xem đầu file)"),
    ("R", "(4) LT-UA sau D38 dùng nhiều instance-hours hơn Reactive với dự báo oracle, chưa có bậc thang oracle để xác nhận nguyên nhân;",
          "(4) [đã hết ở T48b] LT-UA sau D38 dùng nhiều instance-hours hơn Reactive với dự báo oracle; với cách so E, LT-UA oracle trùng LT-U;"),
    # --- SENSITIVITY ---
    ("S", "Số T48 (main a5d1967, 25/11/2026); số v2.1 ghi trong ngoặc ở phần chữ, bảng v2.1 đầy đủ trong git history của file này.",
          "Số T48b (main `421cdcd`, 03/12/2026); số v2.1 ghi trong ngoặc ở phần chữ, bảng v2.1 và T48 đầy đủ trong git history của file này."),
    ("S", "**Số T48** (main `a5d1967`; kết quả ở `E:/SageServe_results_t48m/sens`, `.../sens2`,",
          "**Số T48b** (main `421cdcd`; kết quả ở `E:/SageServe_results_t48b/full/sens`, `.../sens2`; T48: main `a5d1967`, `E:/SageServe_results_t48m/sens*`,"),
    ("S", "`python experiments/analyze_sensitivity.py E:/SageServe_results_t48m/sens --out SENSITIVITY.csv`", "`python experiments/analyze_sensitivity.py E:/SageServe_t48b_view/sens --out SENSITIVITY.csv` (T48b; T48: `E:/SageServe_results_t48m/sens`)"),
    ("S", "**Burst.** Kết quả ở `E:/SageServe_results_t48m/sens2`.", "**Burst.** Kết quả T48b ở `E:/SageServe_results_t48b/full/sens2` (T48: `E:/SageServe_results_t48m/sens2`)."),
    ("S", "Yếu tố đứng thứ hai nay là mức tải (2,9 điểm; ×0,5 cho 19,7%)",
          "Mức tải nay chỉ đứng thứ tư (2,9 điểm; ×0,5 cho 19,7%), sau dao động phút và ε"),
    ("S", "Hai yếu tố tiếp theo:", "Các yếu tố đứng sau θ:"),
    ("S", "Ở T48, thời gian khởi động", "Ở T48b, thời gian khởi động"),
    ("S", "**Đổi so với v2.1 (T48):**", "**Đổi so với v2.1 (T48b):**"),
    ("S", "Ở các mức làm Reactive tăng giờ máy mạnh nhất (khởi động dài, phút phẳng/gai), Reactive T48 tăng ít hơn v2.1", "Ở các mức khởi động dài và phút phẳng/gai (ở v2.1 là các mức làm Reactive tăng giờ máy mạnh nhất; ở T48b Reactive khởi động 1200 s còn thấp hơn gốc), khoảng cách T48b nhỏ hơn v2.1"),
    ("S", "Khoảng cách ở tải ×0,5 giảm mạnh, khả dĩ do sàn 2 instance mỗi endpoint trong mục tiêu ILP (D39) giữ LT-UA ở sàn khi tải thấp.",
          "Khoảng cách ở tải ×0,5 nay không còn giảm (T48 giảm mạnh, giải thích khả dĩ khi đó: sàn 2 instance mỗi endpoint trong mục tiêu ILP (D39))."),
    ("S", "Khi burst nằm ngoài, LT-UA không còn trùng LT-U (v2, v2.1: trùng) mà vi phạm Llama-2 nhiều hơn (bảng); khả dĩ do D38 (LT-UA tăng thêm khi tải vượt xa dự báo, cả ngoài cửa sổ 20 phút cuối giờ); suy theo bậc thang `lt`, chưa đo riêng.",
          "Khi burst nằm ngoài, LT-UA lại trùng LT-U như v2, v2.1 (bảng); bản trước khác, khả dĩ do D38 (LT-UA tăng thêm khi tải vượt xa dự báo, cả ngoài cửa sổ 20 phút cuối giờ), nay cách so E chỉ áp trong cửa sổ."),
    ("S", "Tắt luật ≤ 0,5× nay đổi kết quả chút ít", "Tắt luật ≤ 0,5× nay không đổi kết quả"),
    ("S", "A100 nay hơn H100 −2,3 điểm (v2.1:", "A100 nay kém H100 (chênh có dấu −2,3 điểm), như v2.1 ("),
    ("R", "660 số trong RESULTS.md và `output/SO_DOI_V21.md` tính lại", "660 số trong RESULTS.md và bảng số đổi `SO_DOI_V21.md` (của phiên chạy lại v2.1, ngoài repo) tính lại"),
    # --- sửa sau đọc soát độc lập (agent riêng, 03/12/2026) ---
    ("R", "biên độ bài báo chỉ đạt ở những cấu hình làm xấu độ trễ (ARIMA, oracle_smooth Nov)",
          "biên độ bài báo đạt ở những cấu hình làm xấu độ trễ (ARIMA, oracle_smooth Nov), và cả ở hai cấu hình giữ độ trễ: oracle_smooth trace chính (cả ba chiến lược) và Nov oracle (chỉ LT-U)"),
    ("R", "T48: vi phạm IW Llama-2 cả ngày LT-UA", "T48b: vi phạm IW Llama-2 cả ngày LT-UA"),
    ("R", "`week` T48, khối 3 h", "`week` T48b, khối 3 h"),
    ("R", "(TTFT P95 Llama-2 10,2–74 s)", "(TTFT P95 Llama-2 9,1–74 s)", "dai_ttft_lt"),
    ("R", "độ trễ xấu đi (TTFT P95 10,2–74 s, so với 2,60 s)", "độ trễ xấu đi (TTFT P95 9,1–74 s, so với 2,60 s)", "dai_ttft_lt_r"),
    ("R", "nên LT-I với oracle chuyển từ tốn hơn sang tiết kiệm hơn Reactive một chút", "nên LT-I với oracle chuyển từ tốn hơn sang tiết kiệm hơn Reactive một chút (xét mô hình của dòng này; tổng các mô hình vẫn tốn hơn)"),
    ("R", "cho Bloom 21.486 s", "cho Bloom 20.753 s (T48: 21.486 s)"),
    ("R", "ngày thường +0,00 s (P95 gộp), +0,02 s (trung vị khối); cuối tuần −0,01 s, +0,00 s", "ngày thường −0,00 s (P95 gộp), +0,03 s (trung vị khối); cuối tuần −0,01 s, +0,00 s", "hieu_f16b"),
    ("R", "(v2.1 ngược). Nhưng cuối tuần LT-U", "(v2.1 ngược). Ngoài ra, cuối tuần LT-U"),
    ("S", "dao động 21,6 điểm, gần gấp 3 yếu tố đứng sau", "dao động 21,6 điểm, hơn gấp 3 yếu tố đứng sau"),
    ("S", "LT-UA gần như không đổi (167,00 → 163,00)", "LT-UA đổi cùng cỡ nhưng ngược chiều (167,00 → 163,00)"),
]

raw = {"R": open(RS, encoding="utf-8", newline="").read(), "S": open(SS, encoding="utf-8", newline="").read()}
EOL = {k: "\r\n" if "\r\n" in v else "\n" for k, v in raw.items()}       # giữ kiểu xuống dòng của tệp gốc (RESULTS.md: CRLF)
texts = {k: v.replace("\r\n", "\n") for k, v in raw.items()}
doan = json.load(open(RS + ".doan.json", encoding="utf-8"))
thaychu = json.load(open(RS + ".thaychu.json", encoding="utf-8"))
log, thay, loi = [], {}, []
for k, old, new, *claim in RW:
    t = texts[k]
    assert t.count(old) == 1, f"khớp {t.count(old)} lần: {old[:80]}"
    a = t.index(old); b = a + len(old)
    if claim == ["+"]:                                   # chèn sau mốc: điểm chèn b không được nằm hẳn trong đoạn claim
        for s in [x for x in doan if not x.startswith("[mô tả") and len(x) > 3] + thaychu:
            i = t.find(s)
            while i >= 0:
                if i < b < i + len(s):
                    loi.append(f"điểm chèn nằm trong đoạn claim: {s[:80]} | sau {old[:60]}")
                i = t.find(s, i + 1)
        texts[k] = t[:b] + new + t[b:]
        log.append(f"{k} [chèn] sau {old[:70]}")
        continue
    for s in [x for x in doan if not x.startswith("[mô tả") and len(x) > 3] + thaychu:
        i = t.find(s)
        while i >= 0:
            j = i + len(s)
            giao = i < b and a < j
            if giao and not (i <= a and b <= j):
                loi.append(f"cắt ngang đoạn claim/THAY_CHU: {s[:80]} | {old[:60]}")
            i = t.find(s, i + 1)
    trong = [n for n, s in enumerate(doan) if old in s]
    if trong:
        if claim:                                      # đổi số có chủ đích: đoạn claim phải đúng bằng old, kiem tính giá trị mới
            assert [doan[n] for n in trong] == [old], f"claim thay phải trùng nguyên đoạn: {old[:60]}"
            thay[trong[0]] = claim[0]
        else:
            assert so(old) == so(new), f"đổi dãy số trong đoạn claim: {so(old)} → {so(new)} | {old[:60]}"
        for n in trong:
            doan[n] = doan[n].replace(old, new)
    else:
        assert not claim, f"claim thay không nằm trong đoạn claim nào: {old[:60]}"
    texts[k] = t.replace(old, new)
    log.append(f"{k} {'[trong claim #' + ','.join(map(str, trong)) + ']' if trong else '[ngoài claim]'} {old[:70]}")
if loi:
    raise SystemExit(chr(10).join(["LỖI sửa chữ:"] + loi))
assert not any(x in texts["R"] + texts["S"] for x in ("tổng LT-I 12,9 ≥ LT-U 7,1 ≥",))
for k, h, out in (("R", HR, RO), ("S", HS, SO_)):
    t = texts[k]
    dau = open(h, encoding="utf-8").read().rstrip("\n") + "\n\n---\n\n"
    first, rest = t.split("\n", 1)                       # bỏ tiêu đề T48 (phần đầu có tiêu đề T48b)
    assert first.startswith("# "), first
    open(out, "w", encoding="utf-8", newline=EOL[k]).write(dau + ("## Bảng chấm và phân tích (số T48b)\n" if k == "R" else "## Chi tiết (số T48b)\n") + rest)
json.dump(doan, open(RO + ".doan.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
json.dump(thaychu, open(RO + ".thaychu.json", "w", encoding="utf-8"), ensure_ascii=False)
json.dump(thay, open(RO + ".claim_thay.json", "w", encoding="utf-8"), ensure_ascii=False)       # {chỉ số đoạn: tên claim}
print(f"{len(RW)} chỗ sửa chữ:")
print("\n".join(log))
