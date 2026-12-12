# Dữ liệu các lượt mô phỏng LT-UA và Admit

## Trace 24 giờ

| Chính sách | Seed có kết quả | Dữ liệu |
| --- | --- | --- |
| LT-UA gốc | 0–4 | [Seed 0–3](ltua_original_24h_seeds.csv), [seed 4 trong bảng ghép cặp](admit_universal_vs_ltua_24h_seed0_4.csv) |
| Admit Paced | 0–5 | [Seed 0–3](admit_paced_24h_seeds.csv), [seed 4–5](admission_24h_extra_seeds.csv) |
| Admit Universal | 0–4 | [Số liệu ghép cặp theo seed và mô hình](admit_universal_vs_ltua_24h_seed0_4.csv) |
| Admit Paced Hybrid | 0–1 | [CSV theo seed và mô hình](admit_paced_hybrid_24h_seed01.csv) |

[Bảng toàn hệ thống bốn chính sách](admission_24h_4policies_seed0_4.csv) · [Bảng ghép LT-UA, Paced và Hybrid theo mô hình](admission_24h_comparison_seed0_5.csv). Ô trống trong bảng ghép là số liệu chưa có. Chi tiết seed 3–4 của Universal lấy từ số liệu nhóm công bố. Chưa tìm thấy lượt chạy seed 6–9 thuộc bộ thí nghiệm này.

## Trace tuần, seed 0

- [LT-UA gốc, đủ 168 giờ](ltua_original_week_seed0.csv). Bảng chấm trực tiếp từ lượt chạy lại kết thúc tại giây 604.800.
- [Admit Universal, đủ 168 giờ](admission_week_seed0.csv). Số liệu lượt chạy hoàn tất do nhóm công bố.
- [So sánh đủ 168 giờ](admit_universal_vs_ltua_week_seed0.csv) · [Báo cáo và phương pháp so sánh](ADMISSION_COMPARISONS.md).
- [So sánh 96 giờ đầu từ hai lượt chạy dở](admission_week_seed0_partial_96h.csv). Bảng này dùng chung mốc 96 giờ để đối chiếu.

## Demo phát lại

[Tải file HTML](../../demo_sageserve_so_sanh.html) và mở bằng trình duyệt. Dữ liệu đã nhúng trực tiếp trong file. Phát lại song song cho trace 24 giờ seed 0–2 và 117 giờ đầu của trace tuần seed 0. Bảng tổng kết tuần trong demo dùng số liệu đủ 168 giờ.
