# D37b (nháp, ghi 21/11/2026 TRƯỚC khi đo; chưa vào DECISIONS, chưa sửa code Optimizer)

**Bối cảnh:**
- D37 (gapRel 1e-4) đạt 5/5 trên 5 bài ban đầu.
- Đo thêm trên bench (`MilpLongTermAllocation`, 10 lượt) thì có bài vượt 33 s: lượt 4 mất 41,7 s, lượt 7 mất 135 s.
- Người dùng yêu cầu đo lại 10 bài trên `Optimizer` (lớp mô phỏng gọi). Nếu < 10/10 bài ≤ 33 s thì thử hai hướng dưới. **Tiêu chí D37 không đổi.**

## (a) Tách theo mô hình

**Cơ sở (code `optimizer.py`, worktree w9, dòng 161–196):**
- `lb_{x}`, `pos_{x}`: theo từng (i, j, k).
- `local_{i}_{j}`: dung lượng mô hình i tại vùng j.
- `global_{i}`: tổng theo j của mô hình i.
- Mục tiêu: Σ_{i,j,k} α[k]·δ + σ[i][k]·pos, tức tổng các số hạng riêng của từng i.

Không có ràng buộc nào nối biến của hai mô hình khác nhau (không có giới hạn GPU chung). Vì vậy bài gộp tách được thành l bài con độc lập: tối ưu bài gộp = tổng tối ưu các bài con.

**Cách làm:** với mỗi mô hình i, giải `Optimizer(1, r, g, [θ_i], α, [σ_i], ε)` với n_i, ρ_i, peak_i và cùng bộ giải (CBC, gapRel 1e-4); ghép δ lại.

**Tiêu chí (đặt trước):**
- (a1) 20×20×5: 10/10 bài xong ≤ 33 s, tính cả 20 bài con của mỗi bài.
- (a2) Tổng mục tiêu lệch ≤ 0,01% so với cận tốt nhất đã biết của bài gộp.
- (a3) δ trùng hệt `Optimizer` hiện tại (bài gộp, gapRel 1e-4) trên 24 bài thật lt_ua v2.1 và 10 bài bench 4×3×1.
- Đạt cả (a1)–(a3) thì đề xuất (a).
- Trượt (a3) vì nghiệm tối ưu khác nhau mà cùng chi phí: ghi rõ, **không chọn** (a), vì đổi kết quả mô phỏng.

## (b) gapRel + timeLimit 300 s (lưới an toàn, không phải cách chính)

**Thiết kế:** `PULP_CBC_CMD(msg=0, gapRel=1e-4, timeLimit=300)`. Hết giờ mà có nghiệm khả thi thì dùng nghiệm tốt nhất và ghi gap/trạng thái vào log; không có nghiệm thì giữ δ = 0 như hiện nay.

**Cần kiểm trước:** khi chạm `timeLimit`, PuLP 2.9 trả `status`/`sol_status` gì. `Optimizer` hiện chỉ nhận `status == "Optimal"`.

**Tiêu chí:**
- (b1) Bài không chạm 300 s: δ trùng hệt cấu hình chỉ có gapRel.
- (b2) Bài chạm 300 s: vẫn trả nghiệm khả thi (n + δ thỏa mọi ràng buộc) và log có gap.
- Không dùng (b) để đạt mốc 33 s. Mốc 33 s đánh giá bằng (a) hoặc D37.

**Đề xuất:** ưu tiên (a) nếu đạt; (b) chỉ làm lưới an toàn. Chưa sửa code Optimizer cho tới khi người dùng duyệt.

---

## Kết quả (21/11, sau khi đo; tiêu chí ở trên giữ nguyên)

**(a) trượt nên không chọn.**
- (a1): 20×20×5 có 7/8 bài quá 360 s; chỉ bài 5 xong (40,1 s).
- (a3): chi phí trùng 24/24 bài thật, nhưng δ chỉ trùng 18/24 bài thật và 1/10 bench 4×3×1.
- Dừng sớm lượt 9–10 vì (a) đã trượt a1 và a3 (lệnh người dùng).

**(b) chọn.**
- Mọi bài ở mục 1 (`Optimizer`, gapRel) xong < 300 s, nên timeLimit không kích hoạt; kết quả trùng mục 1: **luôn dừng ≤ 300 s; 9/10 bài 20×20×5 ≤ 33 s** (lâu nhất 117,9 s). Không chạy lại 10 bài (người dùng duyệt).
- (b1): δ trùng bản chỉ gapRel 34/34 (`ket_qua_b1.jsonl`).
- (b2): lượt 10 với timeLimit 5 s dừng ở 5,2 s, có nghiệm khả thi, log ghi gap 0,0165%.

**Đề xuất riêng (chưa áp, chờ người dùng):** chưa có. (a3) đòi δ trùng hệt để không đổi kết quả mô phỏng; khi nhiều nghiệm cùng chi phí thì tiêu chí này loại mọi cách giải khác CBC. Nếu sau này muốn đổi bộ giải thì cần một tiêu chí khác, ví dụ "cùng chi phí và chênh instance-giờ mô phỏng ≤ x%". Phải ghi trước khi đo.
