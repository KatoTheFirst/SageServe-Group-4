# Chuyển tải NIW trên trace thứ Ba đủ 24 giờ

## Trạng thái chạy LT-UA theo seed

Ghi nhận ngày 07/12/2026 trên trace `composed_day_3regions_v2`, với thời lượng mô phỏng 24 giờ.

| Seed | LT-UA gốc | LT-UA `admit_paced` |
|---:|---|---|
| 0 | Hoàn tất | Hoàn tất |
| 1 | Hoàn tất | Hoàn tất |
| 2 | Hoàn tất | Hoàn tất |
| 3 | Hoàn tất | Hoàn tất |
| 4 | Có số liệu nhóm công bố | Hoàn tất |
| 5 | Chưa thấy lượt chạy | Hoàn tất |
| 6 | Chưa thấy lượt chạy | Chưa thấy lượt chạy |
| 7 | Chưa thấy lượt chạy | Chưa thấy lượt chạy |
| 8 | Chưa thấy lượt chạy | Chưa thấy lượt chạy |
| 9 | Chưa thấy lượt chạy | Chưa thấy lượt chạy |

Kết quả đã lưu cho seed 0–3 gồm số liệu theo model và dòng tổng hợp `ALL`. [LT-UA gốc](ltua_original_24h_seeds.csv) · [LT-UA admit_paced](admit_paced_24h_seeds.csv) · [So sánh theo seed](admit_paced_vs_ltua_24h.csv).

Log `admit_paced` seed 4–5 kết thúc ở giây 86.400. Xem [CSV seed 4–5](admission_24h_extra_seeds.csv) và [danh mục toàn bộ kết quả](RUN_DATA_INDEX.md).

## So sánh `admit_paced` và `admit_universal` ở seed 0

So sánh `admit_paced` (chuyển NIW Bloom) và `admit_universal` (mọi mô hình đủ điều kiện) trên `composed_day_3regions_v2`, seed 0. Hai lượt kết thúc tại giây 86.400, xử lý cùng 1.262.821 lượt đến IW và 466.604 lượt đến NIW. Các cấu hình Hydra trùng nhau ngoài chế độ chuyển tải và thư mục đầu ra. Thời gian chạy thực tế khi chạy song song lần lượt là 3.055 và 3.067 giây.

| Chỉ số trên toàn hệ thống | Chỉ Bloom | Universal |
|---|---:|---:|
| Giờ máy, tính đủ 96 ô 15 phút | 1.790,50 | 1.789,25 |
| TTFT P95 IW đã hoàn tất (giây) | 3,055694 | 3,053333 |
| Vi phạm SLA IW đã hoàn tất (%) | 10,651325 | 10,637437 |
| IW chưa xong cuối ngày | 518 | 515 |
| NIW chưa xong cuối ngày | 534 | 453 |
| Thời gian NIW trung bình quan sát được (phút) | 13,21 | 16,75 |
| NIW hoàn tất ở vùng khác vùng ưu tiên đầu tiên | 6.817 | 15.566 |

### Kết quả theo mô hình

Mỗi ô ghi `admit_paced` → `admit_universal`.

| Mô hình | Giờ máy | TTFT P95 IW (giây) | Vi phạm SLA IW (%) | NIW chưa xong | Thời gian NIW trung bình (phút) |
|---|---:|---:|---:|---:|---:|
| Bloom-176B | 1.131 → 1.126,50 | 4,152430 → 4,152438 | 15,6636 → 15,6604 | 152 → 151 | 44,73 → 47,63 |
| Llama-2-70B | 342,75 → 346,25 | 2,500128 → 2,490334 | 6,3860 → 6,3550 | 330 → 250 | 7,43 → 18,66 |
| Llama-3.1-8B | 157,25 → 157,25 | 1,366997 → 1,366905 | 0 → 0 | 17 → 17 | 0,20 → 0,20 |
| Llama-3.2-3B | 159,50 → 159,25 | 1,151519 → 1,149586 | 0 → 0 | 35 → 35 | 0,49 → 0,49 |

Universal xử lý thêm 81 NIW trước cuối ngày, trong đó 80 thuộc Llama-2. Tuy nhiên, thời gian trung bình của NIW Llama-2 tăng 11,23 phút và NIW Bloom tăng 2,90 phút. Chỉ số này tính từ lúc đến đến lúc hoàn tất hoặc mốc cuối ngày, lấy mốc sớm hơn và gồm cả thời gian xử lý. TTFT P95 toàn hệ thống lấy phân vị trên toàn bộ IW đã hoàn tất. Tỷ lệ vi phạm dùng SLA của từng yêu cầu sau khi trừ độ trễ định tuyến cố định. Giờ máy chưa bao gồm phí truyền dữ liệu liên vùng.

Số liệu của một ngày và một seed cho thấy sự đánh đổi giữa tồn cuối kỳ và tốc độ hoàn tất NIW trong ngày. [CSV từng mô hình](admission_day_seed0.csv) · [Mã tổng hợp từ log simulator](compare_admission_day.py).
