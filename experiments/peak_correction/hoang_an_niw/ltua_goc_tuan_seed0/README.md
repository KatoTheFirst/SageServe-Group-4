# LT-UA gốc, seed 0, trace tuần (T48b) – bảng cho nhóm trưởng

Chạy trên code T48b; cấu hình LT-UA gốc giống các bài 24 giờ của nhóm trưởng. **Không chạy lại**: đây là bài có sẵn.

## 1. Nguồn bài
- Đường dẫn: `E:/SageServe_results_t48b/full/week/lt_ua/seed0` (2,0 GB; trong repo chỉ đưa phần nhỏ, xem mục 5).
- Code: commit `421cdcd` (`CODE_COMMIT=421cdcd19b31cc69b8dfc3ad8afdf83c0c246a22`, `CODE_DIFF_SHA256` = băm của diff rỗng, tức cây sạch; `sage_env.txt`).
- Ngày chạy: 02/12/2026 (khởi động 15:10, kết thúc 18:01; `simulator.csv` ghi `end` tại 604800).
- Cấu hình (`.hydra/config.yaml`, `overrides.yaml`): trace `composed_week_3regions_v2` (`trace=random_trace`), `seed: 0`, `router.token_count: prompt1`, `ltua.ratio_mode: e`, `long_term_scaling=True`, arbiter `global_arbiter_ARIMA_checking` ở 3 vùng, `end_time=604800`, `controller=us3-4models`. **Không có khóa `peak_correction`** trong cấu hình (các bài 24 giờ của lead ghi `peak_correction=none`; cùng hành vi LT-UA gốc).

## 2. Cách tính
Script `tinh_bang.py` (cùng thư mục), chạy qua `experiments/chay_phan_tich.py` (RAM đỉnh máy 69,0%).
- **Giờ máy:** đúng cách `analyze_week.py`/`analyze_s4.py`: ô 15 phút lấy số instance lớn nhất, cộng rồi chia 4; **bỏ giờ khởi động (giờ đầu)**; bỏ mẫu cuối đúng giây 604.800 (ngày thứ 8 giả).
- **Cả tuần:** TTFT P95 và SLA IW trên IW xong ≤ 604.800 s; IW tồn, NIW tồn = chưa xong tại 604.800 s; thời gian NIW TB tính tới min(xong, 604.800).
- **Từng ngày:** chia theo ngày đến (trace bắt đầu thứ Sáu: T6, T7, CN, T2…T5, như `analyze_week`). P95/SLA IW của IW đến trong ngày và xong ≤ 604.800. **IW/NIW tồn của ngày = đến trong ngày mà chưa xong tại cuối ngày đó** (không phải tại 604.800); thời gian NIW TB tính tới min(xong, cuối ngày). NIW có hạn 24 giờ nên NIW tồn cuối ngày ở T7, CN lớn là bình thường (đuôi hàng đợi tại mốc cắt, không phải trễ hạn). Định nghĩa này do tôi chọn vì lead chỉ có bảng 24 giờ; nếu cần cách khác, bảng gốc theo từng request ở file nén (mục 5).

## 3. Cả tuần
| Phạm vi | Giờ máy | TTFT P95 IW (s) | SLA IW (%) | IW tồn | NIW tồn | Thời gian NIW TB (phút) |
|---|---:|---:|---:|---:|---:|---:|
| Cả cụm | 9.819,25 | 4,2106 | 11,765 | 498 | 1548 | 75,30 |
| bloom-176b | 5.958,00 | 4,6801 | 16,698 | 244 | 217 | 201,38 |
| llama2-70b | 1.857,25 | 2,8637 | 8,166 | 239 | 1300 | 99,12 |
| llama3.1-8b | 1.002,00 | 1,3685 | 0,000 | 15 | 13 | 0,20 |
| llama3.2-3b | 1.002,00 | 1,1537 | 0,000 | 0 | 18 | 0,49 |

## 4. Từng ngày (cả cụm); từng ngày theo mô hình ở `bang_ltua_goc_tuan_seed0.csv`
| Ngày | Giờ máy | TTFT P95 IW (s) | SLA IW (%) | IW tồn | NIW tồn | Thời gian NIW TB (phút) |
|---|---:|---:|---:|---:|---:|---:|
| T6 | 1.422,75 | 4,0721 | 10,635 | 488 | 118 | 43,22 |
| T7 | 931,75 | 3,0366 | 6,605 | 540 | 30073 | 61,78 |
| CN | 909,25 | 3,1592 | 6,449 | 550 | 37377 | 94,43 |
| T2 | 1.549,25 | 4,6677 | 12,811 | 575 | 218 | 140,23 |
| T3 | 1.719,00 | 4,1601 | 12,248 | 564 | 316 | 28,10 |
| T4 | 1.704,25 | 4,7569 | 16,146 | 575 | 4003 | 29,65 |
| T5 | 1.583,00 | 3,4275 | 11,577 | 498 | 1548 | 47,90 |

Tổng giờ máy 7 ngày = 9.819,25; Llama-2 = 1.857,25.

### Đối chiếu
- Từng ngày khớp `week4_ngay.txt` (`E:/SageServe_results_t48b/full/_phan_tich/`, cột `lt_ua ih`): 1422,75; 931,75; 909,25; 1549,25; 1719,00; 1704,25; 1583,00 — **7/7 trùng**, tổng 9.819,25.
- **`RESULTS.md:223` ghi 9.834,25 (Llama-2 1.860,25), lệch +15,00 (Llama-2 +3,00).** Nguyên nhân đã kiểm: bài `S4 week` (`week_s4.txt`) còn đếm mẫu bộ nhớ đúng giây 604.800 (ngày thứ 8 giả, 15,00 giờ máy: Bloom 9,0; Llama-2 3,0; Llama-3.1 1,5; Llama-3.2 1,5), còn `analyze_week` bỏ mẫu đó. Vậy bảng này trùng `week4_ngay.txt` và lệch `RESULTS.md:223` đúng bằng mẫu giây 604.800; chưa đối chiếu lại cách S4 xử lý mẫu cuối trong mã `analyze_s4.py` ngoài phép đo này.

## 5. File trong thư mục này
`summary/` (168 CSV), `.hydra/`, `schedulers/`, `sage_env.txt`, `simulator.csv`, `server.csv`, `global_ariber_logs.csv`, `forecast_log.csv`, `bang_ltua_goc_tuan_seed0.csv` (cả tuần/từng ngày × cụm/4 mô hình), `bang_ltua_goc_tuan_seed0.txt`, `tinh_bang.py`. Tổng ~8 MB. Không đưa `run.log` (16 MB), `global_router/` (763 MB, kết quả theo request) và `memory/` (1,3 GB), cũng không đưa trace; hai thư mục sau nằm trong file nén gửi qua Drive nếu cần tính lại.
