# So sánh `admit_paced` và `P1` theo chuẩn GĐ3

Ghi ngày 07/12/2026 **trước khi chạy** mọi bài mô phỏng `admit_paced` của GĐ3. Các phần 1 và 2 dưới đây cố định mô tả kỹ thuật, giao thức chạy và **luật kết luận trước khi chạy**; phần 3 và 4 sẽ được điền sau khi chạy đủ 6 bài `admit_paced` (lát A, B × seed 0, 1, 2).

## 1. Tóm tắt `admit_paced` và so sánh với `P1`

### 1.1 Cấu tạo của `admit_paced` (`group4/feature/tuan_dat`, commit `ed2c487`)

- **Nền (`queue_pressure`):** chạy trên LT-UA gốc (`peak_correction=none`, `epsilon=0.9`, `ltua.ratio_mode=e`, dự báo ARIMA offline) kết hợp hai thay đổi ở cấp vùng:
  1. **Định tuyến nội vùng (`QueueRouter` — `experiments/peak_correction/queue_router.py`):** thay `RoundRobin` ở cả 3 vùng × 4 mô hình. Với mỗi request, chọn deployment đang phục vụ (`capacity > 0`, `app.instances` khác rỗng) có `min(instance.sched_pending_tokens)` nhỏ nhất; nếu hòa, ưu tiên tỷ lệ bộ nhớ `app.get_memory() / app.get_max_memory()` thấp hơn (rồi `app.application_id`).
  2. **Co giãn theo bộ nhớ (`AdaptivePressure` — `experiments/peak_correction/adaptive.py`):** **có** co giãn theo bộ nhớ, kế thừa `GlobalArbiterARIMAChecking`, áp cho `MODELS = ("bloom-176b", "llama2-70b")`:
     - *Tăng máy:* khi không có máy đang khởi động (`not pending`), hết cooldown (`_can_scale`), bộ nhớ endpoint `> 0.8` (80%) và ILP không còn phần tăng (`delta <= 0`) → `_scale_up`.
     - *Trả máy:* khi `not pending`, `ready > model_endpoint.min_instances`, dự kiến bộ nhớ sau khi bỏ 1 máy `utilization * ready / (ready - 1) < 0.55` liên tục `>= 600 s`, hết cooldown và ILP không đòi giảm (`delta >= 0`) → `_scale_down`.
     - Các mô hình còn lại (`llama3.1-8b`, `llama3.2-3b`) và các trường hợp còn lại gọi `super().scale()` (LT-UA gốc).
- **Cơ chế `admit_paced` (`BatchAdmissionRouter` — `experiments/peak_correction/batch_admission.py`, `configs/global_router/batch_admission.yaml`):** kế thừa `ProbabilisticRouter`, `admission_mode="paced"`:
  - **Phạm vi:** chỉ xét đầu hàng đợi NIW (`sim.opp["bloom-176b"]`) của mô hình `bloom-176b`.
  - **Nhịp xét:** hàm `batch_tick` chạy mỗi 1 s mô phỏng, nhưng ở mode `paced` chỉ gọi `release_waiting` khi `now % 3 == 0` (mỗi **3 giây** mô phỏng). Ghi log tổng số lượt chuyển mỗi 3.600 s.
  - **Điều kiện vùng nguồn:** request đầu hàng đợi NIW Bloom của vùng có `arrival_timestamp <= now - 30` (đã chờ ít nhất **30 s**) và mức sử dụng bộ nhớ endpoint Bloom tại vùng đó `>= 0.60` (từ **60%**, ngưỡng mà `feed_async` ngừng nhận NIW tại chỗ). Các vùng nguồn đủ điều kiện được xét theo thứ tự ưu tiên request đầu hàng cũ hơn trước.
  - **Điều kiện vùng đích:** khác vùng nguồn (`target != origin`), nằm trong `request.region_priority`, chưa nhận request nào trong lượt xét hiện tại (`target not in used`), có endpoint Bloom hoạt động, bộ nhớ `< 0.50` (**dưới 50%**), và chưa có request Bloom tại chỗ sẵn sàng trong `sim.opp` hoặc `sim.batch_prod` (`arrival_timestamp <= now`). Bỏ qua nếu `no_reroute=True`.
  - **Giới hạn mỗi lượt:** tối đa **1 request mỗi vùng nguồn** và **1 request mỗi vùng đích** trong một lần xét.
  - **Độ trễ:** `popleft()` khỏi `sim.opp["bloom-176b"][origin]`, tăng `simulator.async_count += 1`, và lên lịch `request_arrival(request, region_id=target)` sau `inter_region_delay()` (90% trong `[0, 0.5]` s, 8% trong `(0.5, 1.0]` s, 2% trong `(1.0, 2.5]` s).
- **Cửa sổ và seed đã kiểm trong `BAO_CAO_ADMIT_PACED.md`:**
  - Trace `composed_day_3regions_v2` (thứ Ba — ngày thiết kế), mô phỏng **4 giờ cao điểm 17:00–21:00**: giờ 17:00–18:00 khởi động, chấm **3 giờ 18:00–21:00** (261.957 IW, 58.608 NIW, trong đó 14.668 NIW Bloom).
  - Đã kiểm trên **seed 0 và seed 1**. Nhịp 3 s được chọn sau khi xem kết quả nhịp 1 s (`admit_remote`) trên chính cửa sổ này (bằng chứng sàng lọc, chưa kiểm cả ngày 24 h / 48 h hay trên cửa sổ độc lập).

### 1.2 So với `P1` (`feature/hoang_an_caitien`, commit `f15d951` / `d5f765a`)

- **Điểm giống:**
  - Cùng dùng nền LT-UA gốc (`peak_correction=none`, `epsilon=0.9`, `ltua.ratio_mode=e`, dự báo ARIMA offline).
  - Cùng dùng bộ luật co giãn theo bộ nhớ giống hệt nhau về tham số và mô hình áp dụng (`bloom-176b`, `llama2-70b`; tăng khi `util > 80%`, `not pending`, `delta <= 0`; trả khi `util * ready / (ready - 1) < 55%` liên tục `>= 600 s`, `not pending`, `delta >= 0`). Cả `MemoryRules` (`FLOOR = 2`) và `AdaptivePressure` (`model_endpoint.min_instances`, mặc định `MIN_DEPLOYMENT_INSTANCES = 2`) đều có sàn 2 instance.
- **Điểm khác:**
  1. *Log kiểm toán:* `MemoryRules` của P1 ghi thêm dòng `MEMRULE,...` (kèm `up_fail`), còn `AdaptivePressure` không ghi `MEMRULE`.
  2. *Định tuyến nội vùng:* `P1` giữ nguyên `RoundRobin`; `admit_paced` dùng `QueueRouter` cho cả 3 vùng × 4 mô hình (xét `min(sched_pending_tokens)` rồi đến `memory_util`).
  3. *Điều phối NIW liên vùng:* `P1` giữ nguyên `ProbabilisticRouter` (NIW nằm tại vùng ưu tiên đầu đến khi bộ nhớ `< 60%`); `admit_paced` dùng `BatchAdmissionRouter(admission_mode="paced")` chuyển chủ động NIW Bloom sang vùng `< 50%` mỗi 3 s (và chạy `batch_tick` mỗi 1 s).

## 2. Luật kết luận (ghi trước khi chạy)

Chấm 6 cặp của `admit_paced` (lát A: giờ 72–120, chấm thứ Hai; lát B: giờ 0–48, chấm thứ Sáu; seed 0, 1, 2) theo nguyên văn `TIEU_CHI_GD3.md`, so với 6 bài Reactive GĐ3 đã có cùng lát và cùng seed (P1 đã đạt **5/6 cặp**, trượt lát A seed 1 ở ràng buộc Bloom IW-N).

**Quy tắc quyết định:**
- `admit_paced` **"thắng"** khi:
  1. **Đạt nhiều cặp `TIEU_CHI_GD3` hơn P1** (tức đạt `6/6` cặp vì P1 đạt `5/6`), **HOẶC**
  2. **Bằng số cặp đạt với P1** (cùng `5/6` cặp) **mà giờ máy trung bình ngày đầu thấp hơn P1 ở cả 2 lát** (lát A `< 1.522,00` giờ và lát B `< 1.447,67` giờ).
- **Ngược lại thì không thắng.**

## 3. Bảng so sánh theo chuẩn GĐ3

Nguồn số liệu: 20 lượt chạy trong `E:/SageServe_results_caitien/gd3` (`admit_paced` × 6 mới chạy từ worktree `E:/SageServe_wt_admit` tại `ed2c487`; `P1` × 6, `Reactive` × 6, `LT-UA gốc` × 2 đã có từ GĐ3). Script tổng hợp: `E:/SageServe_Chuyên đề TT&MMT/output/Tuần 12/cai_tien/so_sanh_admit_p1.py` → `ket_qua_so_sanh_admit/`.

### 3.1 Tổng quan ngày đầu (giờ máy và độ trễ vỡ)

| Lát | Phương án | Giờ máy TB 3 seed | Từng seed (s0 / s1 / s2) | Tiết kiệm vs Reactive | NIW quá hạn 24 h | Số giờ P95 > 10 s (gộp IW; theo mô hình) | Đạt `TIEU_CHI_GD3` |
|---|---|---:|---|---:|---:|---|---|
| A (thứ Hai) | `admit_paced` | **1.540,17** | 1.543,75 / 1.537,00 / 1.539,75 | −9,1% (−8,8% đến −9,6%) | 0 | s0: 0, s1: **1** (Bloom h17: 45,88 s), s2: 0 | **2/3** (trượt s1) |
| A (thứ Hai) | `P1` | **1.522,00** | 1.522,25 / 1.522,25 / 1.521,50 | −10,2% (−10,0% đến −10,4%) | 0 | 0 / 0 / 0 | **2/3** (trượt s1) |
| A (thứ Hai) | `Reactive` | **1.694,33** | 1.693,50 / 1.699,75 / 1.689,75 | mốc | 0 | 0 / 0 / 0 | — |
| A (thứ Hai) | `LT-UA gốc` (s0) | **1.481,75** | 1.481,75 / — / — | −12,5% (s0) | 0 | **3** gộp IW (Bloom 3: h13/14/17; Llama-2 1: h7) | — |
| B (thứ Sáu) | `admit_paced` | **1.463,00** | 1.464,00 / 1.455,75 / 1.469,25 | −10,4% (−9,6% đến −11,3%) | 0 | 0 / 0 / 0 | **3/3** |
| B (thứ Sáu) | `P1` | **1.447,67** | 1.459,50 / 1.434,50 / 1.449,00 | −11,3% (−10,5% đến −12,6%) | 0 | 0 / 0 / 0 | **3/3** |
| B (thứ Sáu) | `Reactive` | **1.632,08** | 1.630,00 / 1.641,75 / 1.624,50 | mốc | 0 | 0 / 0 / 0 | — |
| B (thứ Sáu) | `LT-UA gốc` (s0) | **1.422,75** | 1.422,75 / — / — | −12,7% (s0) | 0 | **4** gộp IW (Bloom 1: h13; Llama-2 4: h7/9/12/14) | — |

### 3.2 Chỉ số IW theo từng mô hình (trung bình 3 seed; `LT-UA gốc` chỉ seed 0)

| Lát | Mô hình | `admit_paced` P95 (s) / Vi phạm (%) | `P1` P95 (s) / Vi phạm (%) | `Reactive` P95 (s) / Vi phạm (%) | `LT-UA gốc` P95 (s) / Vi phạm (%) |
|---|---|---:|---:|---:|---:|
| A | Bloom-176B (IW-N) | 4,181 / **0,0942%** | 4,561 / **0,0405%** | 4,314 / **0,0094%** | 35,531 / **4,0047%** |
| A | Llama-2-70B (toàn IW) | 2,440 / **6,172%** | 2,616 / **7,116%** | 2,561 / **7,186%** | 2,840 / **7,461%** |
| A | Llama-3.1-8B (toàn IW) | 1,360 / 0% | 1,360 / 0% | 1,360 / 0% | 1,361 / 0% |
| A | Llama-3.2-3B (toàn IW) | 1,152 / 0% | 1,152 / 0% | 1,153 / 0% | 1,153 / 0% |
| B | Bloom-176B (IW-N) | 3,860 / **0,0002%** | 4,100 / **0,0098%** | 3,959 / **0,0012%** | 4,651 / **0,0614%** |
| B | Llama-2-70B (toàn IW) | 2,463 / **6,304%** | 2,560 / **6,968%** | 2,565 / **7,222%** | 3,124 / **8,550%** |
| B | Llama-3.1-8B (toàn IW) | 1,400 / 0% | 1,400 / 0% | 1,400 / 0% | 1,401 / 0% |
| B | Llama-3.2-3B (toàn IW) | 1,158 / 0% | 1,157 / 0% | 1,159 / 0% | 1,158 / 0% |

Chi tiết Bloom IW-N từng seed ở lát A (giới hạn `Reactive + d_N`, với `d_N = 0,040245` điểm %):
- Seed 0 (giới hạn `0,0466%`): `admit_paced` `0,0010%` (đạt) | `P1` `0,0349%` (đạt) | `Reactive` `0,0064%`.
- Seed 1 (giới hạn `0,0510%`): `admit_paced` **`0,2814%` (trượt)** | `P1` **`0,0584%` (trượt)** | `Reactive` `0,0107%`.
- Seed 2 (giới hạn `0,0513%`): `admit_paced` `0,0003%` (đạt) | `P1` `0,0282%` (đạt) | `Reactive` `0,0111%`.

### 3.3 Chấm 6/6 cặp theo `TIEU_CHI_GD3.md`

| Lát | Seed | `admit_paced` (Giờ máy / P95 / Vi phạm IW / NIW) | `P1` (Giờ máy / P95 / Vi phạm IW / NIW) |
|---|---|---|---|
| A | 0 | ✓ / ✓ / ✓ / ✓ → **đạt** | ✓ / ✓ / ✓ / ✓ → **đạt** |
| A | 1 | ✓ / ✓ / **✗ Bloom IW-N (0,2814% > 0,0510%)** / ✓ → **trượt** | ✓ / ✓ / **✗ Bloom IW-N (0,0584% > 0,0510%)** / ✓ → **trượt** |
| A | 2 | ✓ / ✓ / ✓ / ✓ → **đạt** | ✓ / ✓ / ✓ / ✓ → **đạt** |
| B | 0 | ✓ / ✓ / ✓ / ✓ → **đạt** | ✓ / ✓ / ✓ / ✓ → **đạt** |
| B | 1 | ✓ / ✓ / ✓ / ✓ → **đạt** | ✓ / ✓ / ✓ / ✓ → **đạt** |
| B | 2 | ✓ / ✓ / ✓ / ✓ → **đạt** | ✓ / ✓ / ✓ / ✓ → **đạt** |
| **Tổng** | | **5/6 cặp đạt** | **5/6 cặp đạt** |

## 4. Kết luận đối chiếu

Áp dụng đúng quy tắc đã ghi trước ở mục 2:
1. **Số cặp đạt `TIEU_CHI_GD3`:** `admit_paced` đạt **5/6** cặp, **bằng** `P1` (**5/6** cặp). Cả hai đều trượt đúng cặp lát A seed 1 ở ràng buộc vi phạm IW-N của Bloom (trong đó `admit_paced` vi phạm 0,2814%, cao hơn mức 0,0584% của P1 và phát sinh 1 giờ có P95 > 10 s ở giờ 17 Bloom).
2. **Giờ máy trung bình ngày đầu:** `admit_paced` **cao hơn** `P1` ở cả hai lát:
   - Lát A: `1.540,17` giờ so với `1.522,00` giờ (`+18,17` giờ, `+1,19%`).
   - Lát B: `1.463,00` giờ so với `1.447,67` giờ (`+15,33` giờ, `+1,06%`).

**Kết luận cuối cùng:** **`admit_paced` KHÔNG THẮNG `P1`.**
(Nhận xét bổ sung ngoài tiêu chí chấm: ở 5/6 cặp còn lại, `admit_paced` giảm mạnh vi phạm Bloom IW-N và cải thiện P95/vi phạm Llama-2 nhờ `QueueRouter` + điều phối NIW liên vùng, nhưng phải trả thêm ~15–18 giờ máy/ngày và không giải quyết được điểm trượt tại lát A seed 1.)
