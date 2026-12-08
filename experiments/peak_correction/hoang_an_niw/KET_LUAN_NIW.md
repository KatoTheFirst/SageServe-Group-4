# Kết luận: NIW tồn cuối ngày của admit_paced (hoang_an_niw)

> **Bổ sung 08/12/2026 – `admit_universal` (chạy hộ lead), mới 3 seed, chưa đủ kết luận.** Seed 3 / 4: giờ máy +1,00% / +0,83%, TTFT P95 IW −34,5%, SLA IW −16,5%, NIW tồn 542 / 443 (LT-UA gốc 512 / 469), 0 NIW trễ hạn 24 giờ. Kiểm tái lập seed 0 trùng số của lead (sai lệch ≤ 1,6e-11). Chưa chấm theo tiêu chí (a)/(b). Chi tiết: [ADMIT_UNIVERSAL_SEED3_4.md](ADMIT_UNIVERSAL_SEED3_4.md); bảng: `ket_qua/so_sanh_4chinh_sach_seed3_4.csv`.

Ngày 07/12/2026. Việc giao: khắc phục NIW tồn cuối ngày ở seed 2 và 3 của `admit_paced` so với LT-UA gốc cùng seed (586 → 735 và 512 → 718). Tiêu chí ghi trước: `TIEU_CHI_NIW.md` (commit trước mọi bài biến thể). Trace `composed_day_3regions_v2` (thứ Ba, 24 giờ, sha256 trùng `traces/SHA256SUMS_v2`), chấm tại `end_time = 86.400`, tính cả giờ đầu. Số liệu tóm tắt ở `ket_qua/`; kết quả thô (log, CSV theo giờ) không nằm trong repo.

**Tóm tắt:** nguyên nhân là backlog Llama-2 ở East US tại cổng thả NIW 60% trong ~10 phút cuối; không NIW nào trễ hạn 24 giờ. F1 (chuyển vùng cho Llama-2) đạt 1/4 seed. `admit_paced_hybrid` của lead đạt (a) cả 4 seed (NIW tồn 240–247) nhưng trượt (b) ở 2/4 seed vì giờ máy Llama-2 vượt `admit_paced` + w từ 1,25 đến 1,5 giờ máy; theo luật hybrid **chưa là ứng viên đạt**. Không làm F2.

## 1. Tái lập
Chạy lại `admit_paced` và LT-UA gốc, seed 0–3, kéo tới 93.600 s: số tại 86.400 s trùng CSV của lead ở mọi cột (sai lệch lớn nhất 2,6e-11).

## 2. Chẩn đoán (seed 0–3, chi tiết `ket_qua/cd_seed*.txt`)
- Mọi NIW tồn đến sau giây 85.853 (≈ 10 phút cuối). Llama-2 là 330/371, 498/498, 532/381, 514/304 (`admit_paced`/LT-UA gốc, seed 0–3) trong tổng 534/577, 705/699, 735/586, 718/512; hầu hết ở East US.
- Seed 2, 3: `admit_paced` Llama-2 East US tồn 524 và 500 (LT-UA gốc 381 và 304), Bloom 151–152, Llama-3.1 17, Llama-3.2 35.
- Cơ chế: East US Llama-2 có 3 máy, bộ nhớ 0,61–0,72 ở 30 phút cuối, nên cổng thả NIW của simulator (bộ nhớ < 60%) đóng gần suốt; hàng đợi lên 350–480 rồi 500–524 tại mốc cắt. Không có lần đổi số máy do ILP trong 60 phút cuối. Lúc đó luôn có vùng khác với bộ nhớ Llama-2 < 50% (Central US 0,16–0,21), nhưng `admit_paced` chỉ chuyển NIW Bloom.
- Chỉ số một seed rất nhiễu: LT-UA gốc cũng tồn 265–498 Llama-2 qua 6 seed.

## 3. NIW trễ hạn thật (phép đo phụ)
Kéo dài tới 93.600 s, không có request mới (ILP không có dự báo giờ thứ 25; chỉ để kiểm hạn, không dùng chấm). `admit_paced` và LT-UA gốc seed 0–3, LT-UA gốc seed 4, 5, hybrid seed 4, 5: **không NIW nào xong sau arrival + 24 giờ, không NIW nào chưa xong khi bài kết thúc**. NIW tồn xong cách mốc cắt tối đa 234 s (trung vị 34–50 s). "NIW tồn" là đuôi hàng đợi tại mốc cắt, không phải vi phạm hạn. Hybrid seed 0–3 chạy tới 86.400 s nên chưa đo.

## 4. Tiêu chí (ghi trước, `TIEU_CHI_NIW.md` mục 3)
Ở mỗi seed 0–3, so với LT-UA gốc và `admit_paced` cùng seed: (a) tổng NIW tồn ≤ LT-UA gốc; (b) từng mô hình, giờ máy / TTFT P95 IW / SLA IW ≤ `admit_paced` + w, w = max − min của chính `admit_paced` qua seed 0–3 (số của lead). Lưu ý: bản thân `admit_paced` không đạt (a) ở seed 1, 2, 3.

## 5. F1: `admit_paced` cho cả Llama-2 (`niw_admission.py`): 1/4 seed
| Seed | NIW tồn F1 / paced / LT-UA gốc | Kết quả |
|---|---|---|
| 0 | 446 / 534 / 577 | trượt (b): TTFT P95 Bloom 4,15834 > 4,15243 + 0,001987 |
| 1 | 495 / 705 / 699 | đạt |
| 2 | 449 / 735 / 586 | trượt (b): TTFT P95 Llama-3.2 1,15154 > 1,15001 + 0,001506 |
| 3 | 529 / 718 / 512 | trượt (a): 529 > 512 (Llama-2 vẫn 324 > 304) |

## 6. `admit_paced_hybrid` (lead, commit 087f7e6): 2/4 seed
Luật thêm: thả NIW Llama-2 tại chỗ khi đầu hàng đợi chờ ≥ 45 s, endpoint có 1–4 máy sẵn sàng, bộ nhớ ∈ [60%, 75%). Chạy bằng chính sách `hybrid` trong `chay_niw.py`; seed 2 trùng số của lead (244).

| Seed | NIW tồn hybrid | Kết quả |
|---|---|---|
| 0 | 247 | trượt (b): giờ máy Llama-2 350 > 342,75 + 5,75 |
| 1 | 243 | đạt |
| 2 | 244 | đạt |
| 3 | 240 | trượt (b): giờ máy Llama-2 348,75 > 341,75 + 5,75; TTFT P95 Llama-3.1 1,36702 > 1,36612 + 0,000874 (vượt 0,00003 s) |

Chênh giờ máy Llama-2 so `admit_paced` ≈ 7 giờ máy (~2%), vượt w chưa tới 2 giờ máy; số lần đổi máy Llama-2 hai bên gần bằng nhau (nghiêng về chi phí phục vụ NIW sớm hơn — suy luận, chưa đo theo mốc 15 phút). Kết quả giữ nguyên, không đổi w hay tiêu chí sau khi thấy số. Seed 4, 5 của hybrid chạy để tham khảo, **chưa chấm (a)/(b)**.

## 7. Bảng 6 seed (số `admit_paced` seed 4, 5 do nhóm trưởng cung cấp; chưa có Llama-2 East US và trễ hạn)
NIW tồn / Llama-2 East US tồn:

| Seed | LT-UA gốc | `admit_paced` | Hybrid |
|---|---|---|---|
| 0 | 577 / 371 | 534 / 330 | 247 / 38 |
| 1 | 699 / 489 | 705 / 489 | 243 / 38 |
| 2 | 586 / 381 | 735 / 524 | 244 / 38 |
| 3 | 512 / 304 | 718 / 500 | 240 / 38 |
| 4 | 469 / 265 | 725 / – | 241 / 38 |
| 5 | 594 / 389 | 204 / – | 245 / 38 |
| TB (min–max) | 572,8 (469–699) / 366,5 | 603,5 (204–735) | 243,3 (240–247) / 38 |

% so LT-UA gốc cùng seed (cột ALL), trung bình [min, max] qua 6 seed:

| Chỉ số | `admit_paced` | Hybrid |
|---|---|---|
| Giờ máy | +1,34 [0,55; 2,00] | +1,18 [0,45; 1,76] |
| TTFT P95 IW | −34,45 [−34,50; −34,37] | −34,48 [−34,52; −34,45] |
| SLA IW | −16,74 [−17,05; −16,49] | −16,76 [−16,98; −16,42] |
| IW tồn | +1,52 [0,20; 3,19] | +2,11 [1,58; 2,79] |
| NIW tồn | +8,00 [−65,66; +54,58] | −56,88 [−65,24; −48,61] |
| Thời gian NIW TB | −56,08 [−66,17; −48,38] | −60,84 [−65,63; −55,98] |

Hybrid có Llama-2 East US tồn đúng 38 ở cả 6 seed (xem mục 7b); `admit_paced` seed 5 = 204 (`admission_24h_extra_seeds.csv` của lead: Llama-2 chỉ tồn 1, seed 4 là 521), thấp bất thường so seed 0–4 (534–735), chỉ ghi nhận; số seed 4, 5 trùng file đó.

## 7b. Kiểm con số 38 (Llama-2 East US tồn của hybrid; chỉ đọc, 08/12/2026)
- Đếm trên trace: NIW Llama-2 có vùng ưu tiên đầu là East US đến trong (86.355, 86.400] s là **37**; trong (86.340, 86.400] s là 46; trong (86.370, 86.400] s là 23. Không khớp hẳn với 38.
- 38 request tồn ở hybrid là **cùng một tập `request_id` ở cả 6 seed**, đến từ 86.353,061 đến 86.398,404 s: 37 đến trong 45 s cuối (86.355–86.400 s) và 1 đến lúc 86.353,061 s, tức sớm hơn mốc cắt 46,94 s. Vì giờ đến do trace quyết định nên tập này không đổi theo seed.
- Với 2 bài kéo dài tới 93.600 s (seed 4 và 5): request đến 86.353,061 s được thả lúc 86.399,0 s (nhịp đầu tiên sau khi đã chờ đủ 45 s) và xong lúc 86.400,364 s (seed 4) và 86.400,408 s (seed 5), tức sau mốc cắt khoảng 0,4 s; 37 request còn lại được thả từ 86.401,0 s trở đi (tối đa 86.416,2 s) và xong trước 86.417,7 s. Seed 0–3 chạy tới 86.400 s nên không có số thả/xong sau mốc cắt.
- Kết luận: phần tồn còn lại gồm NIW đến trong 45 s cuối (37, chưa đủ thời gian chờ 45 s của luật hybrid trước mốc cắt) cộng 1 request đến sớm hơn một chút và hoàn tất ngay sau mốc cắt; giờ đến do trace quyết định. Con số không đổi theo seed vì tập request giống nhau; chưa kiểm vì sao seed 0–3 cũng cho đúng 38 ngoài việc cùng tập `request_id`.

## 8. Hạn chế
- Hybrid trượt (b) nên không qua bước xác nhận seed 4, 5; chưa có F2.
- Hybrid giảm NIW tồn mạnh nhưng giờ máy Llama-2 cao hơn `admit_paced` ~2%; w lấy từ dao động chỉ 4 seed của `admit_paced`, rất chặt.
- Tiêu chí (a) đọc đúng chữ lead giao, không có dung sai; ngay `admit_paced` cũng không đạt.

## Tệp
`TIEU_CHI_NIW.md` (tiêu chí, F1, hybrid, luật bổ sung), `ket_qua/` (CSV chấm và so sánh F1 và hybrid, bảng 6 seed, % so LT-UA gốc, chẩn đoán `cd_seed*.txt`, `bang_*.py`), mã: `chay_niw.py`, `cham_niw.py`, `cham_bien_the.py`, `chan_doan_niw.py`, `niw_admission.py`, cấu hình `configs/global_router/niw_admission.yaml`, test `tests/test_hoang_an_niw*.py`.
