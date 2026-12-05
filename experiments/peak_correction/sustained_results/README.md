# Hiệu chỉnh ILP theo đỉnh tải duy trì

Mục tiêu cấp cụm đạt trên cả trace thứ Ba và trace kiểm chứng thứ Năm. So với Reactive, biên 10 phút tiết kiệm 37 giờ máy trên thứ Ba (2,05%) và 57 giờ trên thứ Năm (3,34%). TTFT P95 của Llama-2 thay đổi lần lượt −0,94% và +0,06%. Các kết quả là của hai ngày, cùng seed 0.

| Ngày | Mô hình | Giờ máy Reactive | Giờ máy biên 10 phút | Chênh lệch |
|---|---|---:|---:|---:|
| Thứ Ba | Bloom-176B | 1.144,25 | 1.135,75 | −8,50 |
| Thứ Ba | Llama-2-70B | 384,75 | 354,50 | −30,25 |
| Thứ Ba | Llama-3.1-8B | 139,50 | 139,50 | 0 |
| Thứ Ba | Llama-3.2-3B | 139,50 | 141,25 | +1,75 |
| Thứ Năm | Bloom-176B | 1.077,50 | 1.036,00 | −41,50 |
| Thứ Năm | Llama-2-70B | 349,75 | 334,25 | −15,50 |
| Thứ Năm | Llama-3.1-8B | 139,50 | 139,50 | 0 |
| Thứ Năm | Llama-3.2-3B | 139,50 | 139,50 | 0 |

Trên thứ Ba, đổi từ biên một phút sang 10 phút giảm thêm 58,25 giờ máy. P95 của Llama-2 tăng từ 2,505 lên 2,577 giây và vẫn thấp hơn Reactive (2,601 giây). So với LT-UA gốc, phương án dùng thêm 93,75 giờ máy để đưa P95 từ 9,109 xuống 2,577 giây và giảm số request IW-N vi phạm từ 8.059 xuống 71. Reactive có 9 vi phạm IW-N, biên một phút có 55. Tầng IW-F vi phạm 25,91% với biên 10 phút và 26,10% với Reactive.

Bloom tiết kiệm máy nhưng tỷ lệ vi phạm SLA IW tăng từ 16,85% lên 17,19% trên thứ Ba và từ 15,81% lên 16,19% trên thứ Năm so với Reactive. Llama-2 giảm tỷ lệ vi phạm từ 7,30% xuống 6,65% và từ 8,17% xuống 7,57% tương ứng. Hai mô hình Llama-3 có 0% vi phạm IW trên cả hai ngày với cả Reactive và cấu hình mới.

Trên thứ Năm, LT-UA gốc cũng đạt hai tiêu chí với 1.531 giờ máy và P95 Llama-2 bằng 2,842 giây. Phương án mới dùng thêm 118,25 giờ so với LT-UA gốc, giảm P95 xuống 2,645 giây, giảm số vi phạm IW-N từ 215 xuống 10 và giảm số NIW còn chờ cuối ngày từ 1.516 xuống 178. So với biên một phút, biên 10 phút tiết kiệm 19,75 giờ máy, P95 tăng 0,046 giây và IW-N có thêm 8 vi phạm. Reactive còn 136 NIW chờ và có 0 vi phạm IW-N. Trên thứ Ba, số NIW còn chờ tương ứng là 577 ở LT-UA gốc, 206 ở biên 10 phút và 204 ở Reactive.

Trên thứ Ba, LT-UA gốc vượt ngưỡng độ trễ và biên một phút dùng nhiều giờ máy hơn Reactive. Trong bốn cấu hình đối chiếu, biên 10 phút là cấu hình duy nhất đạt cả hai tiêu chí trên cả hai ngày. Bỏ cả ô 15 phút chỉ chứa thời điểm kết thúc 86.400 giây, mức tiết kiệm so với Reactive vẫn là 39,25 giờ trên thứ Ba và 58,75 giờ trên thứ Năm. Tính độc lập trên trace gốc xác nhận đủ 384 đầu vào ILP mỗi ngày, gồm cả dự phòng NIW.

## Phương án

Ở trace thiết kế thứ Ba, từ 08:00 đến 09:00, P95 thời gian nhận token đầu (TTFT) của request tương tác đến Llama-2 là 1.386 giây ở LT-UA gốc và 2,3 giây khi cộng biên P95. Tuy vậy, trên thứ Tư, ngay cả khi đã giảm một nửa biên cho Bloom, toàn cụm vẫn dùng thêm 39,75 giờ máy so với Reactive. Một đỉnh tải dài một phút có thể nâng biên cấp máy cho nhiều giờ sau.

Với mỗi mô hình ở mỗi vùng, lấy 60 số token IW theo phút của giờ đã kết thúc. Tính tải trung bình của từng đoạn 10 phút liên tiếp và lấy giá trị lớn nhất. Với toàn cụm, cộng tải đồng thời của ba vùng theo phút trước khi tính trung bình. Chọn 10 phút theo thời gian khởi động VM cấu hình trong simulator. Trừ đỉnh ARIMA đã phát hành cho giờ đó để thu được một mẫu sai số có dấu.

Khi cấp máy cho giờ tiếp theo, cộng phần dương của phân vị 95% các sai số vào đỉnh ARIMA. Lịch sử dài 24 giờ, bỏ giờ khởi động và cần ít nhất 2 mẫu. Hệ số biên là 0,5 cho Bloom và 1 cho ba mô hình Llama. ILP tiếp tục dùng ε = 0,9 và β = 0,1. LT-UA dùng chuỗi ARIMA theo phút ban đầu cho vòng điều khiển ngắn hạn.

Tính lại từ trace và các dự báo đã phát hành, biên dự phòng trung bình cho toàn cụm ở các giờ 03–23 giảm như sau. Số liệu là nghìn token IW/phút đưa vào kế hoạch cấp máy.

| Ngày | Mô hình | Biên dùng đỉnh 1 phút | Biên dùng đỉnh 10 phút |
|---|---|---:|---:|
| Thứ Ba | Bloom | 198,1 | 135,8 |
| Thứ Ba | Llama-2 | 305,9 | 186,7 |
| Thứ Tư | Bloom | 212,6 | 126,7 |
| Thứ Tư | Llama-2 | 329,8 | 210,4 |

## Thiết kế so sánh

Thứ Ba là ngày thiết kế. Thứ Tư đã được dùng để xác định vấn đề chi phí của phương án trước. Cửa sổ 10 phút và toàn bộ hệ số được chọn trước khi chạy thứ Năm. Mỗi lượt dùng 86.400 giây mô phỏng, seed 0, cùng dự báo phát hành và cùng cấu hình phần cứng. Đối chứng gồm Reactive, LT-UA gốc và LT-UA dùng đỉnh một phút với hệ số Bloom 0,5. So sánh với đối chứng cuối đo riêng tác động của việc đổi cửa sổ.

Trace thứ Ba có 1.262.821 IW và 466.604 NIW. Trace thứ Năm có 1.160.302 IW và 313.104 NIW, cắt từ giờ 144 đến trước giờ 168 của tuần v2. SHA-256 của CSV thứ Năm khi xuất bằng môi trường Windows của lần chạy là `776dced75d43cf4d58b0c1061d7bc352da27745b957c889d6b4ecfb410654216`.

Tiêu chí chính từ section 3 là tổng giờ máy thấp hơn Reactive và TTFT P95 của Llama-2 không vượt quá 110% Reactive. Giờ máy dùng giá trị lớn nhất trong từng ô 15 phút theo quy ước T48b, bỏ giờ khởi động. P95 và tỷ lệ vi phạm dựa trên request IW đã hoàn tất. Tỷ lệ vi phạm được tính theo SLA riêng của request sau khi trừ một giây định tuyến. NIW còn chờ lúc hết ngày được thống kê riêng.

## Tái lập

Từ thư mục gốc, dùng môi trường có đủ phụ thuộc và trace v2 của dự án. Lệnh thứ Ba tái sử dụng ba lượt đối chứng đã có của section 3 và 4.

Để bật phương án trong một lệnh chạy LT-UA có sẵn, chọn `global_arbiter=milp_sustained`. Cấu hình nằm trong `configs/global_arbiter/milp_sustained.yaml`.

```sh
python -m experiments.peak_correction.sustained run --day tuesday
python -m experiments.peak_correction.sustained compare --day tuesday
python -m experiments.peak_correction.sustained prepare
python -m experiments.peak_correction.sustained run --jobs 2
python -m experiments.peak_correction.sustained compare
```

Lệnh `compare` tính lại toàn bộ 384 quyết định từ trace và dự báo phát hành, rồi đối chiếu với đầu vào ILP. Các tệp `holdout_summary.csv`, `holdout_models.csv` và `holdout_tiers.csv` chứa số liệu cấp cụm, mô hình và tầng SLA.
