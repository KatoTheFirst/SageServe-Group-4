# Tiêu chí chấm giai đoạn 2 (hoang_an): bản đề xuất, chờ duyệt

Ghi ngày 05/12/2026, trước mọi bài của ứng viên GĐ2 (P1, P2). Kết quả chấm GĐ1 theo `TIEU_CHI.md` giữ nguyên, không chấm lại bằng file này.

**Công khai:** người viết đã thấy số GĐ1. Chưa có số nào của P1 và P2. Mức d_N và k chọn theo nguyên tắc nêu ở mục 3, không theo phương án GĐ1 nào đạt hay trượt. Khi nhóm trưởng chọn mức, ghi lựa chọn vào mục 7 rồi mới chạy P1 và P2.

## 1. Mục tiêu

Như GĐ1: tổng giờ máy nhỏ nhất, quy ước T48b (`analyze_s4`, `skip_hours=1`).

## 2. Ràng buộc theo từng mô hình, so với Reactive cùng ngày, seed 0

| Mô hình | TTFT P95 IW | Vi phạm SLA IW | NIW |
|---|---|---|---|
| Bloom | ≤ 1,10 × Reactive + δ (như GĐ1) | **tầng IW-N** ≤ Reactive + d_N; tầng IW-F chỉ ghi để tham khảo | xong tới cuối ngày ≥ Reactive − k |
| Llama-2, Llama-3.1, Llama-3.2 | ≤ 1,10 × Reactive + δ (như GĐ1) | toàn bộ IW ≤ Reactive + d (như GĐ1) | xong tới cuối ngày ≥ Reactive − k |

- δ và d giữ số GĐ1, tức max − min giữa 5 seed Reactive D48 (`TIEU_CHI.md` mục 3).
- Sát ngưỡng P95 đánh dấu như GĐ1.

**Vì sao Bloom chấm tầng IW-N, không chấm IW-F**

- Reactive trượt 32,7–33,7% request IW-F của Bloom ở cả 3 ngày (thứ Ba 33,71%, thứ Năm 32,67%; thứ Tư lấy từ bài Reactive mới). Năm seed của D48 nằm trong khoảng 33,65–33,71%.
- SLA IW-F là TTFT 1 s. Ở Reactive thứ Năm, tỉ lệ trượt IW-F của Bloom theo độ dài prompt như sau (trung vị TTFT tính sau khi trừ 1 s định tuyến):

  | Prompt (token) | Trượt | Trung vị TTFT |
  |---|---:|---:|
  | < 1.000 | 1,5% | 0,23 s |
  | 1.000–2.000 | 1,7% | 0,48 s |
  | 2.000–4.000 | 41,8% | 0,94 s |
  | ≥ 4.000 | 100% | 2,91 s |

  Tỉ lệ trượt do thời gian prefill của prompt dài quyết định, có đủ máy cũng không tránh được. Thêm máy không kéo xuống được.
- Các phương án GĐ1 trượt SLA Bloom chủ yếu ở IW-F. Dung sai GĐ1 (0,029 điểm %) nhỏ hơn cả dao động IW-F giữa 5 seed Reactive (0,058 điểm %). Cách chấm GĐ1 vì thế chủ yếu đo nhiễu của tầng mà chính sách cấp máy khó tác động.
- IW-N (SLA 60 s) mới phản ánh thiếu máy: hàng đợi dài đẩy TTFT lên hàng chục giây.

**Ghi chú về chỉ số NIW**

- "Xong đúng hạn tới cuối ngày" = số NIW của mô hình có `completion_time ≤ 86.400` và `response_time ≤ 86.400`.
- Mọi request đều đến từ giây 0 trở đi, nên xong trước 86.400 s thì cũng xong trong 24 giờ. Chỉ số này vì thế bằng đúng `niw_done` của GĐ1; đã kiểm trên 10 bài D48, khớp từng số.
- Hai bài cùng ngày có cùng số NIW đến, nên "xong ≥ Reactive − k" tương đương "còn chờ ≤ Reactive còn chờ + k". Điểm khác GĐ1 chỉ nằm ở giá trị k.

## 3. Đề xuất d_N và k (nhóm trưởng chọn một mức cho mỗi tham số)

Số đo từ 5 seed D48 thứ Ba (`E:/SageServe_results_caitien/_phan_tich/d48_tang_dao_dong.csv`):

| Chỉ số | Reactive: min – max (khoảng) | LT-UA, tham khảo: khoảng |
|---|---|---|
| Vi phạm IW-N của Bloom (%) | 0,0012 – 0,0049 (0,0037) | 0,0402 |
| Vi phạm IW-F của Bloom (%) | 33,648 – 33,706 (0,058) | 0,299 |
| NIW xong, Bloom | 116.495 – 116.500 (5) | 7 |
| NIW xong, Llama-2 | 116.650 – 116.651 (1) | 233 |
| NIW xong, Llama-3.1 / Llama-3.2 | không đổi (0) | 0 |

**Mức 1: theo nhiễu Reactive, cùng nguyên tắc với GĐ1**

- d_N = 0,0037 điểm %. Trên khoảng 328.000 request IW-N Bloom mỗi ngày, mức này bằng khoảng 12 request.
- k = khoảng dao động theo mô hình: Bloom 5, Llama-2 1, Llama-3.1 0, Llama-3.2 0. Trùng với n của GĐ1.
- Ưu điểm: nhất quán với GĐ1, không đưa vào ngưỡng chủ quan.
- Nhược điểm: rất chặt, chỉ chừa đúng nhiễu seed của Reactive. Mọi phương án có ILP gần như chắc chắn dao động hơn Reactive (ở LT-UA, khoảng IW-N rộng gấp 11 lần, NIW Llama-2 rộng gấp 233 lần). Mức này có thể loại phương án vì nhiễu của chính nó, không vì chất lượng kém hơn thật.

**Mức 2: ngưỡng nghiệp vụ cố định, không phụ thuộc số đã thấy**

- d_N = 0,1 điểm %: cho thêm tối đa 1 trên 1.000 request IW-N trượt SLA 60 s so với Reactive.
- k = 0,1% số NIW đến của mô hình trong ngày: thứ Ba 116 request mỗi mô hình (116.651 NIW đến), thứ Tư và thứ Năm 78 (78.276 NIW đến); làm tròn xuống. Cho thêm tối đa 1 trên 1.000 job NIW chưa xong lúc hết ngày; những job này vẫn còn hạn 24 giờ.
- Ưu điểm: đủ rộng để phủ nhiễu seed của chính sách có ILP (LT-UA: 0,04 điểm % và 233 request ở thứ Ba), mà vẫn bắt được sự cố thật. Ở thứ Tư, sự cố giờ 12 của LT-UA gốc để lại 3.571 NIW Bloom chưa xong, và IW-N Bloom trượt cỡ 1–2%.
- Nhược điểm: 0,1% là con số chọn theo quy ước làm tròn, không có cơ sở đo đạc.

**Lưu ý:** k Mức 2 ở thứ Ba (116) nhỏ hơn khoảng dao động NIW Llama-2 của LT-UA (233). Tức là ngay cả LT-UA gốc cũng có thể trượt NIW Llama-2 chỉ vì nhiễu seed.

## 4. Chấm

- **Đạt một ngày:** cả 4 mô hình thỏa mọi ràng buộc ở mục 2.
- **Ứng viên:** đạt cả thứ Ba, thứ Tư và thứ Năm. Tốt nhất là ứng viên có tổng giờ máy 3 ngày nhỏ nhất.
- **Đề xuất thêm, chờ duyệt:** ứng viên phải có tổng giờ máy 3 ngày nhỏ hơn Reactive (5.259,25). Nếu không, phương án không đạt mục tiêu tiết kiệm.
- **Thứ Sáu:** chỉ chạy cho ứng viên đạt cả 3 ngày, mỗi ứng viên 1 lần.
- **Phương án được chấm:** P1, P2, và các phương án GĐ1 có số thô theo tầng, gồm mọi bài mới GĐ1, Reactive thứ Tư mới, Reactive và LT-UA gốc thứ Ba của D48 seed 0. Các dòng chỉ có trong CSV của lead (bloom_half, quantile, fixed, trend; sustained thứ Ba và thứ Năm; LT-UA gốc thứ Năm; trend_pressure thứ Ba) không có số theo tầng của Bloom, nên ghi "không chấm được". Muốn chấm thì phải chạy lại, và phải xin duyệt trước.
- **Mốc Reactive thứ Tư:** lấy từ bài mới chạy 05/12. Trước khi dùng, phải trùng số với dòng `reactive` trong `wednesday_results/holdout_models.csv` (sai lệch ≤ 1e-9). Không trùng thì dừng và gắn nhãn theo luật 3.

## 5. Ứng viên GĐ2 (mặc định tắt, có test, ghi log từng lần co giãn kèm lý do)

Class mới `MemoryRules` (arbiter vùng) dùng luật bộ nhớ của `AdaptivePressure`, áp cho Bloom và Llama-2 (`adaptive.MODELS`), giữ nguyên ngưỡng:

- **Tăng:** bộ nhớ > 80%, ILP không còn phần tăng (δ ≤ 0), không có máy đang khởi động, hết cooldown → thêm 1 máy.
- **Trả:** thừa liên tục ≥ 600 s và δ ≥ 0 → trả 1 máy. Định nghĩa "thừa" như GĐ1: không có máy đang khởi động, ready > min_instances, `util·ready/(ready−1) < 0,55`.
- **Còn lại:** chuyển cho LT-UA gốc (`GlobalArbiterARIMAChecking.scale`).
- **Log:** mỗi lần luật tăng hoặc trả kích hoạt, ghi dòng `MEMRULE,<giây>,<vùng>,<mô hình>,<up|down>,<lý do>,<bộ nhớ>,<ready>,<pending>,<δ>`. Đếm được số lần mỗi luật kích hoạt theo giờ.
- `AdaptivePressure` và `PressureRelease` không sửa.

| Ứng viên | Cấu hình |
|---|---|
| P1 | `global_arbiter=milp` (peak_correction=none: LT-UA gốc, không biên, không xu hướng) + `controller.regions.{0,1,2}.arbiter=memory_rules` |
| P2 | `global_arbiter=milp_sustained_l2` (như sustained_l2 GĐ1) + `controller.regions.{0,1,2}.arbiter=memory_rules` |

- P1 khác trend_pressure GĐ1 ở chỗ bỏ hẳn phần hiệu chỉnh dự báo theo xu hướng (`AdaptiveForecast`).
- P2 khác sustained_l2 GĐ1 ở chỗ thêm luật tăng máy.

## 6. Thực thi

- Code P1 và P2 cùng test cố định ở một commit trước bài đầu. Chạy lại test cũ, chỉ chạy khi tất cả qua.
- 6 bài: P1 và P2, mỗi bài trên thứ Ba, Tư, Năm, seed 0. Chạy song song tối đa 3 bài, RAM < 70%.
- Kết quả thô ở `E:/SageServe_results_caitien/<ngày>/{p1,p2}`, dọn file như GĐ1. Giữ `.stdout` cho tới khi đã đếm xong `MEMRULE`.
- Trace trong worktree giờ là bản chép thật (đã gỡ link ngày 05/12); kiểm sha256 trước và sau.

## 7. Lựa chọn của nhóm trưởng: nhóm trưởng duyệt 05/12/2026

Điền trước khi chạy P1 và P2. Mục này thay chỗ hai mức đề xuất ở mục 3 và ghi đè lên đề xuất ở mục 2 và mục 4 nếu khác nhau.

1. **Bloom:** chấm vi phạm SLA ở tầng IW-N. Tầng IW-F chỉ ghi để tham khảo.
2. **Dung sai:** lấy khoảng dao động (max − min) của **LT-UA** qua 5 seed D48 thứ Ba, theo từng mô hình. Nhóm trưởng không chọn Mức 1 hay Mức 2.
3. **P95 từng mô hình:** như GĐ1, tức `≤ 1,10 × Reactive + δ`, với δ lấy từ khoảng dao động của Reactive.
4. **Thêm ràng buộc:** tổng giờ máy 3 ngày phải nhỏ hơn Reactive (5.259,25).
5. **Dòng chỉ có trong CSV của lead:** ghi "không chấm theo GĐ2", chỉ so giờ máy và P95, không chạy lại.

Số áp dụng, lấy từ `E:/SageServe_results_caitien/_phan_tich/d48_dao_dong.csv` và `d48_tang_dao_dong.csv`, dòng `lt_ua`:

| Mô hình | δ P95 (s), từ Reactive như GĐ1 | Dung sai vi phạm SLA (điểm %), từ LT-UA | k: NIW xong tới cuối ngày (request), từ LT-UA |
|---|---:|---:|---:|
| Bloom | 0,018405 | d_N tầng IW-N = 0,040245 | 7 |
| Llama-2 | 0,013927 | toàn bộ IW: 0,146646 | 233 |
| Llama-3.1 | 0,001029 | toàn bộ IW: 0 | 0 |
| Llama-3.2 | 0,001462 | toàn bộ IW: 0 | 0 |

**Ràng buộc từng mô hình, so với Reactive cùng ngày, seed 0:**

- `P95_m ≤ 1,10 × P95_R,m + δ_m`
- Bloom: `miss_IW-N ≤ R_IW-N + d_N`. Các mô hình Llama: `miss_IW ≤ R_IW + d_m`.
- `NIW xong_m ≥ R_m − k_m`

**Chấm:**

- **Đạt một ngày:** cả 4 mô hình thỏa đủ 3 ràng buộc.
- **Ứng viên:** đạt cả thứ Ba, Tư, Năm và có tổng giờ máy 3 ngày < 5.259,25.
- **Tốt nhất:** ứng viên có tổng giờ máy 3 ngày nhỏ nhất.
- **Thứ Sáu:** chạy 1 lần cho mỗi ứng viên.

Chương trình chấm dùng số không làm tròn, đọc thẳng từ hai file CSV trên. d_N = 0,040245374830786…, lấy từ `d48_tang_theo_seed.csv`.
