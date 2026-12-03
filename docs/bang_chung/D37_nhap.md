# D37 (nháp, ghi 18/11/2026 TRƯỚC khi đo; ban đầu đặt số D36, đổi thành D37 ngày 21/11 vì D36 trong DECISIONS đã dùng cho T39 của Đoàn Việt Đức)

**Bối cảnh.** D34 (10/11) giữ nguyên bộ giải (`PULP_CBC_CMD(msg=0)`, không giới hạn thời gian/khoảng cách) vì bài báo không nêu bộ giải. Thầy góp ý: ILP cỡ (l, r, g) = (20, 20, 5) chưa xong sau 21 phút, trong khi bài báo báo 33 s → yêu cầu sửa. Đề xuất thay D34.

**Tiêu chí chọn (đặt trước khi có số):**
- (a) Cỡ 20×20×5: xong ≤ 33 s (mốc bài báo §5) ở ≥ 4/5 lần.
- (b) Mục tiêu lệch ≤ 0,01% so với cận tốt nhất đã biết.
- (c) Cỡ 4×3×1: δ trùng hệt nghiệm hiện tại trên 24 bài toán thật (log bài v2.1 lt_ua, đủ 24 giờ) và trên bench 4×3×1.
- (d) Trong các cách thỏa (a)(b)(c), chọn cách thay đổi ít nhất.

**Cách đo (cố định trước):**
- Code: worktree `E:/SageServe_wt_ilp` ghim ở group4/main 714b73d; gọi `optimizer.Optimizer.solve` như thư viện. Đổi bộ giải bằng cách thay tên `optimizer.PULP_CBC_CMD` trong tiến trình thử (không sửa file).
- "5 lần" cỡ 20×20×5 = 5 bài toán liên tiếp theo cách sinh của `bench_ilp.py`: `random.seed(0)`, θ, α, σ, ε = 0,9 như bench, rồi 5 lượt rút n, ρ_peak, peak_global (lượt 1 là bài của kiểm T35 trong D34). Cỡ 4×3×1 sinh cùng cách.
- Mỗi lần giải chạy trong một tiến trình con riêng, giới hạn ngoài 360 s (quá thì giết cả cây tiến trình, ghi "không xong"). Thời gian = thời gian thực của `solve()` (cả ghi/đọc file của PuLP). Chạy tuần tự, một bài một lúc.
- "Xong" = `solve()` trả trạng thái Optimal (với cách có gapRel: Optimal trong khoảng cách đó) trong giới hạn.
- "Cận tốt nhất đã biết" của mỗi bài toán = cận dưới lớn nhất mà bất kỳ lần chạy nào báo được (cận đối ngẫu của HiGHS; nghiệm tối ưu chứng minh được nếu có). Lệch = (mục tiêu − cận) / |cận|.
- (c): so δ (định dạng δ[vùng][mô hình][GPU]) của cách thử với δ của `Optimizer` hiện tại (CBC mặc định) giải lại cùng bài; với 24 bài thật so thêm với δ ghi trong `run.log` ("ILP forecast at time …"). θ, α, σ, ε lấy như `global_arbiter.py` main: θ = 60 × theta_tps_v2, α = 10, σ = 10 × 600/3600, ε = 0,9; n là "Current allocation" ghi cùng giờ (đổi về [mô hình][vùng][GPU]).
- Phiên bản: PuLP 2.9.0 (CBC đi kèm), highspy 1.16.0 (pip, 18/11), Python 3.11.17.
