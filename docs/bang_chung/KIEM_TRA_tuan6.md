# Kiểm tra đầu ra Tuần 6 (T26–T30), 4/11/2026

**Vị trí file (sắp xếp lại 10/11/2026):** file của mỗi đầu việc nằm trong `<Họ tên>/<Txx - tên đầu việc>/` của thư mục tuần này (bản gốc thành viên nộp ở `_goc/`, thư mục làm việc ở `_lam_viec/`; đầu việc chỉ có 1 file thì file nằm thẳng trong `<Họ tên>/`). Tên file trần trong các bảng dưới đây là tên trong thư mục đó. Bảng đường dẫn cũ → mới: `<bài tuần>/_quan_ly/SAP_XEP_OUTPUT.md`.

- **Nguồn:** sheet Plan, tải lúc 16:30 ngày 4/11/2026, lưu ở `<bài tuần>/_quan_ly/_plan_snapshot_2026-11-04.xlsx`. Link và sha256 của từng file ở `_nguon.txt`.
- **Căn cứ đối chiếu:** bài báo `2502.14617v3.pdf`, repo nhánh `pha4-6-v2`, kết quả v2 ở `D:/SageServe_results/v2/full`.
- **Cách sửa:** bản đã sửa dùng track changes và comment của Word (tác giả "Kiểm tra T21–T30 (Claude)").
- **Phân loại:** SAI / V1 / THIẾU / GÓP Ý, như ở Tuần 5.

| Mã | Người | File | Trạng thái trên sheet | Đạt tiêu chí Plan | Phát hiện | Bằng chứng | Giá trị cũ → mới |
|---|---|---|---|---|---|---|---|
| T26 | Trần Tuấn Đạt | `Trần Tuấn Đạt_Tuần 6.docx` (chép nguyên) | Hoàn thành, 100% | đủ | **Khớp §5:** biến δ; ràng buộc vùng Σ(n+δ)θ ≥ ε·đỉnh vùng; ràng buộc toàn cục ≥ đỉnh của tổng (không phải tổng các đỉnh); δ ≥ −n; mục tiêu min γ + μ với γ = Σαδ, μ = Σσ·max(0, δ); σ = α × thời gian khởi động. **Khớp `long_term_allocation.py`:** biến phụ `delta_pos` = p của tài liệu, PuLP/CBC. **GÓP Ý:** (1) nên ghi giá trị repo đang dùng: ε = 0,9 (bài báo không cho số), α = 10 (tương đối), khởi động 600 s; (2) mục 6 yêu cầu "chỉ tạo action khi solver tối ưu", nhưng code chưa kiểm trạng thái solver (việc của code, không phải của tài liệu) | Bài báo trang 12; `long_term_allocation.py:38-61`; `configs/global_arbiter/milp.yaml:11-13` | – |
| T27 | Dương Tiến Đạt | `Dương Tiến Đạt_Tuần 6.docx` (đã sửa: 36 thay đổi, 9 comment; 4/11/2026 thêm hàng "TVAR chuẩn hóa (v2)" ở Bảng 2 và Bảng 3, Word đếm 38 thay đổi, 11 comment), `.ipynb` (chạy lại trên v2, có output), 6 `.csv` v2, `_module_v1.py`, `_beta_hau_xu_ly.py` | Hoàn thành, 100% | một phần → đủ phần số (trừ TVAR) | **Đổi từ THIẾU một phần** (`module_v1.py` trước bị chặn bởi trang Virus scan) sang chấm theo nội dung. **V1 → v2:** cài `hmmlearn` 0.3.3 (pip, môi trường `sim`, không sửa `requirements.txt`; DECISIONS.md D26). Chạy bản copy notebook trên v1 trước: ARIMA, Moving Average, HMM ra đúng mọi số trong báo cáo tới chữ số đã in (đỉnh dự báo từng cửa sổ lệch tương đối: ARIMA ≤ 3,2e-5, do bộ tối ưu của statsmodels; HMM ≤ 1e-13; MA 0), nên đã tính v2. **TVAR không ra đúng trên v1** (MAPE 90,12 so với 90,10%, đỉnh dự báo lệch tới 3,4% ở một cửa sổ): RLS khởi tạo cov = 1e4·I trên dữ liệu ~1e5–1e6 TPM rất nhạy làm tròn. Chạy lại cùng máy thì ra đúng như cũ (tất định), nhưng chỉ đổi thứ tự phép nhân ma trận đã ra 283.901,6 so với 293.626,8 (bản nộp 283.950,3). Vì vậy giữ số TVAR cũ, gắn comment, v2 chỉ ghi tham khảo; **Bổ sung 4/11/2026 (người dùng yêu cầu): biến thể "TVAR chuẩn hóa"** = chia TPM cho trung bình cửa sổ huấn luyện 60 phút, giữ nguyên RLS, dự báo xong nhân lại (`Dương Tiến Đạt/T27 - Mở rộng forecast, buffer β/_lam_viec/_chay_lai_T27/tvar_chuan_hoa.py`). Tiêu chí ổn định do người dùng đặt trước khi chạy: đổi thứ tự nhân ma trận (cùng cách lần kiểm trước) thì đỉnh dự báo lệch < 0,1%. Kết quả trên v2, 72 cửa sổ: TVAR gốc lệch tới 3,3%, TVAR chuẩn hóa lệch tối đa 7,9e-13 → **ổn định**. Hàm RLS viết lại cho đúng đỉnh dự báo TVAR gốc của notebook v2 (lệch 0). Số v2 của TVAR chuẩn hóa: MAPE 91,08%, RMSE 46.064 TPM, Peak APE 35,50% → 34,32% sau β, thiếu đỉnh 66/72 trước và sau β, β TB 1.353,07 TPM (`Dương Tiến Đạt/T27 - Mở rộng forecast, buffer β/_lam_viec/_chay_lai_T27/v2/tvar_chuan_hoa/tom_tat.json`). Thêm thành hàng riêng có comment; hàng TVAR cũ giữ nguyên; các file `.csv` v2 vẫn có dòng TVAR, đọc kèm chú thích này. **β:** notebook không có bước hậu xử lý β; đã viết lại theo đúng mô tả của bạn (`beta_hau_xu_ly.py`), chạy trên v1 với file detail đã nộp cho lại đúng 3 file β (lệch ≤ 1e-12), rồi tính v2. **GÓP Ý:** (1) chỉ dùng cửa sổ 60 phút, còn Fig. 17 so 4 cửa sổ; (2) MAPE theo phút khác đại lượng sai số đỉnh giờ của `compare_forecasters.py`; (3) nên nộp kèm script β. (Rút lại GÓP Ý cũ về `max_windows=8`: tập test từ phút 1080 chỉ chứa đủ 6 cửa sổ, nên không mâu thuẫn.) Công thức β khớp `global_arbiter.py:211` | `<bài tuần>/Tuần 6/Dương Tiến Đạt/T27 - Mở rộng forecast, buffer β/_lam_viec/_chay_lai_T27/` (`kiem_v1/`, `v2/`, `beta_hau_xu_ly.py`, `run_notebook.py`); `module_v1.py:62-71` (TVAR) | ARIMA MAPE 88,27 → 89,08%, RMSE 40.689 → 42.020, Peak APE 35,80 → 35,73%; HMM 92,31 → 93,38%, 47.370 → 49.016, 35,83 → 35,90%; MA 92,42 → 93,54%, 47.822 → 49.724, 36,34 → 36,43%. MAPE Bloom: ARIMA 17,59 → 20,83, HMM 21,16 → 25,42, MA 21,34 → 25,81%. Peak APE sau β: ARIMA 34,61 → 34,55, MA 35,18 → 35,26, HMM 34,67 → 34,74%. Không đổi: β TB 1.353,07 TPM, số cửa sổ thiếu đỉnh, 3 mô hình nhỏ hơn. TVAR: giữ số cũ |
| T28 | Vũ Hoàng Ân | `Vũ Hoàng Ân_Tuần 6.md` + 2 hình + `_sai_so_du_bao.csv` (làm mới, số v2) | Hoàn thành, 0% | đủ | Làm mới theo Phần B. Không có link trên sheet; ô "Tài liệu" để trống | xem file | – |
| T29 | Đoàn Việt Đức | `Đoàn Việt Đức/T29 - Benchmark θ, σ, α/_goc/T29_Đoàn Việt Đức_Bao_cao_SageServe_Benchmark_Theta_Sigma_Alpha.pdf` (3 trang), `Đoàn Việt Đức/T29 - Benchmark θ, σ, α/_goc/T29_Đoàn Việt Đức_SageServe_Benchmark_Data.zip` (3 script, 11 file kết quả, `evidence/` 9 điểm); chép nguyên, không sửa (bản PDF không sửa được bằng track changes) | Hoàn thành, 0% (sheet tải lại 21:56 4/11/2026) | đủ (có bảng θ, α, σ) | **Cập nhật 4/11/2026: đổi từ THIẾU** (bản kiểm trước ghi ô "Tài liệu" trống). Link Drive cần đăng nhập, dùng zip người dùng tải tay. **Không có V1:** benchmark dùng tải tổng hợp (512 token vào, 128 ra, đến đều), không đọc trace. **Đúng:** θ = số hoàn tất trong cửa sổ × 512 / (giây cửa sổ × 2 instance), kiểm lại Bloom A100: 474 × 512 / (60 × 2) = 2022,4; σ = 600 s khớp `configs/global_arbiter/milp.yaml:13` và REPRODUCE.md dòng 137; reclaim spot trung vị 60,5 s, p95 189,8 s, trần 300 s khớp REPRODUCE.md dòng 137; hệ số startup = α × 600 / 3600 đúng công thức repo (`global_arbiter.py:152`); profile hiệu năng trùng repo (sha256 `5cefcadd…` = `git show HEAD:data/perf_model_4models.csv`; bản trên đĩa chỉ khác CRLF). **GÓP Ý, cần nhóm biết trước khi dùng số:** (1) **θ không thay được θ của repo.** Cách đo khác D7: repo đo trên trace v2 giờ 8 (tỉ lệ output trên input thật), 6 instance, Poisson, ngưỡng TTFT P95 theo Table 1 (Bloom 12,9 s, Llama-2 34,5 s); T29 dùng tải 512/128 cố định, 2 instance, ngưỡng 1 s / 60 s. Kết quả A100: Bloom 2022,4 so với 386,42 (5,2x), Llama-2 4177,07 so với 976,26 (4,3x); `analyze_capacity.py` trên bài Reactive v2 cho TPS/instance khi bộ nhớ 60–80% là Bloom 435,45, Llama-2 844,24 (khớp D14), tức θ T29 gấp 4,6x và 4,9x mức instance thật sự gánh trên trace của nhóm; bài báo §2.1: Bloom 50–177, Llama-2 68–293 TPS. Đưa θ này vào ILP sẽ cấp thiếu máy. README của bạn cũng ghi "không copy θ sang trace khác … hoặc mix IW/NIW mà chưa chạy lại". Bài báo chỉ ghi "input TPS achieved at a target latency", không nêu tải và ngưỡng, nên đây là CÁCH HIỂU, không phải SAI. (2) **α** = giá AWS Capacity Blocks (A100 p4de 20,369; H100 p5 47,757 USD/VM-giờ, tra 4/11/2026); repo dùng α = 10 tương đối. Mỗi bài chỉ có 1 loại GPU nên α nhân đều cả hai vế mục tiêu (`long_term_allocation.py:57`, `global_arbiter.py:150-152`): đổi α không đổi nghiệm ILP về mặt toán. Tỉ lệ H100/A100 = 2,345 chỉ có ý nghĩa nếu sau này trộn GPU. (3) Code nền là `a0d7757` + patch T24 (`0a8727f`), không phải HEAD `pha4-6-v2`; benchmark tắt co giãn và NIW nên phần patch không chạy tới, nhưng chưa kiểm bằng chạy lại. (4) 1,8–38,5% iteration ở các điểm được chọn nằm ngoài miền profile và được ngoại suy (`results/profile_audit.csv`). (5) Llama-3.1, Llama-3.2 là cận dưới (≥), như repo. (6) σ là cấu hình, chưa đo cold-start thật (bạn đã ghi rõ). (7) **Nguồn gốc θ (truy lại 5/11/2026):** request tự sinh 512/128, không lấy từ trace v1 hay v2; chạy lại 2 điểm bằng script của bạn ra đúng số đã nộp; xem mục "T29: nguồn gốc θ" bên dưới. | `<bài tuần>/_quan_ly/_inbox/T29-…/SageServe_Benchmark_Data/results/{theta_results,sweep,vm_cost_startup,startup,profile_audit}.csv`, `manifest.json`; `data/theta_tps_v2.csv`; `python analyze_capacity.py D:/SageServe_results/v2/full/lt/reactive traces/composed_day_3regions_v2.csv` (chỉ 2 tham số: tham số thứ 3 sẽ ghi đè file θ); DECISIONS.md D7, D9, D14; REPRODUCE.md dòng 81-92, 137 | – (không có số V1; θ của repo giữ nguyên) |
| T30 | Bùi Thanh Sơn | `Bùi Thanh Sơn_Tuần 6.docx` (đã sửa: 408 thay đổi, 50 comment; lần 1: 394 / 43, lần 2 ngày 4/11 thêm 6 hình + chú thích Hình 1.1) | Hoàn thành, 0% | một phần → đủ phần số → **đủ** (hình chưa vẽ lại: 5 (ghi nhầm) → 6 → **0**; chờ Sơn duyệt) | **V1:** toàn bộ số §4 (`results/s4` là bài v1), Bảng 2.1–2.4, các bảng dự báo 3.1–3.4 (trace v1) và 8/11 hình (kể cả sơ đồ Hình 1.1). Đã đổi sang v2: Bảng 2.1–3.4, các đoạn văn trích các số đó, Hình 2.2, 2.3, 2.5, 3.1, 3.2 (vẽ lại bằng `plot_slides.py`). Hình 1.1 (sơ đồ có chữ số v1 "575.8 instance-hours", "Giảm 32.7%"), 2.1, 2.4, 3.3, 3.4, 3.5 không có script trong repo, nên chưa vẽ lại; đã gắn comment V1. **SAI:** Bảng 1.1 ghi đã đổi `hydra/launcher: basic`, nhưng `configs/config.yaml:23` vẫn là `ray`. **SAI (cả trên v1):** Bảng 3.1, dòng "TB nhóm lớn" ghi đỉnh 742,7 nghìn TPM, trung bình đúng là 709,4. **GÓP Ý:** nhận định về độ dài prompt/output so với trace O365 chưa có số đo (RESULTS.md D18); mô tả hình dạng tải từng ngày chưa có số; thời gian huấn luyện ARIMA "0,68 s" không rõ nguồn. **Đã kiểm, đúng:** Table 1 bài báo ở Bảng 2.4; mô tả code gốc ở Bảng 1.1 (ngưỡng 50/25, `feed_async` ngược, 155/65 s, ray 10.0.0.9); spin-up 600 s / reclaim log-normal | `analyze_s4.py`, `check_paper_rules.py` trên `$R/s4`; `<bài tuần>/Tuần 6/Bùi Thanh Sơn/T30 - Đánh giá chất lượng dự báo/_lam_viec/_tinh_lai/bang_du_bao.py` (tính lại đúng từng số v1 của Bảng 3.1–3.3 trước khi áp cho v2) → `ket_qua_v2.txt`; `compare_forecasters.py` → `Bùi Thanh Sơn/T30 - Đánh giá chất lượng dự báo/_lam_viec/_tinh_lai/forecasters_v2/forecasters.csv`; `configs/config.yaml:23` | Instance-hours tổng 575,75 / 387,50 (−32,70%) → 592,25 / 408,25 (−31,07%). NIW 18.730 / 18.740 → 42.138 / 42.150. MAPE đỉnh giờ TB nhóm lớn 24,5 → 26,0%; Bloom East 19,5 → 21,2%. Thứ Bảy 75.654 TPM (−80%), MAPE 51,2% → 155.409 (−56%), 33,9%. Bias TB giờ 21–23h +16,4 → +19,7%. ARIMA-60 ~24,5–25,0% → ~26,7–27,1%; TVAR-60 ~24,5 → ~25,1%. Toàn bộ giá trị cũ → mới nằm trong track changes của file |

## T29: nguồn gốc θ (truy lại 5/11/2026)

**Bảng θ trong bài nộp** (`<bài tuần>/_quan_ly/_inbox/T29-…/SageServe_Benchmark_Data/results/theta_results.csv`, `manifest.json`, `benchmark_theta.py` của Đức):

| Mô hình | GPU | θ (ngưỡng 1 s / 60 s) | Đơn vị | Cách đo | Script / lệnh | Nguồn request | Cấu hình | Ngày đo |
|---|---|---|---|---|---|---|---|---|
| Bloom-176B | A100 | 2022,4 / 2022,4 | token **vào** / giây / instance | Mức tải cao nhất có TTFT P95 (đã trừ 1 s trễ router) ≤ ngưỡng **và** số hoàn tất trong cửa sổ ≥ 95% số đến; θ = số hoàn tất trong cửa sổ × 512 / (giây cửa sổ × 2) | `python benchmark_theta.py --repo <repo> --out <thư mục> --workers 6 --timeout 420` (README của Đức) | **Tự sinh** trong hàm `trace()`: mọi request 512 token vào, 128 ra, đến cách đều 1/rate giây, chỉ IW-F (SLA 1 s). Không đọc trace nào; 9 file `evidence/*/trace.csv` không trùng sha256 nào trong `traces/SHA256SUMS` (v1) hay `SHA256SUMS_v2` | 2 instance warm, 8 GPU/instance (TP 8), 1 vùng, FCFS, token-JSQ, không co giãn, không NIW; warm-up 30 s, cửa sổ ≥ 60 s và ≥ 100 request, thêm 20 s; mô phỏng tới 3600 s; profile `data/perf_model_4models.csv` (sha256 trùng repo) | 4/11/2026 (`frozen_at` 20:26) |
| Bloom-176B | H100 | 4458,7 / 4770,1 | như trên | như trên | như trên | như trên | như trên | như trên |
| Llama-2-70B | A100 | 4177,1 / 4177,1 | như trên | như trên | như trên | như trên | như trên | như trên |
| Llama-2-70B | H100 | 9612,8 / 9612,8 | như trên | như trên | như trên | như trên | như trên | như trên |
| Llama-3.1-8B | A100 / H100 | ≥ 16375,5 / ≥ 16384,0 (cận dưới) | như trên | như trên | như trên | như trên | như trên | như trên |
| Llama-3.2-3B | A100 / H100 | ≥ 16384,0 / ≥ 32768,0 (cận dưới) | như trên | như trên | như trên | như trên | như trên | như trên |

- **Commit Đức dùng:** `0a8727f` = `a0d7757` + patch T24 (`manifest.json`, `command.json`); không phải `pha4-6-v2` hay main hiện tại.
- **Bảng hiệu năng:** dùng qua simulator (`performance_model.db_path=data/perf_model_4models.csv`), không đọc thẳng một dòng cố định nào. `profile_audit.csv` ghi 1,8–38,5% iteration ngoài miền profile (ngoại suy).
- **Chạy lại để xác nhận** (bản copy `D:/SageServe_results/quyet_dinh/scripts/benchmark_theta_duc.py` (kết quả `theta_duc_chay_lai/`), worktree tạm `a0d7757` + `git apply` patch T24, chỉ đổi symlink thành chép file vì Windows): `--point bloom-176b:a100-80gb:8.17518 --point llama2-70b:a100-80gb:17.07425` cho đúng 2022,4 và 4177,07; TTFT P95 0,4392 / 0,3466 s, tỉ lệ hoàn tất 0,967 / 0,956, trùng `metrics.json` đã nộp. Chạy khoảng 1 phút.

**θ của repo** (D7, D9; REPRODUCE.md dòng 45, 81–92):
- `data/theta_tps.csv` (v1): `benchmark_theta.py` của repo (từ commit `3e75138`, 2/11/2026) trên `traces/composed_day_3regions.csv` (v1), giờ 8 (`--hour 8`). Trước đó (`5bc0fc8`, `a0d7757`) θ đo bằng `analyze_capacity.py` trên bài Reactive.
- `data/theta_tps_v2.csv` (D9, `d54f78f`): đo lại **chỉ Bloom** trên `traces/composed_day_3regions_v2.csv` giờ 8; mô hình khác giữ θ v1 vì tải không đổi.
- Cách đo của repo: 6 instance cố định, 1 vùng, không co giãn, request IW **lấy mẫu từ trace** (giữ tỉ lệ IW-F/IW-N cả ngày), đến theo Poisson; warm-up 600 s, phát tải 2400 s, xả 1800 s; ngưỡng TTFT P95 theo Table 1 (Bloom 12,9 s, Llama-2 34,5 s, Llama-3.x 1 s); request chưa có TTFT tính là vượt; θ nội suy tại điểm P95 cắt ngưỡng (`benchmark_theta.py` dòng 1–30).

| Mô hình (A100) | θ T29 | θ repo v1 | θ repo v2 | T29 / repo v2 | Tải 1 instance gánh khi bộ nhớ 60–80% (`analyze_capacity.py`, Reactive v2) | Điểm chẩn đoán: cách đo của Đức + request lấy mẫu trace v2 giờ 8 |
|---|---:|---:|---:|---:|---:|---:|
| Bloom-176B | 2022,4 | 338,62 | 386,42 | 5,23x | 435,45 | **82,13** (ngưỡng 60 s); ngưỡng 1 s: không mức nào đạt |
| Llama-2-70B | 4177,07 | 976,26 | 976,26 | 4,28x | 844,24 | không đo |
| Llama-3.1-8B | ≥ 16375,47 | 4145,95 | 4145,95 | ≥ 3,95x | – | không đo |
| Llama-3.2-3B | ≥ 16384,0 | ≥ 16940,66 | ≥ 16940,66 | ≈ 0,97x | – | không đo |

**Khác nhau ở định nghĩa:** cùng đơn vị (token vào / giây / instance; ILP nhân 60 ra TPM). Khác ở:
(1) **độ dài request**: 512/128 cố định, so với trace v2 giờ 8 (input trung vị Bloom 1519, Llama-2 1380 token; output trung vị 432, 544; P90 output chạm trần 4096; tỉ lệ token ra/vào 0,55 và 0,63, so với 0,25);
(2) **cách đến**: đều, so với Poisson;
(3) **ngưỡng**: 1 s / 60 s + hoàn tất ≥ 95% trong cửa sổ 60 s, so với TTFT P95 theo Table 1;
(4) **số instance và độ dài đo**: 2 instance, cửa sổ 60 s, so với 6 instance, 2400 s.
Không cách nào dùng mức bộ nhớ 60–80% (đó là `analyze_capacity.py`, chỉ dùng cho cổng T9).

**Điểm chẩn đoán** (`D:/SageServe_results/quyet_dinh/scripts/benchmark_theta_duc_mau_v2.py`, kết quả `theta_chan_doan_mau_v2/`: script của Đức, chỉ thay cặp 512/128 bằng cặp (input, output) lấy mẫu seed 42 từ IW của trace v2 giờ 8, đếm token vào thật; thang tải bắt đầu 0,0625 req/s thay vì 0,5 vì 0,5 đã trượt). Bloom A100: θ = 82,13 (ngưỡng 60 s, tải 0,105 req/s, TTFT P95 1,50 s, hoàn tất 0,960); ngưỡng 1 s không mức nào đạt (TTFT P95 ≥ 1,45 s ngay ở 0,0625 req/s). Chạy khoảng 30 giây. Chỉ để tách nguyên nhân, không dùng làm θ.

**Kết luận:**
- θ của T29 đo trên **request tự sinh 512/128**, không lấy từ trace v1, v2 hay thẳng từ bảng hiệu năng.
- θ lớn gấp 4,3–5,2 lần θ repo chủ yếu vì **request ngắn hơn nhiều**: giữ nguyên cách đo của Đức, chỉ đổi sang độ dài lấy mẫu từ trace v2, θ của Bloom tụt từ 2022,4 xuống 82,13, dưới cả θ repo (386,42). Phần chênh còn lại do **tiêu chí đạt**: Đức đòi hoàn tất ≥ 95% trong 60 s, request trả lời dài khó đạt; repo dùng ngưỡng Table 1.
- Bài báo §2.1: "we focus on input TPS that a model instance can serve. The VM type and model type will determine the instance's performance, defined as input TPS achieved at a target latency [25]. E.g. Llama2-70B [41] and Bloom-176B [7] models can achieve Q1–Q3 performance of 68–293 TPS and 50–177 TPS respectively on 8× Nvidia A100 GPUs". §5: "We assign values to θi,k by benchmarking model i on GPU k, αk using publicly available GPU VM costs and σi,k as the product of alpha_k with the average start up time of the model i on GPU k".
- Bài báo không nêu tải dùng để benchmark; 50–177 TPS (Bloom) là mức đạt trên tải thật. Cách đo trên request lấy từ trace (như repo) gần ý này hơn; điểm chẩn đoán với request trace (82,13) nằm trong dải 50–177, còn 2022,4 thì không. Ngược lại, α của Đức (giá VM công khai) đúng chữ §5 hơn α = 10 của repo.
- Không đổi θ của repo; nhóm quyết (xem `docs/bang_chung/QUYET_DINH_NHOM.md`).

## Vướng mắc B2: θ của T29 khác cách đo của repo

- **Chuyện gì:** θ T29 (Bloom A100 2022,4) gấp 5,2 lần θ repo v2 (386,42) và gấp 4,6 lần mức một instance gánh thật trên trace v2 (435,45).
- **Nguyên nhân:** request tự sinh 512/128 (ngắn hơn trace v2 khoảng 3 lần ở input, 3–4 lần ở output); cùng cách đo nhưng request lấy mẫu trace v2 thì ra 82,13.
- **Ảnh hưởng nếu dùng:** ILP offline trên dự báo v2 giờ 1–23 đặt mục tiêu 427 instance-giờ so với 1410 (0,30x); Bloom 202 so với 973 (`D:/SageServe_results/quyet_dinh/ilp_offline/`). Kết quả mô phỏng ở `docs/bang_chung/QUYET_DINH_NHOM.md`.
- **Trạng thái:** chờ nhóm quyết cách đo θ; θ repo giữ nguyên.

## Cột mốc M3a (Forecast v1), kết luận lại 4/11/2026

- **Tiêu chí** (sheet, tab "Kế hoạch tuần", tuần 6): "MAPE/RMSE theo (mô hình, vùng); bảng θ, α, σ; công thức ILP được chốt".
- **MAPE/RMSE theo cặp:** có (T27, `Dương Tiến Đạt_Tuần 6_forecast_comparison_summary.csv`, 12 cặp × 4 phương pháp).
- **Bảng θ, α, σ:** có (T29, nộp 4/11/2026).
- **Công thức ILP:** có (T26).
- **Kết luận: M3a ĐẠT về nội dung.** Lưu ý: θ của T29 đo theo cách khác repo và không dùng thay `data/theta_tps_v2.csv` (xem dòng T29). Sheet vẫn ghi tuần 6 "Trễ hạn".

## Ghi chú về các số T30 tính lại

- **Định nghĩa:** `bang_du_bao.py` dùng đúng định nghĩa đỉnh giờ của `generate_causal_arima_forecasts.mape_hourly_peak`.
  - Bỏ giờ 0.
  - Ngày 1, 2 của trace tuần là thứ Bảy, Chủ Nhật, theo cách T30 gán ngày.
  - Mức giảm của thứ Bảy so với trung bình đỉnh thứ Hai–thứ Năm, cùng cách tính ra con số −80% ở bản v1.
- **Kiểm định nghĩa:** chạy script trên trace v1 cho lại đúng từng số của Bảng 3.1–3.3 bản cũ, trừ ô 742,7 (là lỗi cộng).
- **Thời gian huấn luyện ở Bảng 3.4:** đo trên laptop nhóm khi đang chạy 3 mô phỏng cùng lúc, nên chỉ dùng để so tương đối giữa các mô hình (TVAR ≈ 21x, HMM ≈ 4x ARIMA).

## File Tuần 6 bản v1 từng nằm lẻ trong `<bài tuần>/`

`Vũ Hoàng Ân_Tuần 6_4_forecast_vs_actual.png`, `_5_forecast_error.png`, `_sai_so_du_bao.csv` (26/10/2026, số **v1**): đã chuyển vào `<bài tuần>/Tuần 6/Vũ Hoàng Ân/T28 - Tích hợp Load Predictor/_lam_viec/_v1_2026-10-26/` (người dùng duyệt 4/11/2026), không xóa.

## Nguồn từ zip do người dùng tải tay (4/11/2026)

| Zip | Gán cho | File dùng | Ghi chú |
|---|---|---|---|
| `forecast v1-20261104T094523Z-1-001.zip` | T27, Dương Tiến Đạt | `module_v1.py` (mới) | Thay cho file bị chặn bởi trang Virus scan. Bảy file còn lại trùng sha256 với bản tải từ link, giữ một bản. Có `module_v1.py` nên chạy lại được (sau khi cài `hmmlearn`, D26) |

- Không có file nào không gán được. Không có Mã nào có hai bản khác nhau.

## Hình T30: đã vẽ lại cả 6 hình (4/11/2026, chờ Sơn duyệt)

- **Số hình:** dòng T30 trước ghi "5 hình chưa vẽ lại" nhưng liệt kê 6 (1.1, 2.1, 2.4, 3.3, 3.4, 3.5); đúng là 6. Nay là 0.
- **Đã thay vào bản cuối** bằng track changes, mỗi hình 1 comment "Claude sửa, Bùi Thanh Sơn duyệt" ghi script và nguồn số:
  - 2.1, 2.4, 3.3, 3.4, 3.5: mỗi hình 1 script `<bài tuần>/Tuần 6/Bùi Thanh Sơn/T30 - Đánh giá chất lượng dự báo/_lam_viec/_hinh_v2/hinh_X_Y_v2.py` (chạy ở gốc repo, không chạy mô phỏng), PNG cùng tên; hình gốc đặt cạnh ở `Bùi Thanh Sơn/T30 - Đánh giá chất lượng dự báo/_lam_viec/_hinh_v2/so_sanh/`.
  - 1.1: thay bằng sơ đồ kiến trúc v2 `<bài tuần>/_quan_ly/so_do_kien_truc_v2/` (không có số kết quả); sửa chú thích cho khớp.
- **Số in trên hình khớp nguồn:** 2.1 IH 242,25 / 203,25; 148,00 / 99,00; 101,00 / 53,00; tổng 592,25 / 408,25 (−31,1%). 2.4 trung vị 44,15 / 31,18; 23,92 / 12,12; 1,58 / 0,79%. 3.4 (b) MAPE theo ngày = cột `mape_dinh_%` Bảng 3.3. 3.5 ARIMA-60 MAPE 26,66%, train 0,09 s (= `log.txt`).
- **Khác bản gốc (ghi trong comment):** Hình 3.3 đường "ngày thường" là 5 ngày (bản gốc ghi 7 ngày); Hình 3.4 (b) đổi tiêu đề sang mô tả trung tính (bản gốc khẳng định nguyên nhân "do mẫu số tải nhỏ", chưa kiểm); Hình 3.5 MA không đổi theo cửa sổ trên v2 nên 4 điểm trùng, gộp nhãn.
- **Còn lại trong file:** các comment "V1 (chưa vẽ lại)" cũ vẫn nằm cạnh hình (không xóa comment của lần kiểm trước); comment mới ngay bên dưới ghi đã vẽ lại.
- Xuất PDF có đánh dấu: `Bùi Thanh Sơn/T30 - Đánh giá chất lượng dự báo/_lam_viec/_pdf_kiem/Bùi Thanh Sơn_Tuần 6_track.pdf` (24 trang); đã xem trang 3, 6, 9, 18, 20, 22.

### Nguồn số v2 đã dùng (giữ để tra)

| Hình | Nội dung | Số v2 ở đâu | Lệnh / ghi chú |
|---|---|---|---|
| 1.1 | Sơ đồ kiến trúc (có chữ số trong ảnh) | Thay chữ "575.8 instance-hours" → 592,25 (Siloed v2) và "Giảm 32.7% instance-hours" → 31,07% (Bảng 2.2; `<bài tuần>/Tuần 5/Vũ Hoàng Ân/T23 - Siloed và Unified/Vũ Hoàng Ân_Tuần 5_so_lieu.csv`) | Sơ đồ vẽ tay, chỉ cần sửa chữ |
| 2.1 | Fig. 8a 3 panel: số instance mỗi 15 phút + nhãn instance-hours | Số instance theo thời gian: `D:/SageServe_results/v2/full/s4/{unified,siloed}/memory/*.csv` (số instance khác nhau theo `time`, đỉnh mỗi 15 phút). Nhãn IH: cột `instance_hours` trong `<bài tuần>/Tuần 5/Vũ Hoàng Ân/T23 - Siloed và Unified/Vũ Hoàng Ân_Tuần 5_so_lieu.csv` (Bloom 242,25 / 203,25; Llama-2 148,00 / 99,00; 8B, 3B 101,00 / 53,00) | Cách tính giống `analyze_s4.py` dòng 39-48 và `plot_slides.py nv1` (hình `_2_instances_over_time.png` đã vẽ đúng chuỗi này, từng panel) |
| 2.4 | Boxplot bộ nhớ hiệu dụng (Fig. 8b) | Chuỗi `util` = Σ memory / Σ max_memory theo (mô hình, time) từ `$R/s4/{unified,siloed}/memory/*.csv`; tứ phân vị kiểm lại với `mem_util_q1/median/q3_%` trong `_so_lieu.csv` (vd. Bloom Unified 35,54 / 44,15 / 54,36%) | `analyze_s4.py` dòng 39-48 (`util`), bỏ giờ 0 nếu dùng `--skip_hours 1` như RESULTS.md |
| 3.3 | Sai số theo giờ trong ngày (MAPE, bias) | Bảng theo khung giờ: `<bài tuần>/Tuần 6/Bùi Thanh Sơn/T30 - Đánh giá chất lượng dự báo/_lam_viec/_tinh_lai/ket_qua_v2.txt` (Bảng 3.2). Số theo từng giờ: hàm `hourly()` trong `<bài tuần>/Tuần 6/Bùi Thanh Sơn/T30 - Đánh giá chất lượng dự báo/_lam_viec/_tinh_lai/bang_du_bao.py` (cột `act_peak`, `pred_peak`, `act_mean`, `pred_mean`, `bias_*`) | `python "<bài tuần>/Tuần 6/Bùi Thanh Sơn/T30 - Đánh giá chất lượng dự báo/_lam_viec/_tinh_lai/bang_du_bao.py" traces/composed_day_3regions_v2.csv traces/forecasts/composed_day_3regions_v2 traces/composed_week_3regions_v2.csv traces/forecasts/composed_week_3regions_v2` |
| 3.4 | Trace 1 tuần: đỉnh thực vs dự báo Bloom East + MAPE theo ngày | Trace `traces/composed_week_3regions_v2.csv`, dự báo `traces/forecasts/composed_week_3regions_v2/final_bloom-176b_prod_1minute_region2_arima.csv`; MAPE/WAPE theo ngày: `ket_qua_v2.txt` (Bảng 3.3) | cùng lệnh như Hình 3.3; ngày 0 = thứ Sáu |
| 3.5 | Fig. 17: MAPE vs thời gian huấn luyện, 4 mô hình × 4 cửa sổ | `<bài tuần>/Tuần 6/Bùi Thanh Sơn/T30 - Đánh giá chất lượng dự báo/_lam_viec/_tinh_lai/forecasters_v2/forecasters.csv` (cột `series, model, window, mape_%, train_s`; trung bình theo `model, window` in ở cuối `log.txt`) | `python compare_forecasters.py traces/composed_day_3regions_v2.csv --out <thư mục>`; thời gian đo khi máy chạy song song mô phỏng, chỉ so tương đối |

## Cập nhật số v2.1 (10/11/2026)

Theo `docs/bang_chung/SO_DOI_V21.md`; nguồn `D:/SageServe_results/v21/s4`. Bản trước khi sửa: `_lam_viec/_v2_truoc_v21/`. Docx: track changes, tác giả "Cập nhật số v2.1 (Claude)", comment "số v2.1 sau sửa lỗi D29/D30".

| Đầu việc | File | Chỗ sửa | Giá trị cũ → mới | Cách sửa |
|---|---|---|---|---|
| T30 | `Bùi Thanh Sơn_Tuần 6.docx` | Tóm tắt, Bảng 2.2, đoạn 2.3–2.4, ô Bảng tổng kết | tổng 592.25 / 408.25, 31.07%, lệch 3.4 điểm → 595.75 / 411.25, 30.97%, lệch 3.5 điểm; Bloom 242.25 / 203.25 (−16.10%, giảm 39.00 ih) → 246.75 / 205.75 (−16.62%, 41.00 ih); Llama-2 148.00 / 99.00 (−33.11%) → 147.00 / 99.50 (−32.31%); "tăng thêm ~43–55 ih" → "~48–58 ih"; E2E P95 tăng tối đa 0.7% → 0.8%; NIW E2E Bloom 101.63 → 101.05 s, Llama-2 79.47 → 79.21 s; R = v2/full → v21 | track changes |
| T30 | nt | Bảng 2.1 (`check_paper_rules`) | NIW 42,138 → 42,139 (Unified); cooldown 1,272 / 1,311 → 1,736 / 1,698 sự kiện; IW 295,019 / 295,020 → 295,021 / 295,021 | track changes, số từ lần chạy lại trên v21 |
| T30 | nt | Bảng 2.3 (bộ nhớ) | Bloom S 22.38 / 31.18 / 39.58 → 21.93 / 31.11 / 39.58, U 35.54 / 44.15 / 54.36 → 35.53 / 44.10 / 54.07, +12.97 → +12.99 điểm; Llama-2 S trung vị 12.12 → 11.97, Q3 24.19 → 22.40, U 15.37 / 23.92 / 42.40 → 15.06 / 23.10 / 40.37, 1.97× → 1.93× | track changes |
| T30 | nt | Bảng 2.4 (P95) + đoạn "Thứ ba" | TTFT Bloom 5.15 / 5.06 (−1.7%) → 5.18 / 5.24 (+1.2%); Llama-2 5.39 / 4.73 (−12.2%) → 6.22 / 5.16 (−17.0%), "nhanh hơn 0.66s" → "1.06s"; E2E Bloom 103.98 / 104.20 → 103.94 / 103.92, Llama-2 88.55 / 89.00 → 87.87 / 87.17, Llama-3.1 18.58 → 18.60 (+0.7 → +0.8%). **Câu đổi nghĩa:** ô nhận xét Bloom "Không làm xấu độ trễ IW" → "Unified chậm hơn 0.06s, vẫn trong ngưỡng 12%" + comment | track changes |
| T30 | nt | Hình 2.1, 2.2, 2.3, 2.4, 2.5 | 5 hình v2 → v2.1 (Hình 2.1, 2.4 vẽ lại bằng `_lam_viec/_hinh_v2/hinh_2_1_v2.py`, `hinh_2_4_v2.py` trên v21 → `hinh_2_1_v21.png`, `hinh_2_4_v21.png`; Hình 2.2, 2.3, 2.5 là 3 hình T23 vẽ lại) | thay hình có theo dõi + comment |
| T30 | nt | Hình 1.1 | không đổi: Hình 1.1 hiện là sơ đồ kiến trúc v2 (`_quan_ly/so_do_kien_truc_v2/`), không có số kết quả (dòng "592,25 → 595,75" trong SO_DOI là của hình gốc đã thay ngày 4/11) | – |
| T28 | `Vũ Hoàng Ân_Tuần 6.md` | toàn bài | **không đổi, đã kiểm v2.1**: `forecast_log.csv` v2.1 (`v21/lt/lt_ua`) trùng v2 (72/72 dòng `nv2_6h/offline`, lệch 0; 288/288 dòng online, lệch ≤ 5,83e-6); MAPE đỉnh giờ tính lại 28,6 / 29,9 / 21,2 / 23,5 / 28,7 / 24,3%, TB 26,0% = bảng cũ | thêm ghi chú đầu bài |
| T26, T27, T29 | – | – | không dùng số mô phỏng §4/§7 → không đổi | – |
