# Số đổi v2 → v2.1

Bảng đối chiếu cho các thành viên sửa bài tuần 5/6: số v2 (code trước `v2.1-fix`) và số v2.1 (commit `v2.1-fix`, 2c70582, sau các sửa của D30). Phiên sửa lỗi không sửa file nào trong `<bài tuần>/Tuần 5`, `Tuần 6`, `Tuần 7`; người viết bài tự thay số theo bảng này.

- **Nguồn v2:** `D:/SageServe_results/v2/full/<bài>`. **Nguồn v2.1:** `D:/SageServe_results/v21/<bài>` (week, sens: `E:/SageServe_results_v21/`).
- Mỗi bài v2.1 có `sage_env.txt` ghi `CODE_COMMIT=2c70582…`.
- Lệnh tính lại giống hệt lệnh v2, chỉ đổi gốc `R=D:/SageServe_results/v21`.

## Phần nhóm A (8/11/2026)

### §4 Siloed / Unified (`s4`, không bỏ giờ đầu)

Lệnh: `python analyze_s4.py $R/s4/unified $R/s4/siloed --out <thư mục>`. Bảng v2.1 đầy đủ: `D:/SageServe_results/v21/phan_tich/s4/compare_with_paper.csv`; v2: `<bài tuần>/Tuần 5/Vũ Hoàng Ân/T23 - Siloed và Unified/Vũ Hoàng Ân_Tuần 5_so_lieu.csv`.

| Số | v2 Siloed / Unified | v2.1 Siloed / Unified |
|---|---|---|
| IH Bloom | 242,25 / 203,25 (−16,1%) | **246,75 / 205,75 (−16,6%)** |
| IH Llama-2 | 148,00 / 99,00 (−33,1%) | **147,00 / 99,50 (−32,3%)** |
| IH Llama-3.1, Llama-3.2 | 101,00 / 53,00 | 101,00 / 53,00 (không đổi) |
| **IH tổng** | 592,25 / 408,25 (−31,1%) | **595,75 / 411,25 (−31,0%)** |
| Unified so với bài báo (350,8) | 1,16x | 1,17x |
| TTFT P95 Bloom (s) | 5,15 / 5,06 (−1,7%) | **5,18 / 5,24 (+1,2%: Unified hơi xấu hơn)** |
| TTFT P95 Llama-2 (s) | 5,39 / 4,73 (−12,2%) | **6,22 / 5,16 (−17,0%)** |
| TTFT P95 Llama-3.1 / 3.2 (s) | 1,46 / 1,49; 1,15 / 1,15 | 1,46 / 1,49; 1,15 / 1,15 (không đổi) |
| E2E P95 Bloom (s) | 103,98 / 104,20 | 103,94 / 103,92 |
| E2E P95 Llama-2 (s) | 88,55 / 89,00 | 87,87 / 87,17 |
| E2E P95 Llama-3.1 / 3.2 (s) | 18,45 / 18,58; 10,28 / 10,29 | 18,45 / 18,60; 10,28 / 10,29 |
| Chênh E2E P95 lớn nhất (câu "≤ 0,7%") | 0,7% | 0,8% |
| Bộ nhớ Bloom Q1 / trung vị / Q3 (%) | S 22,38 / 31,18 / 39,58; U 35,54 / 44,15 / 54,36 | S 21,93 / 31,11 / 39,58; U 35,53 / 44,10 / 54,07 |
| Bộ nhớ Llama-2 Q1 / trung vị / Q3 (%) | S 7,48 / 12,12 / 24,19; U 15,37 / 23,92 / 42,40 | S 7,48 / 11,97 / 22,40; U 15,06 / 23,10 / 40,37 |
| Bộ nhớ Llama-3.1 Q1 / trung vị / Q3 (%) | S 0,40 / 0,79 / 1,32; U 0,79 / 1,58 / 2,65 | không đổi |
| Vi phạm SLA IW Bloom / Llama-2 (%) | S 27,99 / 11,12; U 27,81 / 10,89 | S 27,99 / 11,57; U 27,94 / 11,22 |

Kết luận không đổi: Unified < Siloed (✔); Table 1 vẫn ½, loại D (biên độ TTFT P95 so bài báo còn 0,41x và 0,15x). Có một câu phải sửa: "Unified không làm xấu TTFT P95 ở mọi mô hình" vẫn đúng theo ngưỡng 12%, nhưng Bloom giờ là +1,2% (xấu hơn chút), không còn −1,7%.

**File và hình phải sửa:**

| Bài | Chỗ dùng số | Việc |
|---|---|---|
| `Tuần 5/Vũ Hoàng Ân/T23 - Siloed và Unified/Vũ Hoàng Ân_Tuần 5.md` | bảng IH, bảng P95, câu "≤ 0,7%", câu "v2 là 592,25 / 408,25" | thay số theo bảng trên |
| `Tuần 5/Vũ Hoàng Ân/T23 - Siloed và Unified/Vũ Hoàng Ân_Tuần 5_so_lieu.csv` | toàn bộ | thay bằng `D:/SageServe_results/v21/phan_tich/s4/compare_with_paper.csv` (cùng định dạng, chạy lại `analyze_s4.py`) |
| `Tuần 5/Vũ Hoàng Ân/T23 - Siloed và Unified/Vũ Hoàng Ân_Tuần 5_1_instance_hours.png`, `_2_instances_over_time.png`, `_3_latency_p95.png` | cả 3 hình | **vẽ lại** từ `$R/s4/{unified,siloed}` v2.1; hình 2 có sẵn bản v2.1: `D:/SageServe_results/v21/phan_tich/s4/instances_per_15min.png` |
| `Tuần 5/Bùi Thanh Sơn/T25 - Metric, Fig 8 và Table 1/Bùi Thanh Sơn_Tuần 5.docx` | Bảng 2.2 (IH từng mô hình, −16,10% / −33,11%), Bảng 2.3 (P95) | thay số |
| `Tuần 6/Bùi Thanh Sơn/T30 - Đánh giá chất lượng dự báo/Bùi Thanh Sơn_Tuần 6.docx` | Tóm tắt (408,25 / 592,25; 31,07%; "P95 tăng tối đa 2,1%"), Hình 1.1 (chữ trong sơ đồ), **Hình 2.1** (Fig. 8a 3 panel + nhãn IH), **Hình 2.4** (boxplot bộ nhớ) | thay số; **vẽ lại** Hình 2.1, 2.4 từ `D:/SageServe_results/v21/s4/{unified,siloed}/memory/*.csv` (nguồn và cách tính như `Tuần 6/KIEM_TRA.md` dòng 2.1, 2.4); sửa chữ trong Hình 1.1: 592,25 → 595,75, 31,07% → 30,97% |
| `_quan_ly/slide_tuan5_6/PROMPT_CLAUDE_SLIDES.md` (slide 7) | 592,25 → 408,25 (−31,1%); TTFT 4,73 / 5,39 s, 5,06 / 5,15 s | thay số; ảnh 05 chụp lại từ `analyze_s4.py` v2.1 |

Số % chính xác: tổng (595,75 − 411,25) / 595,75 = 30,97%; Bloom 16,62%; Llama-2 32,31%.

### Patch T24 (slide 10, D25) — không có bản v2.1 trực tiếp

Slide 10 dùng số bài `D:/SageServe_results/v2/t24patch` (patch gốc của Đức trên code v2, 3 giờ): Reactive Llama-2 48,25 → 47,25, tổng 191,50 → 195,75. Code v2.1 không chạy lại bài này: cooldown v2.1 là biến thể B của D29, khác patch gốc ở chỗ áp cho mọi chiến lược và chỉ đặt lại mốc khi số instance đổi. Số tương ứng gần nhất là bảng 2c của D30 (code nền + biến thể B, cùng trace 3 giờ): Reactive 48,25 → 48,75 (+1,04%), tổng 191,50 → 200,75 (+4,83%); LT-UA 42,00 → 41,00, tổng 167,00 → 166,00 (`D:/SageServe_results/quyet_dinh/bang_2c.csv`). Bài 3 giờ trên chính commit `v2.1-fix` là `E:/SageServe_results_v21/sens/base` (nhóm sens, chạy sau cùng); số sẽ ghi ở phần sens.

### Các số nhóm A khác (không thấy bài tuần 5/6 nào dùng; ghi để đối chiếu RESULTS)

Trace chính `composed_day_3regions_v2`, ARIMA-60, bỏ giờ 0 (`analyze_s4.py … --skip_hours 1`).

| Số | v2 | v2.1 |
|---|---|---|
| IH Llama-2 Reactive | 356,25 | **384,00** |
| IH Llama-2 LT-I / LT-U / LT-UA | 306,25 / 307,0 / 306,5 | 306,25 / 307,25 / 306,5 |
| Tiết kiệm Llama-2 | −14,0 / −13,8 / −14,0% | **−20,2 / −20,0 / −20,2%** |
| IH tổng Reactive → LT | – → −8,7 / −4,7 / −6,0% | 1826,75 → 1590,75 / 1705,25 / 1668,5 (−12,9 / −6,7 / −8,7%) |
| TTFT P95 Llama-2 Reactive → LT | 2,64 → 60,31 / 9,79 / 9,75 s | 2,60 → 60,31 / 9,64 / 10,83 s |
| oracle_smooth Llama-2 LT-I / LT-U / LT-UA | −10,1 / −9,0 / −9,0% (324,25 IH ở LT-U) | **−16,6 / −15,1 / −15,4%** (320,25 / 326,0 / 324,75 IH) |
| oracle_smooth TTFT P95 Llama-2 | +8 / +3 / +2% | +9 / +4 / +4% (2,84 / 2,70 / 2,70 s) |
| Chiron IH Llama-2 (so Reactive) | 1850,25 (5,19x) | 1882,25 (4,90x) |
| Chiron TTFT P95 Bloom / Llama-2 | 4,89 / 2,46 s | 6,78 / 2,46 s |
| Lãng phí scale-up Reactive → LT-I / LT-U / LT-UA | 6,05 → 8,25 / 5,06 / 5,25 IH | 8,41 → 8,25 / 5,15 / 5,84 IH |
| sched (sla6, sla60), 8 bài | FCFS 34,76 / 2,50%, … | **không đổi** (`compare_runs`: 0 khác biệt cả 8 bài) |

Lý do Reactive tăng: sau sửa cooldown, lần gọi không co giãn không còn đặt lại mốc 15 s nên Reactive co giãn nhiều hơn (D30). LT-I không co giãn trong giờ nên số giữ nguyên. Lập lịch (sched) chạy với số máy cố định nên không đổi.

## Phần nhóm B, week, sens

### Nhóm B (8/11/2026): trace Nov, oracle, burst, H100

Bỏ giờ 0. Nguồn v2.1: `S4 <tên>` (`D:/SageServe_results/v21/phan_tich/<tên>/compare_with_paper.csv`), `ORC` (`phan_tich/orc_full.csv`), `analyze_burst_day.py` (`phan_tich/burst_day.txt`).

| Số | v2 | v2.1 |
|---|---|---|
| Nov IH Llama-2 Reactive | 254 | **276,5** |
| Nov tiết kiệm Llama-2 ARIMA LT-I / LT-U / LT-UA | −31,1 / −27,2 / −27,2% | **−36,7 / −33,1 / −33,2%** |
| Nov TTFT P95 Llama-2 Reactive → LT-I | 5,2 → 1160 s | 5,21 → 1179 s |
| Nov oracle tiết kiệm Llama-2 | −2,2 / −4,4 / −3,6% | **−10,1 / −10,7 / −10,8%** |
| Nov oracle_smooth tiết kiệm Llama-2 | −28,7 / −24,9 / −24,9% | −34,5 / −31,0 / −31,0% |
| Nov oracle_smooth TTFT Q3 Llama-2 so Reactive | +107 / +43 / +41% | +110 / +43 / +43% |
| Trace chính oracle tiết kiệm Llama-2 LT-I / LT-U / LT-UA | +9,2 / −3,2 / +4,3% | **+1,3 / −4,2 / −7,6%** |
| Dòng chính: số cấu hình đạt (18) | 7 | **8** |
| burst tiết kiệm Llama-2 | −29,9 / −26,0 / −26,6% | **−34,8 / −31,2 / −31,5%** |
| burst vi phạm IW Llama-2 cả ngày LT-UA; LT-U; LT-I | 38,8; 39,0; 43,9% | 38,56; 38,62; 43,89% |
| burst hồi bộ nhớ Llama-2 sau burst 2 / burst 3, LT-UA; LT-U; LT-I | 3788 / 5068; 4800 / 4412; 5180 / 5336 s | **3090 / 4586**; 4832 / 4624; 5180 / 5336 s |
| H100 LT-UA tiết kiệm Llama-2 (tổng) | −17,0% (−7,6%) | **−26,4% (−11,5%)** |
| A100 LT-UA tiết kiệm Llama-2 (tổng), trace chính | −14,0% (−6,0%) | **−20,2% (−8,7%)** |

Không dòng chấm nào của RESULTS đổi vì các số này. Burst: v2.1 LT-UA hồi nhanh nhất ở cả burst 2 và 3 (v2 thua LT-U ở burst 3), nhưng TTFT P95 vẫn kém nhất.

**niw9 / niw1, scale5 (8/11/2026):** nguồn `S4 niw9`, `S4 niw1`, `S4 scale5` (`phan_tich/<tên>/compare_with_paper.csv`).

| Số | v2 | v2.1 |
|---|---|---|
| niw9 tiết kiệm Llama-2 LT-UA (so bài báo) | −12,7% (0,48x) | **−20,0% (0,76x)** |
| niw1 tiết kiệm Llama-2 LT-UA (so bài báo) | −16,0% (0,73x) | **−21,0% (0,95x)** |
| niw9 / niw1 tiết kiệm tổng LT-UA | −5,4% / −5,4% | −8,5% / −9,8% |
| scale5 tiết kiệm `llama4-sub` LT-I / LT-U / LT-UA | −12,0 / −10,6 / −11,8% | **−20,3 / −20,0 / −21,1%** |
| scale5 TTFT P95 `llama4-sub` Reactive → LT-I / LT-U / LT-UA | 2,72 → 256 / 205 / 256 s | 2,70 → 256 / 239 / 218 s |

Dòng chấm đổi: **Phụ lục A IW:NIW ½ → ✔** theo tiêu chí Pha 1 (hướng đúng, biên độ 0,76x và 0,95x đều trong 0,5x–2x; v2 trượt vì 9:1 0,48x). Luật hạ theo dòng chính của D23 chỉ nêu §7.2.1 và Nov 2024 nên không áp cho dòng này; độ trễ và NIW chưa phục vụ ở 1:1 ghi kèm trong dòng. §7.2.5 giữ ½ (instance-hours ✔, độ trễ ✘).

### week

Chạy lại v2.1 ngày 11/11/2026 (`D:/SageServe_results/v21/week`). Lần 1 chết do Windows Update khởi động lại máy; lần 2 Reactive và LT-I chết (0xC0000005, pandas parsers, RAM máy ~85%), LT-U, LT-UA xong; Reactive lần 3 chạy một mình xong 16:06, LT-I lần 3 một mình xong 22:02 (D35). Phân tích: `S4 week` (4 bài), `analyze_week.py`, `analyze_hourly_miss.py`; số tham khảo Fig. 16b: `fig16b_week.py`.

| Dòng | v2 | v2.1 |
|---|---|---|
| Cả tuần Llama-2 so Reactive (LT-I / LT-U / LT-UA) | −14,0 / −11,6 / −13,2% | −22,4 / −20,5 / −22,9% |
| Cả tuần tổng 4 mô hình | −12,5 / −5,4 / −6,5% | −17,4 / −10,4 / −13,3% |
| Ngày thường LT-U / LT-UA, khoảng cách | −3,3 / −4,1%, 0,8 điểm | −8,0 / −11,1%, 3,1 điểm |
| Cuối tuần LT-U / LT-UA, khoảng cách | −13,8 / −15,7%, 1,9 điểm | −20,0 / −22,1%, 2,1 điểm |
| TTFT P95 Llama-2 Reactive → LT-U / LT-UA | 2,56 → 2,86 / 2,87 s | 2,54 → 2,86 / 2,96 s |
| TTFT P95 Llama-2 LT-I; vi phạm IW LT-I | – | 14,15 s; 10,24% |
| Vi phạm IW Llama-2 Reactive → LT-U / LT-UA | 7,0 → 8,1 / 8,5% | 6,94 → 8,18 / 8,58% |

Dòng chấm đổi: **§7.2.7 "LT-U ≈ LT-UA ngày thường, khác nhẹ cuối tuần" ✔ → ✘**: cùng cách đọc như v2, nhưng ở v2.1 khoảng cách ngày thường (3,1 điểm) lớn hơn cuối tuần (2,1 điểm).

### sens / sens2

Lúc mở PR 1 (8/11/2026) chưa bài nào xong: cả 21 bài `sens` và 10 bài `sens2` đang chạy lại v2.1 — PR sau. SENSITIVITY.md và các dòng RESULTS liên quan (§7.2.7 bản cắt, Phụ lục A khởi động 1200 s) vẫn là số v2.

Cập nhật 8/11/2026 23:35: 31 bài xong lúc 23:31, 0 lỗi (`E:/SageServe_results_v21/sens`, `.../sens2`). Số mới vào PR 2: SENSITIVITY.md, `SENSITIVITY.csv`, `SENSITIVITY.png`, RESULTS §7.2.7 (bản cắt) và Phụ lục A (khởi động 1200 s).

| Dòng | v2 | v2.1 |
|---|---|---|
| sens gốc: Reactive / LT-UA IH, khoảng cách tổng | 191,50 / 167,00, 12,8% | 200,75 / 166,00, 17,3% |
| sens θ ±30%: khoảng cách tổng | 3,0% / 24,3% | 0,4% / 27,5% |
| sens dao động phút phẳng / gai | 19,4% / 20,2% | 31,3% / 31,3% |
| **sens khởi động 300 / 1200 s** | 10,3% / **11,2% (không tăng)** | 15,8% / **27,8% (tăng)** |
| sens Reactive chờ instance sẵn sàng | 8,5% | 13,5% |
| sens ε 0,63 / 1,0 | 13,3% / 10,8% | 16,1% / 15,2% |
| sens tải ×0,5 / ×1,5 | 13,8% / 11,7% | 19,7% / 17,0% |
| sens2 burst trong cửa sổ: vi phạm Llama-2 LT-UA / LT-U | 39,4% / 59,4% | 39,37% / 59,82% |
| sens2 bản cắt A100 / H100 | 12,8% / 13,5% | 17,3% / 18,6% |

Kết luận đổi: khởi động A100 1200 s nay **tăng** khoảng cách (hợp với lý giải "longer model loading times" của Phụ lục A). Dòng Phụ lục A vẫn ✘ vì chấm theo cả ngày (A100 −20,2% so với H100 −26,4%). θ vẫn chi phối nhưng chỉ gần gấp 2 yếu tố sau (dao động phút 14,0 điểm, khởi động 12,0 điểm), không còn gần gấp 3. Bằng chứng ghi trong D11 (“các yếu tố khác dưới 5 điểm”) là số v2; quyết định D11 không đổi. Burst bản cắt: kết luận D12 giữ nguyên.
