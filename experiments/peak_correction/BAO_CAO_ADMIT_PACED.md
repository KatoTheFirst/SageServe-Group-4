# Báo cáo cải tiến SageServe với `admit_paced`

## Kết quả chính

`admit_paced` chuyển một phần yêu cầu không tương tác (NIW) của Bloom-176B sang vùng còn năng lực xử lý. Trên hai lượt mô phỏng cùng cửa sổ cao điểm thứ Ba, chính sách giảm **0,63% và 1,79% giờ máy**, đồng thời giảm **86,2% và 28,0% số NIW chưa hoàn tất** so với LT-UA gốc của repo. Tỷ lệ vi phạm SLA của yêu cầu tương tác (IW) giảm trên Bloom và Llama-2, giữ ở 0% trên hai mô hình Llama nhỏ. TTFT P95 tăng tối đa 0,649 ms ở Llama-3.2 trên seed 1. Seed này cũng có thêm 7 IW chưa hoàn tất khi dừng.

## Vấn đề và thiết kế

Trong lượt `queue_pressure` với seed 1, East US là vùng ưu tiên đầu tiên của 1.300 trong 1.341 NIW Bloom chưa hoàn tất lúc dừng. Cơ chế nhận NIW sẵn có của simulator ngừng đưa thêm yêu cầu vào một endpoint khi mức sử dụng bộ nhớ đạt 60%. Vì vậy, một vùng có thể giữ hàng đợi dài dù các vùng khác đang có bộ nhớ và năng lực xử lý.

Chính sách đặt bước chuyển NIW ở bộ định tuyến toàn cục trên nền `queue_pressure`, vốn chọn deployment theo số token chờ và co giãn theo áp lực bộ nhớ. Nó dùng cùng dự báo ngoại tuyến, ILP với ε = 0,9 và chế độ tỷ lệ LT-UA `e` trong thí nghiệm. Các giá trị dưới đây là tham số của bước chuyển NIW. [Mã chính sách](batch_admission.py) · [Cấu hình và lệnh chạy](admission_peak.py).

| Tham số | Giá trị và cách áp dụng |
|---|---|
| Phạm vi | Đầu hàng đợi NIW dev của Bloom-176B |
| Nhịp xét | Mỗi 3 giây mô phỏng |
| Điều kiện vùng nguồn | Yêu cầu đầu hàng đã đến ít nhất 30 giây, mức sử dụng bộ nhớ endpoint từ 60% |
| Điều kiện vùng đích | Vùng khác trong danh sách ưu tiên của yêu cầu, có endpoint Bloom hoạt động, sử dụng dưới 50% bộ nhớ và chưa có NIW Bloom tại chỗ sẵn sàng |
| Giới hạn | Tối đa một yêu cầu mỗi vùng nguồn và một yêu cầu mỗi vùng đích trong mỗi lượt xét |
| Độ trễ | Mô phỏng độ trễ liên vùng trước khi gửi yêu cầu qua luồng định tuyến bình thường |

Mỗi lượt, bộ định tuyến xét các vùng nguồn theo thời điểm đến của yêu cầu đầu hàng, ưu tiên yêu cầu cũ hơn. Với mỗi yêu cầu, hệ thống chọn vùng đích đủ điều kiện đầu tiên theo thứ tự ưu tiên của chính yêu cầu đó. Nếu không có vùng đích phù hợp, yêu cầu tiếp tục chờ trong hàng đợi nguồn. Các quyết định dùng trạng thái bộ nhớ và hàng đợi tại thời điểm xét. Những lượt chạy trên trace này ghi nhận chuyển yêu cầu từ East US sang West US và Central US.

## Phương pháp đánh giá

- Dùng trace `composed_day_3regions_v2`, ba vùng và bốn mô hình. Mô phỏng bốn giờ từ 17:00 đến 21:00, dùng giờ đầu để khởi động và chấm ba giờ 18:00–21:00. Mỗi lượt có 261.957 IW và 58.608 NIW đến trong cửa sổ chấm, trong đó 14.668 NIW thuộc Bloom.
- So sánh cặp theo seed 0 và 1 với LT-UA gốc của repo trên cùng trace và cùng dự báo. Dùng thêm `queue_pressure` và `admit_observe` để phân biệt hiệu quả của việc chuyển tải với ảnh hưởng của cấu hình nền và bộ hẹn giờ.
- Giờ máy lấy số instance lớn nhất của mỗi mô hình trong từng ô 15 phút, nhân 0,25 giờ rồi cộng 12 ô. Đây là thước đo năng lực tính toán của thí nghiệm. Giá truyền dữ liệu giữa các vùng chưa được tính vào chi phí.
- TTFT P95 và tỷ lệ vi phạm SLA IW tính trên yêu cầu đến trong cửa sổ chấm và đã hoàn tất đến mốc 21:00. Khi kiểm tra SLA, simulator trừ một giây định tuyến cố định khỏi TTFT rồi so với ngưỡng của từng yêu cầu. Bảng ghi riêng số IW chưa hoàn tất để theo dõi các yêu cầu ngoài mẫu TTFT.
- Thời gian quan sát của mỗi NIW tính từ lúc đến đến lúc hoàn tất hoặc 21:00, lấy mốc sớm hơn. Chỉ số trung bình bao gồm yêu cầu còn chờ và thời gian xử lý. Số tồn tại 21:00 đo tiến độ trong cửa sổ ba giờ. Việc đánh giá SLA NIW 24 giờ cần một lượt chạy đủ dài theo dõi từng yêu cầu.

## Số liệu tổng hợp

| Chỉ số | Seed 0, LT-UA → `admit_paced` | Seed 1, LT-UA → `admit_paced` |
|---|---:|---:|
| Tổng giờ máy | 319,25 → 317,25 (−2,00) | 321,75 → 316,00 (−5,75) |
| NIW chưa hoàn tất | 1.618 → 224 (−1.394) | 311 → 224 (−87) |
| NIW đã đến ít nhất 60 giây và chưa hoàn tất | 1.455 → 74 | 161 → 75 |
| Thời gian quan sát trung bình của NIW Bloom | 48,12 → 33,76 phút | 43,20 → 34,06 phút |
| IW chưa hoàn tất | 904 → 902 | 897 → 904 |

### Kết quả theo mô hình

Mỗi ô ghi **seed 0 / seed 1**. Δ bằng kết quả `admit_paced` trừ kết quả LT-UA gốc trên cùng seed.

| Mô hình | Δ giờ máy | Δ TTFT P95 IW (ms) | Δ vi phạm SLA IW (điểm %) | NIW tồn, LT-UA → `admit_paced` |
|---|---:|---:|---:|---:|
| Bloom-176B | 0,00 / −3,75 | −117,334 / −113,268 | −2,557 / −2,354 | 1.535 → 142 / 229 → 142 |
| Llama-2-70B | −2,00 / −2,00 | −6,389 / −3,596 | −0,295 / −0,251 | 5 → 4 / 4 → 4 |
| Llama-3.1-8B | 0,00 / 0,00 | +0,085 / +0,387 | 0 / 0 | 30 → 30 / 30 → 30 |
| Llama-3.2-3B | 0,00 / 0,00 | −1,034 / +0,649 | 0 / 0 | 48 → 48 / 48 → 48 |

Bloom chiếm gần như toàn bộ mức giảm NIW tồn. Trong seed 0, Bloom giữ nguyên 235,25 giờ máy và phần tiết kiệm tổng nằm ở Llama-2. Trong seed 1, Bloom và Llama-2 đóng góp lần lượt 3,75 và 2,00 giờ máy tiết kiệm. Những thay đổi của Llama được quan sát trong toàn hệ thống dù bước chuyển NIW chỉ áp dụng cho Bloom. [Số liệu gốc theo seed và mô hình](peak_screen_results/admission.csv).

### Mức thay đổi tương đối so với LT-UA gốc

Mỗi ô ghi **seed 0 / seed 1**. Các tỷ lệ được tính bằng \((mới - gốc) / gốc\) rồi đổi sang phần trăm. SLA của hai mô hình Llama nhỏ giữ ở 0% nên không tính mức thay đổi tương đối.

| Mô hình | Giờ máy | TTFT P95 IW | Tỷ lệ vi phạm SLA IW | NIW còn chờ |
|---|---:|---:|---:|---:|
| Bloom-176B | 0% / −1,58% | −2,51% / −2,43% | −11,80% / −10,98% | −90,75% / −37,99% |
| Llama-2-70B | −4,17% / −4,17% | −0,23% / −0,13% | −2,86% / −2,44% | −20,00% / 0% |
| Llama-3.1-8B | 0% / 0% | +0,006% / +0,027% | Giữ ở 0% | 0% / 0% |
| Llama-3.2-3B | 0% / 0% | −0,087% / +0,055% | Giữ ở 0% | 0% / 0% |

Tổng NIW tồn giảm 86,16% / 27,97%, còn tổng IW tồn thay đổi −0,22% / +0,78%. Thời gian quan sát trung bình của NIW Bloom giảm 29,85% / 21,15%.

## Đối chứng và giới hạn kết luận

| Mốc đối chiếu | Δ giờ máy khi dùng `admit_paced` (seed 0 / 1) | Δ NIW tồn (seed 0 / 1) |
|---|---:|---:|
| `queue_pressure` | +5,25 / +4,25 | −56 / −1.200 |
| `admit_observe`, cùng bộ hẹn giờ với 0 lượt chuyển | +2,00 / +6,75 | −12 / −1.318 |
| `admit_remote`, chuyển mỗi giây | −3,75 / −7,75 | −2 / +2 |

Đối chứng chỉ bật bộ hẹn giờ thay đổi thứ tự xử lý các sự kiện đồng thời trong simulator. So với đối chứng này, `admit_paced` giảm thời gian quan sát trung bình của NIW Bloom khoảng **8,17 / 13,57 phút**, đồng thời đổi một phần giờ máy lấy lượng NIW tồn thấp hơn. Chuyển mỗi giây giảm thời gian của NIW Bloom mạnh hơn, xuống 17,52 / 13,99 phút, với tổng giờ máy cao hơn LT-UA gốc ở cả hai seed. Nhịp ba giây mang lại mức cân bằng tốt hơn cho mục tiêu đồng thời giảm giờ máy và tồn NIW so với gốc.

Nhịp ba giây được chọn sau khi xem kết quả nhịp một giây. Hai seed cùng dùng một cửa sổ tải, nên kết quả là bằng chứng sàng lọc. Chênh lệch TTFT P95 dưới 1 ms và việc tăng 7 IW tồn ở seed 1 cũng cần được kiểm tra trên seed độc lập. Lượt xác nhận kế tiếp dùng nguyên tham số trên cửa sổ tải mới hoặc seed mới trước khi đánh giá trọn ngày.

Một hướng thử tiếp là ghép chuyển vùng Bloom với `queue_bloom`, cấu hình đã dùng 272,50 giờ máy nhưng còn 10.599 NIW tồn ở seed 0. Có thể cho phép tăng máy tại vùng nguồn khi chuyển vùng vẫn chưa giải tỏa được hàng đợi lâu. Tổ hợp này đang ở bước đề xuất và chưa có kết quả mô phỏng.

## Tái lập

Để bật chính sách cho mọi mô hình, truyền `global_router=batch_admission global_router.admission_mode=universal` cho simulator. Chế độ này xét các hàng NIW dev theo tên mô hình thực tế và ưu tiên đầu hàng chờ lâu nhất trên tất cả mô hình. Vùng đích phải phục vụ đúng mô hình, còn dưới 50% bộ nhớ ở endpoint đó và có hàng NIW tại chỗ của mô hình đó rảnh. Mỗi vùng được gửi một và nhận một yêu cầu bổ sung trong mỗi lượt ba giây, tính chung mọi mô hình. Dùng `global_router.admission_mode=paced` để tái lập các bảng số liệu chỉ chuyển tải Bloom trong báo cáo.

Từ thư mục gốc của repo đã có trace, dự báo và môi trường mô phỏng:

```powershell
python -m experiments.peak_correction.admission_peak
python -m pytest -q tests/test_batch_admission.py tests/test_peak_screen_router.py tests/test_paper_rules.py
```

Lệnh mô phỏng chuẩn bị lát cắt khi chưa có, chạy các lượt còn thiếu cho hai seed rồi ghi 56 dòng, tương ứng 7 chính sách × 2 seed × 4 mô hình. Lượt đã hoàn tất được dùng lại từ `results/peak_screen`. [Bảng kết quả đầy đủ](peak_screen_results/admission.csv) · [Các thử nghiệm liên quan](peak_screen_results/README.md).
