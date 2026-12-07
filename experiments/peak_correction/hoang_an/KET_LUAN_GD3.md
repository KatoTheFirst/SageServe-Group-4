# Kết luận giai đoạn 3 (hoang_an): kiểm xác nhận P1

Ghi 06/12/2026, sau khi chấm. Tiêu chí: `TIEU_CHI_GD3.md` (người dùng duyệt, commit `fdb105b`; chạy trước khi nhóm trưởng duyệt). Script: `chay_gd3.py`, `cham_gd3.py`. Kết quả thô: `E:/SageServe_results_caitien/gd3` (không đẩy lên repo).

## 1. Kết quả chấm

**P1 không đạt GĐ3: 5/6 cặp đạt, cần 6/6.** Cặp trượt là lát A seed 1, ở ràng buộc vi phạm IW-N của Bloom: 0,0584%, giới hạn 0,0510% (Reactive 0,0107% + d_N 0,0402). Theo luật đã ghi, không chạy thêm seed.

| Lát | Seed | Giờ máy P1 / Reactive | Tiết kiệm | Giờ máy | P95 | Vi phạm IW | NIW trễ | Kết quả |
|---|---|---|---|---|---|---|---|---|
| A (thứ Hai) | 0 | 1.522,25 / 1.693,50 | 10,1% | ✓ | ✓ | ✓ | ✓ | đạt |
| A | 1 | 1.522,25 / 1.699,75 | 10,4% | ✓ | ✓ | ✗ Bloom IW-N | ✓ | trượt |
| A | 2 | 1.521,50 / 1.689,75 | 10,0% | ✓ | ✓ | ✓ | ✓ | đạt |
| B (thứ Sáu) | 0 | 1.459,50 / 1.630,00 | 10,5% | ✓ | ✓ | ✓ | ✓ | đạt |
| B | 1 | 1.434,50 / 1.641,75 | 12,6% | ✓ | ✓ | ✓ | ✓ | đạt |
| B | 2 | 1.449,00 / 1.624,50 | 10,8% | ✓ | ✓ | ✓ | ✓ | đạt |

Trung bình 3 seed, giờ máy ngày đầu và P95 Llama-2 (LT-UA gốc chỉ seed 0, không chấm):

| Lát | Reactive | P1 | LT-UA gốc |
|---|---|---|---|
| A | 1.694,33 giờ; 2,561 s | 1.522,00 giờ (−10,2%); 2,616 s | 1.481,75 giờ; 2,840 s (P95 Bloom 35,5 s) |
| B | 1.632,08 giờ; 2,565 s | 1.447,67 giờ (−11,3%); 2,560 s | 1.422,75 giờ; 3,124 s |

- NIW trễ (chưa xong trước arrival + 86.400 s) bằng 0 ở cả 14 bài, nên k của GĐ3 bằng k GĐ2 (dao động Reactive bằng 0).
- Bảng đủ: `output/Tuần 12/cai_tien/ket_qua_gd3/` (`cham_cap.csv`, `cham_chi_tiet.csv`, `so_lieu.csv`, `trung_binh.csv`, `gd3_gio_may_p95.png`).

## 2. Request quá hạn theo tầng

Chỉ đọc kết quả GĐ3 (`output/Tuần 12/cai_tien/qua_han_gd3.py` → `ket_qua_gd3/qua_han.csv`). Request đến trong ngày đầu của lát; tầng lấy từ cột `scenario` của trace. IW quá hạn khi `ttft − 1 > SLA` (IW-F 1 s, IW-N 60 s); NIW quá hạn khi chưa xong trước `arrival + 86.400`. Mọi IW ngày đầu đều đã xong trước khi hết mô phỏng.

**Chỉ những ô có quá hạn** (mọi ô còn lại bằng 0 ở cả P1 lẫn Reactive: toàn bộ NIW, Llama-3.1, Llama-3.2, và Llama-2 IW-N trừ 2 ô dưới):

| Lát | Seed | Mô hình, tầng | Số đến | Quá hạn Reactive | Quá hạn P1 | % Reactive | % P1 | P1 − Reactive |
|---|---|---|---:|---:|---:|---:|---:|---:|
| A | 0 | Bloom IW-F | 276.329 | 92.349 | 96.302 | 33,42 | 34,85 | +3.953 |
| A | 0 | Bloom IW-N | 298.196 | 19 | 104 | 0,0064 | 0,0349 | +85 |
| A | 0 | Llama-2 IW-F | 205.412 | 38.374 | 37.767 | 18,68 | 18,39 | −607 |
| A | 1 | Bloom IW-F | 276.329 | 92.616 | 96.037 | 33,52 | 34,75 | +3.421 |
| A | 1 | **Bloom IW-N** | 298.196 | 32 | **174** | 0,0107 | **0,0584** | **+142** |
| A | 1 | Llama-2 IW-F | 205.412 | 37.951 | 37.627 | 18,48 | 18,32 | −324 |
| A | 1 | Llama-2 IW-N | 324.708 | 0 | 10 | 0 | 0,0031 | +10 |
| A | 2 | Bloom IW-F | 276.329 | 92.180 | 95.870 | 33,36 | 34,69 | +3.690 |
| A | 2 | Bloom IW-N | 298.196 | 33 | 84 | 0,0111 | 0,0282 | +51 |
| A | 2 | Llama-2 IW-F | 205.412 | 37.961 | 37.762 | 18,48 | 18,38 | −199 |
| A | 2 | Llama-2 IW-N | 324.708 | 0 | 3 | 0 | 0,0009 | +3 |
| B | 0 | Bloom IW-F | 212.062 | 69.972 | 71.843 | 33,00 | 33,88 | +1.871 |
| B | 0 | Bloom IW-N | 301.379 | 6 | 23 | 0,0020 | 0,0076 | +17 |
| B | 0 | Llama-2 IW-F | 173.692 | 31.344 | 30.523 | 18,05 | 17,57 | −821 |
| B | 1 | Bloom IW-F | 212.062 | 69.881 | 71.652 | 32,95 | 33,79 | +1.771 |
| B | 1 | Bloom IW-N | 301.379 | 1 | 20 | 0,0003 | 0,0066 | +19 |
| B | 1 | Llama-2 IW-F | 173.692 | 31.851 | 30.536 | 18,34 | 17,58 | −1.315 |
| B | 2 | Bloom IW-F | 212.062 | 70.279 | 71.609 | 33,14 | 33,77 | +1.330 |
| B | 2 | Bloom IW-N | 301.379 | 4 | 46 | 0,0013 | 0,0153 | +42 |
| B | 2 | Llama-2 IW-F | 173.692 | 31.688 | 30.482 | 18,24 | 17,55 | −1.206 |

Đọc bảng:
- **Bloom IW-F** quá hạn khoảng 33–35% ở cả hai phương án. P1 cao hơn Reactive 0,6–1,4 điểm %. Tầng này không chấm (TIEU_CHI_GD2: Bloom chấm IW-N).
- **Bloom IW-N:** P1 cao hơn Reactive ở cả 6 cặp (+17 đến +142 request). Ở lát A, phần chênh so với Reactive chiếm 71% dung sai d_N ở seed 0, 42% ở seed 2, và 118% ở seed 1 (trượt).
- **Llama-2:** IW-F của P1 thấp hơn Reactive ở cả 6 cặp. IW-N có 10 và 3 request quá hạn ở lát A seed 1 và 2 (Reactive 0); Llama chấm trên toàn bộ IW nên vẫn đạt.

### Bloom IW-N lát A: thời gian quá hạn

Giây vượt hạn = `ttft − 1 − 60` (`ket_qua_gd3/qua_han_bloom_iwn_A_tom_tat.csv`); giờ tính theo giờ đến trong ngày (0–23) của thứ Hai.

| Phương án | Seed | Số quá hạn | Trung vị (s) | P90 (s) | Max (s) | Giờ nhiều nhất (số request) |
|---|---|---:|---:|---:|---:|---|
| P1 | 0 | 104 | 41,2 | 94,9 | 119,3 | 14 (57) |
| P1 | 1 | 174 | 53,6 | 177,4 | 280,7 | 14 (145) |
| P1 | 2 | 84 | 26,5 | 120,9 | 149,2 | 14 (48) |
| Reactive | 0 | 19 | 10,3 | 34,1 | 39,1 | 17 (13) |
| Reactive | 1 | 32 | 17,8 | 113,7 | 126,3 | 17 (25) |
| Reactive | 2 | 33 | 19,6 | 46,7 | 54,0 | 14 (19) |
| P1, gộp 3 seed | | 362 | 41,8 | 148,6 | 280,7 | 14 (250) |
| Reactive, gộp 3 seed | | 84 | 14,6 | 68,0 | 126,3 | 17 (51) |

Theo giờ đến, gộp 3 seed (P1 / Reactive): giờ 1: 1 / 0; giờ 13: 63 / 3; **giờ 14: 250 / 30**; giờ 15: 4 / 0; giờ 17: 42 / 51; giờ 18: 2 / 0.

- Quá hạn của P1 dồn vào giờ 13–14 (313/362, tức 86%), và mỗi request vượt hạn lâu hơn Reactive (trung vị 41,8 s so với 14,6 s).
- Giờ 17 thì P1 và Reactive tương đương (42 và 51).
- Chưa kiểm vì sao giờ 13–14: cần xem số máy Bloom, các lần MEMRULE và ILP quanh giờ đó. Đây chỉ là mô tả, chưa phải giải thích.

## 3. Hướng giảm giờ máy (ước tính)

Chỉ đọc kết quả GĐ3, lát A và B, seed 0, so P1 với LT-UA gốc (`none`). Không sửa P1, không chạy bài mới. Script: `output/Tuần 12/cai_tien/huong_giam_gio_may.py` → `ket_qua_gd3/giam_gio_may_*.csv`.

**Cách tính:**
- Dựng lại số máy mỗi endpoint (vùng, mô hình) từ `SCALE_EVENT`, gồm cả máy đang khởi động.
- Máy được xếp theo ngăn xếp: lần tăng thêm máy mới lên trên, lần trả (bất kể nguồn) lấy máy mới nhất ra. Cách này theo `arbiter.scale_down_to_spot`, vốn trả `instances[-1]` của deployment cuối, nên chỉ gần đúng thứ tự thật.
- Nguồn của lần tăng xác định như `chan_doan_p3`: MEMRULE, LT-UA, còn lại là ILP. Máy có từ đầu tính vào ILP.
- Giờ máy của mỗi máy tính từ lúc thêm tới lúc trả, cắt trong [3.600, 86.400).
- **Kiểm dựng lại:** số máy dựng lại trùng số instance trong `memory/` ở 99,0–99,6% số mẫu 2 giây. Lệch nhiều nhất ở Bloom eastus (93–97% mẫu trùng, lệch tối đa 5 máy); nhiều khả năng là máy đang khởi động không có trong `memory/`, chưa kiểm.

### 3.1 Giờ máy P1 nhiều hơn LT-UA gốc, tách theo nguồn

| Lát | Mô hình | P1 | LT-UA gốc | Chênh | Máy MEMRULE thêm | ILP khác đi | Còn lại |
|---|---|---:|---:|---:|---:|---:|---:|
| A | Bloom | 905,75 | 874,50 | +31,25 | +191,64 | −161,87 | +1,48 |
| A | Llama-2 | 340,50 | 331,25 | +9,25 | +65,72 | −58,55 | +2,08 |
| B | Bloom | 900,50 | 882,25 | +18,25 | +121,21 | −102,72 | −0,25 |
| B | Llama-2 | 283,00 | 264,50 | +18,50 | +115,08 | −98,02 | +1,43 |

- Llama-3.1 và Llama-3.2: chênh 0.
- **Cột "Còn lại"** = phần LT-UA (bằng 0: không có lần tăng LT-UA nào trong ngày đầu ở cả hai bài) cộng phần lệch giữa giờ máy chính thức (max mỗi 15 phút) và cách cộng liên tục.
- **Máy MEMRULE thêm** chiếm 115–192 giờ máy, nhưng phần ILP tăng ít hơn bù lại gần hết: ILP đặt mục tiêu theo tổng số máy, và đã tính cả máy MEMRULE vào đó. Ngoài ra lần trả của ILP lấy máy MEMRULE (mới nhất) ra trước.
- **Mục tiêu ILP theo giờ** của P1 cũng khác LT-UA gốc ở 78/288 ô (lát A) và 86/288 ô (lát B), vì tải quan sát khác. Vì vậy cột "ILP khác đi" vừa gồm quyết định khác của ILP, vừa gồm phần bù do tính chung số máy; hai phần này không tách được trên log.
- **Theo giờ** (đủ ở `giam_gio_may_tach_theo_gio.csv`): chênh dương dồn vào giờ đầu và các giờ MEMRULE thêm máy. Ở Bloom lát A, giờ 13 và 14 P1 có thêm +10,1 và +11,4 máy so với LT-UA gốc (MEMRULE +15,1 và +24,3; ILP −5,0 và −12,9). Giờ 17 P1 cũng nhiều hơn (+9,2); giờ 15–16 và 18–21 P1 ít máy hơn LT-UA gốc (−0,7 đến −6,4 mỗi giờ).

### 3.2 Máy do MEMRULE thêm (thêm trong ngày đầu)

| Lát | Mô hình | Số máy | Giữ trung bình (phút) | Trong đó bộ nhớ < 60% (phút, trung bình) | Tỷ lệ |
|---|---|---:|---:|---:|---:|
| A | Bloom | 39 | 435,9 (trong ngày đầu 294,8) | 140,9 | 48% |
| A | Llama-2 | 9 | 438,2 | 247,4 | 56% |
| B | Bloom | 18 | 404,3 (trong ngày đầu 404,0) | 230,5 | 57% |
| B | Llama-2 | 16 | 444,0 (trong ngày đầu 431,6) | 271,8 | 63% |

- **"Giữ"** tính tới lúc trả thật trong bài 48 giờ, kể cả phần sau giờ 24. "Phút < 60%" chỉ đếm trong ngày đầu, tính trên bộ nhớ toàn endpoint (mẫu 2 giây), và chia cho thời gian giữ trong ngày đầu.
- 60% cũng là ngưỡng thả NIW, nên lúc endpoint dưới 60% thường là lúc hàng đợi NIW của endpoint đó đã hết.

### 3.3 Phần IW và NIW lúc MEMRULE tăng máy (theo số request, không theo bộ nhớ)

- **Cách đo:** NIW đang chạy ở endpoint = NIW có lúc thả ≤ t < lúc xong, vùng = `regions[0]`. Tổng = Σ `pending_requests` của endpoint ở mẫu `memory/` gần nhất. `global_router` không ghi vùng của IW, nên không đo được trực tiếp phần bộ nhớ.
- **Kết quả:** phần IW có trung vị 100% ở cả 4 nhóm, thấp nhất 88% (Bloom); NIW đang chạy lúc tăng máy nhiều nhất 9 request (Bloom lát A) và 11 (Bloom lát B).
- **Giải thích có thể:** MEMRULE chỉ tăng khi bộ nhớ > 80%, còn NIW chỉ được thả khi < 60%, nên lúc tăng máy hầu như không có NIW đang chạy.

### 3.4 Ước tính tiết kiệm (trên log, không phải kết quả mô phỏng)

Giữ nguyên mọi thứ khác trong log, chỉ đổi thời điểm trả hoặc bỏ máy MEMRULE, tính trong [3.600, 86.400):

| Lát | Mô hình | (a) Trả máy MEMRULE khi bộ nhớ < 60% liên tục 300 s | Số máy có lúc thỏa | Sau khi trả, bộ nhớ dự kiến cao nhất | (b) Bỏ các lần tăng có phần IW < 80% |
|---|---|---:|---:|---:|---:|
| A | Bloom | 94,9 giờ | 39/39 | 64% | 0 (không có lần nào) |
| A | Llama-2 | 57,5 giờ | 9/9 | 66% | 0 |
| B | Bloom | 82,3 giờ | 18/18 | 63% | 0 |
| B | Llama-2 | 86,0 giờ | 14/16 | 74% | 0 |

- **Bộ nhớ dự kiến sau khi trả** = util·ready/(ready−1) tại lúc trả giả định. Không lần nào vượt 80% (tức không kích lại lần tăng ngay), nhưng nhiều lần nằm trên 60% (ngưỡng thả NIW).
- **Vì sao (a) nhiều khả năng cao hơn thực tế:**
  - Trả máy sớm thì ILP ở giờ sau thấy ít máy hơn và sẽ tăng bù. Ở mục 3.1, phần bù này bằng 84–89% số giờ máy MEMRULE.
  - Bộ nhớ trên 60% làm chậm thả NIW.
  - Máy trả rồi có thể bị MEMRULE tăng lại.
  
  Vì vậy (a) chỉ là mức trần, không cộng thẳng vào giờ máy của P1 được.
- **(b) = 0** vì không có lần tăng nào phần IW < 80%. Nếu có, con số đó cũng chỉ là mức trần: bộ nhớ vẫn > 80% nên luật sẽ đòi tăng lại ở lần xét sau.
- **Rủi ro ở Bloom lát A giờ 13–14:** (a) tiết kiệm 17,8 + 3,6 = 21,4 giờ từ 20 máy thêm trong hai giờ này. Đây cũng là nơi 86% request Bloom IW-N quá hạn của P1 (mục 2), nên trả sớm ở đây đánh đổi trực tiếp với ràng buộc đã trượt.
- **Theo giờ thêm máy:** xem `giam_gio_may_uoc_tinh_theo_gio.csv`. Phần lớn (a) đến từ máy thêm ở giờ 1, 6, 13, 17 (lát A) và giờ 1, 5, 12, 13 (lát B).

## 4. So với `admit_paced`

Đối chiếu theo đúng giao thức GĐ3 (`SO_SANH_ADMIT_P1.md`; luật kết luận ghi trước khi chạy). `admit_paced` (`group4/feature/tuan_dat`, commit `ed2c487`) chạy từ worktree riêng `E:/SageServe_wt_admit` (không sửa code nhóm trưởng) trên 6 bài lát A/B × seed 0/1/2, so với 6 bài Reactive GĐ3 đã có.

**Giờ máy ngày đầu (trung bình 3 seed, và từng seed) và số giờ P95 > 10 s:**

| Lát | Phương án | Giờ máy TB 3 seed | Từng seed (s0 / s1 / s2) | NIW quá hạn 24 h | Số giờ P95 > 10 s (gộp IW; theo mô hình) | Kết quả 6/6 cặp |
|---|---|---:|---|---:|---|---|
| A | `admit_paced` | **1.540,17** | 1.543,75 / 1.537,00 / 1.539,75 | 0 | s0: 0, s1: **1** (Bloom h17: 45,88 s), s2: 0 | 2/3 (trượt s1) |
| A | `P1` | **1.522,00** | 1.522,25 / 1.522,25 / 1.521,50 | 0 | 0 / 0 / 0 | 2/3 (trượt s1) |
| A | `Reactive` | **1.694,33** | 1.693,50 / 1.699,75 / 1.689,75 | 0 | 0 / 0 / 0 | — |
| A | `LT-UA gốc` (s0) | **1.481,75** | 1.481,75 / — / — | 0 | **3** gộp IW (Bloom 3: h13/14/17; Llama-2 1: h7) | — |
| B | `admit_paced` | **1.463,00** | 1.464,00 / 1.455,75 / 1.469,25 | 0 | 0 / 0 / 0 | 3/3 |
| B | `P1` | **1.447,67** | 1.459,50 / 1.434,50 / 1.449,00 | 0 | 0 / 0 / 0 | 3/3 |
| B | `Reactive` | **1.632,08** | 1.630,00 / 1.641,75 / 1.624,50 | 0 | 0 / 0 / 0 | — |
| B | `LT-UA gốc` (s0) | **1.422,75** | 1.422,75 / — / — | 0 | **4** gộp IW (Bloom 1: h13; Llama-2 4: h7/9/12/14) | — |

**P95 IW và tỷ lệ vi phạm IW từng mô hình (trung bình 3 seed; `LT-UA gốc` chỉ seed 0):**

| Lát | Mô hình | `admit_paced` P95 / Vi phạm | `P1` P95 / Vi phạm | `Reactive` P95 / Vi phạm | `LT-UA gốc` P95 / Vi phạm |
|---|---|---:|---:|---:|---:|
| A | Bloom-176B (IW-N) | 4,181 s / **0,0942%** | 4,561 s / **0,0405%** | 4,314 s / **0,0094%** | 35,531 s / **4,0047%** |
| A | Llama-2-70B (toàn IW) | 2,440 s / **6,172%** | 2,616 s / **7,116%** | 2,561 s / **7,186%** | 2,840 s / **7,461%** |
| A | Llama-3.1-8B (toàn IW) | 1,360 s / 0% | 1,360 s / 0% | 1,360 s / 0% | 1,361 s / 0% |
| A | Llama-3.2-3B (toàn IW) | 1,152 s / 0% | 1,152 s / 0% | 1,153 s / 0% | 1,153 s / 0% |
| B | Bloom-176B (IW-N) | 3,860 s / **0,0002%** | 4,100 s / **0,0098%** | 3,959 s / **0,0012%** | 4,651 s / **0,0614%** |
| B | Llama-2-70B (toàn IW) | 2,463 s / **6,304%** | 2,560 s / **6,968%** | 2,565 s / **7,222%** | 3,124 s / **8,550%** |
| B | Llama-3.1-8B (toàn IW) | 1,400 s / 0% | 1,400 s / 0% | 1,400 s / 0% | 1,401 s / 0% |
| B | Llama-3.2-3B (toàn IW) | 1,158 s / 0% | 1,157 s / 0% | 1,159 s / 0% | 1,158 s / 0% |

**Kết luận theo luật đã ghi trước (`SO_SANH_ADMIT_P1.md` mục 2):**
- `admit_paced` đạt **5/6 cặp** `TIEU_CHI_GD3`, **bằng** `P1` (**5/6 cặp**; cùng trượt lát A seed 1 ở ràng buộc Bloom IW-N: `0,2814%` vs `0,0584%`, giới hạn `0,0510%`).
- Giờ máy trung bình ngày đầu của `admit_paced` **cao hơn** `P1` ở cả hai lát (lát A `1.540,17 > 1.522,00` giờ; lát B `1.463,00 > 1.447,67` giờ).
- Vì vậy theo luật đã ghi trước, **`admit_paced` không thắng `P1`**.
