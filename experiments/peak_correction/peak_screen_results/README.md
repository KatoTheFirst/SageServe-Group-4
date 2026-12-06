# Sàng lọc chính sách trên ba giờ cao điểm

Chọn cửa sổ ba giờ liên tục có tổng token đầu vào của yêu cầu tương tác (IW) cao nhất trên trace thứ Ba, với đủ một giờ trước đó để khởi động. Khung giờ theo đồng hồ trace là 18:00 đến trước 21:00, gồm 261.957 yêu cầu IW, 573.319.659 token IW và 58.608 yêu cầu không tương tác (NIW). Tất cả chính sách bắt đầu từ cùng trạng thái lúc 17:00, cùng seed 0. Lát cắt lấy trực tiếp từ trace 24 giờ và các dự báo ARIMA đã phát hành cho ngày đó.

| Chính sách | Thay đổi so với LT-UA gốc |
|---|---|
| original | Đối chứng với router gốc, bộ lập lịch prompt1 và hàng đợi FCFS |
| queue | Chọn deployment có instance sẵn sàng với ít token chờ nhất, ưu tiên mức sử dụng bộ nhớ thấp khi hai hàng đợi bằng nhau |
| pool | Giữ cách chọn deployment gốc và chọn instance theo dung lượng token còn trống do bộ lập lịch ước tính |
| queue_pressure | Kết hợp chọn deployment theo hàng đợi với tăng máy khi thiếu bộ nhớ và thu hồi máy sau khi quan sát tải thấp |
| queue_bloom | Giữ định tuyến queue. Khi Bloom cần tăng máy theo yêu cầu, đợi máy đang khởi động và yêu cầu mức sử dụng bộ nhớ đạt ít nhất 78%. Biến thể này được thêm sau khi quan sát toàn bộ chi phí tăng của queue nằm ở Bloom |
| deadline_trend | Xếp yêu cầu trong instance theo chính sách DPA của dự án và hiệu chỉnh đỉnh dự báo theo xu hướng tải Bloom, Llama-2 |
| queue_backlog | Chạy queue_pressure và áp ngưỡng tăng máy 78% cho Bloom chỉ khi cả hai hàng đợi batch của mô hình trong vùng đều chưa có yêu cầu chờ đủ 120 giây. Khi có yêu cầu đủ tuổi, quay về quy tắc tăng máy của queue_pressure |
| queue_inflight | Chạy queue_pressure và hoãn quyết định tăng máy Bloom trùng với một máy đang khởi động khi bộ nhớ dưới 85%. Khi không có máy đang khởi động, áp dụng quy tắc queue_pressure |

Giờ máy cộng cực đại số máy ở mỗi ô 15 phút trong 18:00–21:00, gồm đúng 12 ô. TTFT P95 và tỷ lệ vi phạm SLA IW tính theo yêu cầu **đến trong ba giờ chấm và hoàn tất trước hoặc đúng lúc dừng**. Bảng CSV ghi cả số IW và NIW còn chờ của nhóm yêu cầu này. Vi phạm SLA sử dụng ngưỡng theo yêu cầu, sau khi trừ một giây định tuyến. Phương án đạt nếu tổng giờ máy thấp hơn đối chứng và cả hai chỉ số chất lượng của từng mô hình đều không tăng trước khi làm tròn.

Tái lập toàn bộ các phương án từ gốc repo bằng `python -m experiments.peak_correction.peak_screen --explore`. Bỏ `--explore` để dừng thử phương án mới khi đã có một cấu hình đạt và ít nhất hai phương án đã được chấm. Tùy chọn `--resume` dùng lại các lượt đã hoàn thành trong cùng thí nghiệm. Kết quả chỉ áp dụng cho lát cắt khởi động từ 17:00, seed 0.

Chạy `python -m experiments.peak_correction.validate_peak` sau bước sàng lọc để đối chiếu lại với LT-UA gốc bằng seed 1 trên cùng lát cắt. Tệp `summary.csv` tổng hợp seed 0, `comparison.csv` chứa đầy đủ số liệu từng mô hình và `validation_seed1.csv` ghi kết quả kiểm chứng. [Kết luận và số liệu xuyên suốt các thí nghiệm](../TONG_HOP.md).

## Giảm NIW tồn của queue_pressure

Chạy `python -m experiments.peak_correction.retention_peak` sau hai bước trên. Hai cấu hình bổ sung chỉ đổi quyết định cấp máy cho Bloom theo hàng đợi batch trong vùng. `queue_retention` trì hoãn thu hồi máy khi có yêu cầu chờ đủ 60 giây và cho kết quả trùng với queue_pressure trên hai seed. `queue_batch_scale` cho phép bổ sung một máy khi có yêu cầu chờ ít nhất 300 giây, bộ nhớ đang dùng ít nhất 55% và chưa có máy đang khởi động. Các lần tăng theo tín hiệu batch cách nhau ít nhất 600 giây.

| Seed | NIW tồn gốc → queue_pressure → queue_batch_scale | Giờ máy gốc → queue_pressure → queue_batch_scale |
|---|---:|---:|
| 0 | 1.618 → 280 → 223 | 319,25 → 312,00 → 334,75 |
| 1 | 311 → 1.424 → 222 | 321,75 → 311,75 → 333,25 |

Trên seed 1, cấu hình bổ sung máy xử lý thêm 1.202 NIW trước khi dừng so với queue_pressure và tốn thêm 21,5 giờ máy. Giờ máy vượt LT-UA gốc ở cả hai seed. Số liệu tính trên lát cắt ba giờ, không xác định yêu cầu nào cuối cùng vi phạm hạn NIW 24 giờ. [CSV từng mô hình](retention.csv).
