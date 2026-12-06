# Tiêu chí giai đoạn 3 (hoang_an): kiểm xác nhận P1

Ghi ngày 06/12/2026, trước mọi bài GĐ3. Chưa có số nào của GĐ3. Người dùng duyệt 06/12/2026 với 4 sửa (lát A = A2; quy tắc k mới; mục Hạn chế; trạng thái duyệt của nhóm trưởng).

- **Chạy trước khi nhóm trưởng duyệt.** Nhóm trưởng xem sau; nếu nhóm trưởng đổi tiêu chí thì chạy lại theo tiêu chí mới.

- **P1 giữ nguyên code của commit `f15d951`:** `peak_correction=none` + `MemoryRules` ở 3 vùng (`TIEU_CHI_GD2.md` mục 5). GĐ3 không sửa P1, không dò tham số.
- **Công khai:** người viết đã thấy toàn bộ số GĐ1 và GĐ2 (`KET_LUAN_GD2.md`).

## 1. Kiểm trước: lát cắt có từng được dùng để chọn tham số không

Lịch trace tuần v2 (`traces/composed_week_3regions_v2.csv`, sha256 `fd328d7e…2c33f`) bắt đầu từ thứ Sáu (`make_trace_v2.py:48`; `experiments/peak_correction/README.md:7`):

| Giờ | Ngày |
|---|---|
| 0–24 | thứ Sáu |
| 24–48 | thứ Bảy |
| 48–72 | Chủ Nhật |
| 72–96 | thứ Hai |
| 96–120 | thứ Ba |
| 120–144 | thứ Tư |
| 144–168 | thứ Năm |

| Giờ (ngày) | Đã dùng để chọn hoặc dò? | Bằng chứng |
|---|---|---|
| **96–120 (thứ Ba)** | **Có. Đây là ngày thiết kế.** | `sustained_results/README.md:43` ("Thứ Ba là ngày thiết kế"); `adaptive_results/README.md:3` ("ngày dùng để phát triển thuật toán"); `peak_screen_results/README.md:3` (sàng chính sách trên 3 giờ đỉnh thứ Ba); θ v2 đo trên trace `composed` giờ 8 (`docs/bang_chung/C_theta.md:4`, D9); dung sai δ, d, k của GĐ2 lấy từ 5 seed D48 thứ Ba (`TIEU_CHI_GD2.md` mục 7); GĐ1 và GĐ2 chọn phương án theo kết quả thứ Ba, Tư, Năm (`KET_LUAN_GD2.md` mục 4) |
| 120–144 (thứ Tư), 144–168 (thứ Năm) | Có, dùng để chấm và chọn phương án GĐ1, GĐ2. Thứ Tư còn được dùng khi chọn sustained. | `TIEU_CHI_GD2.md` mục 4; `sustained_results/README.md:43` |
| 48–96 (Chủ Nhật, thứ Hai) | Có: biên đỉnh ILP của lead (`locked_parameters.json`) | `experiments/calibrate_ilp_peak.py:1,16`; `peak_correction/README.md:19`. P1 và Reactive không dùng biên này (`peak_correction=none`; Reactive không có ILP). |
| **0–24 (thứ Sáu)** | **Không tìm thấy.** Được để dành làm ngày kiểm cuối, chưa chạy lần nào. | `TIEU_CHI.md:63`; `KET_LUAN_GD2.md` |
| **24–48 (thứ Bảy)** | **Không tìm thấy.** | Chỉ xuất hiện trong phân tích mô tả MAPE theo ngày (`docs/bang_chung/KIEM_TRA_tuan6.md:82-83`) và cổng kiểm trace (DECISIONS D2, `docs/TRACE_SPEC.md` T7b), không dùng để chọn tham số |

Cách tìm: explorer rà code và README trong `experiments/`, `configs/`, `docs/` và DECISIONS.md, rồi người viết tự đọc lại từng dòng dẫn ở trên. Chưa đọc hết các đoạn dài của DECISIONS.md. Chưa tìm được nguồn gốc ngưỡng LT-UA (tỷ lệ 5, ε, β); giả định đó là số của bài báo.

**Kết luận kiểm trước:**

- Lát B (giờ 0–48, chấm thứ Sáu) **đạt** điều kiện.
- Lát A như đã giao (giờ 96–144, chấm thứ Ba) **không đạt**: thứ Ba là ngày thiết kế của cả lead lần tôi, θ cũng đo trên ngày này. Trace ngày `composed_day_3regions_v2` và giờ 96–120 của trace tuần là hai lần lấy mẫu riêng của cùng một ngày Azure (`REPRODUCE.md:67-68`; `docs/TRACE_SPEC.md` T7c yêu cầu tương quan theo giờ ≥ 0,95). Chưa so từng dòng, nhưng dù không trùng dòng thì vẫn là cùng ngày và cùng phân bố.

**Các lựa chọn lát A đã cân nhắc (đã chọn A2)**

| Lựa chọn | Giờ, ngày chấm | Ưu | Nhược |
|---|---|---|---|
| A1 (đề xuất trong bản nháp) | 24–72, chấm thứ Bảy, Chủ Nhật làm đuôi | Không dùng cho việc chọn nào, đúng điều kiện đã giao. Cùng lát B cho một ngày thường (thứ Sáu) và một ngày cuối tuần. | Tải IW cuối tuần thấp: theo T30, đỉnh thứ Bảy thấp hơn khoảng 56% so với trung bình đỉnh thứ Hai–Năm, đo trên một chuỗi đỉnh của trace v2 (`KIEM_TRA_tuan6.md:16,83`); chưa đo lại cho từng mô hình, nên phép thử nhẹ hơn. IW-N thứ Bảy có lấp bằng request ngày khác. |
| **A2 (đã chọn)** | 72–120, chấm thứ Hai, thứ Ba làm đuôi | Ngày thường, tải giống các ngày thiết kế. Lần dùng duy nhất là hiệu chỉnh biên đỉnh, mà biên này không có tác dụng trong P1 lẫn Reactive. | Lead đã dùng ngày này để chọn tham số, nên không thỏa đúng chữ điều kiện đã giao. |
| A3 | 96–144 như đã giao | Không đổi kế hoạch | Không độc lập. Chỉ đo thêm được độ bền theo seed trên ngày thiết kế, không phải kiểm xác nhận. |

**Đã chọn (người dùng duyệt 06/12/2026): lát A = A2, giờ 72–120, chấm thứ Hai (giờ 72–96), thứ Ba làm đuôi.** Lý do: thứ Hai lead chỉ dùng để chọn biên đỉnh ILP; P1 và Reactive không dùng biên này (`peak_correction=none`; Reactive không có ILP). Thiết kế P1 dựa trên thứ Ba, Tư, Năm. Đuôi thứ Ba chỉ để NIW của thứ Hai chạy hết hạn, không chấm.

Lát B giữ nguyên: giờ 0–48, chấm thứ Sáu, thứ Bảy làm đuôi.

## 2. Bài chạy

| Phương án | Seed | Lát | Số bài | Vai trò |
|---|---|---|---|---|
| P1 | 0, 1, 2 | A, B | 6 | chấm |
| Reactive | 0, 1, 2 | A, B | 6 | mốc, so cùng seed |
| LT-UA gốc (`peak_correction=none`, không MemoryRules) | 0 | A, B | 2 | chỉ để vẽ, không chấm |

Tổng 14 bài.

- **Trace:** cắt 48 giờ từ trace tuần bằng `pilot.prepare(..., first_hour, 48, ...)` với `first_hour` = 72 (lát A) và 0 (lát B), chép (không link) trace tuần vào `traces/` của worktree. Kiểm sha256 của trace tuần trước và sau, xóa bản chép sau khi cắt xong.
- **Dự báo ARIMA:** cắt đúng như `pilot.prepare`, tức lấy các dòng của dự báo tuần trong cửa sổ rồi dời `Time` và `issue_time`. Dự báo tuần là nhân quả (mỗi giờ chỉ huấn luyện trên 60 phút trước đó; `generate_causal_arima_forecasts.py:4-5,55`). Riêng giờ 0 của tuần dùng trung bình của chính giờ đó (`:52-54`). Giờ này rơi đúng vào giờ khởi động của lát B (xem mục 6).
- **Seed** chỉ đổi phần ngẫu nhiên của mô phỏng (`random.seed(cfg.seed)`, `run.py:83`; độ trễ định tuyến ở `global_router.py:119-124`). Trace và dự báo giữ nguyên.
- **Mô phỏng chạy 172.800 s.** `run_holdout.run` cố định `end_time=86400`, nên dùng script chạy riêng `chay_gd3.py` trong thư mục này. Lệnh giữ nguyên các tham số khác của `run_holdout`, chỉ đổi `end_time` và tên trace. Script và test được commit trước bài đầu. Code P1 không đổi.

## 3. Chỉ số, tính cho ngày đầu của lát (giây [0, 86.400) của lát)

- **Giờ máy ngày đầu:** cách T48b (`analyze_s4`: lấy số instance lớn nhất mỗi 15 phút, cộng lại, chia 4), cửa sổ thời gian [3.600, 86.400). Tức là bỏ giờ khởi động và bỏ ngày sau, tính tổng 4 mô hình × 3 vùng.
- **IW:** các request IW đến trong [0, 86.400), giờ đến = `completion_time − response_time`.
  - TTFT P95 theo mô hình.
  - Vi phạm SLA: `ttft − 1 > SLA`, theo cách của `analyze_s4`. Bloom chấm tầng IW-N, tầng lấy từ cột `scenario` của trace. Các mô hình Llama chấm toàn bộ IW.
- **NIW xong sau hạn:** các NIW đến trong [0, 86.400) theo trace mà chưa xong trước `arrival + 86.400`. NIW không có trong `global_router` (chưa xong lúc hết mô phỏng) cũng tính là trễ. Mọi hạn đều nằm trước 172.800 s, nên mô phỏng 48 giờ luôn phủ đủ hạn. Chỉ số này bỏ được phụ thuộc vào mốc cắt ngày đã nêu ở `KET_LUAN_GD2.md` mục 3.1.

## 4. Chấm

δ và d giữ nguyên `TIEU_CHI_GD2.md` mục 7, dùng số không làm tròn. Cột k dưới đây là k GĐ2:

| Mô hình | δ P95 (s) | Dung sai vi phạm (điểm %) | k GĐ2 (request) |
|---|---:|---:|---:|
| Bloom | 0,018405 | d_N tầng IW-N = 0,040245 | 7 |
| Llama-2 | 0,013927 | 0,146646 | 233 |
| Llama-3.1 | 0,001029 | 0 | 0 |
| Llama-3.2 | 0,001462 | 0 | 0 |

**k cho chỉ số NIW mới** (mục 3), tính riêng cho từng lát L và từng mô hình m:

`k_m(L) = max(k GĐ2_m, max_s NIW_R,m,s(L) − min_s NIW_R,m,s(L))`, với s chạy qua 3 seed 0, 1, 2 của Reactive trên lát L.

Quy tắc chỉ dùng số Reactive, không dùng số P1. Bảng chấm ghi rõ k đã tính và phần nào quyết định (k GĐ2 hay dao động Reactive).

Với mỗi cặp (lát, seed), so P1 với Reactive cùng lát và cùng seed:

1. Giờ máy ngày đầu của P1 < Reactive.
2. Với mỗi mô hình m: `P95_m ≤ 1,10 × P95_R,m + δ_m`.
3. Bloom: `vi phạm IW-N ≤ R + d_N`. Các mô hình Llama: `vi phạm IW ≤ R + d_m`.
4. Với mỗi mô hình m: `NIW xong sau hạn_m ≤ R_m + k_m(lát)`.

- **P1 đạt GĐ3** khi cả 6 cặp (2 lát × 3 seed) thỏa đủ 4 điều trên. Trượt một cặp là trượt GĐ3. Không chạy thêm seed để "gỡ".
- **Ghi thêm, không dùng để chấm:**
  - mức tiết kiệm giờ máy theo cặp (trung bình, nhỏ nhất);
  - số lần MEMRULE theo mô hình;
  - NIW chờ lớn nhất trong ngày đầu;
  - ngày sau của lát;
  - LT-UA gốc.

## 5. Thực thi, thời gian và dung lượng

- **Thứ tự:** sau khi duyệt, commit `chay_gd3.py` + test + script chấm. Chạy test cũ và test mới, tất cả qua mới chạy. Cắt trace, kiểm sha256, rồi chạy 14 bài.
- **Song song:** 2 bài (người dùng duyệt); mỗi bài chỉ khởi động khi RAM < 70% (như `chay.py`) và ổ E còn ≥ 8 GB trống.
- **Kết quả thô:** `E:/SageServe_results_caitien/gd3/<lát>/<phương án>_seed<k>`, một tiến trình ghi mỗi thư mục. Sau mỗi bài xóa các thư mục như `chay.py` (`DROP`) và xóa `*.stdout`, vì `run.log` đủ để đếm MEMRULE.

**Ước tính thời gian**, suy từ 1 ngày ở GĐ2 (P1 1.888–2.537 s, Reactive 1.621–1.690 s khi chạy 3 bài song song), giả định 48 giờ tốn gấp 2 lần:

| | Số bài | Mỗi bài |
|---|---:|---:|
| P1 / LT-UA | 8 | khoảng 4.000–5.100 s |
| Reactive | 6 | khoảng 3.300–3.400 s |
| Tổng tuần tự | | khoảng 15–17 giờ |

Chạy 2 song song khoảng 8–9 giờ. Chưa đo. Thứ Bảy tải thấp, có thể nhanh hơn.

**Ước tính dung lượng ổ E** (đang trống 24 GB):

| Khoản | Dung lượng |
|---|---|
| Bản chép trace tuần (xóa sau khi cắt) | 0,65 GB tạm thời |
| Hai trace 48 giờ đã cắt | khoảng 0,4 GB |
| Phần giữ lại mỗi bài 48 giờ (bài 1 ngày giữ 406–462 MB: `memory/` 218, `global_router/` 144, `detailed/` 94) | khoảng 0,8–0,95 GB × 14 ≈ 11–13 GB |
| Lúc đang chạy, mỗi bài thêm thư mục chưa dọn và `.stdout` | khoảng 1,5–2 GB × 3 ≈ 5–6 GB |

- Đỉnh khoảng 18–20 GB, còn trống khoảng 4–6 GB.
- **Cổng:** chỉ khởi động một bài khi ổ E còn ≥ 8 GB trống. Không đủ thì dừng và báo, không xóa gì.
- Nếu cần chỗ, có thể xóa `memory/` của từng bài sau khi đã tính và lưu giờ máy, tiết kiệm khoảng 6 GB. Việc này phải xin duyệt riêng.

## 6. Hạn chế

- **Giờ 0 của lát B:** dự báo ARIMA cho giờ 0 của tuần dùng trung bình của chính giờ đó, tức thấy trước giờ 0. Giờ này không tính vào giờ máy, nhưng ảnh hưởng ILP giờ đầu của P1.
- **δ, d đo trên ngày thiết kế:** δ, d (và k GĐ2) lấy từ seed 0–4 của D48 thứ Ba. Áp cho thứ Hai và thứ Sáu là giữ quy ước GĐ2, không đo lại. Riêng k được nới theo dao động Reactive trên từng lát (mục 4).
- **Đuôi lát A là thứ Ba (ngày thiết kế):** chỉ dùng để NIW của thứ Hai chạy hết hạn, không chấm.
- **3 seed** chỉ đổi phần ngẫu nhiên của định tuyến; trace và dự báo giữ nguyên, nên không đo được dao động do lấy mẫu trace.
