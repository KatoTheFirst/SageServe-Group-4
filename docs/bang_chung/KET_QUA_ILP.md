# ILP cỡ lớn 20×20×5: thử cách làm bộ giải xong kịp (18/11/2026)

**Người thực hiện:** Vũ Hoàng Ân (chạy thử bằng Claude Code). **Chỉ là thử nghiệm:** chưa sửa code repo. `optimizer.py`, `long_term_allocation.py` và `global_arbiter.py` giữ nguyên, vì Tuấn Đạt đang sửa các file này.

## 1. Vấn đề

Mỗi giờ, SageServe giải một bài toán tối ưu nguyên (ILP, §5 bài báo) để quyết định thêm hay bớt bao nhiêu instance cho từng mô hình, vùng và loại GPU. Bài báo báo thời gian giải là 1,41 s ở cỡ 4 mô hình × 3 vùng × 1 GPU, và **33 s ở cỡ 20 × 20 × 5**.

Bộ giải hiện tại là CBC mặc định qua PuLP. Ở cỡ nhỏ 4×3×1 (cỡ mô phỏng của nhóm), nó giải trong khoảng 0,03 s. Ở cỡ 20×20×5 thì **không xong sau 6 phút**: kiểm tuần 7 (D34) đã để chạy 21 phút mà vẫn chưa xong.

Nguyên nhân: CBC tìm được nghiệm rất tốt gần như ngay lập tức, nhưng rồi mất rất lâu để **chứng minh** rằng không còn nghiệm nào tốt hơn. Với bài toán phân bổ giờ tới, phần chứng minh đó gần như vô ích: nghiệm tìm được đã cách tối ưu chưa tới 0,01%.

## 2. Tiêu chí chọn (ghi trước khi đo, nháp D37: `_lam_viec/D37_nhap.md`)

- (a) Cỡ 20×20×5 xong trong ≤ 33 s ở ít nhất 4/5 lần.
- (b) Mục tiêu lệch ≤ 0,01% so với cận tốt nhất đã biết.
- (c) Cỡ 4×3×1 cho **đúng y** nghiệm δ như bộ giải hiện tại, kiểm trên 24 bài toán thật (24 giờ của bài v2.1 lt_ua) và 5 bài bench. Như vậy kết quả mô phỏng hiện có không đổi.
- (d) Trong các cách đạt (a), (b), (c), chọn cách thay đổi ít nhất.

## 3. Các cách đã thử

| Cách | Ý nghĩa |
|---|---|
| CBC mặc định | Bộ giải hiện tại: chạy đến khi chứng minh được tối ưu tuyệt đối |
| **CBC + gapRel = 1e-4** | Như trên, nhưng dừng khi chắc chắn nghiệm cách tối ưu ≤ 0,01% |
| HiGHS mặc định | Bộ giải HiGHS 1.16.0 (`pip install highspy`), gọi qua PuLP. Ngưỡng dừng mặc định của HiGHS đã là 0,01%, nên "mặc định" và "gapRel = 1e-4" thực chất là cùng một cấu hình |
| HiGHS + gapRel = 1e-4 | Như trên, đặt ngưỡng tường minh |
| CBC + nghiệm khởi đầu | Giải bài toán nới lỏng (bỏ yêu cầu số nguyên), làm tròn lên để có nghiệm khả thi, rồi đưa nghiệm đó cho CBC làm điểm xuất phát |

**Cách đo:** mỗi lần giải chạy trong một tiến trình riêng, quá 360 s thì dừng. Các lần chạy nối tiếp nhau trên laptop nhóm (12 luồng). Các bài 20×20×5 sinh theo cách của `bench_ilp.py` (seed 0, lấy 5 lượt liên tiếp). Mọi lần giải đều gọi `Optimizer` của main 714b73d, chỉ thay bộ giải.

## 4. Kết quả

### Cỡ 20×20×5 (5 bài)

| Cách | Xong ≤ 33 s | Thời gian trung vị | Lâu nhất | Lệch lớn nhất so với cận |
|---|---:|---:|---:|---:|
| CBC mặc định (hiện tại) | **0/5** | > 360 s | > 360 s | – (không xong) |
| **CBC + gapRel 1e-4** | **5/5** | 2,75 s | 30,47 s | 0,0100% (đạt sát ngưỡng) |
| HiGHS mặc định | 5/5 | 8,40 s | 11,08 s | 0,0073% |
| HiGHS + gapRel 1e-4 | 5/5 | 8,47 s | 11,48 s | 0,0073% |
| CBC + nghiệm khởi đầu | **0/5** | > 360 s | > 360 s | – (không xong) |

Mục tiêu (chi phí, càng âm càng tốt) của từng bài:

| Bài | 1 | 2 | 3 | 4 | 5 |
|---|---:|---:|---:|---:|---:|
| CBC + gapRel 1e-4 | −604.173,33 | −610.063,33 | −612.168,33 | −613.663,33 | −616.663,33 |
| HiGHS | −604.200,00 | −610.090,00 | −612.195,00 | −613.680,00 | −616.690,00 |
| Cận tốt nhất đã biết | −604.218,65 | −610.124,14 | −612.226,67 | −613.724,70 | −616.720,00 |

"Cận" là con số mà không nghiệm nào có thể tốt hơn; mỗi bài lấy cận chặt nhất mà CBC hoặc HiGHS báo về. Hai bộ giải chênh nhau chỉ 17–27 đơn vị trên khoảng 600 nghìn.

### Cỡ 4×3×1: nghiệm có giữ nguyên không (tiêu chí c)

| Cách | Bench 4×3×1: δ trùng | 24 bài thật: δ trùng bộ giải hiện tại | Mục tiêu trùng | Thời gian lâu nhất |
|---|---:|---:|---:|---:|
| CBC mặc định (hiện tại) | 5/5 | 24/24 (và trùng log v2.1 24/24) | 29/29 | 0,033 s |
| **CBC + gapRel 1e-4** | **5/5** | **24/24** | 29/29 | 0,030 s |
| HiGHS (cả hai cấu hình) | **0/5** | **19/24** | 29/29 | 0,023 s |
| CBC + nghiệm khởi đầu | 5/5 | 24/24 | 29/29 | 0,053 s |

HiGHS cho **cùng chi phí** nhưng **chọn một nghiệm δ khác** ở 10/29 bài: bài toán có nhiều nghiệm tối ưu bằng nhau, và mỗi bộ giải chọn một nghiệm. Nếu đổi sang HiGHS, mô phỏng sẽ thêm hoặc bớt instance ở vùng khác so với trước, nên số trong RESULTS.md sẽ đổi.

## 5. Kết luận theo tiêu chí

| Cách | (a) | (b) | (c) | Thay đổi |
|---|:-:|:-:|:-:|---|
| CBC mặc định | ✗ | – | ✓ | – |
| **CBC + gapRel 1e-4** | ✓ (5/5) | ✓ (0,0100%) | ✓ | **1 tham số, không thêm thư viện** |
| HiGHS | ✓ (5/5) | ✓ | ✗ (19/24, 0/5) | Thêm `highspy` vào requirements và đổi bộ giải |
| CBC + nghiệm khởi đầu | ✗ | – | ✓ | Khoảng 15 dòng |

**Đề xuất: CBC + gapRel = 1e-4.** Đây là cách duy nhất đạt cả (a), (b) và (c), và cũng là thay đổi nhỏ nhất.

Lưu ý khi dùng:
- **Thời gian sát mốc.** Bài 4 mất 30,5 s so với mốc 33 s. Máy chậm hơn hoặc bài khó hơn có thể vượt mốc. Nếu cần chắc chắn cỡ lớn luôn xong, có thể đặt thêm `timeLimit`; nhưng khi chạm giới hạn thời gian, PuLP có thể trả trạng thái khác "Optimal" và `Optimizer` sẽ giữ δ = 0. Cần quyết riêng nếu muốn làm vậy.
- **(b) đạt sát ngưỡng là đương nhiên.** CBC dừng ngay khi khoảng cách tới cận của chính nó ≤ 0,01%, nên độ lệch luôn ≤ 0,01%. Bài 4 lệch 0,00999955%.
- **HiGHS nhanh và ổn định hơn** (8–11 s, nghiệm tốt hơn một chút). Nếu sau này nhóm chấp nhận chạy lại mọi thí nghiệm (δ có thể đổi), HiGHS là lựa chọn đáng cân nhắc.

### Diff đề xuất (CHƯA áp; người sửa: Tuấn Đạt)

```diff
--- a/optimizer.py
+++ b/optimizer.py
@@ def solve(...)
         # ── Giải ──────────────────────────────────────────────────
-        status = prob.solve(PULP_CBC_CMD(msg=0))
+        # D37: dừng khi nghiệm cách tối ưu ≤ 0,01% (20×20×5: CBC mặc định > 6 phút, có ngưỡng ≤ 31 s; 4×3×1 δ không đổi)
+        status = prob.solve(PULP_CBC_CMD(msg=0, gapRel=1e-4))
```

- **Thư viện:** không thêm vào `requirements`. Tham số `gapRel` có sẵn trong PuLP 2.9.0.
- **`long_term_allocation.py`:** có cùng dòng `PULP_CBC_CMD(msg=0)`. Mô phỏng không dùng file này (global_arbiter gọi `Optimizer`), nhưng `bench_ilp.py` thì có, nên nếu giữ file thì sửa cùng.
- **`bench_ilp.py`:** nên thêm cỡ (20, 20, 5) để đo được mốc 33 s của bài báo.
- **Kiểm sau khi áp:** `compare_runs` một bài lt_ua so với v2.1 phải ra TRÙNG (24/24 bài thật ở trên đã cho thấy δ không đổi).

## 6. Ý tưởng chưa làm (2d)

- **Tách theo mô hình.** Mọi ràng buộc chỉ nối các biến của cùng một mô hình, vì ràng buộc vùng và ràng buộc toàn cục đều tính riêng cho mô hình i. Vì vậy bài 20×20×5 thực chất là 20 bài nhỏ độc lập, mỗi bài 20 vùng × 5 GPU, và giải từng bài cho cùng chi phí tối ưu. Cách này có thể nhanh hơn nhiều, nhưng khi có nhiều nghiệm bằng nhau thì δ có thể đổi, nên phải kiểm lại tiêu chí (c).
- **Để `d_pos` là biến liên tục thay vì biến nguyên.** Vì δ nguyên và σ > 0, tại nghiệm tối ưu `d_pos = max(δ, 0)` tự nhiên đã là số nguyên. Cách này giảm một nửa số biến nguyên mà không đổi tối ưu; cũng phải kiểm lại (c).
- **Khử đối xứng.** Không thấy đối xứng rõ ràng: các loại GPU có chi phí khác nhau, các vùng có đỉnh tải khác nhau. Nhiều nghiệm bằng nhau đến từ việc có thể dồn tải sang vùng khác (ε = 0,9), không phải từ các biến đối xứng nhau. Chưa có cách khử đơn giản.

## 7. Ghi chú và tệp

- Không có số từ bài bị cắt ngang nào được dùng làm kết quả. Lần chạy HiGHS với gap = 0, để lấy cận tham chiếu, đã quá 360 s ở bài 1, nên tôi dừng 4 bài còn lại (không thu được gì thêm). Cận trong bảng lấy từ các lần chạy đã xong.
- Đã cài `highspy` 1.16.0 vào môi trường `sim` để thử; không đưa vào `requirements`.
- Tệp: `_lam_viec/giai_mot.py` (giải 1 bài), `chay.py` (chạy tất cả), `phan_tich.py` (bảng), `ket_qua.jsonl` (số thô, 171 lần giải), `chay.out`. Code ghim ở worktree `E:/SageServe_wt_ilp` (main 714b73d).
