# Hiệu chỉnh đỉnh IW trước ILP — section 2

Bộ tham số đã khóa cho lần so sánh 24 giờ nằm trong `locked_parameters.json`. Cấu hình đối chứng T48b dùng router `prompt1`, LT-UA `e`, ARIMA offline, bảng θ v2 và seed 0. Phần hiệu chỉnh chỉ áp vào đỉnh IW cấp cho ILP. β cho NIW được cộng sau đó.

## Dữ liệu và quy tắc chọn

Trace tuần v2 của release `traces-v2` có SHA-256 `fd328d7e232695bd8548751ca55dda3bfd2f907f4080b08e922db3bfc8b2c33f`. Dùng 25 file ARIMA/NIW và metadata của thư mục tuần, đối chiếu với `SHA256SUMS_forecasts_v2` của release. Lịch mô phỏng bắt đầu từ thứ Sáu. Chọn Chủ nhật và thứ Hai (giờ 48 đến trước giờ 96), trước ngày thứ Ba của trace chính. Bước tạo trace tuần đã điền một phần IW-N cho thứ Sáu và thứ Bảy bằng request của ngày khác.

Khởi động lại lịch sử sai số mỗi ngày, giống một lượt mô phỏng 24 giờ độc lập. Bỏ giờ 0 khi học và chấm. Ở mỗi giờ, tạo đỉnh IW trước khi đưa số quan sát của giờ đó vào lịch sử. Với từng model, đỉnh toàn cụm là giá trị lớn nhất của tổng tải ba vùng theo phút. Có 46 giờ chấm × 4 model × (3 vùng + toàn cụm) = 736 quan sát. Các quan sát vùng và toàn cụm có liên hệ với nhau.

Chọn riêng cấu hình có điểm thấp nhất trong từng chế độ. Với sai số `e = thực − dự báo đã chỉnh`, điểm mỗi quan sát là `max(0.9e, −0.1e)`. Cộng điểm của từng chuỗi model/vùng, chia cho tổng đỉnh thực của chuỗi rồi lấy trung bình đều 16 chuỗi. Quy tắc này định giá thiếu một token gấp chín lần dư một token. 32 cấu hình gồm đối chứng gốc, 7 biên cố định và 24 tổ hợp phân vị × cửa sổ × số mẫu. Bảng đầy đủ nằm trong `calibration_scores.csv`.

| Chế độ | Tham số được chọn | Điểm | Số đỉnh thực ≤ đỉnh IW đưa vào ILP |
|---|---|---:|---:|
| `none` | ARIMA gốc | 0,40321 | 18/736 (2,45%) |
| `fixed` | cộng 150% đỉnh ARIMA, thành 2,5 lần đỉnh gốc | 0,15753 | 529/736 (71,88%) |
| `quantile` | P95 của sai số, cửa sổ 24 giờ, tối thiểu 2 mẫu | 0,09357 | 548/736 (74,46%) |

Đây là điểm chọn tham số trên hai ngày lịch sử. P95 là phân vị của sai số đã quan sát. Tỷ lệ bao phủ 74,46% bao gồm các giờ đầu ngày chưa đủ mẫu. Hiệu quả với TTFT, SLA và giờ máy cần đo trên ngày thứ Ba với bộ tham số đã khóa.

## Tái lập

Sau khi lấy trace tuần và dự báo v2 theo `REPRODUCE.md`, chạy tại gốc repo:

```sh
python -m experiments.calibrate_ilp_peak
python -m experiments.peak_correction.pilot prepare
python run.py end_time=14400 trace=random_trace trace.dir=results/peak_section2/pilot_input trace.filename=sunday_6h controller=us3-4models performance_model.db_path=data/perf_model_4models.csv global_arbiter.arima_traces=results/peak_section2/pilot_input global_arbiter.theta_file=data/theta_tps_v2.csv long_term_scaling=True controller.regions.0.arbiter=global_arbiter_ARIMA_checking controller.regions.1.arbiter=global_arbiter_ARIMA_checking controller.regions.2.arbiter=global_arbiter_ARIMA_checking global_arbiter.peak_correction=quantile global_arbiter.peak_quantile=0.95 global_arbiter.peak_min_samples=2 global_arbiter.peak_history_hours=24 output_dir=results/peak_section2/pilot
python -m experiments.peak_correction.pilot check
```

Lượt chạy thử đọc lát cắt sáu giờ từ đầu Chủ nhật và kết thúc sau bốn giờ mô phỏng. Chuỗi ARIMA phát hành cùng trace tuần được dịch về cùng gốc thời gian với request. Phép kiểm đọc lại trace và dự báo theo phút để tính độc lập đỉnh vùng, đỉnh toàn cụm và biên P95 ở từng giờ.

Simulator kết thúc tại giây 14.400 trên nền `2e44498`. Cả 64 dòng trong `pilot_ilp_peaks.csv` khớp phép tính độc lập (dung sai tuyệt đối 0,000001 TPM). Lúc 03:00, cả 16 chuỗi có đủ hai sai số của 01:00–02:00 và 02:00–03:00, và cả 16 nhận biên dương. Dữ liệu chạy thử thuộc tập hiệu chỉnh và dùng để kiểm tra đường đi từ Forecast qua ILP tới LT-UA.
