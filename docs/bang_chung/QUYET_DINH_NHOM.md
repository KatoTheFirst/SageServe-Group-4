# Hai việc nhóm cần quyết (5/11/2026)

Số đo trên code `main` hiện tại, dữ liệu v2, 3 giờ cao điểm (12–15h), 3 vùng, 4 LLM. Luật đọc số được ghi trước khi chạy (D29): lệch ≥ 1% giờ máy, hoặc ≥ 10% độ trễ, hoặc đổi kết luận thì tính là **đáng kể**. Tài liệu chỉ báo số, không chọn hộ nhóm.

## 1. Thời gian chờ 15 giây giữa hai lần co giãn (patch T24)

- **Vấn đề:** code hiện tại tính lại 15 giây chờ sau **mọi lần kiểm**, kể cả khi không thêm hay bớt máy. Vì vậy hệ thống có thể phản ứng chậm hơn bài báo tới 15 giây.
- **Bài báo §7.1:** "with a cooldown period of 15s between scaling events" (15 giây giữa hai lần **co giãn**).
- **Lựa chọn:** (a) giữ như hiện tại; (b) chỉ tính lại 15 giây khi số máy thật sự đổi, theo đúng chữ bài báo.
- **Ảnh hưởng đo được nếu chọn (b):**
  - Reactive: giờ máy Llama-2 +1,04%, tổng 4 LLM +4,83%. Số lần lấy lại máy spot của Llama-2 tăng từ 8 lên 14; bật tắt qua lại tăng từ 0 lên 6 lần.
  - LT-UA: giờ máy Llama-2 −2,38%.
  - Độ trễ đổi dưới 4%.
  - Theo luật: **đáng kể** (giờ máy lệch ≥ 1%), nhưng kết luận "LT tiết kiệm hơn Reactive" vẫn giữ.
- **Chi phí nếu chọn (b):**
  - Chạy lại toàn bộ thí nghiệm trong RESULTS.md, khoảng 11,5 giờ máy.
  - Số §4 (Siloed và Unified) dùng Reactive nên có thể đổi. Kéo theo phải sửa bảng §4 của T23, T25, T30 (Tuần 5–6).
- **Rủi ro nếu giữ (a):** báo cáo phải ghi rõ cooldown của nhóm khác chữ bài báo.

## 2. Cách đo năng lực một máy θ (T29)

- **Vấn đề:**
  - θ của Đức đo bằng request **tự sinh**: mọi request 512 token vào, 128 ra, đến đều, chỉ loại tương tác nhanh (IW-F), trên code `a0d7757` + patch T24.
  - θ của repo (D9) đo bằng `benchmark_theta.py` trên **request lấy từ dữ liệu v2, giờ 8**, ngưỡng độ trễ theo Table 1 của bài báo.
  - Kết quả với Bloom: θ của Đức 2022,4 token/giây/máy, gấp 5,2 lần θ repo (386,42).
- **Độ dài request thật trong dữ liệu v2, giờ 8** (Bloom / Llama-2):
  - input trung vị 1519 / 1380 token, P90 4751 / 4428;
  - output trung vị 432 / 544, P90 4096 / 4096;
  - tức là dài hơn nhiều so với 512 / 128.
- **Thử tách nguyên nhân:** giữ nguyên cách đo của Đức, chỉ thay sang request lấy từ dữ liệu v2, thì θ Bloom còn **82,13**. Vậy chênh lệch chủ yếu đến từ **độ dài request**, không phải từ cách đo.
- **Bài báo:**
  - §2.1: "defined as input TPS achieved at a target latency … Bloom-176B … 50–177 TPS … on 8× Nvidia A100 GPUs".
  - §5: "We assign values to θi,k by benchmarking model i on GPU k, αk using publicly available GPU VM costs".
- **Lựa chọn:** (a) giữ θ repo; (b) dùng θ của Đức; (c) đo lại θ bằng script của Đức nhưng với request lấy từ dữ liệu.
- **Ảnh hưởng đo được nếu chọn (b):**
  - ILP đặt mục tiêu chỉ còn 0,30 lần số máy (cả ngày).
  - LT-UA tốn ít giờ máy hơn: Llama-2 −19,6%, tổng −25,9%.
  - Nhưng độ trễ P95 của Bloom tăng từ 6,10 lên **1026 giây**, vi phạm SLA tăng từ 20,1% lên 52,2%.
  - Theo luật: **đáng kể**.
- **Chi phí:**
  - (b) hoặc (c): chạy lại mọi thí nghiệm có LT (phần lớn RESULTS.md). Số Tuần 5–6 không đổi, vì §4 và các con số dự báo không dùng θ.
  - (c): thêm khoảng 1 giờ đo.
- **Rủi ro:** (b) cấp thiếu máy nặng. (a) không dùng kết quả T29, và α của repo (10, tương đối) vẫn khác chữ §5 (giá VM công khai).

## Tổ hợp (giờ máy LT-UA so với A, cùng dữ liệu 3 giờ)

| | Giữ θ repo | Dùng θ T29 |
|---|---|---|
| **Giữ cooldown** | A: như hiện tại (LT-UA tiết kiệm 12,95% Llama-2 so với Reactive) | C: LT-UA −19,6% Llama-2, nhưng Bloom TTFT P95 1026 s |
| **Đổi cooldown** | B: Reactive +1,04% / +4,83%, LT-UA −2,38% Llama-2; phải chạy lại toàn bộ | D: như C; LT-I sụp (TTFT P95 4587–6580 s, vi phạm khoảng 98%) |

*Nguồn: `D:/SageServe_results/quyet_dinh/` (`bang_2c.csv`, `ilp_offline/`, `scripts/`); nguồn θ ở `docs/bang_chung/KIEM_TRA_tuan6.md`, mục "T29: nguồn gốc θ"; luật đo D29 ở `DECISIONS_D29_truoc_khi_chay.md`.*
