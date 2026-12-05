# Kết luận giai đoạn 2 (hoang_an), 06/12/2026

**GĐ2 kết thúc, không có ứng viên.** Không phương án nào đạt cả thứ Ba, Tư, Năm theo `TIEU_CHI_GD2.md` mục 7 (nhóm trưởng duyệt 05/12/2026), nên không chạy thứ Sáu. Vòng cuối dự kiến thử P3, nhưng chẩn đoán cho thấy luật của P3 gần như không tác động tới chỗ trượt (mục 3), nên dừng ở đó, không chạy P3.

Tiêu chí giữ nguyên từ đầu tới cuối. Mọi số dưới đây là seed 0.

## 1. Kết quả chấm P1, P2

- P1 = LT-UA gốc (`peak_correction=none`) + `MemoryRules` ở cả 3 vùng.
- P2 = `milp_sustained_l2` + `MemoryRules` ở cả 3 vùng.

| Phương án | Thứ Ba | Thứ Tư | Thứ Năm | Giờ máy 3 ngày | So Reactive (5.259,25) |
|---|---|---|---|---|---|
| P1 | 1.706,25, **trượt** | 1.631,75, đạt | 1.519,00, đạt | 4.857,00 | −402,25 (**−7,6%**) |
| P2 | 1.705,25, đạt | 1.644,50, đạt | 1.526,25, **trượt** | 4.876,00 | −383,25 (−7,3%) |
| Reactive | 1.808,00 | 1.745,00 | 1.706,25 | 5.259,25 | mốc |

Giờ máy theo quy ước T48b (`analyze_s4`, bỏ giờ khởi động). Cả hai phương án đều thỏa ràng buộc giờ máy 3 ngày < Reactive. Cả hai trượt đúng một ràng buộc ở đúng một ngày, và ràng buộc đó là NIW:

| | Ngày, mô hình | NIW xong tới cuối ngày | Reactive | Giới hạn (Reactive − k) | Thiếu so với Reactive |
|---|---|---|---|---|---|
| P1 | Thứ Ba, Llama-2 | 116.146 | 116.651 | 116.418 (k = 233) | 505, khoảng 2,2 lần k |
| P2 | Thứ Năm, Bloom | 78.115 | 78.172 | 78.165 (k = 7) | 57, khoảng 8 lần k |

Mọi ràng buộc khác (P95 IW từng mô hình, vi phạm SLA IW-N Bloom, vi phạm IW các mô hình Llama) đều đạt ở cả 6 bài.

So với GĐ1: ở thứ Tư, LT-UA gốc có P95 Llama-2 là 288,6 s, P1 còn 2,68 s. Nguyên nhân ở LT-UA gốc: giờ 12, ARIMA dự báo 437 nghìn token/phút trong khi thực tế là 1.115 nghìn (thấp hơn 61%). ILP để δ = 0 cho Llama-2, tỷ lệ LT-UA lớn nhất chỉ 2,88 (< 5), nên không có lần tăng máy nào; 8 máy chạy ở 99% bộ nhớ, hàng đợi lên tới 9.417.

Ở P1, `MemoryRules` tăng máy 6 lần trong giờ đó (2 lần mỗi vùng, không lần nào báo không cấp được máy). Số máy lên tới 17, và P95 của các request đến trong giờ 12 giảm từ khoảng 2.632 s xuống 2,5 s.

## 2. Số lần đổi số máy theo nguồn (giảm / tăng), Bloom và Llama-2

Đếm từ dòng `SCALE_EVENT` trong `run.log`:

- **MEMRULE:** trùng thời điểm, vùng, mô hình và hướng với một dòng `MEMRULE`.
- **LT-UA:** trùng một dòng `LTUA_RATIO` up/down.
- **ILP (LT-U):** các lần còn lại.
- **Reactive** chạy `long_term_scaling=False`: chỉ có ngưỡng bộ nhớ, không có ILP.

| Phương án – nguồn | Mô hình | Thứ Ba | Thứ Tư | Thứ Năm |
|---|---|---|---|---|
| P1 – ILP (LT-U) | Bloom | 54 / 42 | 40 / 37 | 33 / 20 |
| P1 – MEMRULE | Bloom | 14 / 10 | 27 / 15 | 26 / 11 |
| P1 – ILP (LT-U) | Llama-2 | 66 / 10 | 57 / 11 | 62 / 10 |
| P1 – MEMRULE | Llama-2 | 16 / 21 | 15 / 12 | 12 / 16 |
| P2 – ILP (LT-U) | Bloom | 56 / 43 | 38 / 36 | 34 / 20 |
| P2 – MEMRULE | Bloom | 14 / 12 | 27 / 15 | 27 / 12 |
| P2 – ILP (LT-U) | Llama-2 | 56 / 21 | 56 / 20 | 61 / 16 |
| P2 – MEMRULE | Llama-2 | 26 / 11 | 24 / 12 | 20 / 16 |
| Reactive | Bloom | 105 / 90 | 147 / 123 | 111 / 86 |
| Reactive | Llama-2 | 233 / 184 | 235 / 185 | 186 / 138 |

- LT-UA đổi máy 0–4 lần mỗi ngày, gần như chỉ ở thứ Tư.
- Với Llama-2 ở P1, số lần MEMRULE tăng máy nhiều hơn số lần ILP tăng máy ở cả 3 ngày. Luật bộ nhớ là nguồn tăng máy chính của Llama-2.
- Reactive đổi máy nhiều gấp 1,6–3,7 lần P1 (tính cả hai hướng).

## 3. Chẩn đoán NIW (chỉ đọc, sau khi có số)

NIW chờ ở Queue Manager theo từng cặp (mô hình, vùng ưu tiên đầu của request), cho tới khi endpoint báo bộ nhớ dưới 60%. Khi đó nó nhận 1 NIW mỗi giây, hoặc 2 nếu bộ nhớ dưới 50% (`simulator.py`, `feed_async`). "NIW chờ" tại thời điểm t là số NIW đã đến theo trace mà chưa được thả.

### 3.1 NIW trễ cuối ngày: nguyên nhân trượt

Mọi NIW không xong tới 86.400 s, ở cả P1, P2 và Reactive, đều đến trong khoảng 8–11 phút cuối ngày và chưa được thả trước 86.400 s.

| Trường hợp | NIW trễ theo vùng | Reactive cùng ngày | Phần chênh nằm ở |
|---|---|---|---|
| P1 thứ Ba, Llama-2 | eastus 488, westus 17 (tổng 505) | 0 | eastus: lúc hết ngày còn 3 máy, Reactive còn 5 |
| P2 thứ Năm, Bloom | centralus 86, eastus 69, westus 6 | centralus 29, eastus 71, westus 4 | centralus +57, đúng bằng phần thiếu; giờ 22–23 có 4 máy, Reactive có 5 |

- Theo SLA NIW 86.400 s, mỗi request trễ này còn khoảng 24 giờ. Kết quả trượt vẫn giữ, vì chỉ số được định nghĩa trước là "xong tới cuối ngày".
- Một luật nhắm riêng vào phần đuôi này, ví dụ giữ máy trong giờ cuối, sẽ là chỉnh cho khớp mốc cắt ngày chứ không phải cải tiến thật. Vì vậy không đề xuất luật như thế.

### 3.2 Vì sao không chạy P3

P3 dự kiến = P1 + không trả máy bằng MEMRULE khi endpoint còn NIW chờ.

| Trường hợp | MEMRULE down | Có NIW chờ ở endpoint đó |
|---|---|---|
| P1 thứ Ba, Llama-2 | 16, đều ở centralus | 0 |
| P2 thứ Năm, Bloom | 27 | 1 (lúc 603 s, 1 NIW) |

Lý do nằm ngay trong cách đặt luật. Muốn có một lần "down" thì bộ nhớ phải dưới 55% suốt 600 s. Trong khoảng đó endpoint vẫn nhận NIW mỗi giây vì bộ nhớ dưới 60%, nên tới lúc "down" thì hàng đợi đã trống. Ngoài ra, ở P1 thứ Ba, eastus là nơi trượt nhưng không có lần MEMRULE down nào cho Llama-2. Luật của P3 vì thế gần như không chạm được chỗ trượt.

### 3.3 NIW dồn giữa ngày: không gây trượt nhưng là điểm yếu

Số NIW chờ lớn nhất trong ngày:

| Trường hợp | Endpoint | P1/P2 | Reactive |
|---|---|---|---|
| P1 thứ Ba | eastus Llama-2 | 11.476 (giờ 15) | 245 |
| P1 thứ Ba | cả 3 vùng Llama-2 | 11.487 | 256 |
| P2 thứ Năm | centralus Bloom | 817 (giờ 13) | 57 |
| P2 thứ Năm | cả 3 vùng Bloom | 5.134 | 917 |

Ở P1 thứ Ba, NIW dồn trong giờ 2–8 và 12–16, rồi xả hết trước giờ 17. Cách giải thích hợp lý nhất (chưa kiểm từng mẫu bộ nhớ): P1 và P2 giữ ít máy hơn, nên bộ nhớ thường ≥ 60% và NIW không được thả. Trong khi đó tốc độ thả bị chặn ở 2 NIW mỗi giây cho mỗi endpoint, tức tối đa 7.200 NIW mỗi giờ. Tiết kiệm giờ máy của P1 có một phần đến từ việc đẩy NIW về sau trong ngày. Chỉ số "xong tới cuối ngày" không phạt điều này, miễn là xả kịp trước 86.400 s.

## 4. Hạn chế

- **Chỉ seed 0, 3 ngày thiết kế.** Chưa có khoảng dao động giữa các seed cho P1 và P2. Phần thiếu NIW lớn hơn k (2,2 và 8 lần), nhưng k lấy từ dao động của LT-UA ở thứ Ba, không phải của P1.
- **Dung sai đo ở thứ Ba, áp cho cả thứ Tư và thứ Năm.**
- **Chỉ số NIW phụ thuộc mốc cắt ngày.** Chỉ số dùng `completion ≤ 86.400` chứ không dùng `completion ≤ arrival + SLA`, nên chỉ phạt phần đuôi cuối ngày (mục 3.1). Nó không phản ánh NIW dồn giữa ngày (mục 3.3).
- **Ngưỡng của MemoryRules lấy nguyên từ `AdaptivePressure`** (80% / 55% / 600 s), chưa dò.
- **Người viết đã thấy số GĐ1 trước khi thiết kế P1 và P2.** Các ngày thứ Ba, Tư, Năm đã dùng để chọn phương án, nên không còn là dữ liệu kiểm độc lập.
- **Chẩn đoán ở mục 3 làm sau khi có số**, chỉ để giải thích, không dùng để chấm.

## 5. Hướng tiếp

- **GĐ3: kiểm xác nhận P1, không đổi code.** Dùng lát cắt 48 giờ trên trace tuần v2, nhiều seed, so với Reactive cùng seed. Chỉ số NIW đổi sang "xong sau hạn (arrival + SLA)" để bỏ phụ thuộc mốc cắt ngày; ngày thứ hai của lát chỉ để NIW của ngày đầu chạy hết hạn. Tiêu chí ghi trước trong `TIEU_CHI_GD3.md`.
- **Nếu muốn giảm NIW dồn giữa ngày:** đây là việc của luật thả NIW (ngưỡng 60%, tối đa 2 NIW mỗi giây) hoặc của mục tiêu ILP (β = 10% tải NIW), không phải của luật trả máy. Phải xin duyệt trước khi làm.

## Nguồn số

- **Kết quả thô:** `E:/SageServe_results_caitien/<ngày>/<bài>`, với `run.log`, `global_router/`, `summary/`, `detailed/` và `INDEX.csv`. Reactive thứ Ba lấy từ D48 seed 0 (`E:/SageServe_results_t48b/t48b_bac2/reactive/seed0`).
- **Script:** chấm GĐ2 ở `bang_gd2.py`, chẩn đoán ở `chan_doan_thu_tu.py` (thứ Tư giờ 12) và `chan_doan_p3.py` (NIW và nguồn đổi máy). Các script này nằm ngoài repo, chỉ đọc kết quả thô ở trên. Dung sai lấy từ `d48_nhieu.py` và `d48_tang.py` trong thư mục này.
- **Đã xóa:** các file `*.stdout` của mọi bài. `run.log` vẫn giữ và đủ cho mọi phép đếm ở trên.
