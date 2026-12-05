# Hiệu chỉnh theo xu hướng tải trên trace thứ Ba 24 giờ

Đối chứng là SageServe Forecast + ILP + LT-UA với ARIMA gốc. Ba lượt chạy dùng cùng trace `composed_day_3regions_v2`, seed 0, ba vùng, bốn mô hình, bảng θ v2, ε = 0,9, β = 0,1 và cùng cấu hình router. Mỗi lượt dừng ở giây 86.400. Đây là ngày dùng để phát triển thuật toán.

| Cấu hình | Tổng giờ máy | TTFT P95 Llama-2 (s) | Vi phạm SLA IW Llama-2 | Mô hình giữ cả P95 và SLA |
|---|---:|---:|---:|---|
| LT-UA gốc, chạy lại | 1.677,25 | 9,109 | 9,41% | Đối chứng |
| trend | 1.672,25 | 9,203 | 9,30% | Bloom |
| trend_pressure | 1.718,75 | 2,613 | 7,08% | Bloom và Llama-2 |

Bloom là mô hình duy nhất ở biến thể trend đồng thời giảm giờ máy (−3), giảm P95 (−23 mili giây) và giảm tỷ lệ vi phạm (−0,04 điểm phần trăm). Với trend_pressure, Bloom dùng thêm 21,25 giờ và Llama-2 thêm 20 giờ. P95 của hai Llama-3 tăng khoảng 0,5–2,1 mili giây tùy biến thể, vi phạm IW vẫn bằng 0%. Cả hai biến thể trượt tiêu chí toàn cụm.

Trong 368 quyết định sau giờ khởi động của mỗi biến thể, hiệu chỉnh dự báo làm tăng 45 mục tiêu và chỉ giảm 1 mục tiêu so với đỉnh ARIMA gốc, các mục tiêu còn lại bằng mức gốc. Các số đếm gồm ba vùng và toàn cụm cho cả bốn mô hình. Quy tắc giới hạn đỉnh khi tải ổn định hiếm khi tạo được mục tiêu thấp hơn. Ở giờ 08–09, P95 của 19.655 yêu cầu IW Llama-2 đến trong giờ là 1.386 giây với LT-UA gốc, 1.403 giây với trend và 2,426 giây với trend_pressure. Kết quả đầy đủ theo mô hình và số yêu cầu hoàn tất nằm trong `tuesday.csv`.

* **trend** điều chỉnh đỉnh IW cấp cho ILP của Bloom và Llama-2. Tại đầu giờ, tính ba mức tải trung bình của ba đoạn 10 phút vừa kết thúc. Nếu cả hai khoảng đều tăng, lấy mức cao hơn giữa đỉnh ARIMA và mức tải gần nhất cộng với bước tăng nhỏ hơn trong hai bước vừa quan sát. Trong các trường hợp khác, giới hạn đỉnh ARIMA ở mức 110% của đoạn đông nhất trong ba đoạn. Giờ đầu dùng dự báo gốc. Với dự báo toàn cụm, cộng tải đồng thời của ba vùng trước khi xét xu hướng.
* **trend_pressure** dùng cùng dự báo và bổ sung hai quyết định ngắn hạn cho Bloom và Llama-2. Nếu bộ nhớ vượt 80%, endpoint có thể bổ sung máy khi kế hoạch ILP đã hết phần tăng. Khi quan sát mức sử dụng đủ thấp trong 600 giây để ước tính sau khi bỏ một máy vẫn dưới 55%, endpoint có thể trả một máy. Cả hai quyết định phụ thuộc vào cooldown, sàn/trần và trạng thái máy đang khởi động.

Tiêu chí đạt yêu cầu là giảm tổng giờ máy so với LT-UA gốc, đồng thời TTFT P95 và tỷ lệ vi phạm SLA IW của cả bốn mô hình đều bằng hoặc thấp hơn đối chứng trước khi làm tròn. Sử dụng cùng hàm đo của dự án cho cả ba lượt. Giờ máy bỏ giờ khởi động, còn chất lượng tính trên các yêu cầu IW đã hoàn tất. Hai chính sách có thể ảnh hưởng gián tiếp tới Llama-3 qua tài nguyên cụm.

```sh
python -m experiments.peak_correction.run_adaptive run
python -m experiments.peak_correction.run_adaptive compare
```
