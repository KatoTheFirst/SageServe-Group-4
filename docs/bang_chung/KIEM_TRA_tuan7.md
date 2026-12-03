# Kiểm tra Tuần 7 (T31–T35), 10/11/2026

Nguồn: tab "Phân công chi tiết" của Plan (bản chụp `<bài tuần>/_quan_ly/_plan_snapshot_2026-11-04_2.xlsx`), zip người dùng tải tay ngày 10/11/2026, `group4/main` 7fdd205 (T31).
Phân loại: **SAI** (sai so với bài báo / code), **V1** (dùng số hay tham số cũ trước v2/v2.1), **THIẾU** (thiếu đầu ra hay file để tái lập), **GÓP Ý** (không sai, nên sửa).
Mỗi đầu việc: bản gốc ở `<Họ tên>/<Txx - …>/_goc/`, thư mục làm việc ở `_lam_viec/`, bản cuối nằm thẳng trong thư mục đầu việc.
Code mô phỏng dùng để đối chiếu: tag `v2.1-fix` (2c70582).

## Tổng hợp

| Mã | Người | Đầu ra theo Plan | Bản cuối | Trạng thái | Phân loại chính |
|---|---|---|---|---|---|
| T31 | Trần Tuấn Đạt | ILP (n + δ, ràng buộc cục bộ/toàn cục) + unit test tính tay | `optimizer.py`, `tests/test_optimizer.py` trên `group4/main` 7fdd205 (bản chép ở `_goc/`) | **đủ** | GÓP Ý |
| T32 | Dương Tiến Đạt | Nối forecast (max TPS giờ tới + β) vào ρ(w) của ILP | `Dương Tiến Đạt_Tuần 7.docx` (track changes), `_ilp_allocations_theta_v2.csv`, `_bo_sung_claude/` | **Đủ (phần bổ sung có sự đồng ý của Dương Tiến Đạt)**: test 6/6 đạt trên dự báo của repo | V1 (đã sửa θ), GÓP Ý; file test / data gốc vẫn THIẾU |
| T33 | Vũ Hoàng Ân | Gọi optimizer mỗi giờ trong simulator; log δ và thời gian giải | `Vũ Hoàng Ân_Tuần 7.md` + hình + 2 csv | **đủ** (bài tự làm, chưa review) | – |
| T34 | Đoàn Việt Đức | Autoscaler nhận δ: spot cùng model → khác model; scale-in về spot; chi phí khởi động | `Đoàn Việt Đức_Tuần 7.docx` (trang PDF gốc dạng ảnh + bảng đối chiếu v2.1 có track changes; PDF gốc chép nguyên ở `Đoàn Việt Đức_Tuần 7.pdf`) + gói patch ở `_goc/` | **một phần** | SAI (cooldown), V1 (base cũ), GÓP Ý |
| T35 | Bùi Thanh Sơn | Benchmark runtime ILP (4,3,1)→(20,20,5), so 1,41 s / 33 s (bài báo §5; Plan ghi nhầm "~3 s"); nháp mục 5 | `Bùi Thanh Sơn_Tuần 7.docx` (trang PDF gốc dạng ảnh + đính chính / đo lại có track changes; PDF gốc chép nguyên ở `Bùi Thanh Sơn_Tuần 7.pdf`), `_bo_sung_claude/` | **Một phần**: phép đo bổ sung (có sự đồng ý của Bùi Thanh Sơn) đã xong; (4,3,1) đạt mốc 1,41 s, (20,20,5) **không** xong trong 360 s (mốc 33 s) | SAI (mốc ~3 s; 0,735 s không tái lập), THIẾU (script đo gốc) |

Không đầu việc nào THIẾU hẳn.

**Cột mốc M3b (ILP + Autoscaler v0) – Một phần** (đánh giá lại 11/11/2026 theo tiêu chí Plan "ILP qua unit test nhỏ; runtime (4,3,1) và (20,20,5) so với 1,41 s / 33 s" và tên mốc "ILP + Autoscaler v0"):
- Đạt: ILP qua unit test nhỏ (T31 37/37; ILP trong code v2.1 qua `tests/test_ilp.py`); runtime (4,3,1) 0,026 s ≤ 1,41 s (đo bằng `bench_ilp.py`, 5/5); Forecast → ILP kiểm bằng dự báo của repo (T32, test 6/6); ILP gọi mỗi giờ trong mô phỏng, có log δ và thời gian (T33); Autoscaler nhận δ có trong code v2.1 (bảng đối chiếu T34: 9 chức năng khớp).
- Chưa đạt: runtime (20,20,5) không xong trong 360 s với CBC mặc định (mốc 33 s; D34 không thêm giới hạn); bản Autoscaler của Đức chưa chạy trên v2.1 (không port theo quyết định nhóm); script đo của Sơn và file test / data gốc của Đạt chưa nộp.

## T31 – Trần Tuấn Đạt (main 7fdd205)

- **Đúng §5 và khớp code mô phỏng.** `optimizer.py` có cùng biến, ràng buộc và hàm mục tiêu với `long_term_allocation.py` (v2.1-fix):
  - δ ≥ −n;
  - pos ≥ δ, pos ≥ 0 để tính max(δ, 0);
  - ràng buộc từng vùng Σ_k (n + δ)·θ ≥ ε·ρ_peak;
  - ràng buộc toàn cục Σ_j Σ_k (n + δ)·θ ≥ peak_global;
  - hàm mục tiêu min Σ α·δ + σ·pos;
  - không tối ưu thì trả δ = 0, giống sửa K7.
- **Test:** `python -m pytest tests/test_optimizer.py` trong worktree main (`E:/SageServe_wt_main_t31`): **37/37 đạt** (1,16 s). Mỗi test có bước tính tay ghi trong chú thích. Ba test `test_matches_legacy_*` so trực tiếp với `MilpLongTermAllocation`.
- **Không đổi kết quả mô phỏng:** không file mô phỏng nào import `optimizer.py`. Main sau PR #2 chỉ thêm 2 file này.
- **GÓP Ý:** hiện có hai bản ILP giống nhau (`optimizer.py` và `long_term_allocation.py`). Nên chọn một (ví dụ `global_arbiter.py` gọi `Optimizer`) để không lệch về sau. Việc này đổi code mô phỏng nên phải chạy lại và ghi DECISIONS trước.

## T32 – Dương Tiến Đạt

Đầu ra: `pipeline.py`, notebook, `rho_minute_series.csv`, `ilp_allocations.csv`, `metadata.json`, báo cáo docx (4 mô hình × 3 vùng × 6 giờ 18:00–23:00, 72 quyết định, mọi nghiệm optimal).

| Kiểm | Kết quả | Căn cứ |
|---|---|---|
| Đơn vị TPM / TPS | **đúng**: dự báo theo prompt TPM, θ_TPM = 60 × θ_TPS | `global_arbiter.py:143-149` (`60 * theta[...]`) |
| Độ phân giải thời gian | **đúng**: 60 dự báo phút cho giờ tới, đỉnh vùng = max 60 phút, đỉnh toàn cục = max theo phút của tổng 3 vùng (không cộng các đỉnh) | `global_arbiter.py:199-214` |
| β | **đúng**: β = 0,1 × NIW TPM của giờ trước | `global_arbiter.py:42, 211` (`NIW_BUFFER * prompt_size.sum() / 60`) |
| θ | **V1**: `theta_tps_from_group4.csv` (Bloom 422,08; Llama-2 835,99; Llama-3.1 26.297,77; Llama-3.2 6.757,47) là θ cũ của repo (đổi ở 3e75138 / a0d7757). θ v2 hiện hành: `data/theta_tps_v2.csv` (386,42; 976,26; 4.145,95; 16.940,66) | `git log -S 422.08 -- data` |
| Dự báo đầu vào | dùng ARIMA của Nhiệm vụ 3 (T22, bản chạy lại trên trace v2, phút 1080 Bloom vùng 0 = 339.932,7 TPM), không phải file dự báo mô phỏng dùng (`traces/forecasts/composed_day_3regions_v2`: 338.689,25) | so trực tiếp |
| Tái lập | **THIẾU**: gói không có `tests/test_pipeline.py` (báo cáo nêu 4 unit test) và `data/` (2 file đầu vào). Chạy lại với dự báo T22 v2 trong `<bài tuần>/Tuần 5` và θ gốc: 64/72 dòng trùng số instance, 8 dòng lệch (đều là Bloom: giờ 18 vùng East, giờ 21–23; dự báo lệch tới 18%), nên bài nộp dùng một bản dự báo khác chưa nộp | `_lam_viec/chay_lai_theta_v2/` |
| Chạy được | **GÓP Ý**: `pipeline.py` lỗi trên Windows / pandas 2.0.3 (`astype(int)` cho int32 → merge báo "Buffer dtype mismatch"). Bản chép `_lam_viec/chay_lai_theta_v2/pipeline_int64.py` chỉ đổi thành `astype('int64')` (3 chỗ) | – |
| Mô hình ILP | **GÓP Ý**: `initial_instances = 0`, mỗi giờ giải độc lập; ILP trong mô phỏng nhận n hiện tại (gồm instance đang khởi động, `global_arbiter.py:162`), nên δ khác. Báo cáo đã nêu giới hạn này | – |

**Số cũ → v2.1 (θ v2, cùng dự báo và buffer):** tổng instance theo giờ 112 / 115 / 110 / 92 / 73 / 57 → **117 / 120 / 115 / 95 / 70 / 54**; tổng 559 → **571** (Bloom 409 → 436, Llama-2 114 → 99, Llama-3.1 18 → 18, Llama-3.2 18 → 18). Đã sửa trong bản cuối (track changes + 3 comment).

**Bổ sung 11/11/2026 (Dương Tiến Đạt đã đồng ý, 10/11 23:48)** – thư mục `Dương Tiến Đạt/T32 - Nối forecast vào ILP/_bo_sung_claude/`:
- Dữ liệu đầu vào thay cho `data/` chưa nộp: trích từ `traces/forecasts/composed_day_3regions_v2` (dự báo mô phỏng v2.1 dùng), giờ 18–23, 4.320 dòng dự báo + 72 dòng NIW; nguồn và sha256 ở `du_lieu/NGUON.md`. θ v2 (`data/theta_tps_v2.csv`, D9).
- Test `test_t32_forecast_ilp.py` chạy với code v2.1-fix: **6/6 đạt** (2,08 s). Kiểm: ρ = đỉnh dự báo 60 phút + β đúng công thức `global_arbiter.py:199-214`; đỉnh toàn cục theo phút; θ_TPM = 60 × θ_TPS; mỗi giờ đủ 60 phút và β lấy giờ trước; số máy pipeline bằng `MilpLongTermAllocation` của mô phỏng (ε = 0,9, n = 0); 1 ca tính tay (đáp án [2, 1]).
- Kết quả pipeline trên dự báo của repo (bắt đầu từ 0 máy): ε = 1,0 tổng **555** (116 / 121 / 107 / 89 / 68 / 54); ε = 0,9 như mô phỏng tổng **544** (Bloom 415, Llama-2 93, Llama-3.1 18, Llama-3.2 18). Mọi nghiệm optimal.
- Vẫn THIẾU từ bài nộp: `tests/test_pipeline.py` và `data/` gốc.

## T34 – Đoàn Việt Đức

Đầu ra: báo cáo PDF 2 trang; gói `SageServe_Autoscaler_Delta_Update.zip` (README, THIET_KE, 2 patch, 5 file bằng chứng).

| Kiểm (tiêu chí Plan) | Kết quả |
|---|---|
| Autoscaler nhận δ theo vùng | có: `MilpGlobalArbiter.dispatch_delta` chuyển δ[vùng][mô hình][GPU] thành (endpoint, số có dấu); log `AUTOSCALER_DELTA` (requested / applied / remaining) |
| Thứ tự scale-out: spot cùng model → spot khác model | **đúng** theo THIET_KE và bằng chứng: West US δ = +2 → 1 lần lấy lại spot cùng model (52,83 s) rồi 1 lần đổi model (600 s); Central US δ = +1 → chỉ spot cùng model (61,36 s) |
| Scale-in về spot | **đúng**: bớt instance rảnh về pool spot cùng model, giữ tối thiểu 2 |
| Chi phí khởi động | α·τ/3600, tổng theo log 4,0410 USD so với dự trù ILP 10,1845 USD (3 × 600 s). **GÓP Ý:** dùng α = 20,369 (giá T29) trong khi mô phỏng giữ α = 10 (D31); chỉ đổi cách quy đổi, không đổi nghiệm |
| Cooldown theo D30 (code v2.1) | **SAI / V1**: gói dựng trên base `a0d7757` (trước v2.1) + patch 0001 = patch T24 gốc (cooldown chỉ cho Reactive). D30 chọn biến thể B (mọi chiến lược, mốc tính từ lúc quyết định). Patch 0002 **không áp được** lên `v2.1-fix`: `git apply --check` báo xung đột ở `arbiter.py:267` |
| Test | áp 2 patch lên `a0d7757` trong worktree tạm (`E:/SageServe_wt_t34`): `tests/test_autoscaler_delta.py` + `tests/test_reactive.py` **28/28 đạt** (báo cáo ghi 50 ca vì gồm thêm test khác) |
| Phạm vi | Patch 0002 viết lại 457 dòng `arbiter.py`, 116 dòng `global_arbiter.py` và đổi hành vi LT-I (scale-in trước scale-out, nhiều instance cùng mốc). Nếu nhập vào nhánh chính thì **đổi kết quả mọi bài LT** → phải ghi DECISIONS trước (luật 1) và chạy lại. Hiện chỉ có kịch bản 2 vùng, 2 mô hình nhỏ, không có số trên trace chính |
| Khác | commit trong patch ghi tác giả "Codex <codex@openai.com>", repo `Dashlane04/SageServe-Group-4` (fork) |

Không có số v2 nào để đổi: bằng chứng là kịch bản tự sinh riêng.

**Đối chiếu chức năng với Autoscaler của code v2.1-fix (10/11/2026; theo quyết định nhóm KHÔNG port code của Đức vào simulator):**

| Chức năng | Bản của Đức (base a0d7757 + 2 patch) | Code v2.1-fix (2c70582), file:dòng | Đối chiếu |
|---|---|---|---|
| Nhận δ của ILP theo vùng × mô hình | MilpGlobalArbiter.dispatch_delta → (endpoint, số có dấu) cho từng Region Arbiter | post_process_ilp tách δ thành từng thao tác ±1; schedul_scaling_events gọi force_scale_up / force_scale_down của arbiter vùng (global_arbiter.py:218-247) | Khớp (cài khác, cùng chức năng) |
| LT-I: bớt máy trước, thêm máy sau; nhiều máy cùng mốc | có | δ âm xếp trước δ dương (global_arbiter.py:222-229); mỗi đơn vị δ một sự kiện, delay 0 (global_arbiter.py:238-247) | Khớp |
| Scale-out: spot cùng mô hình trước | scaling_level ≥ 1 | force_scale_up: has_spot_instance(model) và scaling_level ≥ 1 → scale_up_from_spot (arbiter.py:229-231) | Khớp |
| … rồi spot của mô hình khác | scaling_level ≥ 2, giữ processor, tải mô hình đích | has_spot_instance_any() và scaling_level ≥ 2 → free_processors_and_kill_spot + scale_up_from_spot_other (arbiter.py:233-236) | Khớp |
| Không tạo VM ngoài pool | có | force_scale_up chỉ có hai nhánh spot (arbiter.py:224-236) | Khớp |
| Scale-in về spot cùng mô hình, giữ ≥ 2 máy, hoãn khi có máy pending | có | scale_down_to_spot: start_spin_down_instance; chỉ bớt ở deployment 3 máy hoặc gộp 2 + 2; trả False khi có pending (arbiter.py:193-222; bản LT-U: 344-) | Khớp |
| LT-U: chỉ dùng δ khi bộ nhớ > 70% / < 30%, chỉ trừ δ khi thao tác thành công | có | arbiter.py:429-437; ngưỡng 0,7 / 0,3 (arbiter.py:15-16) | Khớp |
| δ mới thay phần chưa làm của giờ trước | có | reset_changes() trước khi lên lịch δ mới (global_arbiter.py:255-257; arbiter.py:52-54) | Khớp (K8, loại C) |
| LT-UA chỉnh theo ARIMA 20 phút cuối giờ | giữ nguyên | arbiter.py:465-505 (ngưỡng 5x / 0,5x) | Khớp |
| Log δ yêu cầu / đã áp / còn lại | AUTOSCALER_DELTA,time,region,model,requested,applied,remaining | chỉ log δ ILP đề xuất ("ILP forecast …", global_arbiter.py:254); không log phần đã áp / còn lại | Thiếu ở v2.1 |
| Chi phí khởi động | AUTOSCALER_STARTUP: α·τ/3600 theo τ thật (spot ~60 s, đổi mô hình 600 s), α = 20,369 | ILP dự trù σ = α·600/3600, α = 10 (global_arbiter.py:150-152, D31); log SCALEUP_WASTE ghi giây chờ theo loại spin_up / reclaim_spot (allocator.py:17, 87, 141), không quy ra tiền | Khác (v2.1 có giây chờ, không có tiền; α khác) |
| Cooldown 15 s | patch 0001 = patch T24 gốc: chỉ Reactive, mốc tính khi máy sẵn sàng | D30 biến thể B: mọi chiến lược, mốc đặt lại khi số máy (gồm pending) đổi (model_endpoint_router.py:140-150) | Khác |
| Code nền | a0d7757 (trước v2.1) | 2c70582 | Khác: patch 0002 không áp được lên v2.1-fix (xung đột arbiter.py:267) |

Tóm tắt: 9 khớp, 1 thiếu ở v2.1 (log δ đã áp / còn lại), 3 khác (chi phí khởi động quy ra tiền, cooldown, code nền). Cùng bảng nằm trong bản cuối `Đoàn Việt Đức_Tuần 7.docx` (trang gốc dạng ảnh + phần bổ sung có track changes).

## T35 – Bùi Thanh Sơn

Đầu ra: PDF 4 trang, Bảng 4.1 runtime 7 cấu hình (4,3,1) → (20,20,5), so Epigraph (repo) với Big-M (bài báo), 10 lần, seed 0; nháp mục 5.

| Kiểm | Kết quả |
|---|---|
| Phát biểu §5 | **đúng**: biến, ràng buộc vùng / toàn cục, δ ≥ −n, mục tiêu γ + μ khớp `long_term_allocation.py`. Giải thích Epigraph (pos ≥ δ) thay Big-M đúng với code |
| Mốc bài báo | §5 trang 13: 1,41 s ở (4, 3, 1) và **33 s** ở (20, 20, 5); §7.1: "the ILP solver adds ∼1.5s overhead". Bài nộp so với "~3 s" (Plan ghi nhầm) ở 4 chỗ (trang 3 Bảng 4.1, trang 4 mục 5.5): đã đính chính trong bản cuối, comment "bài báo §5 ghi 33 s" |
| Khớp `bench_ilp.py` | **THIẾU**: `bench_ilp.py` của repo chỉ đo (4,3,1), (4,3,2), (10,5,2), không có biến thể Big-M, không ghi `results/ilp_bench/ilp_runtime_benchmark.csv`. Script đo 7 cấu hình và bản Big-M không có trong repo hay bài nộp, nên không tái lập được Bảng 4.1 |
| Chạy lại 2 điểm | Bằng ILP của repo (`MilpLongTermAllocation`, v2.1-fix) và cách sinh dữ liệu của `bench_ilp.py` (seed 0, ε = 0,9, 10 lần), script `_lam_viec/bench_2_diem.py`, khi 4 bài week đang chạy: **(20,20,5): lần giải đầu tiên chưa xong sau 21 phút** (CBC 1.289 s CPU, dừng tay). Giải lại chính bài đó (`_lam_viec/treo_20_20_5_lan1.mps`) với giới hạn 60 s: CBC tìm nghiệm −604.175 ngay giây 1, cận −604.217,82 (lệch ~0,007%), hết 60 s vẫn chưa chứng minh tối ưu (`cbc_20_20_5_gioi_han_60s.txt`). Số 0,735 s của Bảng 4.1 **không tái lập** được với bộ sinh dữ liệu và thiết lập CBC của repo. (4,3,1) (chạy sau khi dừng week, `_lam_viec/bench_4_3_1.txt`): trung bình 0,026 ± 0,001 s, trung vị 0,026 s, lớn nhất 0,028 s – **khớp** 0,023 s của Bảng 4.1 |
| Đo lại bằng `bench_ilp.py` (11/11, Bùi Thanh Sơn đã đồng ý) | `_bo_sung_claude/do_runtime_ilp.py` chỉ gọi `bench_ilp.py` có sẵn (thay danh sách cấu hình và số lần), mỗi cấu hình 5 lần, không có mô phỏng nào chạy cùng lúc. Máy: Intel Core i5-11400H, 12 luồng, RAM 15,7 GB, Windows 11; PuLP 2.9.0 + CBC 2.10.3, thiết lập của repo (không giới hạn, D34); mỗi lần trong tiến trình con, dừng từ bên ngoài sau 360 s. **(4,3,1): 5/5, trung vị 0,026 s, lớn nhất 0,030 s** (mốc 1,41 s: đạt). **(20,20,5): 0/5 xong trong 360 s** (mốc 33 s: không đạt; > 10 × 33 s). Đánh giá lại: số 0,735 s của Bảng 4.1 và câu "bám sát ~3 s" không tái lập được với `bench_ilp.py`; kết quả của nhóm ở cỡ lớn chậm hơn bài báo |
| Mốc 1,41 s | giải thích "1,41 s gồm dự báo + I/O" là suy luận, bài báo không nói vậy; nên ghi là giả thuyết. Log mô phỏng v2.1 cho thời gian một lần gọi ILP trong bài thật (xem T33) |
| Test `tests/test_ilp.py` | test có sẵn trong repo; nằm trong pytest toàn bộ 104/104 đạt ngày 9/11 |

**Vướng mắc rút ra (cho nhóm):** ILP của repo gọi CBC không có giới hạn thời gian hay khoảng cách tối ưu (`PULP_CBC_CMD(msg=0)`). Ở cỡ (4,3,1) của mô phỏng thì nhanh (T33), nhưng ở cỡ lớn có thể không kết thúc. Quyết định D34 (11/11/2026): bài báo không đặt giới hạn và không nêu bộ giải → **không thêm giới hạn, không sửa code** (loại C).
