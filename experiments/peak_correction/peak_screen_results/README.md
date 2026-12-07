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

## Dùng năng lực hiện có để xử lý NIW của Bloom

Trên seed 1, ở cấu hình `queue_pressure`, 1.300 trong số 1.341 NIW Bloom còn tồn lúc 21:00 có vùng ưu tiên đầu tiên là East US. Thử hai cách nhận thêm NIW trên nền `queue_pressure`, giữ nguyên quy tắc ILP và quy tắc cấp máy. Mỗi giây, xét các vùng mà yêu cầu đầu hàng đợi NIW dev của Bloom đã chờ ít nhất 30 giây và mức sử dụng bộ nhớ của endpoint đạt ít nhất 60%.

| Biến thể | Cách xử lý |
|---|---|
| `admit_local` | Khi bộ nhớ của vùng nguồn còn dưới 67%, cho vùng đó nhận thêm tối đa một yêu cầu qua bộ chọn ưu tiên sẵn có. |
| `admit_remote` | Xét hàng đợi có yêu cầu cũ nhất trước. Chuyển đầu hàng sang vùng khác theo danh sách ưu tiên của yêu cầu khi bộ nhớ vùng đích dưới 50% và các hàng NIW tại đích chưa có yêu cầu sẵn sàng. Mỗi vùng đích nhận thêm tối đa một yêu cầu mỗi giây, có tính độ trễ chuyển vùng của simulator. |
| `admit_paced` | Áp dụng cùng điều kiện của `admit_remote`, giãn khoảng cách giữa hai lần xét từ một giây thành ba giây để hạn chế tải bổ sung tại vùng đích. |
| `admit_observe` | Chạy cùng bộ hẹn giờ mỗi giây, với số yêu cầu nhận thêm bằng 0. Đối chứng này kiểm tra ảnh hưởng của thứ tự xử lý những sự kiện trùng thời điểm trong simulator. |

Tái lập từ gốc repo bằng `python -m experiments.peak_correction.admission_peak`. Lệnh chuẩn bị lát cắt, chạy các lượt còn thiếu rồi tổng hợp hai seed. Trong `admission.csv`, `niw_pending_60s` đếm NIW đến ít nhất 60 giây trước 21:00 mà vẫn chưa hoàn tất. `niw_elapsed_mean_s` tính thời gian trung bình từ lúc NIW đến đến lúc hoàn tất hoặc 21:00, lấy mốc đến trước. Cách tính này giữ cả yêu cầu còn chờ trong mẫu, đồng thời tính cả thời gian đã xử lý trên GPU.

Hai số trong mỗi ô lần lượt là seed 0 và seed 1. Giờ máy và số tồn cộng cả bốn mô hình. Cột thời gian chỉ tính 14.668 yêu cầu NIW Bloom đến trong ba giờ chấm ở mỗi lượt.

| Phương án | Giờ máy | IW tồn lúc 21:00 | NIW tồn lúc 21:00 | NIW tồn đã đến ≥60 giây | Thời gian NIW Bloom quan sát được (phút) |
|---|---:|---:|---:|---:|---:|
| LT-UA gốc | 319,25 / 321,75 | 904 / 897 | 1.618 / 311 | 1.455 / 161 | 48,12 / 43,20 |
| `queue_pressure` | 312,00 / 311,75 | 907 / 903 | 280 / 1.424 | 131 / 1.261 | 42,81 / 46,95 |
| `queue_batch_scale` | 334,75 / 333,25 | 892 / 892 | 223 / 222 | 71 / 71 | 25,98 / 26,24 |
| Chỉ bật bộ hẹn giờ | 315,25 / 309,25 | 910 / 900 | 236 / 1.542 | 86 / 1.379 | 41,93 / 47,63 |
| Nhận thêm tại chỗ | 320,50 / 319,00 | 906 / 894 | 226 / 223 | 75 / 74 | 25,94 / 23,98 |
| Chuyển vùng mỗi giây | 321,00 / 323,75 | 906 / 896 | 226 / 222 | 76 / 72 | 17,52 / 13,99 |
| **Chuyển vùng mỗi ba giây** | **317,25 / 316,00** | **902 / 904** | **224 / 224** | **74 / 75** | **33,76 / 34,06** |

Khi chỉ bật bộ hẹn giờ, thứ tự xử lý sự kiện trùng thời điểm đã làm kết quả thay đổi so với `queue_pressure`. So với chính đối chứng này, chuyển vùng mỗi giây xử lý thêm 10 và 1.320 NIW trước 21:00, đồng thời rút ngắn thời gian trung bình của NIW Bloom khoảng 24,41 và 33,65 phút. So với LT-UA gốc, phương án này dùng thêm 1,75 và 2,00 giờ máy. Giờ máy đo chi phí tính toán. Mô phỏng tính độ trễ chuyển vùng, còn phí truyền dữ liệu giữa các vùng chưa được định giá.

**Ứng viên cân bằng là chuyển vùng mỗi ba giây.** Cả hai seed đều dùng ít giờ máy hơn LT-UA gốc và hoàn tất nhiều NIW hơn trước 21:00. So với `queue_pressure`, phương án này dùng thêm 5,25 / 4,25 giờ máy và giảm tồn lần lượt 56 / 1.200 NIW. So với đối chứng chỉ bật bộ hẹn giờ, chi phí tăng 2,00 / 6,75 giờ máy và số NIW tồn giảm 12 / 1.318.

| Mô hình | Δ giờ máy so với gốc (seed 0 / 1) | Δ TTFT P95 IW (ms) | Δ tỷ lệ vi phạm SLA IW (điểm %) |
|---|---:|---:|---:|
| Bloom-176B | 0,00 / −3,75 | −117,334 / −113,268 | −2,557 / −2,354 |
| Llama-2-70B | −2,00 / −2,00 | −6,389 / −3,596 | −0,295 / −0,251 |
| Llama-3.1-8B | 0,00 / 0,00 | +0,085 / +0,387 | 0 / 0 |
| Llama-3.2-3B | 0,00 / 0,00 | −1,034 / +0,649 | 0 / 0 |

So với LT-UA gốc, seed 0 còn ít hơn 2 IW và seed 1 còn nhiều hơn 7 IW. Tỷ lệ vi phạm IW tính trên yêu cầu đã hoàn tất. Cỡ mẫu mới có hai seed của cùng một cửa sổ, và nhịp ba giây được chọn sau khi xem kết quả nhịp một giây. Bước kiểm chứng độc lập là giữ nguyên tham số rồi chạy trên seed mới trước khi mở rộng sang cả ngày. [CSV theo mô hình và seed](admission.csv).
