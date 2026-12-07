# Tiêu chí NIW tồn cuối ngày của admit_paced (hoang_an_niw)

Ghi 07/12/2026, trước mọi bài biến thể. Việc lead giao: khắc phục NIW tồn cuối ngày ở seed 2 và 3 của `admit_paced` so với LT-UA gốc cùng seed. Nhánh `feature/hoang_an_niw` (tách từ `group4/feature/tuan_dat` 29d08b0), chưa push. Code của lead không sửa tại chỗ; mã mới ở `experiments/peak_correction/hoang_an_niw/`.

**Công khai:** người viết đã thấy số 4 seed của lead (`admit_paced_24h_seeds.csv`, `ltua_original_24h_seeds.csv`) và số chẩn đoán dưới đây; chưa có số nào của biến thể.

## 1. Thiết lập (đọc từ kết quả lead và đã tái lập)

- **Trace:** `composed_day_3regions_v2` (thứ Ba, 24 giờ, sha256 `c65dd19b…9d751` trùng `traces/SHA256SUMS_v2`), 1.262.821 IW và 466.604 NIW. Chấm tại `end_time=86400`, tính cả giờ đầu (không bỏ giờ khởi động).
- **Lệnh:** lead không đẩy `.hydra/overrides.yaml`; dựng lại bằng `run_holdout.run` cộng các override của `peak_screen.simulate('admit_paced')` (queue_router ×12, `adaptive_pressure` ×3, `global_router=batch_admission`, `admission_mode=paced`), seed và `end_time` đặt sau cùng. LT-UA gốc: `run_holdout` chế độ `none` (`peak_correction=none`). Test `test_paced_overrides_match_lead_peak_screen` kiểm tập override trùng `peak_screen.simulate`.
- **NIW tồn** (như lead): NIW đến trong [0, 86.400) mà `completion_time > 86.400` hoặc chưa xong.
- **Tái lập:** chạy cả 8 bài (`admit_paced` và LT-UA gốc, seed 0–3) kéo dài tới 93.600 s; số chấm tại 86.400 s trùng CSV của lead ở mọi cột (giờ máy, TTFT P95, vi phạm SLA, IW tồn, NIW tồn, thời gian NIW trung bình), sai lệch lớn nhất 2,6e-11.

## 2. Chẩn đoán (chỉ đọc, 8 bài trên, seed 0–3)

Chi tiết: `E:/SageServe_results_niw/_phan_tich/` (`cd_seed*.txt`, `niw_ton_theo_10phut_*.csv`, `llama2_30phut_cuoi_*.csv`, `doi_so_may_*.csv`).

1. **NIW tồn chủ yếu là Llama-2, đến trong 10 phút cuối** (đã xác nhận): ở cả 8 bài mọi NIW tồn của từng mô hình đến sau giây 85.853; Llama-2 là 330/371, 498/498, 532/381, 514/304 (`admit_paced`/LT-UA gốc, seed 0–3) trong tổng 534/577, 705/699, 735/586, 718/512. Llama-2 tồn hầu hết thuộc vùng ưu tiên đầu là East US; chỉ 8–14 cái ở West US trong bốn bài (`admit_paced` seed 1, 2, 3 và LT-UA gốc seed 1).
2. **NIW trễ hạn thật = 0** (phép đo phụ): kéo dài 7.200 s sau 86.400 s, không NIW nào xong sau `arrival + 86.400` ở cả 8 bài, và không NIW nào chưa xong khi bài kết thúc. NIW tồn xong cách 86.400 s tối đa 234 s (trung vị 34–50 s). Vậy "NIW tồn" ở đây đo đuôi hàng đợi tại mốc cắt, không phải vi phạm hạn 24 giờ. Sau 86.400 s không có dự báo ARIMA cho giờ thứ 25 (ILP thấy tải 0), nên số này chỉ để kiểm hạn, không dùng chấm.
3. **Cơ chế ở East US:** trong 30 phút cuối, endpoint Llama-2 East US có 3 máy ở cả `admit_paced` và LT-UA gốc ở mọi seed, bộ nhớ 0,61–0,72 ở các mốc lấy mẫu từ giây 85.500. Cổng thả NIW của simulator (bộ nhớ < 60%) vì thế đóng gần suốt, hàng đợi NIW của endpoint này dao động từ khoảng 60 đến 355 rồi đạt 304–524 tại mốc cắt. Không có lần đổi số máy Llama-2 nào do ILP trong 60 phút cuối; các lần giảm cuối cùng ở East US xảy ra khoảng 55 phút trước mốc cắt. Chênh `admit_paced` − LT-UA gốc ở seed 2 và 3 là backlog East US lúc cắt (524 so 381, 500 so 304), cộng chênh nhỏ ở West US.
4. **Vùng khác còn chỗ:** ở 6 mốc lấy mẫu mỗi bài (30, 15, 10, 5, 1 phút trước mốc cắt và đúng mốc cắt), lúc East US có backlog, ít nhất một vùng khác có bộ nhớ Llama-2 < 50% (Central US 0,16–0,48, West US 0,38–0,71 tùy lúc). `admit_paced` hiện chỉ chuyển NIW Bloom, nên không dùng được chỗ trống này cho Llama-2.
5. **Tần suất:** LT-UA gốc cũng có backlog tương tự (381, 304, 498, 371 ở Llama-2): sai khác giữa hai phương án phụ thuộc pha dao động quanh cổng 60% tại mốc cắt, nên chỉ số một seed rất nhiễu.

## 3. Tiêu chí đạt (ghi trước)

Một biến thể V **đạt** khi ở **cả 4 seed** s ∈ {0, 1, 2, 3}, so với LT-UA gốc và `admit_paced` cùng seed (số chạy của tôi, đã trùng lead):

- **(a) NIW tồn:** tổng 4 mô hình `NIW_V(s) ≤ NIW_LT-UA gốc(s)`. Đọc đúng chữ lead giao, không cộng dung sai. Ghi chú: ở seed 1, `admit_paced` có 705 > 699 (+6), tức đã không đạt (a) chữ này; tiêu chí cũng đòi V thấp hơn mức đó.
- **(b) Chi phí và chất lượng không kém `admit_paced` quá dao động:** với từng mô hình m và từng chỉ số X ∈ {giờ máy, TTFT P95 IW, vi phạm SLA IW (%)}:
  `X_V(s, m) ≤ X_paced(s, m) + w(X, m)`, với `w(X, m)` = (lớn nhất − nhỏ nhất) của X qua 4 seed 0–3 của chính `admit_paced` (số của lead, không làm tròn khi chấm):

| Mô hình | w giờ máy | w TTFT P95 IW (s) | w vi phạm SLA IW (điểm %) |
|---|---:|---:|---:|
| Bloom-176B | 13,00 | 0,001987 | 0,014917 |
| Llama-2-70B | 5,75 | 0,008423 | 0,041336 |
| Llama-3.1-8B | 0,00 | 0,000874 | 0,000000 |
| Llama-3.2-3B | 0,00 | 0,001506 | 0,000000 |

  "Kém" = lớn hơn. Chỉ tiêu (b) tính từng mô hình; giờ máy tổng chỉ ghi.
- **Ghi thêm, không chấm:** giờ máy tổng, IW tồn, thời gian NIW trung bình quan sát (theo lead), NIW tồn theo mô hình, số NIW xong ở vùng khác vùng ưu tiên đầu, NIW trễ hạn thật.
- **Xác nhận:** biến thể đạt cả 4 seed thì chạy seed 4 và 5 (không dùng khi thiết kế) cùng với `admit_paced` và LT-UA gốc seed 4, 5; áp đúng (a) và (b), giữ nguyên w (từ seed 0–3). Không đạt cả 2 seed thì không là ứng viên. Phát sinh vấn đề mới thì chẩn đoán và sửa tiếp, mỗi lần sửa ghi lý do và tiêu chí vào đây trước khi chạy, và kết quả cuối phải qua seed 4, 5.
- **Trượt thì giữ nguyên kết quả:** không đổi tiêu chí hay tham số sau khi thấy số.
- **Luật biến thể:** mặc định tắt, có test, không dựa vào giờ trong ngày hay mốc kết thúc mô phỏng.

## 4. Biến thể F1: admit_paced cho cả NIW Llama-2

- **Lý do** (mục 2, điểm 1, 3 và 4): NIW tồn của hai seed trượt là backlog Llama-2 ở East US tại cổng bộ nhớ 60%, trong khi vùng khác còn dưới 50%; cơ chế chuyển vùng sẵn có đúng cho chỗ này nhưng đang chỉ áp cho Bloom.
- **Định nghĩa:** `global_router=niw_admission global_router.models=[bloom-176b,llama2-70b]` (`niw_admission.py`, `configs/global_router/niw_admission.yaml`). Mỗi mô hình chạy đúng luật `admit_paced` của lead với cùng tham số: nhịp 3 s, đầu hàng đợi đã chờ ≥ 30 s, bộ nhớ vùng nguồn ≥ 60%, vùng đích < 50% và không có NIW tại chỗ sẵn sàng. Giới hạn 1 gửi mỗi vùng nguồn và 1 nhận mỗi vùng đích mỗi nhịp tính **riêng từng mô hình**, để Bloom giữ quyết định như `admit_paced`. Khác `universal` của lead (dùng chung giới hạn, thêm Llama-3.1/3.2).
- **Mặc định tắt:** `models=[bloom-176b]` (cấu hình mặc định) giống hệt `admit_paced`, có test so cả trạng thái hàng đợi và số lần chuyển (`tests/test_hoang_an_niw_admission.py`).
- **Dự đoán ghi trước:** (a) và (b) đạt cả 4 seed. Điểm có thể không đạt: Llama-2 giờ máy (nhận thêm tải ở vùng đích), và seed 1 (a) vì ngưỡng +6 so LT-UA gốc.
- **Nếu F1 không đạt:** chẩn đoán nguyên nhân từ log F1 và ghi biến thể F2 (nhắm đúng nguyên nhân) cùng lý do vào mục này trước khi chạy; tối đa 3 biến thể.

## 5. Kết quả F1 (07/12/2026, 4 seed, chấm đúng mục 3, không đổi gì sau khi thấy số)

**F1 KHÔNG ĐẠT (1/4 seed).** Lệnh chấm: `cham_bien_the f1 0 1 2 3`.

| Seed | NIW tồn F1 / admit_paced / LT-UA gốc | Llama-2 tồn F1 / paced / LT-UA | Kết quả |
|---|---|---|---|
| 0 | 446 / 534 / 577 | 242 / 330 / 371 | (b) trượt: Bloom TTFT P95 IW 4,15834 > 4,15243 + 0,001987 |
| 1 | 495 / 705 / 699 | 293 / 498 / 498 | đạt |
| 2 | 449 / 735 / 586 | 245 / 532 / 381 | (b) trượt: Llama-3.2 TTFT P95 IW 1,15154 > 1,15001 + 0,001506 |
| 3 | 529 / 718 / 512 | 324 / 514 / 304 | (a) trượt: 529 > 512 |

Nhận xét (số đã có): F1 giảm Llama-2 tồn rõ ở cả 4 seed so với `admit_paced`, nên (a) đạt ở seed 0–2. Hai lần trượt (b) là chênh P95 rất nhỏ (0,004 s Bloom; 0,0015 s Llama-3.2, mô hình F1 không chạm tới), cỡ nhiễu giữa seed; theo luật vẫn tính là trượt. Seed 3 trượt vì Llama-2 vẫn tồn 324 > 304 của LT-UA gốc: chuyển vùng không đủ khi cổng thả NIW 60% ở East US vẫn đóng (mục 2 điểm 3).

## 6. Đối chiếu `admit_paced_hybrid` của lead (commit 087f7e6, ghi trước khi chạy hybrid seed 0 và 1)

- Lead đã chạy hybrid ở seed 2 và 3 (`llama_day_ablation.csv`: NIW tồn 244 và 240, Llama-2 tồn 41 và 38). Chưa có seed 0, 1.
- Hybrid = `admit_paced` + luật `release_local_llama`: thả NIW Llama-2 tại chỗ khi đầu hàng đợi đã chờ ≥ 45 s, endpoint có 1–4 máy sẵn sàng và bộ nhớ vùng ∈ [60%, 75%). Nhắm đúng cổng 60% (mục 2 điểm 3); không dựa vào giờ trong ngày hay mốc kết thúc.
- Chạy hybrid seed 0–3 trong worktree riêng (nhánh local gộp `group4/feature/tuan_dat`), chấm bằng đúng tiêu chí mục 3 và cùng w; seed 2 dùng để kiểm tái lập số của lead. Hybrid đạt cả 4 seed thì xác nhận seed 4, 5 như mục 3. Hybrid không do tôi thiết kế nên không tính vào giới hạn 3 biến thể của tôi.

## 7. Luật bổ sung của người giao việc (07/12/2026, sau khi bài hybrid đầu lỗi vì thiếu trace)

- Sau mỗi lần khởi động bài, kiểm log sau 3–5 phút: bài phải chạy qua giây mô phỏng > 600; không thì dừng và sửa, không đợi.
- Sau hybrid còn tối đa **1** biến thể (F2); kết quả cuối phải qua seed 4, 5.
- Ghi nhận: lần khởi động hybrid đầu (19:30) lỗi ngay vì worktree mới thiếu `traces/`; đã chép trace (sha256 khớp) và chạy lại lúc 20:15; tiêu chí không đổi. Đã xác nhận hybrid seed 2 qua giây 6.790 lúc 20:16.
