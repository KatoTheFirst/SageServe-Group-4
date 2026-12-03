# RESULTS – chấm từng tuyên bố của bài báo (T48b, main `421cdcd`, chấm 03/12/2026)

**Phạm vi (D47):** T48b = router `prompt1` (D41: “token còn lại” = prompt + 1, chỉ dùng thông tin biết lúc quyết định) + LT-UA phương án E (D45: so token cộng dồn từ đầu cửa sổ 20 phút, chỉ khi đã ≥ 60 s và ≥ 5 request IW); KHÔNG D46 (bảng hiệu năng, θ giữ như T48). Code main `421cdcd`, mô phỏng trùng `ff29fe6` nên `lt` = 4 bài bậc 2; các họ khác chạy mới vào `E:/SageServe_results_t48b/full/` (bản nhìn `E:/SageServe_t48b_view`). Luật chấm ✔/½/✘ giữ như T48 (Pha 1).

**Chạy lại phần tái hiện:** checkout tag `t48b-ket-qua` (= `421cdcd`, code đã chạy T48b): `git checkout t48b-ket-qua`, rồi chạy theo lệnh ở từng dòng bên dưới. Bộ kiểm `experiments/t48b/` và các tài liệu sau đó nằm trên `main`.

**Cách đọc:** mục 1–9 là phần mới của T48b. Sau đường kẻ là bảng chấm và phân tích đầy đủ, số T48b: chữ của RESULTS T48 với mọi số trong các đoạn claim của `doi_chieu_t48` thay bằng số T48b (`experiments/t48b/doi_chieu_t48b.py viet`), cộng các chỗ sửa chữ ở câu không còn đúng (`experiments/t48b/sua_chu.py`; trong đoạn claim chỉ đổi chữ, dãy số giữ nguyên trừ một dải được duyệt). Các mục lịch sử (“Khác biệt v2.1 → T48”, “Phụ lục: góp ý của thầy”, các mục cũ của “Kiểm tra cuối”) giữ như T48; “Phụ lục: θ theo cận trên bài báo” mang số T48b. Cột “v2.1” giữ để so như ở T48; RESULTS T48 đầy đủ ở git `421cdcd`. Trên `lt` (1 ngày, ARIMA), đuôi độ trễ ghi kèm D48 (trung bình [min–max] theo 5 seed) bên cạnh số seed 0.

## 1. Bảng chính: bài báo | T48 | T48b

| Tuyên bố | Bài báo | T48 | T48b | Chấm T48 → T48b |
|---|---|---|---|---|
| §4 IH Unified / Siloed | 350,8 / 538,4 (−34,8%) | 401,00 / 591,50 (−32,2%) | 405,00 / 584,25 (−30,7%) | ✔ → ✔ |
| §4 Table 1 TTFT P95 Unified Bloom / Llama-2 | 12,9 / 34,5 s | 5,17 / 5,31 s | 5,19 / 5,77 s | ½ → ½ |
| §7.2.1 tiết kiệm Llama-2 LT-I / LT-U / LT-UA (ARIMA) | −24,2 / −19,7 / −23,4% | −21,9 / −21,0 / −20,9% | −20,8 / −20,3 / −19,5% | ½ → ½ |
| … tiết kiệm tổng 4 mô hình | – | −14,3 / −7,8 / −7,4% | −12,9 / −7,1 / −7,2% | ½ → ½ |
| §7.2.2 TTFT P95 Llama-2 Reactive → LT-I / LT-U / LT-UA | Q3 gần bằng Reactive | 2,70 → 109,8 / 10,05 / 11,49 s | 2,60 → 74,0 / 10,16 / 9,11 s | ✘ → ✘ |
| Dòng chính: số cấu hình đạt cả hai vế | – | 9/18 | 9/18 | ½ → ½ |
| Dòng chính – oracle trace chính: tiết kiệm Llama-2 / tổng | – | −0,9 / −7,5 / −8,1%; tổng +3,5 / −1,8 / +6,8% | −0,5 / −7,0 / −7,0%; tổng +4,0 / −0,6 / −0,6% | ½ → ½ |
| §7.2.3 Chiron IH Llama-2 so Reactive | 3,16x | 5,02x | 4,67x | ✔ → ✔ |
| §7.2.4 lãng phí scale-up Reactive → LT-U / LT-UA | ≈ −70% | 8,64 → 5,22 / 8,34 IH (−40 / −3%) | 8,53 → 5,21 / 5,18 IH (−39 / −39%) | ½ → ½ |
| §7.2.7 burst: vi phạm IW Llama-2 LT-UA so LT-U / LT-I | LT-UA tốt hơn | 40,54 so với 38,91 / 43,13% | 38,52 so với 38,29 / 44,11% | ½ → ½ |
| §7.2.7 burst: tiết kiệm Llama-2 | – | −34,1 / −29,8 / −29,5% | −35,9 / −32,2 / −32,4% | ✔ → ✔ |
| §7.2.7 cả tuần: tiết kiệm Llama-2; tổng | "also apply" | −23,1 / −20,7 / −22,7%; −18,3 / −10,2 / −10,7% | −22,3 / −19,9 / −20,4%; −17,5 / −9,9 / −11,2% | ✔ → ✔ |
| §7.2.7 tuần: LT-U / LT-UA ngày thường; cuối tuần | ≈ ngày thường, khác cuối tuần | −7,8 / −8,9%; −19,6 / −17,8% | −7,3 / −9,1%; −19,9 / −19,5% | ½ → ✘ **(đổi chấm)** |
| §7.2.7 Nov ARIMA: tiết kiệm Llama-2 | −24,8 / −17,9 / −22,8% | −36,1 / −32,1 / −32,1% | −37,1 / −33,3 / −33,3% | ½ → ½ |
| Nov oracle: tiết kiệm Llama-2 | – | −9,8 / −9,5 / −9,6% | −11,5 / −11,1 / −11,1% | ½ → ½ |
| Nov TTFT P95 Llama-2 Reactive → LT | – | 5,24 → 1161 / 1205 / 1163 s | 5,34 → 1181 / 1212 / 1212 s | ✘ → ✘ |
| Phụ lục A: LT-UA Llama-2 A100 / H100 | A100 −28,2% (hơn H100) | −20,9 / −24,7% | −19,5 / −23,6% | ✘ → ✘ |
| Phụ lục A: LT-UA Llama-2 IW:NIW 9:1 / 1:1 | −26,3 / −22% | −19,4 / −20,5% | −18,5 / −16,1% | ✔ → ✔ |
| §7.2.6 FCFS vi phạm IW-F / IW-N | ~45 / ~25% | 37,5 / 2,0% | 34,8 / 2,5% | ½ → ½ |

Số lấy theo vị trí trong ô “Kết quả nhóm” của hai bảng (T48: `RESULTS.md` ở git `421cdcd`; T48b: bảng chấm bên dưới), cả hai đã qua `doi_chieu`. Tiết kiệm: % so Reactive cùng phiên, Llama-2 bỏ giờ 0. Thứ tự trong một ô: LT-I / LT-U / LT-UA trừ khi ghi khác.

Trên `lt` (ARIMA, 1 ngày; số trong bảng là seed 0), LT-U và LT-UA tương đương trong mức nhiễu (D48: min–max chồng nhau ở cả 3 chỉ số); LT-I tách được khỏi LT-UA ở cả 3 chỉ số. Đuôi độ trễ: D48, 5 seed, TTFT P95 Llama-2 trung bình [min–max]: Reactive 2,61 [2,60–2,61], LT-I 70,5 [59,4–77,3], LT-U 11,85 [10,16–13,91], LT-UA 9,84 [9,11–10,62] s.

## 2. Dòng đổi chấm

Chấm lại cả 25 dòng có chấm bằng `cham_lai.py` (mã hóa luật cũ theo từng dòng; chạy trên ô T48 tái tạo đúng 25/25 chấm đã ghi). Đổi: 1 dòng.

- **§7.2.7: LT-U ≈ LT-UA ngày thường, khác nhẹ khi vào cuối tuần**: ½ → ✘. Luật (giữ như T48): ✔ nếu cả hai điều kiện, ½ nếu một, ✘ nếu không điều kiện nào. T48: cách ngày thường < cuối tuần: True; cuối tuần LT-UA hơn: False. T48b: cách ngày thường < cuối tuần: False; cuối tuần LT-UA hơn: False. Số: T48 ngày thường LT-U −7,8 / LT-UA −8,9%, cuối tuần −19,6 / −17,8%; T48b ngày thường −7,3 / −9,1% (cách 1,8 điểm), cuối tuần −19,9 / −19,5% (cách 0,4 điểm). Giữ ✘ theo luật; khoảng cách 0,4–1,8 điểm, có thể nằm trong mức nhiễu một seed (D48 đo nhiễu trên `lt` 1 ngày; `week` chưa đo nhiễu).

Các dòng còn lại giữ chấm; chỗ chữ trong ô đổi theo số (vd. §7.2.4 nay LT-U và LT-UA đều đạt biên độ, burst: LT-UA thắng LT-U ở burst 3) không đổi chấm theo luật cũ.

## 3. Kết quả thay đổi (điều kiện đã kiểm ở T48 không còn đúng trên T48b; giữ nguyên điều kiện, ghi lại, chấm lại theo luật)

**Điều kiện BOUND của doi_chieu T48 (dùng cho chữ):** 2 điều kiện sai trên T48b:
- `Bloom ≤ +5% (max % lệch LT-U/LT-UA so Reactive, 6 chỉ số độ trễ + vi phạm IW)`
- `niw: xu hướng 9:1 > 1:1 không lặp lại (LT-UA 9:1 tiết kiệm ít hơn 1:1)`
  - Bloom: TTFT P95 Reactive → LT-U / LT-UA 4,40 → 4,65 / 4,65 s (+5,7%), vượt +5%. Dòng §7.2.2 vốn ✘ vì Llama-2; chấm không đổi.
  - IW:NIW: LT-UA Llama-2 9:1 / 1:1 T48 −19,4 / −20,5% → T48b −18,5 / −16,1%: xu hướng 9:1 > 1:1 của bài báo nay lặp lại; dòng Phụ lục A giữ ✔ (tiêu chí dòng là “vẫn tiết kiệm” + biên độ).

**Điều kiện mô tả T48 (không dùng để chấm):** 5/9 sai trên T48b:
- [mô tả T48] thứ tự ARIMA trace chính: LT-I > LT-U > LT-UA (Llama-2 và tổng)
- [mô tả T48] smooth_nov: số giờ thiếu máy như nhau ở cả ba chiến lược
- [mô tả T48] week: cuối tuần LT-U tiết kiệm hơn LT-UA; |cách| ngày thường < cuối tuần
- [mô tả T48] s4load: Bloom TTFT P95 21.486 s (≥ 6,45), Llama-2 < 17,25 → D
- [mô tả T48] sens: mức tải đứng thứ hai
  - thứ tự ARIMA trace chính: Llama-2 vẫn LT-I 20,79 > LT-U 20,34 > LT-UA 19,49%, nhưng tổng nay LT-I 12,9 > LT-UA 7,2 > LT-U 7,1% (T48: 14,3 / 7,8 / 7,4). Theo D48, phần LT-UA/LT-U trên `lt` tương đương trong mức nhiễu (D48: min–max chồng nhau ở cả 3 chỉ số) ở cả IH Llama-2 lẫn IH tổng, nên đảo thứ tự này không phân biệt được với nhiễu.
  - smooth_nov: giờ thiếu máy LT-I / LT-U / LT-UA T48 12/24 / 12/24 / 12/24 → T48b 13/24 / 12/24 / 12/24.
  - week: T48 ngày thường LT-U −7,8 / LT-UA −8,9%, cuối tuần −19,6 / −17,8% → T48b −7,3 / −9,1%, −19,9 / −19,5%: cách ngày thường nay lớn hơn cuối tuần (đổi chấm dòng §7.2.7, mục 2).
  - s4load: Bloom TTFT P95 Unified T48 21486 s → T48b 20753 s (vẫn ≥ 6,45 s, Llama-2 vẫn < 17,25 s): loại D không đổi, điều kiện sai chỉ vì ghim đúng số T48.
  - sens: thứ tự yếu tố theo độ rộng khoảng cách (điểm) T48: d) θ 21,7, e) Mức tải 11,4, a) Dao động phút 7,7, b) Khởi động 3,1, d) ε 2,3, c) Cooldown Reactive 2,2, d) β 0,0; T48b: d) θ 21,6, a) Dao động phút 6,7, d) ε 3,2, e) Mức tải 2,9, b) Khởi động 2,4, c) Cooldown Reactive 1,7, d) β 0,0. Mức tải không còn đứng thứ hai; θ vẫn chi phối.
- Điều kiện mô tả “thứ tự LT-I ≥ LT-UA ≥ LT-U (tiết kiệm Llama-2) đúng ở 4/6 cấu hình” vẫn đúng trên T48b. Một trong 2 cấu hình trượt là trace chính ARIMA (`lt`): ở đó phần LT-UA/LT-U tương đương trong mức nhiễu (D48: min–max chồng nhau ở cả 3 chỉ số). Các cấu hình khác chưa đo nhiễu.

**7 điều kiện của doi_chieu v2.1:** T48 0/7 đúng; T48b 3/7 đúng – đúng trở lại: `sched sla6: DPA IW-F cao nhất, IW-N thấp nhất; PF IW-N cao nhất; EDF IW-F thấp nhất`; `Nov: SLA 60 s LT-U = LT-UA`; `sens2: ngoài cửa sổ LT-U = LT-UA = LT-UA tắt luật giảm; trong cửa sổ LT-UA = LT-UA tắt luật giảm`. Câu chữ các dòng liên quan đã sửa (sua_chu).

## 4. Khác biệt T48 → T48b (bậc thang trên `lt`, D47)

Bậc 0 = T48 (`t48_d40/lt`), bậc 1 = + router `prompt1`, bậc 2 = + LT-UA E (= T48b `lt`). Bloom và Llama-2 (đầy đủ: `E:/SageServe_results_t48b/BAC_THANG.md`, script `experiments/t48b/bac_thang_t48b.py`):

| Chiến lược | Mô hình | IH b0 / b1 / b2 | TTFT P95 (s) b0 / b1 / b2 | Vi phạm SLA IW (%) b0 / b1 / b2 |
|---|---|---|---|---|
| reactive | bloom-176b | 1160,8 / 1144,2 / 1144,2 | 4,58 / 4,40 / 4,40 | 18,94 / 16,85 / 16,85 |
| reactive | llama2-70b | 387,5 / 384,8 / 384,8 | 2,70 / 2,60 / 2,60 | 7,91 / 7,30 / 7,30 |
| lt_i | bloom-176b | 984,0 / 991,8 / 991,8 | 4,69 / 4,68 / 4,68 | 20,15 / 18,02 / 18,02 |
| lt_i | llama2-70b | 302,5 / 304,8 / 304,8 | 109,81 / 73,95 / 73,95 | 14,73 / 13,58 / 13,58 |
| lt_u | bloom-176b | 1100,2 / 1093,8 / 1093,8 | 4,66 / 4,65 / 4,65 | 19,51 / 17,51 / 17,51 |
| lt_u | llama2-70b | 306,2 / 306,5 / 306,5 | 10,05 / 10,16 / 10,16 | 10,05 / 9,42 / 9,42 |
| lt_ua | bloom-176b | 1070,2 / 1084,2 / 1086,8 | 4,66 / 4,56 / 4,65 | 19,58 / 17,32 / 17,52 |
| lt_ua | llama2-70b | 306,5 / 303,2 / 309,8 | 11,49 / 12,13 / 9,11 | 10,24 / 9,70 / 9,41 |
| lt_ua | llama3.2-3b | 176,2 / 174,0 / 141,2 | 1,15 / 1,15 / 1,15 | 0,00 / 0,00 / 0,00 |

| | b0 | b1 | b2 |
|---|---|---|---|
| IH tổng LT-UA | 1692,5 | 1701,0 | 1677,2 |
| Sự kiện do luật tỉ lệ LT-UA (3B) | 212 | 216 | 3 |

Dự đoán ghi trước (D47): P1 Reactive, LT-I, LT-U TRÙNG bậc 1 – đúng; P2 sự kiện LT-UA 3B giảm ≥ 80% – đúng; P3 IH 3B LT-UA cách LT-U ≤ 5 IH – đúng; P4 Bloom, Llama-2 LT-UA |ΔIH| ≤ 1% và TTFT P95 ±5% – **sai** ở Llama-2 (cơ chế: mục 6). Để so, nhiễu theo seed của chính bậc 2 (D48; bậc 1 chỉ có một seed): D48, 5 seed, IH Llama-2 trung bình [min–max]: LT-UA 308,8 [306,2–310,2]; D48, 5 seed, TTFT P95 Llama-2 trung bình [min–max]: LT-UA 9,84 [9,11–10,62] s. P4 vẫn ghi sai theo luật ghi trước.

**Các họ khác (không có bậc thang riêng, suy ra):** với `lt`, `prompt1` đổi Reactive, LT-I, LT-U và LT-UA; E chỉ đổi LT-UA. Suy rộng: ở mọi họ, khác biệt T48 → T48b của Reactive, LT-I, LT-U là do `prompt1`; của LT-UA là do `prompt1` + E. Chưa đo riêng từng họ.

## 5. LT-UA (E) trên mọi họ

Sự kiện co giãn do luật tỉ lệ LT-UA (sau giờ 0, tăng + giảm; `experiments/t48b/dem_lai.py`, qua `ltua_moi_ho.py`), T48 → T48b, và IH LT-UA − LT-U (Llama-2; tổng; bỏ giờ 0, `analyze_s4`). Cột “đếm độc lập” = `experiments/t48b/dem_doc_lap.py` (đi theo dòng LTUA_RATIO, regex) trên T48b.

| Họ | Sự kiện T48 → T48b (Bloom / Llama-2 / 8B / 3B / mô hình 5) | Đếm độc lập T48b | IH LT-UA − LT-U Llama-2 T48 → T48b | IH LT-UA − LT-U tổng T48 → T48b |
|---|---|---|---|---|
| lt | 36 / 8 / 0 / 212 / 0 → 0 / 0 / 0 / 3 / 0 | 0 / 0 / 0 / 3 / 0 | +0,25 → +3,25 | +7,00 → −2,00 |
| oracle/lt | 10 / 3 / 0 / 1041 / 0 → 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | −2,25 → +0,00 | +156,25 → +0,00 |
| oracle_smooth/lt | 7 / 2 / 0 / 116 / 0 → 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | −1,75 → +0,00 | +5,50 → +0,00 |
| nov2024 | 28 / 1 / 0 / 24 / 0 → 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | −0,25 → +0,00 | −4,25 → +0,00 |
| oracle/nov2024 | 8 / 2 / 18 / 188 / 0 → 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | −0,25 → +0,00 | +31,25 → +0,00 |
| oracle_smooth/nov2024 | 1 / 0 / 0 / 0 / 0 → 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | +0,00 → +0,00 | −0,25 → +0,00 |
| burst | 42 / 14 / 5 / 207 / 0 → 4 / 0 / 0 / 3 / 0 | 4 / 0 / 0 / 3 / 0 | +1,50 → −0,75 | +52,25 → −4,75 |
| h100 | 22 / 5 / 0 / 216 / 0 → 0 / 0 / 0 / 4 / 0 | 0 / 0 / 0 / 4 / 0 | −2,75 → +4,50 | +20,75 → +16,25 |
| niw9 | 34 / 9 / 0 / 158 / 0 → 1 / 1 / 0 / 0 / 0 | 1 / 1 / 0 / 0 / 0 | −3,50 → −3,25 | +15,00 → −4,50 |
| niw1 | 13 / 14 / 7 / 209 / 0 → 0 / 0 / 0 / 1 / 0 | 0 / 0 / 0 / 1 / 0 | −15,50 → −0,75 | +12,75 → −5,25 |
| scale5 | 36 / 7 / 0 / 217 / 14 → 1 / 0 / 0 / 3 / 6 | 1 / 0 / 0 / 3 / 6 | −2,00 → +3,50 | −1,50 → +0,25 |
| theta177 | 38 / 7 / 0 / 220 / 0 → 3 / 0 / 0 / 3 / 0 | 3 / 0 / 0 / 3 / 0 | −2,50 → −0,50 | +9,00 → +0,50 |
| week | 229 / 68 / 21 / 2305 / 0 → 77 / 27 / 0 / 0 / 0 | 77 / 27 / 0 / 0 / 0 | −48,50 → −13,25 | −53,25 → −145,25 |
| sens/base | 0 / 0 / 0 / 26 / 0 → 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | – → – | – → – |
| sens/b7 | 0 / 0 / 0 / 26 / 0 → 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | – → – | – → – |
| sens/b13 | 0 / 0 / 0 / 26 / 0 → 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | – → – | – → – |
| sens/eps70 | 0 / 0 / 0 / 26 / 0 → 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | – → – | – → – |
| sens/eps100 | 0 / 0 / 0 / 25 / 0 → 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | – → – | – → – |
| sens/flat | 0 / 0 / 0 / 26 / 0 → 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | – → – | – → – |
| sens/spike | 0 / 0 / 0 / 35 / 0 → 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | – → – | – → – |
| sens/r50 | 0 / 0 / 0 / 67 / 0 → 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | – → – | – → – |
| sens/r150 | 0 / 0 / 0 / 22 / 0 → 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | – → – | – → – |
| sens/su300 | 0 / 0 / 0 / 25 / 0 → 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | – → – | – → – |
| sens/su1200 | 0 / 0 / 0 / 25 / 0 → 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | – → – | – → – |
| sens/thm30 | 0 / 0 / 0 / 26 / 0 → 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | – → – | – → – |
| sens/thp30 | 0 / 0 / 0 / 25 / 0 → 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | – → – | – → – |
| sens2/burst_in | 39 / 41 / 57 / 81 / 0 → 39 / 50 / 58 / 30 / 0 | 39 / 50 / 58 / 30 / 0 | – → – | – → – |
| sens2/burst_out | 0 / 0 / 0 / 20 / 0 → 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | – → – | – → – |
| sens2/h100 | 0 / 0 / 0 / 25 / 0 → 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | – → – | – → – |

Đếm độc lập: 29 họ, khớp hết với `dem_lai`.

## 6. LT-UA so LT-U ở Llama-2 khi luật tỉ lệ không quyết định (chỉ đọc; chi tiết `docs/LTUA_VS_LTU.md`)

- Trên `lt` T48b, luật tỉ lệ E chỉ tạo 3 sự kiện, đều ở Llama-3.2-3B; Llama-2 không có sự kiện nào, nhưng IH và TTFT P95 Llama-2 của LT-UA vẫn khác LT-U (bảng mục 4).
- Code: khi luật tỉ lệ không ra quyết định ở một endpoint, `GlobalArbiterARIMAChecking.scale()` gọi đúng `super().scale()` của LT-U (`arbiter.py:330-351`); không nơi nào khác rẽ nhánh theo chiến lược → **không phải lỗi** (không xếp loại B).
- Khác biệt Llama-2 là lan truyền gián tiếp từ 3 lần tăng máy 3B: (a) bộ sinh `random` dùng chung cho thời gian lấy lại spot (`allocator.py:25`) và chọn máy spot bị lấy lại (`region_cluster.py:107`) – hai lần lấy lại spot của 3B nhận đúng hai thời gian vốn thuộc về Llama-2 ở LT-U; (b) đầu vào ILP giờ kế tiếp khác ở ô 3B; (c) một đường lan vài giây chưa xác định từ log.
- Ở `week`, khác biệt Llama-2 còn do chính luật tỉ lệ (Llama-2 có sự kiện, mục 5).

## 7. Nhiễu theo seed (D48)

`lt` 1 ngày, 4 chiến lược, seed 0 (= T48b `lt`) và seed 1–4 (`D:/SageServe_results/t48b_seed_nhieu`, code `421cdcd`); 5 seed mỗi chiến lược; trung bình [min–max] (`experiments/t48b/d48_nhieu.py`, analyze_s4, bỏ giờ 0).

| Chiến lược | IH Llama-2 | IH tổng | TTFT P95 Llama-2 (s) |
|---|---|---|---|
| reactive | 383,40 [380,00–387,50] | 1819,15 [1808,00–1831,25] | 2,61 [2,60–2,61] |
| lt_i | 303,75 [302,00–305,00] | 1572,80 [1561,25–1580,75] | 70,53 [59,42–77,26] |
| lt_u | 305,40 [303,25–306,75] | 1681,30 [1678,00–1689,00] | 11,85 [10,16–13,91] |
| lt_ua | 308,80 [306,25–310,25] | 1684,85 [1677,25–1688,50] | 9,84 [9,11–10,62] |

Theo tiêu chí D48 (thứ tự chỉ khi min–max không chồng nhau):
- reactive so lt_i, ih_llama2: lt_i < reactive
- reactive so lt_i, ih_tong: lt_i < reactive
- reactive so lt_i, ttft_p95_llama2: reactive < lt_i
- reactive so lt_u, ih_llama2: lt_u < reactive
- reactive so lt_u, ih_tong: lt_u < reactive
- reactive so lt_u, ttft_p95_llama2: reactive < lt_u
- reactive so lt_ua, ih_llama2: lt_ua < reactive
- reactive so lt_ua, ih_tong: lt_ua < reactive
- reactive so lt_ua, ttft_p95_llama2: reactive < lt_ua
- lt_i so lt_u, ih_llama2: tương đương trong mức nhiễu
- lt_i so lt_u, ih_tong: lt_i < lt_u
- lt_i so lt_u, ttft_p95_llama2: lt_u < lt_i
- lt_i so lt_ua, ih_llama2: lt_i < lt_ua
- lt_i so lt_ua, ih_tong: lt_i < lt_ua
- lt_i so lt_ua, ttft_p95_llama2: lt_ua < lt_i
- lt_u so lt_ua, ih_llama2: tương đương trong mức nhiễu
- lt_u so lt_ua, ih_tong: tương đương trong mức nhiễu
- lt_u so lt_ua, ttft_p95_llama2: tương đương trong mức nhiễu

**Kết luận theo tiêu chí ghi trước:** mọi chiến lược LT tách khỏi Reactive ở cả 3 chỉ số; **LT-U ≈ LT-UA trên cả 3 chỉ số** (tương đương trong mức nhiễu), nên không viết thứ tự LT-UA/LT-U trên `lt`; LT-I tách khỏi LT-UA ở cả 3 chỉ số, khỏi LT-U ở IH tổng và TTFT P95 (IH Llama-2 tương đương). TTFT P95 đuôi dao động mạnh theo seed: LT-I 59,4–77,3 s, LT-U 10,16–13,91 s (Reactive 2,60–2,61 s).

## 8. Hạn chế bổ sung của T48b

1. **Bộ sinh số ngẫu nhiên dùng chung giữa các mô hình** (`allocator.py:25`, `region_cluster.py:107`): một thay đổi nhỏ ở một mô hình (vd. 3 sự kiện LT-UA ở 3B) lan sang mọi mô hình; với một seed, chênh vài phần trăm giữa LT-UA và LT-U có thể là nhiễu. Đề xuất: tách dãy ngẫu nhiên theo mô hình (chưa làm, không sửa code). Độ nhiễu chỉ đo trên `lt` (mục 7); các họ khác một seed.
2. **Một seed ngoài `lt`:** mọi họ khác (oracle, oracle_smooth, Nov, week, burst, niw, h100, scale5, sched, sens, sens2…) chạy một seed; thứ tự giữa các chiến lược LT ở các họ đó chưa đo nhiễu. Dòng đổi chấm §7.2.7 tuần dựa trên chênh 0,4–1,8 điểm của một seed.
3. **Bảng hiệu năng Llama-3.x không đo:** D46 không áp dụng (quyết định nhóm; 50/400 dòng prefill của file đo vượt trần A100, chưa rõ `prompt_time` đo gì), nên hệ số Llama-3.x vẫn suy từ Llama-2 như T48.
4. **θ Llama-3.2-3B:** nguồn không xác định (θ 8B xác định ở `3e75138`); giữ số cũ (D9, D46).

## 9. Kiểm tra

`python experiments/t48b/doi_chieu_t48b.py kiem RESULTS.md SENSITIVITY.md experiments/t48b/RESULTS_t48b` (cwd = repo): số trong bảng chấm tính lại từ `E:/SageServe_results_t48b/full/_phan_tich`; cụm D48 tính lại từ `d48_nhieu.json`; phần đầu này (mục 1–9) sinh lại từ nguồn và phải trùng từng ký tự. Kết quả: mục “Kiểm tra cuối”.

---

## Bảng chấm và phân tích (số T48b)

**T48b (03/12/2026):** số trong bảng là số T48b; cột "v2.1" giữ chấm, loại và số chính của RESULTS v2.1 (8–11/11/2026) để so như ở T48 (bản v2.1 đầy đủ trong git history); số T48 để so ở bảng chính đầu file, RESULTS T48 đầy đủ ở git `421cdcd`. Dòng đổi chấm ghi **(đổi chấm)**; câu ghi "kết quả thay đổi so với v2.1" là chỗ một điều kiện đã kiểm ở v2.1 không còn đúng trên T48b. Giải thích khác biệt: mục 4 đầu file (T48 → T48b) và mục "Khác biệt v2.1 → T48".

**Đường dẫn kết quả:** `$RESULTS_ROOT` là thư mục gốc chứa kết quả mô phỏng trên máy chạy (máy nhóm, T48b: `E:/SageServe_results_t48b/full`; bài `lt` dùng lại 4 bài bậc 2 `E:/SageServe_results_t48b/t48b_bac2` (D47); D48 seed 1–4 ở `D:/SageServe_results/t48b_seed_nhieu`; phân tích đọc qua bản nhìn junction `E:/SageServe_t48b_view` theo bố cục v2.1, dựng bằng `experiments/t48b/dung_view.py`. T48: `D:/SageServe_results/t48m`, bản nhìn `E:/SageServe_t48_view`). Khi tự chạy, đặt nó thành thư mục của bạn; `bash experiments/run.sh` nhận gốc của từng đợt qua biến cùng tên, ví dụ `RESULTS_ROOT=$RESULTS_ROOT/v21`.

**T48b:** mọi số chạy lại trên main `421cdcd` (code mô phỏng trùng `ff29fe6`; `CODE_COMMIT` trong `sage_env.txt` của từng bài), tức T48 cộng router `prompt1` (D41) và LT-UA phương án E (D45); không áp D46. **T48** chạy trên main `a5d1967` (merge PR #13; `CODE_COMMIT` trong `sage_env.txt` của từng bài), tức `v2.1-fix` cộng PR #8 (D36: router, hàng đợi, NIW, ILP đúng đầu giờ), PR #10 (D37/D37b: ILP; D38: LT-UA tăng thêm khi tải vượt xa dự báo), PR #12 (D39: deployment 2–3 instance tính cả pending, cooldown theo request, sàn 2 trong mục tiêu ILP) và PR #13 (D40: LT-I áp đủ δ ILP tại mốc giờ). Tiêu chí chấm giữ nguyên (Pha 1; quy tắc T48 ghi trước khi chạy). Số v2 giữ trong ngoặc như RESULTS v2.1.

**Tiêu chí (đóng băng ở Pha 1):** BẮT BUỘC là đúng hướng và thứ tự; MONG MUỐN là biên độ trong 0,5x–2x con số bài báo. ✔ đạt cả hai, ½ đạt hướng nhưng trượt biên độ hoặc chỉ đạt một phần, ✘ sai hướng. Loại nguyên nhân: A trace, B code, C bài báo thiếu thông tin hoặc mâu thuẫn, D giới hạn không khắc phục được.

**Dữ liệu:** trace v2 (`sha256sum -c traces/SHA256SUMS_v2`), θ `data/theta_tps*_v2.csv`, GPU A100 trừ `h100`. Mỗi thí nghiệm chạy một lần (một seed; riêng `lt` có thêm seed 1–4 ở D48), mô phỏng tất định (chạy lại trùng theo `compare_runs.py`, xem "Kiểm tra cuối").
**Chạy:** `python experiments/runner.py --config experiments/configs/<tên>.yaml --out <gốc>` (T48b: chạy tuần tự theo 17 đợt (14 họ mới, `lt` dùng lại, 2 đợt kiểm tái lập) trên worktree ghim `421cdcd`: 87 bài mới, 4 bài `lt` dùng lại bậc 2, 2 bài kiểm tái lập; 01/12 22:55 → 03/12 07:31; đợt oracle: 12 bài ghi xong kết quả 01/12 23:29 → 02/12 01:21; lần kiểm lúc 06:30 02/12 báo nhầm 12 bài chưa xong, lần quét lại 06:40 ghi 12/12 “đã có”, không chạy lại. T48: điều phối `t48m_hang.py`, worktree ghim a5d1967). T48 chạy trên laptop 12 nhân, RAM 16 GB, số bài song song theo RAM (≤ 85% tổng, chừa ≥ 2 GB): RAM đỉnh 1 bài cả ngày đo được 1,54 GB (h100) đến 3,39 GB (niw1, IW:NIW 1:1); 89 bài chạy và 4 bài `lt` dùng lại, 23/11 22:24 → 25/11 10:39 (4 bài `week` chạy lần lượt, mất khoảng 15 giờ); 0 bài chết.
**Phân tích:** đặt `R=E:/SageServe_t48b_view` (bản nhìn T48b theo bố cục v2.1), `O=$R`; mọi bảng sinh lại bằng `experiments/t48/sinh_phan_tich.py` (T48b: ra `E:/SageServe_results_t48b/full/_phan_tich`) (cùng lệnh với v2.1; chạy trên dữ liệu v2.1 cho `doi_chieu` gốc 922 số, 0 sai). `ORC` viết tắt cho `python experiments/analyze_oracle.py $R --oracle_root $O`. `S4 <tên>` viết tắt cho `python analyze_s4.py $R/<tên>/reactive $R/<tên>/lt_i $R/<tên>/lt_u $R/<tên>/lt_ua --skip_hours 1 --out $R/<tên>/compare`; `W <tên>` viết tắt cho `python analyze_waste.py` với cùng 4 thư mục và `--skip_hours 1`. Phần trăm là instance-hours so với Reactive, bỏ giờ 0.

**Cơ sở so sánh:** các con số −24,21 / −19,65 / −23,38% của §7.2.1 tính **trên Llama-2** (Fig. 11: "aggregated ... for Llama-2", 362,25 / 274,5 / 291 / 277,5), nên mọi dòng tiết kiệm báo theo Llama-2, kèm tổng 4 mô hình. **D13 được quyết SAU khi nhóm đã thấy số** (trước đó so theo tổng 4 mô hình), nên các dòng tiết kiệm ghi cả hai cơ sở; người đọc tự chọn.
**Dự báo:** "ARIMA" là ARIMA-60 như bài báo; "oracle" là dự báo bằng tải thực từng phút; "oracle_smooth" là tải thực làm trơn 60 phút căn giữa (D18). Hai dự báo sau không có trong bài báo, chỉ dùng để chẩn đoán.

| Mục / hình | Giá trị bài báo | Tiêu chí | Kết quả nhóm (T48b) | Chấm | Loại | v2.1 (chấm, loại; số chính) | Bằng chứng |
|---|---|---|---|---|---|---|---|
| §4, Fig. 8a: Unified < Siloed | 350,8 so với 538,4 IH (−34,8%; §4 ghi 34,5%) | hướng; biên độ | 405,00 so với 584,25 (−30,7%, 0,88x); Unified 1,15x bài báo | ✔ | – | ✔; 411,25 so với 595,75 (−31,0%) | `run.sh s4`; `python analyze_s4.py $R/s4/unified $R/s4/siloed --out $R/s4/compare` |
| §4, Table 1: Unified không làm xấu độ trễ | TTFT P95 Bloom 12,9 s, Llama-2 34,5 s | hướng; biên độ | Unified và Siloed: Bloom 5,19 và 5,22 s (Unified tốt hơn 0,6%); Llama-2 5,77 và 5,83 s. Biên độ so bài báo 0,40x, 0,17x. Kiểm mức tải bên phải chạy lại ở T48, và lại ở bản này (`s4load`) | ½ | D | ½ D; Bloom 5,24 / 5,18 s, Llama-2 5,16 / 6,22 s; mức tải (số v2): Bloom 20.834 s, Llama-2 4,08 s | như trên. Kiểm mức tải (D18): §4 Unified với đúng 1,39M IW/ngày (`traces/diag_fork_s4_westus_load.csv`) cho Bloom 20.753 s (T48: 21.486 s) (vi phạm IW 86%, quá tải sụp), Llama-2 4,25 s (0,12x; ngưỡng 17,25 s) (số v2: Bloom 20.834 s, Llama-2 4,08 s). Llama-2 không đạt ngưỡng nên mức tải không giải thích được Table 1, xếp D, dừng. Cách hiểu D18 "cả hai mô hình phải đạt" được chốt SAU khi thấy số (D18 không nói rõ; nếu chỉ cần một mô hình thì Bloom đạt). Lệnh: `runner.py --config experiments/configs/s4load.yaml`; `python analyze_s4.py $R/s4load/unified` |
| **§7.2.1–7.2.2 (dòng chính): LT tiết kiệm instance-hours VÀ không làm xấu độ trễ** (Llama-2 TTFT Q3, P95 ≤ +10% so Reactive) | −24,2 / −19,7 / −23,4% Llama-2; Q3 gần bằng Reactive | hướng (cả hai vế); biên độ | **T48b, đủ 18 cấu hình: 9/18 đạt theo Llama-2 (v2.1: 8/18; v2: 7/18).** Trace chính: **ARIMA 0/3** — tiết kiệm Llama-2 −20,8 / −20,3 / −19,5% nhưng TTFT P95 74,0 / 10,16 / 9,11 s (Reactive 2,60 s). **oracle 3/3** — LT-I −0,5% (v2.1: tốn hơn Reactive), LT-U −7,0%, LT-UA −7,0% (0,36x / 0,30x), tổng +4,0 / −0,6 / −0,6%, TTFT P95 2,50 / 2,51 / 2,51 s. **oracle_smooth 3/3** — LT-I / LT-U / LT-UA Llama-2 −17,0 / −15,3 / −15,3% (0,70x / 0,78x / 0,65x), tổng −7,6 / −4,0 / −4,0%, TTFT Q3 +4 / +1 / +1%, P95 +9 / +4 / +4%, vi phạm IW 7,3 / 6,7 / 6,7% (Reactive 7,3%). Trace Nov (Reactive 277,25 IH, TTFT P95 5,34 s): **ARIMA 0/3** — −37,1 / −33,3 / −33,3% nhưng TTFT P95 1181 / 1212 / 1212 s. **oracle 3/3** — −11,5 / −11,1 / −11,1% (0,46x / 0,62x / 0,49x), tổng −0,2 / −1,4 / −1,4%, TTFT Q3 −19 / −18 / −18%, P95 −43% (3,02–3,02 s). **oracle_smooth 0/3** — −34,7 / −31,2 / −31,2% nhưng TTFT Q3 +113 / +45 / +45%, P95 14,0–19,6 s. Kết quả so với v2.1: TTFT P95 Nov oracle của ba chiến lược lại bằng nhau (v2.1 cùng 3,02 s), nhưng mức giảm so với Reactive vẫn khác điều kiện cũ. Hướng của bài báo chỉ đứng khi dự báo đủ gần tải thực; biên độ bài báo đạt ở những cấu hình làm xấu độ trễ (ARIMA, oracle_smooth Nov), và cả ở hai cấu hình giữ độ trễ: oracle_smooth trace chính (cả ba chiến lược) và Nov oracle (chỉ LT-U). (v2: ARIMA 0/6; oracle chính chỉ LT-U đạt; Nov oracle −2,2 / −4,4 / −3,6%). Trên `lt` ARIMA (số ở trên là seed 0), LT-U và LT-UA tương đương trong mức nhiễu (D48: min–max chồng nhau ở cả 3 chỉ số); D48, 5 seed, TTFT P95 Llama-2 trung bình [min–max]: LT-I 70,5 [59,4–77,3], LT-U 11,85 [10,16–13,91], LT-UA 9,84 [9,11–10,62] s | ½ (giữ theo D23: 9/18, ARIMA 0/6) | C (bài báo không cho sai số dự báo đỉnh trên trace thật) | ½ (giữ theo D23: 8/18, ARIMA 0/6) C (bài báo không cho sai số dự báo đỉnh trên trace thật); 8/18 (ARIMA 0/6); oracle trace chính 2/3 | `run.sh lt`, `run.sh nov2024`, `run.sh oracle` (RESULTS_ROOT=$O, cần dự báo oracle, xem dòng "Nguyên nhân độ trễ"); `ORC` |
| §7.2.1, Fig. 11: LT-I, LT-U, LT-UA < Reactive | 362,25 → 274,5 / 291 / 277,5 (−24,2 / −19,7 / −23,4%) | hướng; biên độ | ARIMA: 384,75 (1,06x) → 304,75 / 306,50 / 309,75 (−20,8 / −20,3 / −19,5%; 0,86x / 1,04x / 0,83x); tổng −12,9 / −7,1 / −7,2%. Theo đúng tiêu chí là đạt cả hướng và biên độ, nhưng **hạ theo dòng chính** như v2: phần tiết kiệm này đi cùng cấp thiếu máy (TTFT P95 Llama-2 9,1–74 s). Với oracle_smooth còn −15,3 đến −17,0% (0,65–0,78x) và giữ độ trễ. (v2: Reactive 356,25, tiết kiệm −14,0 / −13,8 / −14,0%; v2.1 ở cột v2.1). Đuôi độ trễ trên `lt` (số ở trên là seed 0): D48, 5 seed, TTFT P95 Llama-2 trung bình [min–max]: LT-I 70,5 [59,4–77,3], LT-U 11,85 [10,16–13,91], LT-UA 9,84 [9,11–10,62] s | ½ | C | ½ C; 384,0 → 306,25 / 307,25 / 306,5 (−20,2 / −20,0 / −20,2%) | `run.sh lt`; `S4 lt`; `ORC` |
| §7.2.1: thứ tự LT-I ≥ LT-UA ≥ LT-U | 24,2 ≥ 23,4 ≥ 19,7% | thứ tự | ARIMA: Llama-2 LT-I 20,79 ≥ LT-U 20,34 ≥ LT-UA 19,49% (LT-UA và LT-U đảo chỗ, cách 0,84 điểm, nhưng tương đương trong mức nhiễu, xem cuối ô; cả ba cách nhau ≤ 1,30 điểm); tổng LT-I 12,9, LT-U 7,1, LT-UA 7,2% (tổng: LT-I tách được khỏi nhiễu; LT-UA và LT-U tương đương trong mức nhiễu, xem cuối ô). oracle_smooth: 17,0 ≥ 15,3 ≥ 15,3%. oracle: ngược, LT-UA 7,02 ≥ LT-U 7,02 ≥ LT-I 0,52% (v2.1: LT-I tốn hơn Reactive). Nov: ARIMA 37,06 ≥ 33,27 ≥ 33,27% và oracle_smooth 34,72 ≥ 31,20 = 31,20% đạt; oracle nay cũng đạt (LT-I 11,45 ≥ LT-UA 11,09 ≥ LT-U 11,09%; v2.1 ngược). **Cơ chế của thứ tự ngược với oracle (phân tích chỉ đọc 8/11/2026):** LT-I đúng §6.4 ("instantly scale to the instance count recommended by the scaler every hour"): dưới mục tiêu ILP chỉ 2 IH tổng (đều ở Llama-2; Nov 0), 0 lần giảm giữa giờ; vượt mục tiêu 8,75 IH tổng, trong đó 0 IH do sàn 2 instance mỗi endpoint, toàn bộ nằm ở khối đầu giờ trước khi giảm xong (kết quả thay đổi so với v2.1: v2.1 không khối nào dưới mục tiêu, vượt 169,5 IH, trong đó 138 IH do sàn 2; T48 không còn phần sàn vì D39 đưa sàn 2 vào chính mục tiêu ILP, nên LT-I với oracle chuyển từ tốn hơn sang tiết kiệm hơn Reactive một chút (xét mô hình của dòng này; tổng các mô hình vẫn tốn hơn)). LT-U / LT-UA chỉ tăng khi bộ nhớ > 70%: dưới mục tiêu 219,00 / 219,00 IH tổng (Llama-2 42,25 / 42,25), giảm giữa giờ 26 / 26 lần. Nay LT-UA trùng LT-U: LT-UA giảm giữa giờ 26 lần và thừa 159,75 IH tổng so với nhu cầu, tổng IH so với Reactive −0,6% (v2.1: 41 lần, thừa 146,25 IH, tổng −1,7%). Phần tốn hơn Reactive của bản trước (khả dĩ do D38: tăng thêm giữa giờ khi tải vượt xa dự báo, rồi luật giảm bớt lại; suy theo bậc thang `lt` 1 → 1b) không còn, vì với cách so E luật tỉ lệ không tạo sự kiện nào trên oracle trace chính (mục LT-UA (E) ở đầu file). Giả thuyết "LT-U/UA giảm lúc tải thấp trong giờ" chỉ đúng một phần: phần tiết kiệm chủ yếu do hoãn tăng máy. IH thừa so nhu cầu theo θ (sàn 2) LT-I / LT-U / LT-UA 79,25 / 159,75 / 159,75 tổng, IH thiếu 50,75 / 215,75 / 215,75: LT-U/UA trễ cả hai chiều, nhưng hoãn tăng nhiều hơn hoãn giảm. Với oracle, mục tiêu ILP là đỉnh thật của giờ, LT-I giữ mức đó cả giờ, đúng điều §6.4 cảnh báo ("transient over-provisioning, well before the peak load actually arrives"). Nov: mục tiêu ILP không khối nào vượt nhu cầu theo θ nên bộ nhớ luôn cao, LT-U/UA tăng gần đủ (dưới mục tiêu 40,25 / 40,25 IH tổng), ba chiến lược cách nhau 0,36 điểm. Không phải lỗi code. T48b: thứ tự của bài báo đúng ở 4/6 cấu hình như v2.1, nhưng đổi chỗ: trace chính ARIMA nay tính là trượt vì LT-UA và LT-U đảo, song phần LT-UA/LT-U trên `lt` tương đương trong mức nhiễu (D48: min–max chồng nhau ở cả 3 chỉ số), nên lần trượt này không phân biệt được với nhiễu (các cấu hình khác chưa đo nhiễu); Nov oracle nay đạt | ½ (oracle trace chính ngược; ARIMA trace chính LT-UA/LT-U đảo, nhưng tương đương trong mức nhiễu theo D48) | C | ½ (oracle ngược ở cả hai trace) C; ARIMA 20,25 ≥ 20,18 ≥ 19,99% (đạt); oracle ngược ở cả hai trace | `S4 lt`; `ORC`; `experiments/t48/thu_tu_oracle.py` |
| §7.2.2, Fig. 13a: LT-U, LT-UA không làm xấu độ trễ (Q3, P95) quá 10% | Q3 gần bằng Reactive (đọc từ hình) | hướng (≤ +10%) | Bloom không còn ≤ +5% ở mọi chỉ số (kết quả thay đổi) (TTFT P95 4,40 → 4,65 / 4,65 s). Llama-2 so với Reactive: TTFT Q3 +12,2 / +11,7%, E2E Q3 +11,7 / +11,3%, E2E P95 +7,6 / +7,6%, **TTFT P95 2,60 → 10,16 / 9,11 s**; LT-U và LT-UA tương đương trong mức nhiễu (D48: min–max chồng nhau ở cả 3 chỉ số); D48, 5 seed, TTFT P95 Llama-2 trung bình [min–max]: Reactive 2,61 [2,60–2,61], LT-U 11,85 [10,16–13,91], LT-UA 9,84 [9,11–10,62] s | ✘ | C | ✘ C; TTFT P95 Llama-2 2,60 → 9,64 / 10,83 s | `S4 lt`; nguyên nhân: dòng "Nguyên nhân độ trễ" |
| §7.2.2: LT-I làm xấu độ trễ nhẹ | "slightly harms" | hướng | Llama-2 TTFT Q3 1,55 → 2,02 s, P95 2,60 → 74,0 s (v2.1: 60,3 s; đuôi tăng từ PR #8, xem mục "Khác biệt v2.1 → T48"); seed 0 ở trên, D48, 5 seed, TTFT P95 Llama-2 trung bình [min–max]: LT-I 70,5 [59,4–77,3] s | ✔ | – | ✔; P95 2,60 → 60,3 s | `S4 lt` |
| Nguyên nhân độ trễ (cho 3 dòng ✘ về độ trễ) | – | thí nghiệm | Ở 5 giờ LT-U vi phạm thêm nhiều nhất, đỉnh dự báo ARIMA chỉ đạt 0,56–0,71 đỉnh thực (`lt`: giờ 5, 6, 7, 8, 13, +13.205 trên ròng +10.621); `nov2024` 0,38–0,61 (giờ 8–11, 14: +109.146 / +118.174); `week` 0,36–0,67 (giờ 12, 14, 104, 132, 158: +40.454 trên ròng +37.546). **Kiểm can thiệp (`lt`):** LT-U với dự báo bằng tải thực làm lệch độ trễ biến mất: vi phạm IW Llama-2 6,44% (Reactive 7,30%, LT-U ARIMA 9,42%); 5 giờ trên có 3921 vi phạm (Reactive 3982, LT-U ARIMA 17.187); TTFT P95 2,51 s (2,60 và 10,16 s). **Nhưng tiết kiệm cũng phần lớn mất:** Llama-2 357,75 IH (−7,0%), tổng 1797,25 (−0,6%); TTFT P95 ở trên là seed 0, D48, 5 seed, TTFT P95 Llama-2 trung bình [min–max]: Reactive 2,61 [2,60–2,61], LT-U 11,85 [10,16–13,91] s | – | C | – C; can thiệp: vi phạm 6,57% (Reactive 7,30%) | `python experiments/analyze_hourly_miss.py $R/<tên>`; số giờ của can thiệp: `experiments/t48/can_thiep.py`; với T ∈ {composed_day_3regions_v2, fork_day_3regions_v2}: `python generate_causal_arima_forecasts.py --oracle exact --trace traces/$T.csv --output_dir traces/forecasts/${T}_oracle` (và `--oracle smooth` → `${T}_oracle_smooth`); `run.sh oracle` (RESULTS_ROOT=$O); `ORC` |
| §7.2.3: Chiron dùng nhiều instance hơn Reactive | Llama-2 1146 so với 362,25 (3,16x) | hướng; biên độ | Llama-2 1797,25 so với 384,75 (4,67x; 1,48x tỉ số bài báo); tổng 5583,00 so với 1808,00 (3,09x) | ✔ | – | ✔; 1882,25 so với 384,0 (4,90x) | `run.sh chiron`; `python analyze_s4.py $R/lt/reactive $R/chiron/chiron --skip_hours 1 --out $R/chiron/compare` |
| §7.2.3: đuôi độ trễ của Chiron không tốt hơn | "without clear tail latency improvements" | hướng | Bloom xấu hơn (TTFT P95 4,64 so với 4,40 s; E2E P95 +1%); Llama-2 tốt hơn 5% (TTFT P95) và 8% (E2E P95) (2,46 so với 2,60 s; 223,6 so với 242,1 s) | ½ | C ("clear" không định lượng) | ½ C ("clear" không định lượng); Bloom 6,78 so với 4,38 s; Llama-2 tốt hơn 5–8% | như trên |
| §7.2.3: Chiron dùng phần cứng kém hơn | thấp hơn cả Reactive | hướng | Q3 bộ nhớ Llama-2 10,3% so với 50,9%, Bloom 40,1% so với 57,8% | ✔ | – | ✔; Q3 9,7% so với 51,1% | như trên |
| §7.2.4, Fig. 13b: LT giảm GPU-giờ lãng phí khi scale-up | ~70% (Reactive ~93 IH, đọc từ hình) | hướng; biên độ | Reactive 8,53 IH (248 lần) → LT-U 5,21 (−39%; 0,56x), LT-UA 5,18 (−39%; 0,56x), LT-I 8,25 (−3%; 117 lần). Cả ba đúng hướng; LT-U và LT-UA đạt biên độ, LT-I không. Khi Reactive dao động nhiều (`nov2024`, 1815 lần, 42,81 IH): LT-I / LT-U / LT-UA 1,90 / 1,54 / 1,54 IH (−96 / −96 / −96%) | ½ | C | ½ C; 8,41 → LT-U 5,15 (−39%), LT-UA 5,84 (−31%), LT-I 8,25 (−2%) | `W lt`; `W nov2024` |
| §7.2.5, Fig. 14: mô hình thứ 5 ít instance-hours hơn và độ trễ tốt hơn | Llama 4 Scout (MoE) | hướng | `llama4-sub` (profile Llama-2): IH 328,25 → 264,00 / 266,25 / 263,25 (−19,6 / −18,9 / −19,8%) ✔; tổng −14,5 / −9,2 / −9,2%; TTFT P95 2,70 → 266 / 249,74 / 247 s ✘ (v2: −12,0 / −10,6 / −11,8%; 2,72 → 256 / 205 / 256 s) | ½ | D (không có profile Llama 4 Scout) | ½ D (không có profile Llama 4 Scout); −20,3 / −20,0 / −21,1%; TTFT P95 2,70 → 256 / 239 / 218 s | `run.sh scale5`; `S4 scale5` |
| §7.2.6, Fig. 15: FCFS vi phạm IW-F > IW-N | ~45% và ~25%; Q3 ~5,6 s | hướng; biên độ | 34,8% và 2,5% (SLA IW-N 6 s; 60 s: 0,01%); Q3 1,47 / 0,85 s | ½ | C | ½ C; 34,8% và 2,5% | `run.sh sched`; `python analyze_sched.py $R/sched/sla6/{fcfs,edf,pf,dpa}` (và `sla60`) |
| §7.2.6: EDF cân bằng hơn | IW-F 31%, IW-N 34% | hướng | IW-F 34,8 → 34,0%, IW-N 2,5 → 3,2%. EDF lại thấp nhất ở IW-F (như v2.1; T48: PF thấp nhất) | ½ | C | ½ C; IW-F 34,8 → 34,0%, IW-N 2,5 → 3,2% | như trên |
| §7.2.6: PF thấp nhất cho IW-F, IW-N trả giá | 24% và 60% | hướng | IW-F 34,1% (không thấp nhất, EDF thấp hơn); IW-N 3,3% (cao hơn FCFS 2,5%, DPA 2,0% và EDF 3,2%). Kết quả so với v2.1: như v2.1, EDF thấp nhất ở IW-F và PF cao nhất ở IW-N (T48: PF thấp nhất ở IW-F, EDF cao nhất ở IW-N) | ½ | C | ½ C; PF IW-F 34,1% (EDF 34,0% thấp hơn); IW-N 3,3% (cao nhất) | như trên |
| §7.2.6: DPA ở giữa | 28% và 38% | hướng | IW-F 34,9% (cao nhất), IW-N 2,0% (thấp nhất) | ✘ | C | ✘ C; IW-F 34,9% (cao nhất), IW-N 2,0% (thấp nhất) | như trên; nguyên nhân: dòng dưới |
| Nguyên nhân §7.2.6 | – | đo | 19,9% request IW-F trượt 1 s ngay cả khi không chờ (prefill tối thiểu > 1 s: Bloom 27,8%, Llama-2 14,0%), không lập lịch nào gỡ được. Các chính sách cách nhau 0,88 điểm ở IW-F và 1,31 điểm ở IW-N (`analyze_sched_floor.py` chạy lại ở T48 cho đúng các tỉ lệ trên). Bài báo không cho năng lực cụm (nhóm chọn 0,75x Reactive) và τ_p, τ_n | – | C | – C; như T48 (19,9% IW-F trượt 1 s) | `python experiments/analyze_sched_floor.py $R/sched/sla60 traces/composed_day_3regions_12to15_v2.csv` |
| §7.2.7, Fig. 16a: LT-UA xử lý burst tốt hơn LT-I, LT-U | bộ nhớ hồi nhanh hơn | hướng | T48b: vi phạm IW Llama-2 cả ngày LT-UA 38,52% so với LT-U 38,29% / LT-I 44,11%; TTFT Q3 658 so với 596 / 877 s; P95 2555 so với 2603 / 2698 s (LT-I kém nhất; v2.1 LT-UA kém nhất. LT-UA vi phạm nhiều hơn LT-U, v2.1 ít hơn). Hồi bộ nhớ Llama-2 về < 70%: sau burst 1 cả ba không hồi trong cửa sổ 3 giờ (10.798 s); sau burst 2: 4664 so với 4530 / 4922 s; sau burst 3: 4544 so với 4834 / 6844 s (LT-UA thắng LT-U ở burst 3; v2 thua, v2.1 thắng). Reactive hồi trong 764–928 s, nhanh hơn mọi LT. Bản cắt: chỉ hơn khi burst rơi vào 20 phút cuối giờ (vi phạm Llama-2 LT-UA 35,99% so với LT-U 60,73%); ngoài cửa sổ LT-UA lại trùng LT-U (66,72% so với 66,72%; v2.1 trùng) | ½ | C (D12) | ½ C (D12); vi phạm LT-UA 38,56% / LT-U 38,62% / LT-I 43,89%; hồi sau burst 3: 4586 / 4624 / 5336 s | `run.sh burst`; `S4 burst`; `python experiments/analyze_burst_day.py $R/burst`. Bản cắt: `python experiments/make_sens_traces.py`; `bash experiments/run_sens.sh sens2 $RESULTS_ROOT/v21/sens2`; `python experiments/analyze_burst_cut.py $RESULTS_ROOT/v21/sens2` (SENSITIVITY.md) |
| §7.2.7: burst, tiết kiệm instance-hours | – | hướng | Llama-2 473,50 → 303,50 / 321,00 / 320,25 (−35,9 / −32,2 / −32,4%), tổng −24,7 / −15,2 / −15,4% (v2: −29,9 / −26,0 / −26,6%) | ✔ | – | ✔; −34,8 / −31,2 / −31,5% | `S4 burst` |
| §7.2.7, Fig. 16b: cả tuần, LT < Reactive | "insights ... also apply" | hướng | LT-I / LT-U / LT-UA: Llama-2 2338,00 → 1816,5 / 1873,50 / 1860,25 (−22,3 / −19,9 / −20,4%); tổng 11076,50 → 9138,00 / 9979,50 / 9834,25 (−17,5 / −9,9 / −11,2%). LT-I chạy lần 3 (D35). (v2: Llama-2 −14,0 / −11,6 / −13,2%; tổng −12,5 / −5,4 / −6,5%) | ✔ | – | ✔; −22,4 / −20,5 / −22,9% | `run.sh week`; `S4 week` |
| §7.2.7: LT-U ≈ LT-UA ngày thường, khác nhẹ khi vào cuối tuần | – | hướng | Ngày thường: LT-U −7,3 so với LT-UA −9,1% (cách 1,8 điểm); thứ Bảy, Chủ Nhật: −19,9 so với −19,5% (cách 0,4 điểm, LT-U tiết kiệm hơn). Vi phạm IW Chủ Nhật: LT-UA 6,45%, LT-U 6,82%. Đọc như v2 (khoảng cách ngày thường nhỏ hơn cuối tuần) thì T48b lại ngược (v2.1 ngược). Ngoài ra, cuối tuần LT-U tiết kiệm hơn LT-UA (v2, v2.1: LT-UA hơn). §7.2.7 gán khác biệt cuối tuần cho việc LT-UA "accounts for errors in ARIMA forecasts when the trend in TPS differs during the weekend"; cuối tuần (ngày 1–2, trace bắt đầu thứ Sáu) tải IW chỉ khoảng một nửa ngày thường, nên bù đúng sai số dự báo ứng với LT-UA giảm máy nhiều hơn, tức tiết kiệm hơn LT-U. T48b ngược chiều đó, và khoảng cách cũng ngược: không đạt. Tiêu chí nhóm (instance-hours theo ngày) khác đại lượng của Fig. 16b (TTFT P95 theo khối 3 h); xem số tham khảo bên dưới — không dùng để chấm. (v2: ngày thường −3,3 / −4,1%, cách 0,8; cuối tuần −13,8 / −15,7%, cách 1,9; ✔) | ✘ **(đổi chấm: T48 ½; v2.1 ✘)**; khoảng cách 0,4–1,8 điểm, có thể nằm trong mức nhiễu một seed (D48 đo nhiễu trên `lt` 1 ngày; `week` chưa đo nhiễu) | C | ✘ C; ngày thường cách 3,1 điểm, cuối tuần 2,1 điểm (LT-UA hơn) | `python experiments/analyze_week.py $R/week` |
| §7.2.7: Reactive có độ trễ kém hơn (cả tuần) | Fig. 16b | hướng | Reactive tốt hơn LT-I / LT-U / LT-UA: TTFT P95 Llama-2 2,54 so với 12,44 / 2,86 / 2,86 s, vi phạm IW 6,91 so với 10,17 / 8,22 / 8,17%. (v2: 2,56 so với 2,86 / 2,87 s; 7,0 so với 8,1 / 8,5%) | ✘ | C | ✘ C; TTFT P95 2,54 so với 14,15 / 2,86 / 2,96 s | `S4 week`; `python experiments/analyze_hourly_miss.py $R/week` |
| §7.2.7, Nov 2024: instance-hours Llama-2 | 302 → 227 / 248 / 233 (−24,8 / −17,9 / −22,8%) | hướng; biên độ | ARIMA: 277,25 (0,92x) → 174,5 / 185,0 / 185,00 (−37,1 / −33,3 / −33,3%; 1,49x / 1,86x / 1,46x); tổng −32,7 / −28,0 / −28,0%; thứ tự LT-I ≥ LT-UA ≥ LT-U đạt (LT-UA bằng LT-U, cách 0,00 điểm). Hạ theo dòng chính: độ trễ ✘ (dòng dưới); với oracle chỉ còn −11,5 / −11,1 / −11,1% (0,46–0,62x), tổng −0,2 / −1,4 / −1,4%. (v2: Reactive 254, −31,1 / −27,2 / −27,2%; oracle −2,2 / −4,4 / −3,6%) | ½ | C | ½ C; 276,5 → −36,7 / −33,1 / −33,2% | `run.sh nov2024`; `S4 nov2024`; `ORC` |
| §7.2.7, Nov 2024: độ trễ (bài báo không nêu; áp tiêu chí ≤ +10%) | – | hướng | TTFT P95 Llama-2 5,34 → 1181 / 1212 / 1212 s; vi phạm SLA một tầng 60 s (D4): Reactive 0,09%, LT-U 30,77%, LT-UA 30,77%; kết quả thay đổi so với v2.1: v2.1 LT-U = LT-UA 30,47%, T48 khác nhau; nay bằng nhau trở lại (v2: 5,2 → 1160 s; 0,03% và 30,1%) | ✘ | C | ✘ C; TTFT P95 5,21 → 1179 / 1145 / 1145 s; LT-U = LT-UA 30,47% | `S4 nov2024`; `python experiments/analyze_hourly_miss.py $R/nov2024` |
| Phụ lục A: A100 tiết kiệm nhiều hơn H100 | A100 LT-UA −28,2% | hướng; biên độ | A100 (trace chính, ARIMA) LT-UA Llama-2 −19,5% (0,69x), tổng −7,2%; H100 LT-UA −23,6%, tổng −8,4%. A100 không hơn H100 (v2: A100 −14,0%, H100 −17,0%). Bản cắt: khởi động A100 1200 s cho khoảng cách Reactive − LT-UA 17,8% so với 16,8% ở gốc, tức **tăng** (v2: 11,2%, không tăng). Bản cắt A100 16,8% nay thấp hơn H100 19,1% (như v2.1: 17,3% so với 18,6%) | ✘ | C (không có thời gian tải A100) | ✘ C (không có thời gian tải A100); A100 −20,2%, H100 −26,4%; bản cắt 17,3% so với 18,6% | `run.sh h100`; `S4 h100`; `SENSITIVITY.md`. Dòng khởi động 1200 s: `SAGE_SPIN_UP=1200 python experiments/run_patched.py performance_model.db_path=data/perf_model_4models.csv end_time=10800 trace=random_trace trace.filename=composed_day_3regions_12to15_v2 controller=us3-4models global_arbiter.arima_traces=traces/forecasts/composed_day_3regions_12to15_v2 global_arbiter.theta_file=data/theta_tps_v2.csv output_dir=$RESULTS_ROOT/v21/sens/su1200/reactive long_term_scaling=False` và cùng lệnh với `output_dir=.../su1200/lt_ua long_term_scaling=True` + `controller.regions.{0,1,2}.arbiter=global_arbiter_ARIMA_checking`; `python experiments/analyze_sensitivity.py $RESULTS_ROOT/v21/sens` |
| Phụ lục A: IW:NIW 9:1 và 1:1 vẫn tiết kiệm | LT-UA −26,3% và −22% | hướng; biên độ | Llama-2 9:1: 383,50 → 304,25 / 315,75 / 312,50 (−20,7 / −17,7 / −18,5%); 1:1: 382,00 → 305,00 / 321,25 / 320,50 (−20,2 / −15,9 / −16,1%). LT-UA so với bài báo 0,70x và 0,73x; tổng LT-UA −7,0% và −7,5%. Xu hướng 9:1 > 1:1 của bài báo nay lặp lại (kết quả thay đổi) (LT-UA 9:1 tiết kiệm nhiều hơn 1:1; chênh có dấu −2,4 điểm). Đi kèm (không thuộc tiêu chí dòng này): TTFT P95 Llama-2 Reactive → LT-I / LT-U / LT-UA 2,60 → 291,55 / 9,18 / 9,53 s (9:1) và 2,63 → 65,14 / 3,30 / 3,39 s (1:1); ở 1:1 LT-I chỉ hoàn thành trong ngày 45,8% số request NIW Bloom của Reactive, nên tiết kiệm tổng −19,8% của LT-I ở 1:1 phần lớn đến từ NIW chưa phục vụ. (v2: Llama-2 −12,7% (0,48x) và −16,0% (0,73x); tổng −5,4% và −5,4%; chấm ½ vì 9:1 trượt biên độ.) Kiểm cơ chế (D18, số v2, không chạy lại ở v2.1 và T48): β = 5% / 15% (gốc 10%) ở 3:1 cho LT-UA Llama-2 −13,96 / −13,89% (gốc −13,96%), tổng −5,98 / −6,21%. Đổi < 1 điểm: cơ chế bộ đệm NIW của Phụ lục A gần như không tác động trong mô phỏng (β = 5% cho đúng cùng quyết định ILP như 10%) | ✔ | – | ✔; LT-UA −20,0% (9:1), −21,0% (1:1) | `run.sh niw_ratio`; `S4 niw9`, `S4 niw1`; `run.sh beta` (RESULTS_ROOT=$O; lệnh này chạy `SAGE_BETA=0.05` và `SAGE_BETA=0.15 python experiments/run_patched.py …`); `python analyze_s4.py $R/lt/reactive $O/beta/b0.05/lt_ua $O/beta/b0.15/lt_ua --skip_hours 1` |

**Số tham khảo Fig. 16b (không dùng để chấm).** TTFT P95 IW Llama-2 (s, như cột `iw_ttft_p95` của `S4`), `week` T48b, khối 3 h; trace bắt đầu thứ Sáu, cuối tuần = thứ Bảy, Chủ Nhật.

| | Reactive | LT-I | LT-U | LT-UA |
|---|---|---|---|---|
| Ngày thường, P95 gộp | 2,61 | 17,84 | 2,88 | 2,88 |
| Ngày thường, trung vị P95 các khối | 2,44 | 2,79 | 2,75 | 2,77 |
| Cuối tuần, P95 gộp | 2,24 | 2,85 | 2,41 | 2,40 |
| Cuối tuần, trung vị P95 các khối | 2,24 | 2,38 | 2,35 | 2,35 |

LT-UA − LT-U: ngày thường −0,00 s (P95 gộp), +0,03 s (trung vị khối); cuối tuần −0,01 s, +0,00 s. Khối xấu nhất cả 3 LT cùng rơi vào thứ Tư 12–15 h (LT-I / LT-U / LT-UA 1541,56 / 1909,97 / 1932,44 s; Reactive 2,58 s) và thứ Ba 6–9 h (911,83 / 890,40 / 946,28 s). Lệnh: `fig16b_week.py` (bản lưu `experiments/t48/fig16b_week.py`).

## Khác biệt v2.1 → T48 (bậc thang)

Bậc thang đo trên `lt` 1 ngày (4 chiến lược, Bloom và Llama-2), mỗi bậc thêm một nhóm thay đổi code:

| Bậc | Thay đổi | Đổi ở `lt` |
|---|---|---|
| v2.1 → 1 | PR #8 (D36: router, hàng đợi, NIW về vùng phát tín hiệu, ILP đúng đầu giờ; TokenJSQ dùng độ dài đầu ra thật của request, loại C) | cả 4 chiến lược, kể cả Reactive; phân bổ ILP của LT-I không đổi nhưng đuôi TTFT Llama-2 của LT-I tăng |
| 1 → 1b | PR #10 (D37/D37b: ILP; D38: LT-UA tăng thêm khi tải vượt xa dự báo) | chỉ LT-UA (Reactive, LT-I, LT-U TRÙNG) |
| 1b → 2 | PR #12 (D39: deployment 2–3 instance tính cả pending, cooldown theo request, sàn 2 trong mục tiêu ILP) | cả 4; thứ tự tiết kiệm LT-UA/LT-U trên trace chính ARIMA đảo ở bậc này |
| 2 → T48 | PR #13 (D40: LT-I áp đủ δ ILP tại mốc giờ) | chỉ LT-I; LT-I sau D40 TRÙNG bậc 1b |

Vì vậy với `lt`: Reactive đổi do PR #8 và D39; LT-I chỉ do PR #8; LT-U do PR #8 và D39; LT-UA do PR #8, D38 và D39. Các họ khác (oracle, week, niw, sched, burst, h100, nov2024, scale5, chiron, θ177, s4, s4load, sens, sens2) **không có bậc thang riêng**: nguyên nhân ghi trong bảng (ví dụ oracle LT-I theo D39, LT-UA oracle/burst/sens2 theo D38) là suy theo bậc thang của `lt`, chưa đo riêng.

**Vấn đề còn mở:** (1) đuôi TTFT LT-I Llama-2 sau PR #8 chưa tách được nguyên nhân (TokenJSQ, hàng đợi, router; không chạy bài cắt bỏ); (2) SLA IW-N của trace DEV-1D là 10 s, bài báo §2.2 "< 1 min" (loại A), nên số DEV-1D không so trực tiếp với bảng này; (3) ILP cỡ 20×20×5 (D37/D37b) luôn dừng trong giới hạn thời gian nhưng chưa kiểm δ trùng nghiệm tối ưu ở cỡ đó (mọi bài T48 ở cỡ 4×3×1); (4) [đã hết ở T48b] LT-UA sau D38 dùng nhiều instance-hours hơn Reactive với dự báo oracle; với cách so E, LT-UA oracle trùng LT-U; (5) giả thuyết sàn 2 của D39 làm khoảng cách độ nhạy ở tải thấp giảm mạnh chưa kiểm.

## Hạn chế

1. **Kết luận tiết kiệm phụ thuộc θ.** Ở θ = cận trên bài báo (Bloom 177 TPS, §2.1), LT dùng nhiều giờ máy hơn Reactive (+13 đến +55% tổng, +22 đến +67% Llama-2); tuyên bố tiết kiệm của §7.2.1 đổi chiều (bảng ở "Phụ lục: θ theo cận trên bài báo"). Kết luận chính của bảng trên phụ thuộc θ, và bài báo không cho đủ thông tin để đo θ (loại request và độ trễ mục tiêu khi benchmark; loại C, D30, D32). Các dòng chấm trong bảng dùng θ repo (D9) và không đổi theo phụ lục này.
2. **Biên độ độ trễ không tái lập được (loại D).** TTFT P95 tuyệt đối của Unified chỉ 0,40x (Bloom) và 0,17x (Llama-2) Table 1; chạy đúng mức tải §4 vẫn không ra (D18, D23; chạy lại ở T48 và T48b, kết luận như số v2).
3. **Dự báo ARIMA-60 hụt đỉnh lúc tải tăng (loại C).** Tiết kiệm LT đi cùng cấp thiếu máy và độ trễ Llama-2 xấu đi; bài báo không cho sai số dự báo đỉnh (dòng "Nguyên nhân độ trễ", "Cách đọc số tiết kiệm").
4. **Bộ đệm NIW β gần như không tác dụng (loại C, số v2).** β 5–15% đổi khoảng cách với Reactive < 1 điểm (Phụ lục A IW:NIW).
5. **§7.2.6 lập lịch (loại C):** các chính sách cách nhau dưới 1,5 điểm vì ~20% request IW-F trượt 1 s ngay cả khi không chờ; bài báo không cho năng lực cụm, τ_p, τ_n.
6. **Không kiểm được giả thuyết dao động Reactive của Fig. 13b (loại D):** `reactive_literal` sai logic (D21, D22).
7. **Thiếu thông tin phần cứng/mô hình (loại D/C):** không có profile Llama 4 Scout (§7.2.5 dùng profile Llama-2); không có thời gian tải A100 (Phụ lục A).
8. **Chưa chạy lại ở T48, T48b:** β, `reactive_literal` (Table 1 theo mức tải §4 đã chạy lại ở T48 và T48b). Các dòng đó ghi rõ "(số v2…)".

## Phụ lục: θ theo cận trên bài báo (nếu–thì)

**Chỉ báo cáo, không thay kết quả chính** (D30 giữ θ repo; luật của phụ lục ghi trước khi chạy ở D32, một vòng duy nhất). Nếu θ Bloom lấy đúng cận trên 177 TPS của §2.1 ("50–177 TPS … on 8× Nvidia A100") và các mô hình khác hạ cùng tỉ lệ k = 0,458 (`data/theta_tps_v2_177.csv`), thì trên trace chính `composed_day_3regions_v2` (ARIMA-60, bỏ giờ 0, code main `421cdcd`):

| Chiến lược | θ | IH Bloom | IH Llama-2 | IH tổng | so với Reactive (Bloom / Llama-2 / tổng) | TTFT P95 Bloom / Llama-2 | Vi phạm SLA IW Bloom / Llama-2 |
|---|---|---|---|---|---|---|---|
| Reactive | (không dùng θ) | 1144,25 | 384,75 | 1808,00 | – | 4,40 / 2,60 s | 16,9 / 7,3% |
| LT-I | repo | 991,75 | 304,75 | 1575,50 | −13,3 / −20,8 / −12,9% | 4,68 / 73,95 s | 18,0 / 13,6% |
| LT-I | 177 | 1873,50 | 642,00 | 2794,50 | **+63,7 / +66,9 / +54,6%** | 4,30 / 2,47 s | 16,4 / 6,1% |
| LT-U | repo | 1093,75 | 306,50 | 1679,25 | −4,4 / −20,3 / −7,1% | 4,65 / 10,16 s | 17,5 / 9,4% |
| LT-U | 177 | 1293,00 | 468,00 | 2040,00 | **+13,0 / +21,6 / +12,8%** | 4,39 / 2,49 s | 16,8 / 6,4% |
| LT-UA | repo | 1086,75 | 309,75 | 1677,25 | −5,0 / −19,5 / −7,2% | 4,65 / 9,11 s | 17,5 / 9,4% |
| LT-UA | 177 | 1292,25 | 467,50 | 2040,50 | **+12,9 / +21,5 / +12,9%** | 4,39 / 2,49 s | 16,8 / 6,4% |

- Hàng θ repo là `lt` T48b (seed 0); D48, 5 seed, TTFT P95 Llama-2 trung bình [min–max]: Reactive 2,61 [2,60–2,61], LT-I 70,5 [59,4–77,3], LT-U 11,85 [10,16–13,91], LT-UA 9,84 [9,11–10,62] s.
- Reactive không dùng θ: ở T48b, `summary/` của `$R/lt/reactive` và `$R/theta177/reactive` trùng 24/24 tệp (so từng byte); `detailed/` của bài theta177 đã xóa khi làm gọn dung lượng nên `compare_runs.py` báo KHÁC vì thiếu tệp; cấu hình hiệu lực khác `global_arbiter.theta_file` và `CODE_COMMIT` (bài `lt` chạy trên `ff29fe6`, cùng code mô phỏng). T48: `compare_runs.py` cho TRÙNG (2040 file, 0 khác biệt).
- **Nếu θ = 177 thì** cả ba chiến lược LT dùng **nhiều** giờ máy hơn Reactive (+13 đến +55% tổng), độ trễ bằng hoặc tốt hơn Reactive một chút. Tuyên bố tiết kiệm của §7.2.1 khi đó đổi chiều (✘). Với θ repo, LT tiết kiệm nhưng độ trễ Llama-2 xấu đi. Kết quả LT trong mô phỏng này nhạy với θ hơn mọi yếu tố khác đã thử; bài báo không cho loại request và độ trễ mục tiêu dùng để benchmark θ, nên đây là hạn chế loại C (D30).
- Lệnh: như `run.sh lt` với `global_arbiter.theta_file=data/theta_tps_v2_177.csv` (`experiments/configs/theta177.yaml`, chưa commit: việc sau T48); `python analyze_s4.py $R/theta177/reactive $R/theta177/lt_i $R/theta177/lt_u $R/theta177/lt_ua --skip_hours 1`.

## Phụ lục: góp ý của thầy (27–28/11/2026)

**Chỉ báo cáo, không đổi mặc định code, không thay kết quả chính.** Ba hướng; tiêu chí ghi trước khi đo ở D41–D43, mỗi hướng một vòng. Kết quả ở `$RESULTS_ROOT/thay_gop_y/`.

- **ILP cỡ lớn (D43).** 100 bài 20×20×5 mới trên `Optimizer` (gapRel 1e-4, timeLimit 300 s), mỗi bài một tiến trình, chạy một mình: **80/100 bài xong ≤ 33 s** (lần đầu); trung vị 0,9 s, P90 300,5 s, max 301,3 s; 13 bài hết 300 s. 21 bài chậm (20 bài mới > 33 s và bài cũ 117,9 s) chạy lại 5 lần: **cả 21 là "bài khó", không bài nào "nhiễu"** (max/min 1,00–1,24, không lần nào ≤ 33 s, 5 lần cùng mục tiêu). Luôn dừng ≤ 300 s; gap lúc dừng ≤ 1,55e-4. Bài báo §5: 33 s ở (20, 20, 5); ở đây đạt ở 80% bài.
- **Router trong vùng: cách đếm "token còn lại" (D41).** Tùy chọn `router.token_count`; `oracle` (mặc định, độ dài đầu ra thật) chạy lại `lt_i` TRÙNG T48. Tiết kiệm so Reactive cùng cách đếm, 4 bài `lt`:

| Cách đếm | Tiết kiệm tổng LT-I / LT-U / LT-UA | Tiết kiệm Llama-2 LT-I | TTFT P95 Llama-2 LT-I | Vi phạm SLA IW Llama-2 LT-I |
|---|---|---|---|---|
| `oracle` (mặc định, T48) | 14,32 / 7,76 / 7,37% | 21,94% | 109,81 s | 14,73% |
| `prompt1` (prompt + 1, như v2.1) | 12,86 / 7,12 / 5,92% | 20,79% | 73,95 s | 13,58% |
| `pool` (sức chứa KV − đang chiếm) | 13,85 / 8,52 / 6,87% | 21,54% | 74,68 s | 16,79% |

  Ba cách cách nhau ≤ 1,5 điểm tiết kiệm; đuôi TTFT LT-I Llama-2 giảm 109,81 → 73,95–74,68 s khi bỏ độ dài đầu ra thật nhưng vẫn > 60 s (liên quan vấn đề còn mở (1)). **Mặc định giữ `oracle`.** Đề xuất `prompt1` (nhóm quyết): chỉ dùng thông tin biết lúc quyết định và sát §6.1 "the instance with the minimum remaining tokens to process" hơn `pool` (đếm bộ nhớ, căn cứ của cấp vùng/endpoint).
- **θ (D42).** (a) TPS đầu vào/instance lớn nhất mà TTFT P95 IW-N ≤ 60 s (2 instance, trace v2 giờ 8): Bloom 448,9 (θ repo 386,42, +16,2%), Llama-2 981,1 (θ repo 976,26, +0,5%); Llama-3.1-8B và 3.2-3B không xác định (≥ 2273,7 và ≥ 100: thang đo dừng ở tải giờ cao nhất mà chưa mức nào vượt 60 s). Trượt tiêu chí (2) của D42 nên **giữ θ repo**; số (a) của Bloom, Llama-2 chỉ là phụ lục. (b) điểm bão hòa: nhiễu (Bloom trượt ngay mức thấp nhất), chỉ tham khảo.

## Kiểm tra cuối

- **Kiểm tái lập T48b (03/12/2026):** chạy lại `lt/lt_ua` (trên `421cdcd`, so với bài bậc 2 chạy trên `ff29fe6`) và `s4/unified` cùng override, chỉ đổi `output_dir`. `compare_runs.py` cho TRÙNG cả 2 bài (2040 và 696 file, 0 khác biệt; `lt_ua` khác cấu hình chỉ ở `CODE_COMMIT`).
- **Đối chiếu số tự động T48b:** `python experiments/t48b/doi_chieu_t48b.py kiem RESULTS.md SENSITIVITY.md experiments/t48b/RESULTS_t48b` (bảng phân tích `E:/SageServe_results_t48b/full/_phan_tich`, sinh bằng `experiments/t48/sinh_phan_tich.py`) in: (a) lỗi số: 755 số và điều kiện, 0 sai; (b) kết quả thay đổi: đúng 2 điều kiện BOUND của doi_chieu T48 sai trên T48b (Bloom ≤ +5%; niw: xu hướng 9:1 > 1:1 không lặp lại), giữ nguyên điều kiện, chữ hai dòng liên quan ghi rõ; (c) 7 điều kiện v2.1: 3/7 đúng (chỉ báo); (d) 9 điều kiện mô tả T48: 4/9 đúng (chỉ báo, mục 3 đầu file); (e) cụm D48: 10 cụm, 0 sai; (f) phần đầu (mục 1–9) sinh lại trùng từng ký tự.
- **Kiểm chéo độc lập T48b:** 10 số chính chốt trước khi tính, tính lại chỉ bằng module `csv` và numpy (`experiments/t48b/kiem_cheo_10_so_t48b.py`, không dùng analyze_s4, doi_chieu, pandas): 10/10 khớp.
- **Chấm lại T48b:** `experiments/t48b/cham_lai.py` mã hóa luật chấm cũ theo từng dòng; trên ô T48 tái tạo đúng 25/25 chấm; trên T48b chỉ đổi dòng §7.2.7 tuần (½ → ✘).
- **Đếm lại sự kiện LT-UA:** `experiments/t48b/dem_doc_lap.py` (regex theo dòng LTUA_RATIO) khớp `dem_lai.py` ở 29/29 họ.
- **pytest T48b:** `pytest` toàn bộ trên worktree `E:/SageServe_wt_t48b` (`421cdcd`, cây sạch, 03/12/2026): 197 passed, 0 lỗi (bản ghi `E:/SageServe_results_t48b/kiem/pytest_421cdcd.txt`).
- **Cấu hình hiệu lực mọi bài T48b:** `experiments/t48b/kiem_cau_hinh_t48b.py` đọc `.hydra/config.yaml` và `sage_env.txt`: 93/93 bài đúng `router.token_count = prompt1`, `ltua.ratio_mode = e` (bài LT-UA), `CODE_COMMIT` `421cdcd` (4 bài `lt` dùng lại: `ff29fe6`), 0 sai.
- **Số đếm ở mục này và mục "Chạy":** `doi_chieu_t48b.py kiem` nhóm (g) tính lại từ `INDEX.csv`, `_hang_t48b.log`, `runner_log.txt` và bản ghi các phép kiểm ở `E:/SageServe_results_t48b/kiem/`.
- **Kiểm tái lập T48 (25/11/2026):** chạy lại `lt/lt_ua` (trên a5d1967, so với bài `t48_d40` chạy trên cc0659d) và `s4/unified` cùng override, chỉ đổi `output_dir`. `compare_runs.py` cho TRÙNG cả 2 bài (2040 và 696 file, 0 khác biệt). Các mục bên dưới là kiểm tra của v2.1 và v2, giữ để tham khảo.
- **pytest T48:** 182/182 đạt trên cc0659d (D40; code mô phỏng trùng a5d1967).
- **Đối chiếu số tự động T48:** `DC_RES=RESULTS.md DC_SEN=SENSITIVITY.md DC_MAP=experiments/t48/doi_chieu_t48_map.json python experiments/t48/doi_chieu_t48.py kiem . <phan_tich> <gốc RAM json> <gốc sens>` (bảng phân tích sinh bằng `experiments/t48/sinh_phan_tich.py`) in 3 nhóm: (a) lỗi số: 757 số và điều kiện, 0 sai; (b) kết quả thay đổi so với v2.1: đúng 7 điều kiện của `doi_chieu.py` v2.1 sai trên T48, giữ nguyên điều kiện, câu chữ 7 dòng liên quan ghi rõ v2.1 và T48; (c) 9 điều kiện mô tả T48 (không dùng để chấm), đều đúng. Trước đó, sinh lại bảng phân tích trên dữ liệu v2.1 bằng cùng script và chạy `doi_chieu` gốc: 922 số v2.1, 0 sai.
- **Trace T48:** sha256 744/744 file trace và dự báo gốc OK sau khi gỡ worktree T48 (25/11/2026).
- **Chạy lại độc lập v2.1 (8/11/2026):** chạy lại `lt/lt_ua` và `s4/unified` trên commit `v2.1-fix` vào `$RESULTS_ROOT/v21/kiem_doc_lap`, cùng override, chỉ đổi `output_dir`. `compare_runs.py` cho TRÙNG cả 2 bài (2040 và 696 file, 0 khác biệt, cấu hình giống). Đây là bằng chứng tái lập chính. Hai mục bên dưới là kiểm tra của v2.
- **Chạy lại độc lập (3/11/2026):** một phiên không tham gia làm việc đã chạy lại từ đầu dòng "§4, Fig. 8a" và các dòng §7.2.6 (SLA IW-N 6 s), vào `$RESULTS_ROOT/v2/verify` (đã xóa, xem mục dưới), bằng đúng lệnh ghi trong bảng. Mọi giá trị khớp đến độ chính xác đang ghi: 408,2 / 592,2 IH; TTFT P95 5,06 / 5,15 và 4,73 / 5,39 s; FCFS 34,76 / 2,50%, Q3 1,47 / 0,85 s; EDF 34,04 / 3,17%; PF 34,10 / 3,29%; DPA 34,92 / 1,98%. Không kiểm biến thể `sla60`.
- **Chạy lại độc lập Pha 5 (3/11/2026):** một phiên khác chạy lại `run.sh lt` (4 bài) và `oracle_smooth/lt/lt_u` vào `$RESULTS_ROOT/v2/verify`. `compare_runs.py` cho TRÙNG cả 5 bài (2040 file, 0 khác biệt, cấu hình giống). `ORC` trên bản chạy lại cho đúng số dòng chính: 306,25 / 307,0 / 306,5 và 324,25 IH Llama-2, TTFT P95 60,31 / 9,79 / 9,75 / 2,71 s. Lần kiểm tương tự trên v2 (3/11) cũng TRÙNG; thư mục đã xóa 19/11, summary và .hydra lưu ở `_archive_summaries/D/SageServe_results/v2/verify`.
- **pytest v2.1 (8/11/2026):** 101/101 đạt (`python -m pytest`, 5 phút), gồm `tests/test_v21_fixes.py` cho các sửa D30.
- **Đối chiếu số tự động v2.1:** 660 số trong RESULTS.md và bảng số đổi v2.1 `docs/bang_chung/SO_DOI_V21.md` tính lại từ output phân tích, 0 sai (script `doi_chieu.py` của phiên chạy lại, ngoài repo: `$RESULTS_ROOT/v21/phan_tich/`).
- **pytest v2:** 89/89 đạt (`python -m pytest`), gồm smoke test của `analyze_oracle.py`, `analyze_week.py`, `reactive_behavior.py`, `make_sens_traces.py` và phần đối chiếu cấu hình của `compare_runs.py` (`tests/test_analysis_scripts.py`).
- **Trace:** `sha256sum -c traces/SHA256SUMS_v2` cho 15/15 OK. `qualify_trace.py` cho 0 FAIL trên mọi trace v2 (D8, D14).
- **Trace v1:** `sha256sum -c traces/SHA256SUMS` cho 13/13 OK; `composed_s4_westus.csv` chuyển sang `traces/SHA256SUMS_archive` (D19).
- **DECISIONS.md:** không có quyết định nào bị đảo. D13 sửa cơ sở so sánh, có trích dẫn §7.2.1, và được quyết sau khi thấy số. D22, D23 chỉ áp luật D18, D21, D21a đã ghi trước. T48 thêm D40 (loại B: LT-I áp đủ δ ILP theo §6.4; tiêu chí ghi trước khi sửa, đạt 5/5).

## Cách đọc số tiết kiệm của LT

**Kết luận (nguyên nhân khả dĩ, không khẳng định; số T48b):** ở dự báo ARIMA-60, LT tiết kiệm Llama-2 −19,5 đến −20,8% trên trace chính (kết quả thay đổi so với v2.1: v2.1 cả ba làm tròn ra −20%), và số tiết kiệm này đi cùng việc cấp thiếu máy; độ trễ xấu đi (TTFT P95 9,1–74 s, so với 2,60 s); trên `lt`, LT-U và LT-UA tương đương trong mức nhiễu (D48: min–max chồng nhau ở cả 3 chỉ số), LT-I tách khỏi LT-UA; D48, 5 seed, TTFT P95 Llama-2 trung bình [min–max]: Reactive 2,61 [2,60–2,61], LT-I 70,5 [59,4–77,3], LT-U 11,85 [10,16–13,91], LT-UA 9,84 [9,11–10,62] s. Với dự báo tốt (oracle_smooth, trace chính), LT vẫn vừa tiết kiệm vừa giữ độ trễ, nhưng chỉ −15,3 đến −17,0% Llama-2 (0,65–0,78x bài báo) và −4,0 đến −7,6% tổng. Với dự báo đúng tải thực từng phút (oracle), tiết kiệm phần lớn mất (từ −0,5% đến −7,0% Llama-2, tổng +4,0 đến −0,6%). Nguyên nhân khả dĩ của khoảng cách biên độ với bài báo là dự báo thấp lúc tải tăng, và có thể cả mức dao động của Reactive (xem "Hướng mở"). Không thí nghiệm nào ở đây tách được hai nguyên nhân này. Trace Nov từng là bằng chứng ủng hộ: tiết kiệm −33 đến −37% (1,46–1,86x bài báo) và Reactive scale-up rất nhiều (1815 lần lấy lại spot hoặc khởi động mới, so với 65 / 51 / 51 lần của LT). Nhưng bằng chứng này bị kết quả oracle làm yếu đi: với dự báo đúng tải thực, tiết kiệm trên Nov chỉ còn −11,1 đến −11,5% (0,46–0,62x), tổng gần như không đổi (−0,2 đến −1,4%), tức phần lớn tiết kiệm trên Nov cũng đi cùng dự báo thấp; oracle_smooth trên Nov vẫn tiết kiệm −31 đến −35% nhưng làm xấu độ trễ (TTFT Q3 +45 đến +113%). Nguyên nhân là tính giật của tải, không phải lỗi tạo dự báo: oracle trùng TPM thực từng phút, oracle_smooth trùng trung bình trượt 60 phút căn giữa (lệch 0). Đỉnh 1 phút / đỉnh làm trơn trong giờ (Llama-2, cộng 3 vùng) có trung vị 1,66 (max 2,03) trên Nov, so với 1,18 (max 1,30) trên trace chính, nên trên Nov ILP thấy đỉnh thấp hơn khoảng 40%. 12/24 giờ thiếu máy so với oracle cùng chiến lược (LT-U và LT-UA; LT-I khác, xem đầu file), và các giờ này chứa 99,8–100% số request trễ hạn thêm (`smooth_nov.py`). Thứ tự tiết kiệm ngược với oracle trên trace chính là cơ chế §6.4 (LT-I giữ mức đỉnh giờ suốt giờ; LT-U/UA hoãn tăng khi bộ nhớ chưa vượt 70%), không phải lỗi code (xem dòng thứ tự). Tóm lại: hướng của bài báo đứng được khi dự báo gần tải thực (9/18 cấu hình đạt cả hai vế), biên độ thì không tái lập được mà không làm xấu độ trễ; bài báo không cho sai số dự báo đỉnh, nên không biết bao nhiêu trong 20–24% đến từ cùng cơ chế (loại C). Số theo `ORC`, 18 bài, 2 trace (v2: −14% ARIMA, oracle_smooth −9,0 đến −10,1%, Nov −27 đến −31%, Nov oracle −2,2 đến −4,4%).

## Lệch còn mở

Không còn dòng nào "chưa chứng minh". Hai lệch mở ở Pha 4 đã có đúng một thí nghiệm theo D18 và dừng (Table 1 chạy lại ở T48 và T48b; β là số v2, không chạy lại):
- **Table 1, biên độ TTFT P95:** chạy với đúng mức tải §4 thì Llama-2 vẫn 0,12x, Bloom quá tải sụp. Mức tải không giải thích được lệch, xếp D. Cách hiểu D18 "cả hai mô hình phải đạt" được chốt sau khi thấy số.
- **IW:NIW 9:1 so với 1:1:** đổi β 5–15% làm khoảng cách với Reactive đổi ≤ 0,23 điểm. Cơ chế của Phụ lục A gần như không tác động trong mô phỏng, xếp C. Quan sát chưa kiểm (giữ lại): ở 1:1, NIW Bloom hoàn thành ít hơn Llama-2 (v2: 238.096 so với 349.934). T48b, Reactive / LT-I / LT-U / LT-UA: Bloom 285.651 / 130.892 / 257.652 / 256.338, Llama-2 349.937 / 304.061 / 346.742 / 347.391 (`S4 niw1`, `niw_done`; số T48b).

## Hướng mở (chưa kiểm, không có vòng 2 trong Pha 6)

- **Dao động của Reactive và Fig. 13b:** có bằng chứng gián tiếp. Trên trace Nov, Reactive lấy lại spot nhiều hơn khoảng 5,2x trace chính: Llama-2 có 871 lần, so với 168, bỏ giờ đầu (`python experiments/reactive_behavior.py $R/nov2024/reactive`; v2: 323 so với 57). Tiết kiệm của LT trên Nov (ARIMA) cũng gần bài báo hơn: 1,46–1,86x, so với 0,83–1,04x ở trace chính. Điều này hợp với giả thuyết "dao động nhiều thì LT tiết kiệm nhiều". Nhưng bằng chứng yếu: với dự báo oracle, tiết kiệm trên Nov chỉ còn 0,46–0,62x, nên phần lớn phần chênh có thể đến từ dự báo thấp chứ không phải từ dao động.
- **Nguyên nhân `reactive_literal` kẹt (nghi ngờ):** `arbiter.BasicArbiter.scale_up_from_spot` chỉ có nhánh cho deployment cuối cỡ 3, các cặp (2, 2), (2, 3) hoặc một deployment cỡ 2. Khi `size()` không đếm instance đang chờ, và luật 7 bị tắt nên vẫn bớt máy lúc còn instance chờ, deployment có thể rơi vào cỡ khác (1 hoặc 4). Khi đó không nhánh nào khớp, nên lệnh scale-up không làm gì. Chưa kiểm vì `arbiters/*.csv` không ghi cỡ từng deployment.

## Mâu thuẫn trong bài báo (loại C)

- **70% so với 80%:** §7.2.4 ghi giảm "about 70%" GPU-giờ lãng phí, phần tóm tắt ghi 80%.
- **7:1 so với 3:1:** §4 cho IW:NIW = 1,4M : 0,2M = 7:1; Phụ lục A dùng 3:1 làm mặc định; §3 ghi 72% IW.
- **$0,6M so với phép tính:** §7.2.1 ghi $98,32 × 85 × 3 mô hình × 4 vùng × 7 ngày, ra $702.005 ≈ $0,70M, không phải $0,6M. Thí nghiệm chỉ có 3 vùng.
- **GPU của thí nghiệm chính:** bài báo không nêu. Phép tính chi phí ở §7.2.1 lại dùng giá cụm H100. Nhóm giữ A100 như code gốc.
- **Thời gian tải trên A100:** bài báo không cho, dù Phụ lục A dùng chính yếu tố này để giải thích vì sao A100 tiết kiệm nhiều hơn.
- **Fig. 13b so với §7.1:** Reactive lãng phí ~93 instance-hours, trong đó ~74 là "Spot > Llama2-70B" (đọc từ hình). Theo §7.1, lấy lại spot mất tối đa 5 phút, nên con số này cần ít nhất 888 lần lấy lại spot mỗi ngày cho Llama-2; bài báo không báo số lần. Bài `lt` Reactive của nhóm có 168 lần lấy lại spot cho Llama-2 sau giờ đầu, lãng phí 3,39 instance-giờ (`reactive_behavior.py`; v2: 66 lần, 1,42 giờ). Phần lãng phí bài báo giảm được (~75 IH) xấp xỉ bằng phần tiết kiệm của LT-I ở Fig. 11 (87,75 IH), nên đây có thể là cơ chế chính đằng sau con số 20–24%. Pha 6 thử kiểm đúng một vòng (D21, D21a, D22) bằng `reactive_literal`, tắt luật 6, 7, 8b do nhóm thêm. **KHÔNG KIỂM ĐƯỢC:** `reactive_literal` sai logic (co giãn kẹt ở mọi vùng từ khoảng giờ thứ 8; Bloom westus giữ 7 instance, TTFT P95 Bloom 5959 s). Xếp D theo D21, đóng. Số đo được trước khi kẹt không dùng để kết luận (số v2, không chạy lại ở v2.1 và T48): Llama-2 có 12 lần lấy lại spot sau giờ đầu, gốc 57. Xem "Hướng mở". Lệnh: `run.sh literal` (chạy `SAGE_LITERAL=1 python experiments/run_patched.py …`); `python experiments/reactive_behavior.py $R/literal/reactive_literal`.
- **Thêm:** câu "LT strategies are better for all regions" (§7.2.1) trái với Fig. 12a, nơi East có LT-U, LT-UA ≈ 100 so với Reactive ≈ 85 (đọc từ hình). §7.2.6 không cho τ_p, τ_n của DPA. §2.1 cho θ 68–293 TPS, trong khi chú thích Fig. 9 cho prompt TPS 21000.
