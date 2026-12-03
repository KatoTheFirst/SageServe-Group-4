# Nhóm A – khép các việc còn lại (chỉ đọc + thủ tục, không chạy mô phỏng mới)

Bắt đầu 01/12/2026. Mọi số qua script kiểm, chạy bằng `experiments/chay_phan_tich.py`: `du_kien_muc1.py` (mục 1), `phan_tich_ltua.py` (mục 2) → `D:/SageServe_results/thay_gop_y/nhom_a/{muc1,ltua}.json`; `kiem_nhom_a.py` đối chiếu số trong file này (kèm tính lại độc lập IH từ `memory/` và đếm SCALE_EVENT): **102 số, 0 sai**; mục 4–5, D44, C_theta: `kiem_oracle_ltua.py`, `du_kien_muc_llama3.py` → `kiem_nhom_a2.py`: **97 số, 0 sai**.

## 1. Nguồn của bảng hiệu năng và θ = 177

**a. `data/perf_model_4models.csv`**
- Dòng Bloom-176B và Llama-2-70B (315 + 945 = 1260 dòng, 3 loại phần cứng) trùng 1260/1260 với `data/perf_model.csv` của repo gốc `shashwatj07/SageServe` commit `635bcbd` ("initial commit", 13/10/2025): 1256 dòng trùng từng byte, 4 dòng lệch ở chữ số cuối của `prompt_time` (lệch tương đối ≤ 3e-16, do ghi lại CSV). **Đính chính** `C_theta.md` mục 2 ("1616/1620 dòng trùng, 4 dòng khác ở cột công suất"): sai số dòng và sai cột.
- `635bcbd:data/perf_model.csv` trùng từng byte (sha256 `dbbe505d…bf41`) với `data/perf_model.csv` của **SplitwiseSim** (`github.com/Mutinifni/splitwise-sim`, commit cuối của file `3780880`, người commit Pratyush Patel – tác giả đầu của bài Splitwise [35] – 30/03/2024; bản tải về và URL ở `D:/SageServe_results/thay_gop_y/nhom_a/splitwise_sim/`). README của SplitwiseSim, mục "Performance Model": "`performance_model=db`: This model uses extensive profiling data from the DGX-A100 and DGX-H100 machines … The associated raw data can be found in `data/perf-model.csv`." README không nói đây là số đo dùng trong bài báo Splitwise [35] (chỉ nói "profiling data"). Repo gốc SageServe là bản kế thừa SplitwiseSim (`635bcbd:README.md:18` "SplitwiseSim takes in a hierarchical set of YAML configuration files…"); README repo gốc không ghi nguồn bảng.
- Llama-3.1-8B và Llama-3.2-3B trong bảng của nhóm = Llama-2 × hằng số (8B: `prompt_time` × 0,25, `token_time` × 0,3; 3B: × 0,1 và × 0,15; `e2e_time` × 1), thêm ở `5bc0fc8` (25/10/2026), không ghi nguồn.
- **Repo gốc CÓ số đo Llama-3.x riêng mà bảng của nhóm không dùng:** `635bcbd:data/Llama-3.1-8B-tp-2.csv`, `-tp-4.csv`, `Llama-3.2-3B-tp-2.csv`, `-tp-4.csv` (mỗi file 100 dòng, phần cứng `a100-80gb`, công suất ghi 0) và notebook `635bcbd:notebooks/combine_perf_model.ipynb` ghép chúng với `perf_model.csv` thành `data/perf_model_4_models.csv` (đổi tên mô hình thành A/B/C/D, `tensor_parallel` × 2); cấu hình mặc định repo gốc trỏ vào file này (`635bcbd:configs/performance_model/db.yaml`: `db_path: data/perf_model_4_models.csv`). Hai bộ số khác cách ghi: trong file Llama-3.x, `prompt_time` lớn nhất 0,33–0,69 và `e2e_time` ≈ `prompt_time` + `token_time` (lệch ≤ 0,03) – khả dĩ là giây và `token_time` là tổng thời gian sinh; trong `perf_model.csv`, `prompt_time` cỡ 196 (Llama-2, prompt 512, batch 1) – khả dĩ là ms. Notebook ghép không đổi đơn vị. Vì sao `5bc0fc8` không dùng các file này: không tìm thấy ghi chép.

**b. Bài báo, simulator và cách lấy hiệu năng** (trang 15, §7.1): "we extend the SOTA LLM simulator Splitwise [35] … It uses a robust interpolation-based performance model from real inference traces to predict batch inferencing time per model … We verify simulator accuracy against real hardware deployments. Given the proprietary nature of O365's GPT models, we profile open-source models: Bloom-176B, Llama3.1-8B, Llama3.2-3B, and Llama2-70B on H100-80GB VMs with various input/output sizes [35]." Trích dẫn [35] (trang 22) = Patel et al., "Splitwise: Efficient generative llm inference using phase splitting", ISCA 2024. Ghi chú: bài báo nói profile trên **H100-80GB**, còn mô phỏng của nhóm và khoảng 50–177 TPS là A100.

**c. Đoạn chứa 177** (trang 5, §2.1): "The VM type and model type will determine the instance's performance, defined as input TPS achieved at a target latency [25]. E.g. Llama2-70B [41] and Bloom-176B [7] models can achieve Q1–Q3 performance of 68–293 TPS and 50–177 TPS respectively on 8× Nvidia A100 GPUs; this improves to 95–522 TPS and 82–397 TPS respectively with 8×H100 GPUs." [25] (trang 22) = Mei et al., "Helix: Distributed Serving of Large Language Models via Max-Flow on Heterogeneous GPUs", arXiv 2406.01566, gắn với câu **định nghĩa**; [41] (trang 22) = Schmid et al., "Llama 2 is here - Get it on Hugging Face" (blog Hugging Face); [7] (trang 21) = BigScience, "Introducing The World's Largest Open Multilingual Language Model: BLOOM" (blog) – đều là giới thiệu mô hình, không phải nguồn số đo. Câu chứa 50–177 **không có trích dẫn nguồn số đo**, không nêu độ trễ mục tiêu.

**d. Kết luận cho người không đọc code.** Bài báo không nói con số 177 lấy từ đâu: trích dẫn gần nhất [25] (Helix) chỉ dùng cho định nghĩa "thông lượng ở độ trễ mục tiêu", nên không khẳng định được 177 lấy từ bài khác. Bảng hiệu năng của nhóm cho Bloom và Llama-2 trùng hệt file dữ liệu của SplitwiseSim (README ghi là "profiling data" từ máy DGX-A100/H100; người commit là tác giả đầu bài Splitwise [35], nhưng không có chỗ nào nói đây là số đo trong bài [35]), đi qua repo gốc SageServe mà không đổi; còn Llama-3.1-8B và 3.2-3B là Llama-2 nhân hằng số, dù repo gốc có kèm file đo Llama-3.x riêng (khác đơn vị) mà nhóm chưa dùng.

## 2. Phương pháp LT-UA oracle (ghi TRƯỚC khi có số, 01/12/2026 16:30)

Câu hỏi: LT-UA T48 với dự báo oracle (trace chính `composed_day_3regions_v2`, `oracle/lt/lt_ua`) tốn hơn Reactive (+6,8% IH tổng, `<bài tuần>/Tuần 10/Vũ Hoàng Ân/T48 - Chạy thật/TONG_HOP_T48.md:100`) có phải do "bật tắt liên tục" không.

Dữ liệu: `D:/SageServe_results/t48m/oracle/oracle/lt/lt_ua/seed0` (run.log, memory/); Reactive = `D:/SageServe_results/t48_d40/lt/reactive/seed0` (bài Reactive không dùng dự báo).

1. **IH theo mô hình trước**: `analyze_s4.analyze(skip_hours=1)` cho LT-UA oracle và Reactive; chênh từng mô hình và tổng. Phần giải thích tính trên chênh tổng (IH), và trên chênh của từng mô hình.
2. **Sự kiện thay đổi máy** đọc từ `SCALE_EVENT,` (tách như `check_paper_rules.py`): `t, vùng, mô hình, trigger, up|down, ready trước, pending trước, ready sau, pending sau`. Số instance đổi = (ready + pending sau) − (ready + pending trước). Sự kiện **của LT-UA** = SCALE_EVENT có dòng `LTUA_RATIO` cùng `t`, vùng, mô hình với hành động `up`/`down`. Dòng `LTUA_RATIO … down` không kèm SCALE_EVENT (không đổi máy, ví dụ ở sàn) không đếm là thay đổi. SCALE_EVENT `request` còn lại = đường cơ sở (LT-U/bộ nhớ); `hourly` = theo ILP (trong bài này không có sự kiện `hourly` nào sau giờ 0). Bỏ giờ 0 (t < 3600).
3. **Theo giờ**: số sự kiện LT-UA up/down và tổng instance đổi, theo giờ mô phỏng.
4. **Cặp đảo chiều (luật 5, đếm 1–1)**: trên cùng (vùng, mô hình), xét mọi SCALE_EVENT (mọi trigger) theo thời gian; mỗi sự kiện chỉ ghép với một sự kiện ngược chiều gần nhất trước nó chưa được ghép. Hai loại: tăng→giảm và giảm→tăng; ngưỡng khoảng cách ≤ 5, 10, 20 phút (đếm riêng mỗi ngưỡng, ghép lại từ đầu). Ghi số cặp có ít nhất một sự kiện của LT-UA.
5. **Tỉ lệ thực/dự báo**: phân bố `ratio` của dòng `LTUA_RATIO` (mọi hành động), số `inf` (dự báo 0). Chỉ quan sát được trong cửa sổ 20 phút cuối mỗi giờ (`LTUA_WINDOW`, `arbiter.py:277`); ngoài cửa sổ không có số. Chuỗi theo phút mỗi endpoint (phút = ⌊t/60⌋, lấy dòng cuối của phút): "vượt 1 phút rồi quay lại" = phút m có ratio > 5 (hoặc < 0,5), phút m−1 và m+1 đều có số và nằm trong [0,5; 5].
6. **IH do máy thêm-rồi-bớt**, hai số:
   (a) theo thời gian thực: với mỗi cặp tăng→giảm ≤ 20 phút, Σ min(số tăng, số giảm) × khoảng cách / 3600;
   (b) theo đúng định nghĩa chỉ số (max số instance mỗi khối 15 phút, `analyze_s4.py:43-46`, chỉ đếm instance đã ready vì `memory/` chỉ ghi `app.instances`, `simulator.py:184`): IH khối-max − IH trung bình theo thời gian (từ cùng `memory/`), cho LT-UA và Reactive; phần chênh của LT-UA trừ phần chênh của Reactive là phần IH do dao động trong khối 15 phút.
   Kèm phân loại SCALEUP_WASTE theo loại (spin_up / reclaim_spot), vì máy bớt trước khi ready không vào IH.
7. **Tiêu chí "bật tắt liên tục giải thích được +6,8%"** (ghi trước): (6b) ≥ 50% chênh IH tổng so Reactive → "đúng, giải thích phần lớn"; 20–50% → "một phần"; < 20% → "không phải nguyên nhân chính", ghi giả thuyết khác dữ liệu gợi ý, không khẳng định. (6a) chỉ báo kèm.
8. **So v2.1**: thư mục v2.1 (`D:/SageServe_results/v21/oracle/lt/lt_ua`) chỉ còn `run.log`, `sage_env.txt`, `summary/` (đã dọn đợt 5); run.log v2.1 không có dòng SCALE_EVENT/LTUA_RATIO. So được: số dòng SCALEUP_WASTE; IH v2.1 lấy từ `TONG_HOP_T48.md:100` (trích, không tính lại). Phần còn lại: "không tìm thấy".

**Thêm SAU khi có số lần chạy đầu (01/12, chỉ để mô tả, tiêu chí 7 không đổi):** cặp đảo chiều theo nguồn (LT-UA/cơ sở) và theo mô hình; đối chứng LT-U oracle (cùng thư mục họ `oracle/lt/lt_u`); tỉ lệ thực/dự báo theo mô hình và số lần `up` do `inf`.

Luật 1 nói tiêu chí ghi vào `DECISIONS.md`; thêm dòng DECISIONS không có trong danh sách duyệt nên ghi ở đây, báo người dùng.

## 2. Kết quả (01/12/2026, `D:/SageServe_results/thay_gop_y/nhom_a/ltua.json`)

**IH so Reactive (bỏ giờ 0):** tổng 1950,75 so 1827,25 (+123,5 IH, +6,76%). **Toàn bộ phần dư nằm ở Llama-3.2-3B: 304,25 so 139,5 (+164,75)**; Bloom −10,0, Llama-2 −31,25, Llama-3.1-8B 0.

**Sự kiện thay đổi máy (SCALE_EVENT, sau giờ 0):** của luật tỉ lệ LT-UA 654 tăng + 400 giảm (mỗi lần 1 instance); **mọi lần tăng và 387 lần giảm ở Llama-3.2-3B** (Bloom 10 giảm, Llama-2 3 giảm), rải đủ 23 giờ (nhiều nhất 40 lần tăng ở giờ 19); đường cơ sở (`request`) 80 tăng + 318 giảm, trong đó Llama-3.2-3B 0 tăng + 262 giảm. *(đính chính 01/12/2026: bản trước ghi sai do lỗi ghép khóa trong `phan_tich_ltua.py`; số cũ ở `nhom_a/ltua_cu_loi_khoa.json`)* Dòng `LTUA_RATIO` ghi 7256 `down` và 924 `up`, nhưng 6856 `down` và 270 `up` không đổi máy nào (ở sàn hoặc trần). *(đính chính 01/12/2026: bản trước ghi sai do lỗi ghép khóa trong `phan_tich_ltua.py`; số cũ ở `nhom_a/ltua_cu_loi_khoa.json`)* **Đối chứng LT-U oracle** (cùng đường cơ sở, không có luật tỉ lệ): Llama-3.2-3B không có sự kiện nào, IH 139,5 = Reactive.

**Cặp đảo chiều (đếm 1–1, mọi trigger):** ≤ 5 phút 302 tăng→giảm + 78 giảm→tăng; ≤ 10 phút 467 + 20; ≤ 20 phút 607 + 8. Ở ≤ 20 phút: 607/615 cặp trên Llama-3.2-3B; theo nguồn: **LT-UA→LT-UA 387, LT-UA→cơ sở 228**, không cặp nào chỉ do đường cơ sở (≤ 5 phút: 332 + 48; ≤ 10 phút: 370 + 117). *(đính chính 01/12/2026: bản trước ghi sai do lỗi ghép khóa trong `phan_tich_ltua.py`; số cũ ở `nhom_a/ltua_cu_loi_khoa.json`)*

**Tỉ lệ thực/dự báo** (12238 dòng trong cửa sổ 20 phút cuối giờ; ngoài cửa sổ không có số): trung vị 0,42, Q1 0,11, Q3 0,93; 615 dòng `inf` (dự báo 0, tải > 0); 924 dòng ≥ 5×, 7260 dòng ≤ 0,5×. Theo mô hình: Bloom trung vị 0,99, Llama-2 1,00, Llama-3.1-8B 0,50, **Llama-3.2-3B 0,18; cả 615 dòng `inf` và cả 924 dòng ≥ 5× đều ở Llama-3.2-3B** (615/924 lần `up` là `inf`). Chuỗi theo phút (4902 phút-endpoint): 291 phút > 5×, chỉ 19 lần là vượt 1 phút rồi quay lại; 811 phút < 0,5×, 220 lần dưới 1 phút rồi quay lại.

**IH do máy thêm-rồi-bớt:** (6a) theo thời gian thực của cặp tăng→giảm ≤ 20 phút: 59,95 IH (toàn bộ Llama-3.2-3B), 48,5% chênh tổng. (6b) theo định nghĩa chỉ số (max mỗi khối 15 phút − trung bình theo thời gian): LT-UA 141,80, Reactive 58,36 → **phần dao động trong khối 83,44 IH = 67,6% chênh tổng**; riêng Llama-3.2-3B 108,47 so 1,5 → 106,97 IH (64,9% phần dư +164,75 của mô hình này); phần còn lại là số instance trung bình cao hơn thật (+57,78 IH ở Llama-3.2-3B). `memory/` chỉ ghi instance đã ready nên máy bớt trước khi ready không vào IH. SCALEUP_WASTE sau giờ 0: lấy lại spot 705, khởi động mới 29 (cả ngày 771).

**So v2.1:** run.log v2.1 không có dòng SCALE_EVENT/LTUA_RATIO (0/0) → so số lần tăng/giảm, cặp, tỉ lệ: không tìm thấy. SCALEUP_WASTE v2.1 cả ngày 87 (sau giờ 0: lấy lại spot 56, khởi động 23) so T48 771. IH v2.1 (trích `TONG_HOP_T48.md:100`, không tính lại): tổng −1,7% so Reactive, T48 +6,8%.

**Kết luận (theo tiêu chí 7 ghi trước): đúng, giải thích phần lớn** – 67,6% phần tốn thêm là dao động số máy trong khối 15 phút. Nói cách khác: tính theo trung bình thời gian, LT-UA dùng 1808,95 IH so Reactive 1768,89 (+40,06 IH, +2,26%); khoảng hai phần ba mức +6,8% chỉ xuất hiện vì chỉ số lấy max mỗi khối 15 phút (`analyze_s4.py:43-46`). "Bật tắt" gần như toàn bộ ở Llama-3.2-3B (607/615 cặp) và **do chính luật tỉ lệ của LT-UA**: 387/615 cặp là luật tỉ lệ tăng rồi chính nó giảm, 228/615 là luật tỉ lệ tăng rồi đường cơ sở giảm; đường cơ sở yên ở LT-U *(đính chính 01/12/2026: bản trước ghi sai do lỗi ghép khóa trong `phan_tich_ltua.py`; số cũ ở `nhom_a/ltua_cu_loi_khoa.json`)*. **Vì sao tỉ lệ của hai mô hình nhỏ lệch (đính chính sau mục 4):** đoạn trước đây ở chỗ này đoán "sai lệch có hệ thống giữa tải đo ở endpoint và dự báo" là sai: mục 4 cho thấy endpoint nhận đúng tải mà dự báo mô tả (K1, K2); lệch đến từ cách so (60 s trượt tại lúc gọi so với dự báo phút lịch, phần lớn dòng ghi ở đầu phút) trên tải thưa. Ở Llama-3.2-3B, các lần `inf`/≥ 5× kích LT-UA tăng máy (615/924 dòng `up` là `inf`), rồi chính luật tỉ lệ (≤ 0,5×) hoặc đường cơ sở giảm lại. *(đính chính 01/12/2026: bản trước ghi sai do lỗi ghép khóa trong `phan_tich_ltua.py`; số cũ ở `nhom_a/ltua_cu_loi_khoa.json`)* Bảng hiệu năng 3B là Llama-2 × 0,1/0,15 (mục 1), nên mô hình này nằm ở vùng ít số đo thật nhất. Số 414 lần "giảm giữa giờ" ở `TONG_HOP_T48.md:244` đếm khác: `<bài tuần>/Tuần 10/Vũ Hoàng Ân/T48 - Chạy thật/scripts/thu_tu_oracle.py:85-89` đếm số lần số instance ready (từ `memory/`, cộng mọi mô hình, mọi nguồn) giảm sau phút 10 của giờ; ở đây đếm sự kiện SCALE_EVENT: luật tỉ lệ LT-UA giảm 400 lần, đường cơ sở 318 lần. *(đính chính 01/12/2026: bản trước ghi sai do lỗi ghép khóa trong `phan_tich_ltua.py`; số cũ ở `nhom_a/ltua_cu_loi_khoa.json`)*

## 3. Thủ tục sau PR #15 (01/12/2026)

- PR #15 đã merge (`d19629c`, 28/11/2026 03:05 UTC). `feature/hoang_an` là tổ tiên của `group4/main` nên "rebase" = fast-forward về `d19629c`.
- Bỏ "Nháp, " ở D42, D43 (thay theo byte; `git diff --word-diff` chỉ hai token). D41 giữ "Nháp". D42 vẫn ghi "(CHỈ điều tra + đề xuất, chưa đo)" ở đầu dòng dù đã có kết quả – để nguyên theo lệnh "không đổi nội dung khác". `kiem_phu_luc.py` chạy lại: 97 số, 0 sai.
- Commit `b481659`, push `feature/hoang_an`, PR #16: https://github.com/KatoTheFirst/SageServe-Group-4/pull/16
- `git branch -d router_tc`: "Deleted branch router_tc (was faf6472)." (đã gộp nên git không từ chối).
- Sự cố nhỏ: lỡ tạo nhánh `feature/hoang_an_nhap` (cùng commit `d19629c`, không có commit riêng); đã chuyển về `feature/hoang_an` và xóa bằng `git branch -d` trước khi commit.

## Tài liệu cần đính chính (ĐÃ SỬA 01/12/2026, người dùng duyệt)

- ĐÃ SỬA (01/12, ngoài repo): `docs/bang_chung/C_theta.md` (ghi chú phiên, không có trên repo) mục 2: "1616/1620 dòng trùng hệt (4 dòng khác ở cột công suất)" → đúng là 1260/1260 (1256 trùng byte, 4 dòng lệch chữ số cuối `prompt_time`); mục 4: "`data/perf_model.csv` … chỉ có `bloom-176b` và `llama2-70b`" đúng với file đó nhưng thiếu: repo gốc có file đo Llama-3.x riêng (mục 1a).
- ĐÃ SỬA (commit `afc9673`, PR #16): `DECISIONS.md` D42 (đã merge): "bảng hiệu năng Llama-3.1-8B / 3.2-3B = Llama-2 × hằng số … không có nguồn" – đúng về hệ số, nhưng thiếu việc repo gốc có số đo Llama-3.x riêng chưa dùng. Không tìm thấy "1616" trong RESULTS, DECISIONS, README, `docs/`, SENSITIVITY.

## 4. Phép kiểm oracle cho tỉ lệ LT-UA (tiêu chí ghi TRƯỚC khi đo, 01/12/2026)

Câu hỏi: vì sao với dự báo oracle (= tải thật), tỉ lệ thực/dự báo của LT-UA ở Llama-3.2-3B (trung vị 0,18) và Llama-3.1-8B (0,50) không ≈ 1, trong khi Llama-2 ≈ 1. Chỉ đọc; bài T48 `D:/SageServe_results/t48m/oracle/oracle/lt/lt_ua/seed0`, dự báo `traces/forecasts/composed_day_3regions_v2_oracle`, trace `traces/composed_day_3regions_v2.csv`. Ba mô hình: Llama-3.2-3B, Llama-3.1-8B, Llama-2-70B (đối chứng); 3 vùng.

Code liên quan (đọc trước khi đo): dự báo oracle = Σ `prompt_size` của request IW (`workload_type == prod`) theo **phút lịch** `⌊arrival/60⌋`, nhóm theo vùng = ký tự đầu của `regions` (`generate_causal_arima_forecasts.py:92-100`, `oracle_series` :61-66). Tải thực LT-UA dùng = Σ `prompt_size` IW ghi lúc global router nhận request, theo vùng `region_priority[0]` (`global_router.py:162-167`), cộng trong **60 s trượt** tính tại lúc gọi (`model_endpoint_router.py:149-152`); tỉ lệ = tải 60 s trượt / dự báo của phút lịch chứa thời điểm gọi (`arbiter.py:290-295`); `scale()` được gọi ở mỗi lần route một request tới endpoint (`model_endpoint_router.py:156-163`), kể cả request NIW.

**Các phép đo:**
- K1 (file dự báo đúng): so TPM theo phút trong file với TPM tính lại từ trace (IW, vùng = ký tự đầu `regions`). Thử thêm: lệch k phút (k = −60…60) và k giờ, hoán vị vùng, đổi tên mô hình, hệ số đơn vị (×60, ÷60, ×1000), làm mượt.
- K2 (endpoint nhận đúng tải đó): TPM theo phút lịch của request IW đã xong trong `global_router/` (thời điểm đến = `completion_time − response_time`, vùng/kích thước lấy từ trace theo `request_id`) so với file.
- K3 (tái tạo tỉ lệ đã ghi): với mỗi dòng `LTUA_RATIO`, tính lại tải 60 s trượt từ trace tại `t` và dự báo phút `⌊t/60⌋`; so với tỉ lệ đã ghi.
- K4 (tách cơ chế): tại cùng các thời điểm, tính lại tỉ lệ với tải theo phút lịch hiện tại (đến thời điểm t) và với tải phút lịch đủ; đếm các dòng được gọi lúc phút lịch không có IW (dự báo 0) và các dòng gọi do request NIW (có request NIW của mô hình đến đúng lúc `t` trong trace).

**Tiêu chí kết luận (ghi trước):**
1. K1 đạt nếu ≥ 99,9% phút khớp (|lệch| ≤ 0,01 token, file làm tròn 2 chữ số) ở cả 9 cặp (mô hình, vùng) với k = 0, vùng đúng, tên đúng, hệ số 1. K1 trượt → nguyên nhân = phép biến đổi (lệch k, hoán vị, đơn vị, làm mượt) cho khớp ≥ 99,9%; không phép nào khớp → "không xác định".
2. K2 đạt nếu ≥ 99% phút có |lệch| ≤ 1% (chênh chỉ do request chưa xong). K2 trượt → so IW/NIW (đếm cả NIW), vùng đích thay vì vùng gốc.
3. K3 đạt nếu ≥ 99% dòng tái tạo được tỉ lệ trong 1e-6 tương đối (inf ↔ inf). K3 trượt → ghi "không tái tạo được", không kết luận cơ chế.
4. **Xác nhận lỗi** khi K1, K2, K3 đạt mà trung vị tỉ lệ đã ghi của mô hình nằm ngoài [0,9; 1,1], và K4 cho thấy nguyên nhân là cách so (cửa sổ/thời điểm), tức với cùng dữ liệu, tỉ lệ tính theo đại lượng cùng định nghĩa với dự báo nằm trong [0,9; 1,1]: phép so của LT-UA không trả về ≈ 1 khi dự báo đúng tuyệt đối, trái mục đích §6.4 (trang 14–15: "observed TPS load is ≥ 5× of what ARIMA predicted") → **lỗi loại B** (cài đặt). Llama-2 phải có trung vị trong [0,9; 1,1], nếu không thì cả phép kiểm không dùng được.
5. K1 hoặc K2 trượt có nguyên nhân xác định → lỗi loại B ở dữ liệu/định tuyến (ghi nguyên nhân đó).

### Kết quả mục 4 (01/12/2026, `D:/SageServe_results/thay_gop_y/nhom_a/oracle_kiem.json`; mọi dòng `LTUA_RATIO` của 3 mô hình, kể cả giờ 0)

- **K1 đạt:** 9/9 cặp (mô hình, vùng) khớp 100% số phút. File dự báo đúng tên, đúng vùng, đúng đơn vị (TPM), không làm mượt, không lệch thời gian.
- **K2 đạt:** thời điểm đến trong mô phỏng lệch trace ≤ 7,3e-12 s; IW đã xong/IW trong trace: Llama-3.2-3B 7490/7491, Llama-3.1-8B 102331/102339, Llama-2 496563/496777; số phút khớp trong 1%: 99,58–100%. Endpoint nhận đúng tải IW mà file dự báo mô tả.
- **K3 đạt:** tái tạo 100% dòng đã ghi (7828 + 2727 + 1173) bằng công thức "Σ token IW trong [t − 60, t] / dự báo phút ⌊t/60⌋", ánh xạ vùng westus = 0, centralus = 1, eastus = 2.
- **K4 (trung vị tỉ lệ theo cách so):**

| Mô hình | IW mỗi phút có IW (trung vị) | Phút có IW | Đã ghi (60 s trượt / phút lịch) | Phút lịch vừa xong / dự báo của nó | 60 s trượt / dự báo nội suy cùng cửa sổ | Dòng `inf` đã ghi | Dòng gọi lúc dự báo phút = 0 |
|---|---|---|---|---|---|---|---|
| Llama-3.2-3B | 2,15 | 77,2% | 0,16 | 1,00 | 0,43 | 649 | 765 |
| Llama-3.1-8B | 21,1 | 100% | 0,50 | 1,00 | 0,97 | 0 | 0 |
| Llama-2-70B (đối chứng) | 117,9 | 100% | 1,00 | 1,00 | 1,00 | 0 | 0 |

Ghi chú bảng: cột "60 s trượt / dự báo nội suy cùng cửa sổ" **thêm SAU lần đo đầu** (không có trong K4 ghi trước). Phần K4 ghi trước còn lại: "tải phút lịch tính đến t / dự báo phút" trung vị 0 / 0,03 / 0 (Llama-3.2-3B / Llama-3.1-8B / Llama-2) – gần 0 vì phần lớn dòng `hold`/`lt_u` được ghi ở lần gọi đầu mỗi phút (`arbiter.py:300-304`); số dòng gọi lúc một request NIW cùng mô hình tới global router (thời điểm tới = `completion_time − response_time`, `request.py:228-229`): 3506/7828, 636/2727, 64/1173. Phép đếm "gọi đúng lúc IW của vùng gốc tới" (0 / 4 / 10) và "lúc IW tới, mọi vùng" (0 / 14 / 22) là phép thay thế, thêm sau. Llama-3.1-8B: lỗi có mặt nhưng trong bài này không làm đổi máy nào (0 sự kiện LT-UA, IH bằng Reactive 139,5) vì tỉ lệ thấp chỉ kích "giảm" mà không đổi máy (không có SCALE_EVENT nào của mô hình này).

**Kết luận (tiêu chí 4): xác nhận lỗi loại B (cài đặt) ở Llama-3.2-3B và Llama-3.1-8B; Llama-2 đối chứng ≈ 1 nên phép kiểm dùng được.** Dữ liệu, vùng, tên, đơn vị, làm mượt, IW/NIW đều đúng (K1, K2). Nguyên nhân là **cách so**: tải trong 60 s trượt tính tại lúc gọi `scale()` đem chia cho dự báo của phút lịch chứa lúc gọi. Hai đại lượng chỉ xấp xỉ nhau khi tải dày. Với Llama-3.1-8B, phần lệch đến từ chỗ cửa sổ trượt và phút lịch không trùng: lấy dự báo cho đúng cửa sổ 60 s thì tỉ lệ về 0,97. Với Llama-3.2-3B, tải thưa (khoảng 2 request IW mỗi phút có tải, 22,8% số phút không có IW) nên mọi phép so trong 60 s đều nhiễu: vẫn 0,43 dù đã nội suy, và 765 lần gọi rơi vào phút có dự báo 0 (649 thành `inf`, kích LT-UA tăng máy). Giới hạn của tiêu chí: cột "phút lịch vừa xong / dự báo của nó" = 1 gần như theo định nghĩa khi K1, K2 đạt; phần mang thông tin là K3 (log tái tạo đúng bằng công thức trượt) cùng cột nội suy. Thêm: dòng `hold`/`lt_u` chỉ ghi lần gọi đầu mỗi phút (`arbiter.py:300-304`), còn `up`/`down` ghi mọi lần, nên phân bố tỉ lệ trong log lệch về đầu phút.

**Dòng RESULTS/DECISIONS dùng bài oracle có thể bị ảnh hưởng (CHƯA sửa code, CHƯA chạy lại):**
- `RESULTS.md:22` (dòng chính 9/18): oracle LT-UA (tổng +6,8%), oracle_smooth LT-UA (tổng −4,6%), Nov oracle LT-UA (tổng +0,7%).
- `RESULTS.md:24` (thứ tự LT-I ≥ LT-UA ≥ LT-U): thứ tự oracle và Nov oracle có LT-UA. Số Llama-2 ít khả năng bị ảnh hưởng vì tỉ lệ của Llama-2 ≈ 1 (chưa kiểm).
- `RESULTS.md:43` (Nov 2024): Nov oracle LT-UA tổng +0,7%.
- `RESULTS.md:137` (kết luận): "tổng +6,8 đến −1,8%" với oracle.
- `DECISIONS.md` D38 (điều kiện so tải thực/dự báo của LT-UA: chỗ cài phép so), D18 (thiết kế oracle_smooth). D16, D17 cũng dùng `run.sh oracle` nhưng chỉ LT-U và Llama-2, không có LT-UA → không bị ảnh hưởng.
- Ngoài phạm vi câu hỏi nhưng cùng cơ chế: phép so này dùng cho mọi bài LT-UA (cả ARIMA), nên cột "tổng" của LT-UA ở mọi họ bài có thể bị ảnh hưởng qua hai mô hình nhỏ; chưa kiểm.

## 5. Bảng hiệu năng Llama-3.x: đơn vị file đo của repo gốc (01/12/2026, `nhom_a/llama3.json`, `du_kien_muc_llama3.py`)

- Mô phỏng đọc bảng theo **ms** và chia 1000 (`performance_model.py:87-88`); `token_time` là thời gian **một** vòng sinh. `perf_model.csv` (Llama-2) đúng như vậy: với batch 1, `e2e_time` ≈ `prompt_time` + `token_size` × `token_time` (lệch tương đối trung vị 0,7%); `prompt_time` (prompt 512, batch 1) 195,5 / 127,0 / 93,0 ms ở TP 2 / 4 / 8.
- File Llama-3.x của repo gốc ghi **giây** và `token_time` là **tổng** thời gian sinh: `e2e_time` ≈ `prompt_time` + `token_time` (lệch ≤ 0,03 s); `token_time` tăng theo `token_size` (tương quan log-log 0,96–0,99); `prompt_time` trung vị 0,023–0,042. Muốn dùng phải × 1000 và chia `token_size`; notebook gốc ghép thẳng không đổi.
- Quy đổi rồi so với Llama-2 trên 18 khóa chung (prompt, batch, token). Mô phỏng dùng TP 8 (`configs/start_state_repo/start_states/*.yaml`: `tensor_parallelism: 8`); notebook gốc đổi file tp-4 thành TP 8. So file tp-4 với Llama-2 TP 8: **Llama-3.1-8B prompt × 0,44, decode × 0,16** (nhóm đang dùng 0,25 / 0,3); **Llama-3.2-3B prompt × 0,30, decode × 0,13** (nhóm dùng 0,1 / 0,15). Các cặp TP khác: 8B prompt 0,15–0,44, decode 0,13–0,20; 3B prompt 0,10–0,30, decode 0,10–0,13. Mỗi file chỉ 100 dòng, công suất ghi 0.
- Commit `5bc0fc8`: tác giả `acw`, 25/10/2026 16:32 (+0700), kèm dòng `Co-Authored-By: Claude Opus 5.5` (viết cùng Claude Code); hai commit sinh `docs/REPORT.md` (`d54f78f`, `62048f9`, `acw`) cũng có dòng này; thông điệp "Tái hiện SageServe theo bài báo…" không nhắc bảng hiệu năng. `docs/REPORT.md:336-338` (tác giả `acw`) ghi mục đích bảng 4 mô hình là "Ngăn ngừa hoàn toàn lỗi `KeyError` khi `PerformanceModel` tra cứu bảng độ trễ GPU A100", không ghi nguồn hệ số. Không đổi bảng.

## 6. Phạm vi lỗi phép so LT-UA trên mọi bài LT-UA của T48 (01/12/2026, chỉ đọc; `pham_vi_ltua.py` → `nhom_a/pham_vi.json`)

31 bài LT-UA trong `E:/SageServe_t48_view`; đối chứng = LT-U cùng họ, không có thì Reactive cùng họ (`sens/*`, `sens2/h100`; 6 bài `sens` không có đối chứng nào). Bỏ giờ 0. Sự kiện = SCALE_EVENT của mô hình; trong ngoặc = số do luật tỉ lệ LT-UA (cùng `t`, vùng, mô hình với dòng `LTUA_RATIO` up/down). *(Cột trong ngoặc tính lại 01/12 sau khi sửa lỗi ghép khóa.)*

| Bài LT-UA | Đối chứng | 3B sự kiện (của LT-UA) / đối chứng | 3B `inf` | 3B trung vị tỉ lệ | 3B IH LT-UA / đối chứng | 8B sự kiện / đối chứng | 8B IH LT-UA / đối chứng | IH tổng LT-UA / đối chứng |
|---|---|---|---|---|---|---|---|---|
| `burst/lt_ua` | lt_u | 252 (207) / 0 | 0 | 0,09 | 175,00 / 139,50 | 6 / 0 | 141,25 / 139,50 | 1817,75 / 1765,50 |
| `h100/lt_ua` | lt_u | 244 (216) / 0 | 0 | 0,10 | 169,75 / 139,50 | 0 / 0 | 139,50 / 139,50 | 1329,00 / 1308,25 |
| `lt/lt_ua` | lt_u | 250 (212) / 0 | 0 | 0,10 | 176,25 / 139,50 | 0 / 0 | 139,50 / 139,50 | 1692,50 / 1685,50 |
| `niw1/lt_ua` | lt_u | 236 (209) / 0 | 0 | 0,07 | 169,00 / 139,50 | 14 / 0 | 143,25 / 139,50 | 1813,50 / 1800,75 |
| `niw9/lt_ua` | lt_u | 178 (158) / 0 | 0 | 0,14 | 161,75 / 139,50 | 0 / 0 | 139,50 / 139,50 | 1619,25 / 1604,25 |
| `nov2024/lt_ua` | lt_u | 30 (24) / 0 | 0 | 0,42 | 143,50 / 139,50 | 0 / 0 | 139,50 / 139,50 | 1151,00 / 1155,25 |
| `oracle/lt/lt_ua` | lt_u | 1303 (1041) / 0 | 615 | 0,18 | 304,25 / 139,50 | 0 / 0 | 139,50 / 139,50 | 1950,75 / 1794,50 |
| `oracle/nov2024/lt_ua` | lt_u | 227 (188) / 0 | 24 | 0,49 | 169,25 / 139,50 | 20 / 0 | 144,00 / 139,50 | 1617,75 / 1586,50 |
| `oracle_smooth/lt/lt_ua` | lt_u | 120 (116) / 0 | 0 | 0,09 | 152,50 / 139,50 | 0 / 0 | 139,50 / 139,50 | 1743,75 / 1738,25 |
| `oracle_smooth/nov2024/lt_ua` | lt_u | 0 (0) / 0 | 0 | 0,42 | 139,50 / 139,50 | 0 / 0 | 139,50 / 139,50 | 1202,75 / 1203,00 |
| `scale5/lt_ua` | lt_u | 250 (217) / 0 | 0 | 0,09 | 173,25 / 139,50 | 0 / 0 | 139,50 / 139,50 | 1960,00 / 1961,50 |
| `sens/b13/lt_ua` | – | 31 (26) / – | 0 | 0,12 | 18,25 / – | 0 / – | 13,50 / – | 167,50 / – |
| `sens/b7/lt_ua` | – | 31 (26) / – | 0 | 0,12 | 18,25 / – | 0 / – | 13,50 / – | 167,50 / – |
| `sens/base/lt_ua` | reactive | 31 (26) / 0 | 0 | 0,12 | 18,25 / 13,50 | 0 / 0 | 13,50 / 13,50 | 167,50 / 196,00 |
| `sens/eps100/lt_ua` | – | 30 (25) / – | 0 | 0,12 | 18,00 / – | 0 / – | 13,50 / – | 168,75 / – |
| `sens/eps70/lt_ua` | – | 31 (26) / – | 0 | 0,12 | 18,25 / – | 0 / – | 13,50 / – | 172,00 / – |
| `sens/flat/lt_ua` | reactive | 26 (26) / 0 | 0 | 0,09 | 19,00 / 13,50 | 0 / 0 | 13,50 / 13,50 | 164,50 / 202,25 |
| `sens/r150/lt_ua` | reactive | 25 (22) / 0 | 0 | 0,20 | 16,75 / 13,50 | 0 / 0 | 13,50 / 13,50 | 227,00 / 273,00 |
| `sens/r50/lt_ua` | reactive | 75 (67) / 0 | 0 | 0,00 | 30,50 / 13,50 | 0 / 0 | 13,50 / 13,50 | 114,75 / 121,25 |
| `sens/spike/lt_ua` | reactive | 38 (35) / 0 | 0 | 0,09 | 19,25 / 13,50 | 0 / 0 | 13,50 / 13,50 | 166,00 / 213,50 |
| `sens/su1200/lt_ua` | reactive | 30 (25) / 0 | 0 | 0,12 | 18,00 / 13,50 | 0 / 0 | 13,50 / 13,50 | 161,75 / 195,25 |
| `sens/su300/lt_ua` | reactive | 30 (25) / 0 | 0 | 0,12 | 18,25 / 13,50 | 0 / 0 | 13,50 / 13,50 | 170,50 / 198,50 |
| `sens/thm30/lt_ua` | – | 31 (26) / – | 0 | 0,12 | 17,50 / – | 0 / – | 13,50 / – | 192,25 / – |
| `sens/thp30/lt_ua` | – | 30 (25) / – | 0 | 0,12 | 18,00 / – | 0 / – | 13,50 / – | 149,75 / – |
| `sens2/burst_in/lt_ua` | lt_u | 104 (81) / 0 | 0 | 0,40 | 36,75 / 13,50 | 114 / 0 | 50,50 / 13,50 | 311,25 / 162,25 |
| `sens2/burst_in/lt_ua_nodown` | lt_u | 103 (52) / 0 | 0 | 10,46 | 47,50 / 13,50 | 106 / 0 | 48,00 / 13,50 | 318,75 / 162,25 |
| `sens2/burst_out/lt_ua` | lt_u | 25 (20) / 0 | 0 | 0,12 | 16,75 / 13,50 | 0 / 0 | 13,50 / 13,50 | 166,50 / 163,25 |
| `sens2/burst_out/lt_ua_nodown` | lt_u | 29 (11) / 0 | 0 | 0,79 | 20,75 / 13,50 | 0 / 0 | 13,50 / 13,50 | 170,50 / 163,25 |
| `sens2/h100/lt_ua` | reactive | 30 (25) / 0 | 0 | 0,12 | 18,00 / 13,50 | 0 / 0 | 13,50 / 13,50 | 134,75 / 157,00 |
| `theta177/lt_ua` | lt_u | 250 (220) / 0 | 0 | 0,10 | 173,75 / 139,50 | 0 / 0 | 139,50 / 139,50 | 2060,00 / 2051,00 |
| `week/lt_ua` | lt_u | 2610 (2305) / 0 | 0 | 0,00 | 1284,25 / 1003,50 | 40 / 0 | 1013,50 / 1003,50 | 9968,75 / 10022,00 |

**Đọc bảng:**
- **Llama-3.2-3B bật tắt ở mọi bài LT-UA trừ `oracle_smooth/nov2024`**, kể cả dự báo ARIMA: số sự kiện `lt` 250, `week` 2610, và khoảng 40–50% sự kiện nằm trong cặp đảo chiều ≤ 20 phút ghép 1–1 (`lt` 120 cặp, `week` 1288, `nov2024` 15/30, `sens/base` 13/31; `cap_3b.py` → `nhom_a/cap_3b.json`), trong khi LT-U cùng họ có 0 sự kiện ở 3B. Với ARIMA không có `inf` nào nhưng trung vị tỉ lệ của 3B chỉ 0,00–0,20 ở trace chính và `sens` (ngoại lệ: `nov2024` 0,42, `sens2/burst_in` 0,40, hai bài `nodown` 0,79 và 10,46), nên luật ≤ 0,5× và ≥ 5× cứ thay nhau kích. Ở các bài 1 ngày dùng ARIMA có LT-U đối chứng (`lt`, `burst`, `h100`, `niw1`, `niw9`, `nov2024`, `scale5`, `theta177`; không tính `sens2`), IH 3B cao hơn LT-U 4,0–36,75 IH (`lt`: 176,25 so 139,5); `week`: 1284,25 so 1003,5.
- **Llama-3.1-8B** hầu như không đổi máy (0 sự kiện ở 11/17 bài có LT-U; nhiều nhất `sens2/burst_in` 114, `week` 40). Trung vị tỉ lệ 0,42–0,50 ở trace chính; luật giảm kích nhưng không đổi máy (như mục 4; chưa kiểm vì sao, chẳng hạn đã ở sàn).
- Ở 3B, phần lớn sự kiện là **của chính luật tỉ lệ LT-UA** (vd. `lt` 212/250, `week` 2305/2610; tỉ lệ thấp nhất 0,38 ở `sens2/burst_out/lt_ua_nodown`, cao nhất 1,00 ở `sens/flat/lt_ua`), như ở oracle. *(đính chính 01/12/2026: bản trước ghi "phần lớn là đường cơ sở, vd. `lt` 49/250" – sai do lỗi ghép khóa trong `pham_vi_ltua.py`; số cũ ở `nhom_a/pham_vi_cu_loi_khoa.json`; cột "(của LT-UA)" của bảng trên đã tính lại)*
- Không tách được trong log phần nào do sai số ARIMA và phần nào do cách so (với ARIMA không có "đúng" để so); phép kiểm oracle (mục 4) cho thấy riêng cách so đã đủ đẩy tỉ lệ 3B xa 1.

**Dòng RESULTS/SENSITIVITY có số tổng cả cụm hoặc số riêng mô hình nhỏ của LT-UA.** "Có" nghĩa là số đó chứa máy 3B bật tắt của LT-UA; với ARIMA chưa tách được phần do lỗi cách so và phần do sai số ARIMA. Bảng `sens` không có đối chứng riêng cho 6 biến thể (b7, b13, eps70, eps100, thm30, thp30: SENSITIVITY so chúng với Reactive gốc 196,00), nên để "–".

| Dòng | Nội dung LT-UA | Bị ảnh hưởng? |
|---|---|---|
| RESULTS:22 | dòng chính 9/18: tổng LT-UA ARIMA −7,4%, oracle +6,8%, oracle_smooth −4,6%, Nov oracle +0,7% (ghi kèm, không là tiêu chí) | **Có** (cột tổng). Phần chấm theo Llama-2 khó bị ảnh hưởng: endpoint riêng, tỉ lệ Llama-2 ≈ 1 (chưa kiểm) |
| RESULTS:23 | tổng −14,3 / −7,8 / −7,4% | **Có** (số LT-UA) |
| RESULTS:24 | tổng LT-I 14,3 ≥ LT-U 7,8 ≥ LT-UA 7,4%; thứ tự oracle theo Llama-2 | **Có** phần tổng; thứ tự Llama-2: không trực tiếp |
| RESULTS:25 | độ trễ Q3/P95 Bloom, Llama-2 | Không (mô hình lớn) |
| RESULTS:31 | lãng phí khi scale-up (LT-UA 8,34 IH, Nov 2,14) – cộng mọi mô hình | **Có** (máy 3B lấy lại spot nằm trong số này) |
| RESULTS:38 | burst: vi phạm Llama-2 | Không |
| RESULTS:40 | week: tổng 11162,25 → … / 9968,75 (−10,7%) | **Có** (3B tuần +280,75 IH so LT-U) |
| RESULTS:41 | week: tiết kiệm tổng LT-U so LT-UA ngày thường/cuối tuần | **Có** |
| RESULTS:42, 44, 52–57 | độ trễ Llama-2 | Không |
| RESULTS:43 | Nov: tổng −28,4% (LT-UA), oracle +0,7% | **Có** (nhẹ: 3B Nov +4,0 IH) |
| RESULTS:45 | A100/H100: tổng LT-UA −7,4% / −8,7%; bản cắt khoảng cách Reactive − LT-UA | **Có** |
| RESULTS:46 | IW:NIW: tổng LT-UA −6,7% / −7,7% | **Có** |
| RESULTS:96–97 | Phụ lục θ: IH tổng LT-UA 1692,50 / 2060,00 | **Có** |
| RESULTS:110–114 | Phụ lục góp ý: tiết kiệm tổng LT-UA (3 cách đếm) | **Có** |
| RESULTS:137 | kết luận: "tổng +6,8 đến −1,8%" (oracle) | **Có** |
| SENSITIVITY:16–28 | LT-UA IH và "khoảng cách tổng" mọi yếu tố | **Có** (3B LT-UA 16,75–30,5 IH so Reactive 13,5) |

**Kết luận nào mong manh (ước lượng cận, giả sử 3B của LT-UA bằng đối chứng; KHÔNG phải kết quả):**
- RESULTS:24, thứ tự tổng `lt` ARIMA (Reactive 1827,25): LT-U 1685,50 (−7,76%) ≥ LT-UA 1692,50 (−7,37%). Trừ phần 3B dư 36,75 IH thì LT-UA 1655,75 (−9,39%) → **thứ tự LT-U/LT-UA có thể đảo**.
- RESULTS:40, `week` tổng (Reactive 11162,25): LT-UA 9968,75 (−10,69%), LT-U 10022,00 (−10,22%); trừ phần 3B dư 280,75 IH thì LT-UA 9688,00 (−13,21%).
- SENSITIVITY:16, khoảng cách tổng gốc (Reactive 196,00): LT-UA 167,50 → 14,54%; trừ phần 3B dư 4,75 IH thì 162,75 → 16,96%.
- RESULTS:41 (khoảng cách ngày thường/cuối tuần) và RESULTS:45 (bản cắt khoảng cách): cần IH 3B theo ngày/bài cắt, chưa ước.
| SENSITIVITY:39–40 | LT-UA gốc 167,50; khoảng cách | **Có** |
| SENSITIVITY:56, 59 | burst: IH LT-UA 311,25 / 166,5 | **Có** (`burst_in`: 3B 36,75, 8B 50,5 so 13,5) |
| SENSITIVITY:61, 63 | vi phạm Llama-2 | Không |

## 7. Nháp D45 – sửa phép so tải thực/dự báo của LT-UA (CHƯA ghi DECISIONS, chưa sửa code)

**Bài báo §6.4 (trang 14–15):** "during the last 20 mins of the hour, if we have reached the scale out instance count and the observed TPS load is ≥ 5× of what ARIMA predicted, then we continue to scale up the instance count (ARIMA highly underestimated). On the other hand, if the TPS load received is ≤ 0.5× of what the ARIMA prediction, we continue scaling down (ARIMA highly overestimated). So, we switch from a memory-based strategy to a traffic-based strategy based on observed demand." Bài báo nói "observed TPS load", không nói cửa sổ đo; dự báo ARIMA của repo là TPM theo phút (§6.3).

**Đã biết trước khi viết D45 (công khai):** trung vị oracle của (A) (0,43 / 0,97 / 1,00) đã thấy ở mục 4 (cột nội suy, thêm sau); dải [0,9; 1,1] lấy từ tiêu chí 4 mục 4. Phần mới của tiêu chí 1 dưới đây là điều kiện ≤ 1% đánh giá cực trị và yêu cầu cả 4 mô hình.

**Phương án (ghi trước, chưa đo):**
- **(A) Dự báo cho đúng cửa sổ quan sát** (dựa vào "the observed TPS load is ≥ 5× of what ARIMA predicted": cùng khoảng thời gian cho cả hai vế). Giữ tải 60 s trượt; mẫu số = dự báo nội suy theo đúng cửa sổ [t − 60, t]: (1 − w)·F[phút trước] + w·F[phút này], w = (t mod 60)/60. Sát chữ "observed TPS load … of what ARIMA predicted" (cùng khoảng thời gian). Đã biết (mục 4): oracle 8B 0,97, Llama-2 1,00, nhưng 3B 0,43 → khả năng trượt tiêu chí 1 ở 3B.
- **(B) (A) + dự báo cửa sổ = 0 thì giữ nguyên (`hold`)** (bài báo im lặng về dự báo 0; §6.4 chỉ nói "ARIMA highly underestimated/overestimated") thay vì `inf`. Luật 4: `inf`/`1.0` hiện tại là chặn chia cho 0 nhưng đang thành hành vi (kích tăng máy); bài báo không nói gì về dự báo 0 → tắt hành vi đó. Không sửa nhiễu do tải thưa.
- **(C) So trên cả đoạn đã qua của cửa sổ 20 phút** (dựa vào "TPS load received" và "based on observed demand": tải đo như tốc độ trên khoảng đã quan sát): tải = Σ token IW từ đầu cửa sổ (phút 40 của giờ) đến t; dự báo = Σ dự báo cùng đoạn (nội suy phần phút lẻ); chỉ đánh giá khi đoạn ≥ 60 s; dự báo đoạn = 0 thì `hold`. Sát "TPS load" như tốc độ trung bình trên khoảng quan sát; giảm nhiễu tải thưa nhưng phản ứng chậm hơn ở đầu cửa sổ. Bài báo không nói đoạn đo → lựa chọn cài đặt, ghi rõ.
- **(D) (A) + chỉ đánh giá khi tải đủ dày** (ví dụ của người dùng; dựa vào "observed demand"): chỉ áp luật 5×/0,5× khi cửa sổ 60 s có ≥ k request IW và dự báo cửa sổ ≥ k request trung bình; không đủ thì `hold`. k = 5, chốt trước, **không có nguồn bài báo** (chọn để sai số tương đối của số đếm Poisson ≈ 1/√5 ≈ 45%). Khác (C): (C) giảm nhiễu bằng cửa sổ dài, (D) bỏ qua lúc tải thưa (3B sẽ gần như không bao giờ đánh giá).

**Tiêu chí chọn (ghi TRƯỚC khi đo; không chọn theo IH):**
1. Phép kiểm oracle ngoại tuyến (phát lại thời điểm gọi đã ghi trong log `oracle/lt/lt_ua`, dữ liệu như mục 4, không chạy mô phỏng): với dự báo đúng tuyệt đối, trung vị tỉ lệ của **cả 4 mô hình** trong [0,9; 1,1] và tỉ lệ số lần đánh giá ra ≥ 5× hoặc ≤ 0,5× ≤ 1% ở mỗi mô hình.
2. Nhiều phương án đạt (1) → chọn phương án thay đổi ít nhất theo thứ tự (A) < (B) < (D) < (C); (D) chỉ chọn nếu (A), (B) trượt, và ghi rõ k không có nguồn; không phương án nào đạt → báo, không tự đặt ngưỡng mới.
3. Không đổi ngưỡng 5× / 0,5×, cửa sổ 20 phút, điều kiện `changes ≤ 0` (D38).
4. Một vòng; không thử biến thể sau khi xem số.

**Test cần có:** đơn vị cho hàm tỉ lệ: (i) tải đều, dự báo đúng → 1 ở mọi thời điểm trong phút; (ii) cửa sổ vắt qua 2 phút có dự báo khác nhau; (iii) dự báo 0 → `hold`, không tăng máy; (iv) (C): đoạn < 60 s không đánh giá; (v) (D): cửa sổ < k request → `hold`; hồi quy: phát lại oracle (tiêu chí 1) thành test với trace nhỏ cố định; bài cũ không LT-UA (Reactive, LT-I, LT-U) chạy lại TRÙNG; pytest toàn bộ.

## 8. Nháp D46 – bảng hiệu năng Llama-3.x đo thật (CHƯA ghi DECISIONS, không đổi bảng)

**Nguồn:** `635bcbd:data/Llama-3.1-8B-tp-{2,4}.csv`, `635bcbd:data/Llama-3.2-3B-tp-{2,4}.csv` (repo gốc SageServe, Shashwat Jaiswal; A100-80GB; 100 dòng mỗi file; công suất ghi 0; không ghi công cụ đo). Notebook gốc `635bcbd:notebooks/combine_perf_model.ipynb` (ô 6, 11) nhân `tensor_parallel` × 2, tức gán file tp-2 → TP 4, tp-4 → TP 8, **không ghi lý do** – đây là giả định lấy từ notebook. Phương án khác: hiểu đúng như tên file (tp-4 = TP 4), khi đó TP 8 (mức mô phỏng dùng) **không có số đo**. Hệ số 0,44 / 0,16 ở mục 5 và (i) dưới đây phụ thuộc giả định này.

**Quy đổi (mục 5):** `prompt_time` (s) × 1000 → ms; `token_time` (s, tổng thời gian sinh) × 1000 / `token_size` → ms mỗi token; `e2e_time` × 1000. Kiểm sau quy đổi: `e2e` ≈ `prompt` + `token_size` × `token_time` như Llama-2 (lệch ≤ 1%); không âm; tăng theo `batch_tokens`.

**18 khóa chung có đủ không:** mô hình hiệu năng nội suy theo `batch_tokens` = prompt × batch trên từng (mô hình, phần cứng, TP), lấy trung vị theo `batch_tokens`, ngoại suy tuyến tính ngoài dải (`performance_model.py:100-117`, `fill_value="extrapolate"`). Mô phỏng dùng TP 8. File tp-4 có 8 mức `batch_tokens` 128–16384; Llama-2 TP 8 có thêm 32768 → **đủ cho dải 128–16384, thiếu 32768 (phải ngoại suy)**. 18 khóa chung chỉ dùng để so hệ số, không phải điều kiện dùng.

**Phần thiếu – phương án (ghi trước):**
- (i) A100 TP 8 = file tp-4 quy đổi; A100 TP 4 = file tp-2; A100 TP 2: không có số đo → bỏ (mô phỏng không dùng).
- (ii) `batch_tokens` 32768: ngoại suy tuyến tính như mô hình hiện có; ghi số lần mô phỏng gọi ngoài dải 16384 (log) để biết ảnh hưởng.
- (iii) H100 / H100-pcap (họ `h100`, `sens2/h100`): không có số đo Llama-3.x → (a) giữ Llama-2 H100 × hệ số hiện tại (ghi rõ là suy), hoặc (b) Llama-2 H100 × hệ số A100 đo được (trung vị theo `batch_tokens`). Tiêu chí: chọn (b) chỉ nếu tỉ số Llama-3/Llama-2 trên A100 ổn định theo `batch_tokens` (hệ số biến thiên ≤ 20%); không thì (a). Ghi trước, chấm sau khi quy đổi.
- (iv) Bí danh `C`, `D` (945 dòng mỗi cái, trùng hệt `llama3.1-8b`, `llama3.2-3b`; dùng cho cấu hình ký hiệu `us3-new`): cập nhật cùng lúc bằng cùng số, giữ trùng hệt; test kiểm trùng.
- (v) θ của Llama-3.x (`data/theta_tps_v2.csv`) đo lại bằng `benchmark_theta.py` (cách D30) trên bảng mới, vì θ phụ thuộc bảng hiệu năng.

**Test:** bảng mới đọc được bởi `DatabasePerformanceModel`; Bloom/Llama-2 không đổi (so từng dòng); dự đoán prompt/token của Llama-3.x tại vài `batch_tokens` khớp số đo quy đổi; pytest toàn bộ.

## 9. Ước tính một lần chạy lại gộp (router `prompt1` + D45 + D46)

- **Phạm vi:** router (TokenJSQ) và bảng hiệu năng dùng cho mọi chiến lược kể cả Reactive → chạy lại **toàn bộ T48: 91 bài** (lt 4, oracle 12, week 4, nov2024 4, burst 4, niw 8, scale5 4, theta177 4, h100 4, sched 8, s4 2, s4load 1, chiron 1, sens 21, sens2 10), cộng đo lại θ Llama-3.x (D46 (v)) trước khi chạy. 8 bài `router_prompt1`/`router_pool` của D41 bị thay thế.
- **Thời gian:** tổng thời gian từng bài ở T48 (cộng `thoi_gian_s` trong các `INDEX.csv`) 167.673 s ≈ 46,6 giờ tuần tự; hàng đợi T48 lần trước chạy 23/11 22:24 → 25/11 10:39 ≈ 36 giờ thực (kể cả phân tích). Ước **35–45 giờ thực**, week quyết định: mỗi bài 3,5–3,9 giờ, RAM đỉnh 4,48 GB, ngân sách chỉ cho khoảng 1 bài week một lúc – đợt week T48 chạy 23/11 22:24 → 24/11 13:27 ≈ **15 giờ thực cho 4 bài** (`_hang_t48m.log`); thêm θ và phân tích, doi_chieu khoảng 3–5 giờ. Bảng mới làm Llama-3.x chậm hơn ở prefill (8B ×0,44 thay 0,25; 3B ×0,30 thay 0,10) nên số instance và thời gian có thể tăng nhẹ (chưa ước được).
- **Dung lượng:** T48 hiện chiếm khoảng 57,2 GiB (`t48m` 48,4 + `t48_d40/lt` 5,5 + `sens` 2,1 + `sens2` 1,1; `du -sk` lúc 17:56, `nhom_a/dung_luong.txt`). Ổ D còn 25,2 GiB, E còn 68,3 GiB → **không đủ trên D**; ghi lên E thì E còn khoảng 11,1 GiB, dưới ngưỡng dừng 15 GB. Cần dọn trước (ví dụ gọn `detailed/` của bài cũ theo kiểu đợt 5, hoặc lưu trữ bản T48 cũ) – việc cần duyệt riêng.
- **Dòng RESULTS sẽ đổi:** gần như mọi dòng có số: bảng chấm 22–46 (router đổi cả Reactive; D46 đổi IH và θ hai mô hình nhỏ; D45 đổi LT-UA), bảng tuần 50–57, bảng "Khác biệt v2.1 → T48" 59–72 (thêm một bậc), Hạn chế 74–84 (chỗ có số), Phụ lục θ 177 (85–102), Phụ lục góp ý 103–118 (router thành mặc định thì bảng 3 cách đếm cần đo lại hoặc bỏ), Kiểm tra cuối 119–134 (số claim doi_chieu, kiểm tái lập), "Cách đọc số tiết kiệm" và "Lệch còn mở" 135–144; SENSITIVITY toàn bộ bảng. Không đổi: các dòng chỉ trích bài báo hoặc mâu thuẫn trong bài báo (mục loại C, 150–158), trừ chỗ có số mô phỏng.

## 10. T48b đợt 1 – phát lại D45 (01/12/2026; `phat_lai_d45.py` → `nhom_a/phat_lai_d45.json`)

Quyết định ghi trước ở DECISIONS (commit `2eb5468`, đã push) rồi mới phát lại, một vòng. Kiểm bộ phát lại: tính lại công thức cũ (60 s trượt / dự báo phút lịch) khớp tỉ lệ đã ghi, lệch 0 ở cả 4 mô hình.

| Phương án | Bloom (lần đánh giá; trung vị; % cực trị) | Llama-2 | Llama-3.1-8B | Llama-3.2-3B | Đạt tiêu chí 1 |
|---|---|---|---|---|---|
| A (dự báo nội suy 60 s) | 1091; 1,00; 0,27% | 1173; 1,00; 0% | 2727; 0,97; 9,83% | 7828; 0,43; 54,43% | Không |
| B (A + dự báo 0 → giữ) | 1091; 1,00; 0,27% | 1173; 1,00; 0% | 2727; 0,97; 9,83% | 7671; 0,41; 55,55% | Không |
| C (tích lũy từ đầu cửa sổ 20 phút) | 1038; 1,00; 0% | 1114; 1,00; 0% | 2569; 1,00; 0% | 7264; 0,98; **3,36%** | Không (3B cực trị > 1%) |
| D (A + chỉ khi ≥ 5 request) | 1091; 1,00; 0,27% | 1173; 1,00; 0% | 2573; 0,98; 8,51% | 80; 0,99; 11,25% | Không |

**Kết luận theo D45: không phương án nào đạt → DỪNG, báo người dùng.** Không cài D45, không nới tiêu chí. Gần nhất là (C): mọi mô hình trung vị 0,98–1,00, ba mô hình 0% cực trị, chỉ 3B 3,36% (> 1%).

### Vòng 2 (quyết định ghi trước ở D45, commit `db45dad`; `phat_lai_d45_v2.py` → `nhom_a/phat_lai_d45_v2.json`)

| Phương án | Bloom | Llama-2 | Llama-3.1-8B | Llama-3.2-3B | Đạt |
|---|---|---|---|---|---|
| C (nhắc lại vòng 1, trùng hệt) | 1038; 1,00; 0% | 1114; 1,00; 0% | 2569; 1,00; 0% | 7264; 0,98; 3,36% | Không |
| **E = C + ≥ 5 request IW** | 1038; 1,00; 0% | 1114; 1,00; 0% | 2569; 1,00; 0% | **6000; 0,99; 0%** | **Có** |

Cực trị còn lại của (C): 244 lần, đều ở Llama-3.2-3B, đều ≤ 0,5×, rơi vào phút 1 (165), 2 (48), 3 (25), 5 (6) của cửa sổ 20 phút – lúc đoạn cộng dồn còn ít request. (E) không còn cực trị nào. **Theo D45: cài (E).**
