# C. θ: nguồn gốc 177, đơn vị, quy đổi, đề xuất đo (D42, chỉ điều tra, 26/11/2026)

## 1. Bài báo
- §2.1 (trang 5): "Tokens per Second (TPS), the sum of input and output tokens processed per second forms the key throughput capacity metric, and we focus on input TPS that a model instance can serve. The VM type and model type will determine the instance's performance, defined as input TPS achieved at a target latency [25]. E.g. Llama2-70B [41] and Bloom-176B [7] models can achieve Q1–Q3 performance of 68–293 TPS and 50–177 TPS respectively on 8× Nvidia A100 GPUs; this improves to 95–522 TPS and 82–397 TPS respectively with 8×H100 GPUs."
- §2.1 (trang 5): "Each VM is exclusively to one LLM instance."
- §5 (trang 12), Bảng 2: "θ_{i×k} [float] l×g: TPS provided by model i on GPU k". Cuối §5: "We assign values to θ_{i,k} by benchmarking model i on GPU k".
- §5 (trang 12): "We use tools like the SplitWise simulator [35] to estimate the latency for serving requests at a certain request rate to ensure we meet the SLA".
- §7.1: mô phỏng dựng trên Splitwise, profile Bloom-176B, Llama3.1-8B, Llama3.2-3B, Llama2-70B trên **H100-80GB**; Phụ lục A có chạy cụm A100.
- [25] = Helix (Mei et al. 2024, arXiv 2406.01566), được trích cho định nghĩa "input TPS achieved at a target latency"; câu chứa 50–177 không ghi nguồn đo, không nêu độ trễ mục tiêu, không nêu Q1–Q3 lấy trên phân bố nào (khả dĩ là phân bố kích thước request; bài báo không nói).
- 177 = **cận trên Q3 của Bloom-176B trên 8× A100**; đơn vị **TPS đầu vào của một instance (= 1 VM 8 GPU)**. (Số 177,5×10⁴ TPS ở §4 trang 9 là TPS trung bình của tải NIW, không liên quan.)

## 2. Repo
- `benchmark_theta.py` (D7, D9, T29): θ = TPS đầu vào mỗi instance ở độ trễ mục tiêu. 1 vùng, **6 instance cố định** (2 deployment × 3), không co giãn; request IW lấy mẫu có hoàn lại từ trace (θ v2: `composed`, giờ 8, D9), Poisson; thang tải 100 × 1,25^k TPS/instance + 10 bước mịn; θ = điểm TTFT P95 IW cắt mục tiêu (nội suy log). **Mục tiêu = TTFT P95 của Unified ở Table 1** (Bloom 12,9 s, Llama-2 34,5 s, Llama-3.x 1 s), không phải SLA §2.2.
- Không đo bằng request 512/128: 512/128 chỉ là một điểm lưới của bảng hiệu năng; θ đo trên phân bố prompt/output của trace v2.
- Phần cứng mô phỏng: `dgx-a100`, `tensor_parallelism: 8` → 1 instance = 8× A100, cùng đơn vị với 177.
- `data/perf_model_4models.csv`: dòng Llama-2 và Bloom lấy từ `data/perf_model.csv` của commit đầu repo SageServe upstream (635bcbd, Shashwat Jaiswal; repo kế thừa Splitwise), trùng 1260/1260 dòng (1256 dòng trùng từng byte, 4 dòng chỉ lệch chữ số cuối của `prompt_time`, lệch tương đối ≤ 3e-16; đính chính 01/12/2026, trước đó ghi sai "1616/1620, 4 dòng khác ở cột công suất", xem NHOM_A.md mục 1a). **Llama-3.1-8B và Llama-3.2-3B không phải số đo**: bằng Llama-2 nhân hằng số (8B: prefill ×0,25, decode ×0,3; 3B: ×0,1 và ×0,15), thêm ở 5bc0fc8 (25/10). Không có ghi chú nguồn cho hệ số.

## 3. Quy đổi (cùng đơn vị: TPS đầu vào / instance 8× A100)
| Mô hình | θ repo v2 | Bài báo Q1–Q3 | repo / Q3 | repo / Q1 |
|---|---:|---|---:|---:|
| Bloom-176B | 386,42 | 50–177 | 2,18× | 7,7× |
| Llama-2-70B | 976,26 | 68–293 | 3,33× | 14,4× |
Không cần đổi đơn vị (cả hai là TPS đầu vào mỗi instance 8 GPU A100); lệch còn 2,2–3,3× so cận trên, 7,7–14× so cận dưới. Nguồn lệch khả dĩ (chưa tách): mục tiêu độ trễ (repo dùng P95 quan sát ở Table 1: 12,9 / 34,5 s), phân bố request (trace v2: prompt dài, output ngắn), bảng hiệu năng Splitwise.

## 4. Hạn chế: bảng hiệu năng Llama-3.x là Llama-2 × hằng số
- Nguồn: `data/perf_model.csv` của commit đầu repo SageServe upstream (635bcbd, Shashwat Jaiswal, 13/10/2025) chỉ có `bloom-176b` và `llama2-70b` (3 loại phần cứng). Các dòng `llama3.1-8b`, `llama3.2-3b` (và bí danh C, D) được thêm vào `data/perf_model_4models.csv` ở commit 5bc0fc8 (acw, 25/10/2026), không có ghi chú nguồn.
- Kiểm số (26/11, so từng dòng cùng khóa prompt/batch/token/phần cứng): `llama3.1-8b` = `llama2-70b` × 0,25 (prompt_time) và × 0,3 (token_time); `llama3.2-3b` = × 0,1 và × 0,15; `e2e_time` giữ nguyên ×1. Tỉ số là hằng số ở mọi dòng → không phải số đo.
- Hệ quả: θ của Llama-3.x (4145,95 / 16940,66) và mọi độ trễ Llama-3.x trong mô phỏng dựa trên giả định tỉ lệ này. Bài báo §7.1 nói đã profile Llama3.1-8B, Llama3.2-3B trên H100-80GB nhưng không công bố bảng. Ghi là hạn chế (loại C/D); kết luận chính của repo dựa trên Llama-2 và Bloom (số đo Splitwise).

## 5. Đề xuất đo θ (CHƯA chạy): 3 định nghĩa thay thế
Chung cho (a), (b): sửa tối thiểu `benchmark_theta.py` bằng cờ mới (mặc định giữ cách cũ); **1 instance** 8× A100 ("the instance's performance", §2.1); request IW lấy mẫu từ trace v2 `composed` giờ 8 như D9; Poisson; thang tải cố định 100 × 1,25^k TPS/instance + 10 bước mịn; seed cố định; một vòng, không chỉnh thang sau khi xem số. (a) và (b) tính từ **cùng một loạt bài** (ghi thêm độ dài hàng đợi theo thời gian), nên chi phí không cộng dồn.

| | Định nghĩa | Lý do / nguồn | Số bài, thời gian ước | Rủi ro |
|---|---|---|---|---|
| (a) | θ = TPS đầu vào/instance lớn nhất mà TTFT P95 của request **IW-N** ≤ 60 s | §2.1 "input TPS achieved at a target latency"; §2.2 "< 1 min for IW-N at the 95th percentile (P95)": mục tiêu là SLA bài báo nêu, không phải số quan sát | Khoảng 20–30 mức × 4 mô hình ≈ 80–120 bài ngắn (80 phút mô phỏng, 1 instance). Ước thô **30–60 s/bài** (suy từ T48: 1 ngày `lt` khoảng 1600 s; bài θ có vài nghìn request) → 1–2 giờ chạy tuần tự, khoảng 20–30 phút nếu song song 4–6. Chưa đo, đề xuất đo thử 1 mức trước | Bỏ qua IW-F: Bloom có TTFT P95 khoảng 3 s ngay ở tải 100 TPS (curve v2_a100_h8), nên SLA 1 s của IW-F không đạt ở mức nào; (a) chấp nhận vi phạm IW-F. Điểm cắt 60 s nằm ở đoạn dốc (hàng đợi bùng), nên θ(a) ≈ điểm bão hòa và có thể ≥ θ repo, tức xa 177 hơn |
| (b) | θ = TPS lớn nhất mà hàng đợi **không tăng mãi** trong cửa sổ đo: số request trong hệ thống ở nửa sau cửa sổ đến không có xu hướng tăng (độ dốc hồi quy ≤ 0, hoặc tăng ≤ 5% so đầu nửa sau) VÀ ≥ 99% request đến trong cửa sổ xong trước khi hết thời gian xả | Công suất thông lượng (ρ < 1) theo lý thuyết hàng đợi; §2.1 "TPS … forms the key throughput capacity metric"; §5 Bảng 2 "θ: TPS provided by model i on GPU k" | Dùng chung loạt bài với (a): 0 bài thêm | Không có mục tiêu độ trễ nên trái chữ "at a target latency"; ILP lập kế hoạch ở sát 100% công suất nên độ trễ có thể rất xấu; ngưỡng "không tăng" phải chốt trước (chốt ở trên) |
| (c) | Giữ θ repo hiện tại (D30): điểm TTFT P95 IW cắt P95 quan sát của Table 1 (Bloom 12,9 s, Llama-2 34,5 s), 6 instance | D7, D9, D30: đã dùng cho mọi số T48; đo theo §2.1 với mục tiêu lấy từ Table 1 | 0 bài, 0 giờ | Mục tiêu là kết quả quan sát, không phải SLA nêu trong bài báo (loại C, D30); lệch cận trên bài báo 2,2–3,3×; Llama-3.x dựa trên bảng hiệu năng nhân hằng số (mục 4) |

Tuỳ chọn thêm cho (a): hai biến thể theo tứ phân vị độ dài prompt (Q1, Q3) để so với dải "Q1–Q3" của bài báo; gấp 3 số bài (khoảng 240–360).

**Tiêu chí chọn (ghi TRƯỚC khi đo, cũng ghi vào nháp D42):**
1. Mục tiêu độ trễ phải là con số bài báo nêu thành SLA (§2.2), không phải kết quả quan sát: (a) đạt; (b) không có mục tiêu độ trễ; (c) dùng số quan sát của Table 1.
2. θ phải xác định được (hữu hạn, > 0) cho cả 4 mô hình trên trace v2 với thang tải đã chốt.
3. Không chọn theo việc θ gần 177 hay theo kết quả tiết kiệm. Số đo chỉ dùng để kiểm điều kiện 2.
4. (a) đạt 1 và 2 thì đề xuất (a) làm θ chính, kèm đủ phép chạy lại mọi kết quả (nhóm quyết có chạy lại không). (a) trượt 2 ở mô hình nào thì giữ (c) và báo (a) như phụ lục nếu–thì (như D32). (b) chỉ báo làm cận trên tham khảo, không chọn làm θ chính.
5. Một vòng duy nhất, không thử mức hay ngưỡng khác sau khi xem số.
