# Tiêu chí chấm phần tối ưu thêm (hoang_an), ghi trước khi chạy

Ghi ngày 05/12/2026, trước mọi bài mô phỏng của phần này. Theo luật 1 của CLAUDE.md: không sửa tiêu chí, trace hay tham số sau khi thấy số. Muốn đảo một mục thì phải có bằng chứng định lượng mới và ghi lại ở cuối file.

Nhánh `feature/hoang_an_caitien` tách từ `group4/feature/tuan_dat` (33ab54d). Remote `origin` của máy này là repo gốc shashwatj07/SageServe, không có nhánh `feature/tuan_dat`.

## 1. Mục tiêu

Tổng giờ máy nhỏ nhất, cộng 4 mô hình và 3 vùng. Dùng quy ước T48b như lead: `analyze_s4.analyze(d, skip_hours=1)`. Với mỗi mô hình, lấy số instance lớn nhất trong từng ô 15 phút, cộng lại rồi chia 4. Bỏ giờ khởi động (thời điểm < 3600 s) và giữ ô 24:00.

## 2. Ràng buộc theo từng mô hình

Mỗi mô hình m (Bloom, Llama-2, Llama-3.1, Llama-3.2) được so với Reactive cùng ngày, cùng seed 0:

1. TTFT P95 IW: `P95_m ≤ 1,10 × P95_Reactive,m + δ_m`.
2. Vi phạm SLA IW, tính bằng điểm phần trăm: `miss_m ≤ miss_Reactive,m + d_m`.
3. NIW còn chờ cuối ngày: `pending_m ≤ pending_Reactive,m + n_m`.

Cách tính các chỉ số:

- P95 và tỉ lệ vi phạm lấy từ các request IW đã hoàn tất, tức `iw_ttft_p95` và `iw_sla_miss_%` của analyze_s4. Một request vi phạm khi TTFT trừ 1 giây định tuyến lớn hơn SLA của chính request đó.
- `pending_m` = số NIW của mô hình m trong trace của ngày − `niw_done` của m. `niw_done` là số NIW đã hoàn tất trước 86.400 s. Đây là định nghĩa `niw_pending_at_end` của lead, `analyze_holdout.py`, áp cho từng mô hình.

## 3. Dung sai d, n, δ (từ D48, không chạy mới)

**Cách tính.** Với mỗi mô hình, dung sai = max − min của chỉ số tương ứng giữa 5 seed (0–4) của Reactive trong D48:

- δ_m dùng `iw_ttft_p95`, đơn vị giây;
- d_m dùng `iw_sla_miss_%`, đơn vị điểm %;
- n_m dùng `pending_m`, đơn vị request.

Nguồn số liệu:

- Seed 0 ở `E:/SageServe_results_t48b/t48b_bac2/reactive/seed0`.
- Seed 1–4 ở `D:/SageServe_results/t48b_seed_nhieu/t48b_bac2/reactive/seed{1..4}`.
- Trace là thứ Ba `composed_day_3regions_v2`.
- Script tính: `hoang_an/d48_nhieu.py`, chạy qua `experiments/chay_phan_tich.py`.

**Phương án bị loại.** Không lấy khoảng lớn nhất qua mọi chiến lược (Reactive, LT-I, LT-U, LT-UA). Dao động của LT-UA gồm cả biến động do chính sách cấp máy, nên dùng nó sẽ nới ràng buộc cho đúng những phương án đang được chấm. Khoảng dao động của LT-UA chỉ ghi để tham khảo.

**Giới hạn.** Dao động đo trên thứ Ba nhưng áp cho cả thứ Tư và thứ Năm.

**Sát ngưỡng.** Phương án có P95 nằm trong khoảng `[1,10 × P95_Reactive,m − δ_m ; 1,10 × P95_Reactive,m + δ_m]` được đánh dấu "sát ngưỡng", để giai đoạn 2 chạy thêm seed. Dấu này không đổi kết quả đạt/trượt.

Số tính được (điền sau khi chạy script, trước bài mô phỏng đầu tiên):

| Mô hình | δ (s) | d (điểm %) | n (request) | Tham khảo LT-UA: P95 / miss / pending |
|---|---:|---:|---:|---|
| Bloom | 0,018405 | 0,028893 | 5 | 0,041533 / 0,169529 / 7 |
| Llama-2 | 0,013927 | 0,107295 | 1 | 1,507279 / 0,146646 / 233 |
| Llama-3.1 | 0,001029 | 0 | 0 | 0,000926 / 0 / 0 |
| Llama-3.2 | 0,001462 | 0 | 0 | 0,002338 / 0 / 0 |

Số đầy đủ ở `E:/SageServe_results_caitien/_phan_tich/d48_theo_seed.csv` và `d48_dao_dong.csv`, chạy ngày 05/12/2026 qua chay_phan_tich: RSS đỉnh 1,55 GB, RAM máy cao nhất 51,4%.

Đối chiếu: Reactive seed 0 có tổng 1808,00 giờ máy và P95 Llama-2 2,601 s, trùng số lead ghi cho thứ Ba. Trace thứ Ba có 116.651 NIW cho mỗi mô hình.

## 4. Chấm

- **Đạt một ngày:** cả 4 mô hình thỏa đủ 3 ràng buộc so với Reactive của ngày đó.
- **Ứng viên:** đạt trên cả 3 ngày thiết kế (thứ Ba, thứ Tư, thứ Năm). Ngày nào thiếu số thì phương án không được tính là ứng viên.
- **Tốt nhất:** ứng viên có tổng giờ máy cộng 3 ngày nhỏ nhất. Reactive là mốc so sánh, không phải ứng viên.
- **Ngày kiểm cuối:** thứ Sáu, giờ [0, 24) của tuần v2. Chỉ chạy 1 lần cho ứng viên cuối, sau khi được duyệt. Lead ghi chú rằng tuần v2 có lấp một phần IW-N của thứ Sáu và thứ Bảy bằng request của ngày khác.

## 5. Phương án và cấu hình

Mọi bài dùng seed 0, 86.400 s, cùng lệnh nền với `run_holdout.run` của lead.

| Tên | Cấu hình |
|---|---|
| Reactive | `long_term_scaling=False` |
| LT-UA gốc (`none`) | `global_arbiter=milp` (peak_correction=none) |
| sustained | `global_arbiter=milp_sustained`: quantile, q 0,95, lịch sử 24 h, ≥ 2 mẫu, đỉnh 10 phút, Bloom 0,5 |
| trend_pressure | `global_arbiter=milp_adaptive` + `controller.regions.{0,1,2}.arbiter=adaptive_pressure` |
| sustained_l2 (mới) | `global_arbiter=milp_sustained_l2` + `controller.regions.{0,1,2}.arbiter=pressure_release` |
| rising (mới) | `global_arbiter=milp_rising` |

Các phương án bloom_half và quantile của lead, thứ Ba/Tư/Năm nếu có, được đưa vào bảng nhưng không chạy thêm.

**sustained_l2.**

- Giống sustained, nhưng `peak_margin_scale.bloom-176b = 0`; Llama giữ 1.
- Thêm luật trả máy khi bộ nhớ thấp của `AdaptivePressure`, chỉ phần trả máy.
  - "Thừa": không có instance đang chờ, ready > min_instances, và `util·ready/(ready−1) < 0,55`.
  - Thừa liên tục ≥ 600 s và ILP không đòi giảm (delta ≥ 0) thì trả 1 máy.
  - Áp cho Bloom và Llama-2, như `adaptive.MODELS`.
- Bỏ nhánh tăng máy khi bộ nhớ > 80%. Bỏ phần dự báo xu hướng (`AdaptiveForecast`).
- Class mới `PressureRelease`, không sửa `AdaptivePressure`.

**rising.**

- Tham số như sustained: q 0,95, đỉnh 10 phút, lịch sử 24 h, ≥ 2 mẫu, Bloom 0,5. Không có luật trả máy. Chỉ khác sustained ở luật sau, nên đo riêng được tác dụng của luật.
- Giờ bắt đầu ở phút s ≥ 60 được gọi là "tăng" khi trung bình theo phút của dự báo ARIMA cho [s, s+60) lớn hơn trung bình theo phút của token IW quan sát trong [s−60, s).
  - Theo vùng: dùng chuỗi của vùng đó. Toàn cụm: cộng các vùng rồi mới lấy trung bình.
  - Dự báo dùng đúng chuỗi mà ILP dùng: đã điền 0 cho đủ 60 phút, trước khi cộng biên.
  - Nhãn quyết định ngay lúc cấp máy, chỉ từ số đã có.
- Chỉ giờ "tăng" mới được cộng biên. Giờ không tăng dùng đỉnh ARIMA thô.
- Lịch sử sai số chỉ nhận sai số của các giờ đã được gắn nhãn "tăng".

## 6. Kiểm tái lập trước khi tin số mới

- Trace thứ Năm cắt bằng `pilot.prepare` (giờ 144–168) phải có SHA-256 bằng `776dced7…0654216`, số lead ghi trong `sustained_results/README.md`.
- Reactive thứ Năm chạy lại phải trùng từng số theo mô hình với dòng `reactive` của `sustained_results/thursday/holdout_models.csv`, sai lệch ≤ 1e-9.
- Không trùng thì dừng và gắn nhãn theo luật 3.
- Lead thay đổi code giữa các lần chạy, nên bài này cũng kiểm rằng code hiện tại giữ nguyên hành vi Reactive.

## 7. Thực thi

- Code của mọi bài cố định ở một commit trước bài đầu. Không sửa worktree khi còn bài đang chạy.
- Kết quả thô ở `E:/SageServe_results_caitien/<ngày>/<phương án>`, ngoài repo.
- Sau mỗi bài chỉ giữ:
  - `summary/`, `memory/`, `global_router/`, `detailed/` (để `compare_runs.py` dùng);
  - `simulator.csv`, `ilp_peak_log.csv`, `.hydra/`, `sage_env.txt`, log;
  - xóa `arbiters/`, `region_routers/`, `request_nodes/`, `schedulers/`, `server.csv`;
  - ghi dung lượng thực tế.
- Ghi thời gian chạy (wall clock) và RSS đỉnh của từng bài. Khi chạy 2 bài song song, thời gian là thời gian thực lúc chạy song song.
