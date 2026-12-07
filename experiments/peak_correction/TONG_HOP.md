# Kết quả cải tiến SageServe

[Báo cáo chi tiết về `admit_paced`](BAO_CAO_ADMIT_PACED.md).

**Ứng viên mới trên ba giờ cao điểm là chuyển NIW Bloom sang vùng còn rảnh mỗi ba giây** (`admit_paced`). Trên seed 0, giờ máy giảm từ 319,25 xuống 317,25 và NIW còn chờ giảm từ 1.618 xuống 224 so với LT-UA gốc. Trên seed 1, giờ máy giảm từ 321,75 xuống 316,00 và NIW tồn giảm từ 311 xuống 224. Tỷ lệ vi phạm SLA IW của Bloom và Llama-2 giảm ở cả hai seed, hai mô hình Llama nhỏ giữ mức 0%. Mức tăng TTFT P95 lớn nhất là 0,649 ms ở Llama-3.2 trên seed 1, với tổng IW tồn tăng 7 yêu cầu trên seed này. Kết quả hiện áp dụng cho cửa sổ 18:00–21:00 thứ Ba. [Cách chạy và đối chứng](peak_screen_results/README.md#dùng-năng-lực-hiện-có-để-xử-lý-niw-của-bloom) · [Số liệu từng mô hình](peak_screen_results/admission.csv).

Kết quả bổ sung trên cùng đoạn cao điểm cho thấy `queue_batch_scale` giảm NIW còn chờ ở seed 1 từ 1.424 xuống 222 so với `queue_pressure`, nhưng dùng thêm 21,5 giờ máy. `queue_pressure` vẫn tiết kiệm giờ máy so với LT-UA gốc trên cả hai seed. [Thử nghiệm giảm NIW tồn](peak_screen_results/README.md#giảm-niw-tồn-của-queue_pressure) · [CSV hai seed](peak_screen_results/retention.csv).

Mục tiêu hiện tại là giảm tổng giờ máy so với **LT-UA gốc**, giữ hoặc giảm cả TTFT P95 và tỷ lệ vi phạm SLA IW ở **từng mô hình**. Các lượt dùng seed 0. Với mô phỏng ngắn, cần đọc thêm số yêu cầu chưa hoàn tất khi dừng để tránh đánh giá quá cao một cấu hình chỉ trì hoãn công việc.

## Từ trace dev đến trace 24 giờ

Trace dev ban đầu có tải thưa. Reactive, LT-U và LT-UA đều dùng 552 giờ máy, TTFT P95 bằng 2,657 giây, vi phạm IW bằng 8,224%. Sàn hai máy mỗi endpoint hạn chế tác dụng của ILP. Cấu hình và nhật ký nằm trong [báo cáo end-to-end v1](../../docs/E2E_DEV_V1.md).

Thử nghiệm tiếp theo chọn biên dự báo trên hai ngày lịch sử rồi chạy từng ngày độc lập. Bảng dưới dùng quy ước giờ máy của thí nghiệm 24 giờ, bỏ giờ khởi động. Cột P95 tính trên yêu cầu IW đã hoàn tất của Llama-2.

| Trace | Phương án | Giờ máy | P95 Llama-2 (s) |
|---|---|---:|---:|
| Thứ Ba | Reactive | 1.808,00 | 2,601 |
| Thứ Ba | LT-UA gốc | 1.677,25 | 9,109 |
| Thứ Ba | Biên cố định +150% | 2.103,00 | 2,484 |
| Thứ Ba | Biên theo phân vị 95% của sai số đỉnh | 1.857,00 | 2,502 |
| Thứ Ba | Biên P95, giảm một nửa hệ số Bloom | 1.829,25 | 2,505 |
| Thứ Ba | Biên P95 theo tải duy trì 10 phút | 1.771,00 | 2,577 |
| Thứ Ba | Điều chỉnh theo xu hướng 30 phút | 1.672,25 | 9,203 |
| Thứ Ba | Xu hướng + kiểm tra bộ nhớ | 1.718,75 | 2,613 |
| Thứ Tư | Reactive / biên nửa Bloom / P95 đầy đủ | 1.745,00 / 1.784,75 / 1.843,25 | 2,696 / 2,837 / 2,837 |
| Thứ Năm | Reactive / LT-UA gốc | 1.706,25 / 1.531,00 | 2,643 / 2,842 |
| Thứ Năm | Biên nửa Bloom / tải duy trì 10 phút | 1.669,00 / 1.649,25 | 2,599 / 2,645 |

Trên thứ Ba, bản xu hướng tiết kiệm 5 giờ máy nhưng P95 Llama-2 tăng 0,094 giây. Bản xu hướng kết hợp kiểm tra bộ nhớ giảm P95 xuống 2,613 giây nhưng dùng thêm 41,5 giờ máy. Chưa có kết quả 24 giờ chứng minh đồng thời các điều kiện trên. [Hiệu chỉnh tham số](README.md) · [Phân tích biên 10 phút](sustained_results/README.md) · [So sánh các mô hình trên 24 giờ](adaptive_results/tuesday.csv).

## Sàng lọc trên ba giờ cao điểm thứ Ba

Mỗi lượt khởi động từ 17:00. Chỉ chấm 18:00–21:00, cửa sổ ba giờ liên tục có tổng token IW cao nhất. Cùng 261.957 IW và 58.608 NIW đến trong ba giờ này. Bảng ghi số NIW thuộc nhóm đó còn chờ khi dừng, chưa thể kết luận số vi phạm hạn 24 giờ của NIW.

| Phương án | Giờ máy | Δ so với gốc | Số mô hình giữ cả P95 và SLA | NIW còn chờ |
|---|---:|---:|---:|---:|
| LT-UA gốc | 319,25 | — | Đối chứng | 1.618 |
| Chọn deployment theo hàng đợi | 329,75 | +10,50 | 4/4 | 221 |
| Chọn instance theo dung lượng token | 326,75 | +7,50 | 0/4 | 608 |
| Hàng đợi + co giãn theo bộ nhớ | 312,00 | −7,25 | 4/4 | 280 |
| Hàng đợi + chặn tăng máy Bloom khi còn máy khởi động hoặc bộ nhớ dưới 78% | 272,50 | −46,75 | 4/4 | 10.599 |
| Ưu tiên theo hạn DPA + dự báo theo xu hướng | 323,50 | +4,25 | 2/4 | 267 |
| Hàng đợi + nới giới hạn tăng máy khi NIW chờ 120 giây | 311,50 | −7,75 | 3/4 | 290 |
| Hàng đợi + hoãn lệnh tăng trùng khi bộ nhớ dưới 85% | 290,50 | −28,75 | 3/4 | 9.807 |

Trong các cấu hình đã chạy ở bước này, hàng đợi kết hợp co giãn theo bộ nhớ tiết kiệm 2,27% giờ máy và giảm số NIW còn chờ 1.338 so với gốc. Số IW còn chờ là 907 so với 904. Chặn tăng máy riêng cho Bloom tiết kiệm nhiều giờ máy hơn nhưng dồn thêm 8.981 NIW sang sau giờ kết thúc. Bằng chứng hiện tại chỉ áp dụng cho đoạn cao điểm được dùng để thử. [Cách chạy và cách tính](peak_screen_results/README.md) · [CSV theo từng mô hình](peak_screen_results/comparison.csv).

## Kiểm tra lại ứng viên với seed 1

Trong bảy phương án thử ở seed 0, chọn cấu hình dùng ít giờ máy nhất trong số các cấu hình đồng thời đạt tiêu chí IW và có lượng NIW tồn cuối kỳ không cao hơn gốc. Chỉ **queue_pressure** đạt đủ các điều kiện đó. Chạy lại ứng viên và LT-UA gốc với seed 1 trên đúng các yêu cầu và dự báo của 18:00–21:00.

| Seed | Giờ máy gốc → queue_pressure | Mô hình giữ P95 và SLA | IW chưa xong gốc → mới | NIW chưa xong gốc → mới |
|---|---:|---:|---:|---:|
| 0 | 319,25 → 312,00 | 4/4 | 904 → 907 | 1.618 → 280 |
| 1 | 321,75 → 311,75 | 3/4 | 897 → 903 | 311 → 1.424 |

Trên seed 1, Bloom và Llama-2 tiếp tục giảm cả giờ máy, P95 và tỷ lệ vi phạm IW. Llama-3.1 giữ SLA vi phạm ở 0% nhưng P95 tăng từ 1,455854 lên 1,457332 giây, tức tăng 1,48 mili giây. Tổng giờ máy giảm 3,11%, còn tồn NIW tăng 1.113. Với yêu cầu giữ chất lượng từng mô hình trước khi làm tròn, kết quả chưa đủ để chốt cấu hình tối ưu hoặc mở rộng sang trace dài. [Tổng theo chính sách, seed 0](peak_screen_results/summary.csv) · [So sánh theo mô hình, seed 1](peak_screen_results/validation_seed1.csv).
