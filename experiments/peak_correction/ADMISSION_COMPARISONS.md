# So sánh admit_universal với LT-UA gốc

| Thí nghiệm | Seed | Báo cáo Word | Số liệu toàn hệ thống và theo mô hình |
|---|---|---|---|
| Trace thứ Ba, 24 giờ | 0–4 | [Báo cáo 24 giờ](So_sanh_admit_universal_24h.docx) | [CSV so sánh 24 giờ](admit_universal_vs_ltua_24h_seed0_4.csv) |
| Trace tuần, 168 giờ | 0 | [Báo cáo toàn tuần](So_sanh_admit_universal_168h.docx) | [CSV so sánh toàn tuần](admit_universal_vs_ltua_week_seed0.csv) |

Mỗi dòng CSV ứng với một seed, một mô hình hoặc toàn hệ thống (`ALL`), và một chỉ số. Cột `relative_change_pct` tính theo `100 × (universal − original) / original`. Ô trống thể hiện mẫu số bằng 0 hoặc thiếu số liệu nguồn. `ih` là giờ máy, `p95_s` là TTFT P95 (giây), `miss_pct` là tỷ lệ vi phạm SLA IW (%), và `niw_elapsed_mean_s` là thời gian NIW trung bình tới lúc hoàn tất hoặc tới mốc chấm (giây).

## Nguồn số liệu

- **24 giờ.** Bảng `ALL` dùng [số liệu ghép cặp seed 0–4](admission_24h_4policies_seed0_4.csv). Chi tiết seed 0–2 lấy từ [LT-UA gốc](ltua_original_24h_seeds.csv) và [universal](admit_universal_24h_seeds.csv). Chi tiết seed 3–4 lấy từ [bảng universal theo mô hình](https://github.com/KatoTheFirst/SageServe-Group-4/blob/b603c140fad1d7a4587fb42f658bf01771dcfeb9/experiments/peak_correction/hoang_an_niw/ket_qua/admit_universal_bang.txt) và [bảng LT-UA gốc](https://github.com/KatoTheFirst/SageServe-Group-4/blob/b603c140fad1d7a4587fb42f658bf01771dcfeb9/experiments/peak_correction/hoang_an_niw/ket_qua/ltua_goc_seed0_5.csv). Các chỉ số chấm tại giây 86.400. Bảng theo mô hình seed 3–4 có giá trị đã làm tròn và giữ phần trăm công bố. Riêng thời gian NIW trung bình LT-UA gốc theo mô hình của seed 4 được ước tính từ giá trị universal và phần trăm làm tròn của nguồn, có đánh dấu trong `value_note`.
- **168 giờ.** [CSV universal gốc](admission_week_seed0.csv) và [mô tả lượt chạy](ADMISSION_WEEK_SEED0.md) ghi kết quả tới giây 604.800. Số đối chứng được chấm từ ZIP `ltua_goc_tuan_seed0_chi_tiet.zip` do nhóm cung cấp, SHA-256 `F208C1FA26190B51E2E9B86DE9A8D5B2C5028831C17766EE64656D761309E1A7`. Bản ZIP dữ liệu thô được lưu trong workspace. Hai bên có cùng 6.925.789 IW và 2.191.728 NIW. ZIP đối chứng lưu log định tuyến toàn cục và bộ nhớ theo giờ, nên cột đếm NIW hoàn tất ngoài vùng ưu tiên đầu tiên chỉ có số liệu phía universal.
