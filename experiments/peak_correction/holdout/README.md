# Section 3 — Kết quả trên trace thứ Ba

Bốn cấu hình đã chạy đủ 86.400 giây trên `composed_day_3regions_v2` (1.729.425 request), seed 0, simulator tại commit `5df59ff`. LT-UA P95 đưa TTFT P95 của Llama-2 xuống 2,502 giây, tốt hơn Reactive 3,8%, nhưng dùng thêm 49 instance-hours toàn cụm (+2,71%). Trong ba biến thể LT-UA, chưa có biến thể nào vừa tiết kiệm tổng giờ máy vừa giữ TTFT P95 Llama-2 trong 110% mức Reactive.

| Cấu hình | Instance-hours toàn cụm | Instance-hours Llama-2 | TTFT P95 IW Llama-2 (s) | Vi phạm SLA IW Llama-2 | NIW chưa hoàn tất cuối ngày |
|---|---:|---:|---:|---:|---:|
| Reactive | 1.808,00 | 384,75 | 2,601 | 7,30% | 204 |
| LT-UA gốc | 1.677,25 | 309,75 | 9,109 | 9,41% | 577 |
| LT-UA biên cố định +150% | 2.103,00 | 494,25 | 2,484 | 6,33% | 198 |
| LT-UA P95, cửa sổ 24 giờ, tối thiểu 2 mẫu | 1.857,00 | 376,25 | 2,502 | 6,37% | 200 |

## Sai lệch so với kỳ vọng

- Trong 368 đỉnh IW theo giờ sau khởi động (4 mô hình × 3 vùng và toàn cụm × 23 giờ), dự báo gốc bao phủ 15 đỉnh, biên cố định 284 và P95 bao phủ 299. Đỉnh thực và dự báo gốc khớp giữa cả ba lượt LT-UA. Trên toàn bộ mô hình, số vi phạm của tầng IW-N giảm từ 8.059 ở LT-UA gốc xuống 5 ở P95. Tỷ lệ vi phạm IW-F giảm từ 27,31% xuống 25,30%.
- Riêng Llama-2, P95 dùng ít hơn Reactive 8,50 instance-hours và giảm vi phạm từ 7,30% xuống 6,37%. Trên toàn cụm, Bloom lại tăng 55,75 instance-hours, Llama-3.2 tăng 1,75 và Llama-3.1 giữ nguyên, cộng thành mức tăng ròng 49. Tiêu chí chọn tham số ở section 2 phạt dự báo thiếu đỉnh gấp chín lần dự báo dư cùng lượng token. Tiêu chí đó không trực tiếp tính giờ máy mà ILP sẽ cấp cho từng model.
- So với biên cố định, P95 dùng ít hơn 246 instance-hours (11,70%) và TTFT P95 Llama-2 cao hơn khoảng 18 mili giây. Đây là một ngày và một seed. Các tham số trong `../locked_parameters.json` được chọn trên hai ngày trước đó.

## Điều kiện đo và tái lập

Dùng trace release v2 có SHA-256 `c65dd19b732370cbcc948ae9c15016c711d63844c8acda171dc7ea5239a9d751`. 25 file dự báo, NIW và metadata của trace ngày khớp manifest release. Cấu hình T48b dùng `us3-4models`, `prompt1`, LT-UA `e`, ARIMA offline và θ v2. Mỗi lượt có đủ 24 file theo giờ cho summary, bộ nhớ và kết quả request. Hai lượt chạy lại sau gián đoạn dùng cùng cấu hình. Với từng lượt, kết quả request, bộ nhớ và summary của bốn giờ đầu trùng từng byte với bản trước khi gián đoạn.

Instance-hours theo quy tắc T48b lấy số instance cao nhất mỗi khối 15 phút và bỏ giờ khởi động. TTFT và tỷ lệ vi phạm dùng các request IW hoàn tất trong lượt mô phỏng. Phép kiểm SLA trừ 1 giây trễ router theo `analyze_s4.py`. Trong 466.604 request NIW đến trong ngày, chỉ số đúng hạn tính các request đã xong trong hạn 24 giờ trước lúc chốt số. Những request còn chờ cuối ngày có thể vẫn còn hạn.

```sh
python -m experiments.peak_correction.run_holdout --jobs 2
python -m experiments.peak_correction.analyze_holdout --out experiments/peak_correction/holdout
```

Các bảng CSV lưu kết quả tổng, kết quả theo mô hình, theo tầng IW và tỷ lệ bao phủ đỉnh.
