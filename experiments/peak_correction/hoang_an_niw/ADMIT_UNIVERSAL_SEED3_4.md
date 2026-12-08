# admit_universal, seed 3 và 4, trace thứ Ba 24 giờ (chạy hộ nhóm trưởng)

Ngày 08/12/2026. Soạn bởi Hoàng An; chạy qua đêm theo yêu cầu, không sửa code của nhóm trưởng, không push. Đọc cùng `experiments/peak_correction/ADMISSION_24H.md` (nhóm trưởng).

## 1. Cấu hình và cách chạy

- **admit_universal** (lead, `peak_screen.simulate('admit_universal')`): `admit_paced` với `global_router.admission_mode=universal`, tức cùng 12 `queue_router`, 3 `adaptive_pressure` và `global_router=batch_admission`; chuyển vùng áp cho mọi mô hình đủ điều kiện (đầu hàng chờ ≥ 30 s, nguồn ≥ 60%, đích < 50%, nhịp 3 s, giới hạn 1 gửi/1 nhận mỗi nhịp dùng chung).
- **Trace:** `composed_day_3regions_v2` (sha256 `c65dd19b…9d751` trùng `traces/SHA256SUMS_v2`), 1.262.821 IW và 466.604 NIW, seed 3 và 4.
- **Code:** worktree `E:/SageServe_wt_univ` từ commit `1851176` (đã gồm `group4/feature/tuan_dat` 38fd9fe; code của lead không bị sửa). Chính sách `universal` thêm vào `hoang_an_niw/chay_niw.py` của worktree (đã commit cùng file này); bộ override kiểm trùng `peak_screen.simulate('admit_universal')`.
- **Lệnh:** `python -m experiments.peak_correction.hoang_an_niw.chay_niw run universal:3:93600 universal:4:93600 universal:0:93600 --jobs 2 --exp universal` (gọi `run_holdout.run`, `seed=` và `end_time=93600` đặt sau cùng). Chạy tới 93.600 s để đo NIW trễ hạn 24 giờ; mọi chỉ số chính chấm tại 86.400 s như lead (xác nhận ở mục 4).
- **Nhóm trưởng chưa có** universal ở seed 3 và 4 (`admission_day_seed0.csv` chỉ có seed 0). Số `admit_paced` seed 3 từ `admit_paced_24h_seeds.csv`, seed 4 từ `admission_24h_extra_seeds.csv`; LT-UA gốc là bài chạy của tôi (`ltua_goc_seed0_5.csv`; seed 3 trùng `ltua_original_24h_seeds.csv` của lead).

## 2. Bảng như bảng của lead (số tuyệt đối, ALL; mỗi ô `admit_paced` → `admit_universal`)

| Chỉ số trên toàn hệ thống | Seed 3 | Seed 4 |
|---|---:|---:|
| Giờ máy, đủ 96 ô 15 phút | 1.791,75 → 1.788,25 | 1.791,25 → 1.785,00 |
| TTFT P95 IW đã hoàn tất (giây) | 3,052378 → 3,049749 | 3,053954 → 3,052626 |
| Vi phạm SLA IW đã hoàn tất (%) | 10,638591 → 10,626767 | 10,628643 → 10,635706 |
| IW chưa xong cuối ngày | 511 → 518 | 515 → 507 |
| NIW chưa xong cuối ngày | 718 → 542 | 725 → 443 |
| Thời gian NIW trung bình quan sát được (phút) | 19,82 → 17,02 | 16,26 → 15,46 |
| NIW hoàn tất ở vùng khác vùng ưu tiên đầu | 6.911 → 13.817 | 6.224 → 13.143 |

### Theo mô hình (universal; trong ngoặc `admit_paced`)

| Seed | Mô hình | Giờ máy | TTFT P95 IW (s) | SLA IW (%) | NIW chưa xong | Thời gian NIW TB (phút) |
|---:|---|---:|---:|---:|---:|---:|
| 3 | bloom-176b | 1.126,75 (1.133,25) | 4,152847 (4,152599) | 15,6608 (15,6588) | 154 (152) | 46,60 (42,08) |
| 3 | llama2-70b | 344,75 (341,75) | 2,489229 (2,496197) | 6,3272 (6,3600) | 336 (514) | 20,78 (36,52) |
| 3 | llama3.1-8b | 157,25 (157,25) | 1,367026 (1,366122) | 0,0000 (0,0000) | 17 (17) | 0,20 (0,20) |
| 3 | llama3.2-3b | 159,50 (159,50) | 1,150870 (1,150402) | 0,0000 (0,0000) | 35 (35) | 0,49 (0,49) |
| 4 | bloom-176b | 1.120,25 (1.126,75) | 4,148629 (4,152701) | 15,6569 (15,6553) | 154 (152) | 47,97 (47,97) |
| 4 | llama2-70b | 348,25 (347,75) | 2,491981 (2,491536) | 6,3551 (6,3393) | 237 (521) | 13,15 (16,36) |
| 4 | llama3.1-8b | 157,25 (157,25) | 1,366973 (1,366984) | 0,0000 (0,0000) | 17 (17) | 0,20 (0,20) |
| 4 | llama3.2-3b | 159,25 (159,50) | 1,150487 (1,149528) | 0,0000 (0,0000) | 35 (35) | 0,49 (0,49) |

## 3. % so LT-UA gốc cùng seed (ALL; giờ máy, TTFT P95 IW, SLA IW, IW tồn, NIW tồn, thời gian NIW TB)

| Seed | Chính sách | Giờ máy | TTFT P95 IW | SLA IW | IW tồn | NIW tồn | Thời gian NIW TB |
|---:|---|---:|---:|---:|---:|---:|---:|
| 3 | admit_paced | +1,20% | −34,48% | −16,49% | +0,20% | +40,23% | −49,35% |
| 3 | admit_universal | +1,00% | −34,53% | −16,59% | +1,57% | +5,86% | −56,52% |
| 4 | admit_paced | +1,19% | −34,45% | −16,55% | +1,78% | +54,58% | −54,93% |
| 4 | admit_universal | +0,83% | −34,48% | −16,50% | +0,20% | −5,54% | −57,15% |

Số tuyệt đối LT-UA gốc: seed 3: giờ máy 1.770,50, NIW tồn 512, IW tồn 510; seed 4: giờ máy 1.770,25, NIW tồn 469, IW tồn 506.

## 4. NIW tồn Llama-2 East US và NIW trễ hạn 24 giờ (admit_universal)

| Seed | NIW tồn tổng | NIW tồn Llama-2 East US | NIW trễ hạn (xong sau arrival + 24 giờ) | NIW chưa xong khi bài kết thúc (93.600 s) |
|---:|---:|---:|---:|---:|
| 3 | 542 | 327 | 0 | 0 |
| 4 | 443 | 228 | 0 | 0 |

NIW trễ hạn 24 giờ = 0 ở cả hai seed. Phép đo phụ: bài chạy tới 93.600 s không có request mới (ILP không có dự báo giờ thứ 25), chỉ để kiểm hạn, không dùng chấm.

## 5. Kiểm tái lập (universal seed 0, số của lead)

Lead có universal ở seed 0 (`admission_day_seed0.csv`). Tôi chạy lại bằng cùng cấu hình (tới 93.600 s) và so với CSV của lead ở giờ máy, TTFT P95, SLA, IW tồn, NIW tồn, thời gian NIW TB, từng mô hình và ALL: **sai lệch lớn nhất 1,6e-11, không cột nào lệch quá 1e-9**; số NIW hoàn tất ở vùng khác vùng ưu tiên đầu của ALL trùng (15.566 và 15.566). Vậy chạy tới 93.600 s cho cùng số tại 86.400 s như bài lead.

Seed 0 (tham khảo): giờ máy 1.789,25, NIW tồn 453, NIW tồn Llama-2 East US 242, NIW trễ hạn 0.

## 6. Nhận xét (số đã đo)

- NIW tồn của universal: seed 3 là 542 (admit_paced 718, LT-UA gốc 512); seed 4 là 443 (admit_paced 725, LT-UA gốc 469). Ở seed 3 universal vẫn cao hơn LT-UA gốc (+5,9%), ở seed 4 thấp hơn (−5,5%).
- TTFT P95 IW và SLA IW của universal gần như bằng admit_paced (chênh dưới 0,01 s và dưới 0,02 điểm %); giờ máy cao hơn LT-UA gốc ở cả hai seed, trong đó Llama-2 cao hơn 5,8–5,9% (5,75% và 5,93%).
- Chỉ hai seed nên chưa đủ để kết luận universal tốt hơn admit_paced; chưa chấm theo tiêu chí (a)/(b) của `TIEU_CHI_NIW.md` (tiêu chí đó viết cho biến thể của tôi, đòi 4 seed).

## 7. Đường dẫn kết quả thô và số liệu

- Thô: `E:/SageServe_results_niw/universal/universal_seed3`, `universal_seed4`, `universal_seed0` (log, CSV theo giờ, `.hydra`), `INDEX.csv`, `*.stdout`; hàng đợi `E:/SageServe_results_niw/universal_hang_doi.log`.
- Chấm: `E:/SageServe_results_niw/_phan_tich/universal/admit_universal_seed3_4_0.csv`, `bang_universal.txt`; mã chấm `E:/SageServe_results_niw/_phan_tich/bang_universal.py`, mã viết file này `.../universal/viet_md.py`.
- Điểm của từng bài: `E:/SageServe_results_niw/_phan_tich/diem_universal_seed{3,4,0}.csv`.

## 8. Bảng số trong repo
`ket_qua/admit_universal_seed0_3_4_ALL.csv` (cả cụm, seed 0, 3, 4), `ket_qua/admit_universal_bang.txt` (theo mô hình), `ket_qua/so_sanh_4chinh_sach_seed3_4.csv` (LT-UA gốc / admit_paced / hybrid / universal, seed 3 và 4; % so LT-UA gốc cùng seed). Các đường dẫn `E:/...` ở trên là kết quả thô, không nằm trong repo.
