# LT-UA (E) so với LT-U: vì sao Llama-2 khác nhau khi luật tỉ lệ không quyết định ở Llama-2 (chỉ đọc, 02/12/2026)

Code: worktree `E:/SageServe_wt_t48b` (main `421cdcd`, mô phỏng trùng bậc 2). Số liệu: `experiments/t48b/lech_ltua_ltu.py` → `E:/SageServe_results_t48b/kiem/lech_lt.json` (bậc 2 `lt`), `lech_week.json` (T48b `week`); so request: đọc `global_router/` hai bài bậc 2.

## 1. LT-UA và LT-U khác nhau ở đâu trong code

- **Cấu hình:** hai bài chỉ khác lớp arbiter: `global_arbiter_memory_utilization` → `arbiter.GlobalAribiterMemoryUtilizationScaling` (LT-U) và `global_arbiter_ARIMA_checking` → `arbiter.GlobalArbiterARIMAChecking` (LT-UA); `overheads` giống hệt (`configs/arbiter_repo/arbiters/*.yaml`); `experiments/runner.py:30-31`.
- **Code riêng của LT-UA:** chỉ lớp con `GlobalArbiterARIMAChecking` (`arbiter.py:289-351`) và việc nạp dự báo cho nó (`global_arbiter.py:111-112, 134-135`, `hasattr(arbiter, "set_arima_forecast")`). Không nơi nào khác rẽ nhánh theo chiến lược (grep `ARIMAChecking`, `arima_forecast`, `ltua` trong mã mô phỏng).
- **`scale()` của LT-UA (`arbiter.py:330-351`) khi luật tỉ lệ không ra quyết định:**
  1. ngoài 20 phút cuối giờ, hoặc `changes > 0`, hoặc đang cooldown → `super().scale()` = đúng code LT-U (`arbiter.py:256-265`);
  2. trong cửa sổ, `changes < 0`, tỉ lệ < 5× → ghi log `lt_u` rồi `super().scale()` = code LT-U (`arbiter.py:342-344`);
  3. trong cửa sổ, `changes == 0`, tỉ lệ trong (0,5×; 5×) hoặc `None` → `hold`: không co giãn; LT-U với `delta == 0` cũng không co giãn (`arbiter.py:261-263`). Cả hai gọi `log_state` như nhau.
  → **Với riêng một endpoint, khi luật tỉ lệ không ra quyết định, LT-UA làm đúng như LT-U.** `log_ltua` (`arbiter.py:318-328`) chỉ ghi log.
- **Lần gọi `_scale_up`/`_scale_down` thất bại không có tác dụng phụ** (`arbiter.py:130-175, 216-222`): hoặc đổi máy và ghi `SCALE_EVENT`, hoặc trả `False` trước khi đụng trạng thái.
- **Đường liên kết giữa các mô hình** (khác biệt ở mô hình này làm đổi mô hình khác):
  (a) **ILP toàn cục mỗi giờ** nhận số máy hiện có của mọi mô hình (`global_arbiter.py:167-179`) – theo thiết kế §5;
  (b) **bộ sinh số ngẫu nhiên dùng chung**: thời gian lấy lại spot rút từ `random.lognormvariate` (`allocator.py:25`) cho mọi mô hình – lấy lại spot thêm ở mô hình A làm lệch dãy số của mọi lần lấy lại spot sau đó, kể cả mô hình B;
  (b2) cũng từ bộ sinh `random` chung: `region_cluster.py:107` (`random.choice`) chọn **máy spot của mô hình nào** bị lấy lại khi cần chỗ cho máy mới – thêm một đường liên kết giữa các mô hình;
  (c) chọn vùng (`global_router.py:138-151`) và thả NIW (`simulator.py:356-373`) dùng bộ nhớ **của chính mô hình đó** – không liên kết trực tiếp.

## 2. Đối chiếu log (bậc 2 = T48b `lt`; Llama-2 không có lần nào do luật tỉ lệ)

- 192 SCALE_EVENT đầu tiên trùng hệt. Khác đầu tiên: **t = 9766 s (giờ 2, phút 42), luật tỉ lệ LT-UA tăng 1 máy Llama-3.2-3B ở westus** (lấy lại spot); lần thứ hai 9786 s; lần thứ ba 74697 s (centralus). Cả ngày chỉ 3 sự kiện do luật tỉ lệ, đều ở 3B.
- **Không request nào đến trước 9766 s được phục vụ khác đi**; từ 9770 s, request Bloom và Llama-2 (đầu tiên 9785 s) có TTFT lệch vài ms – vài chục ms; tổng 1.541.017/1.728.190 request có TTFT khác (lệch nhỏ). Đường lan trong vài giây đầu (trước khi ILP hay lấy lại spot của mô hình khác xảy ra) **chưa xác định** từ log.
- **Bộ sinh số ngẫu nhiên:** 6 dòng `SCALEUP_WASTE` đầu trùng; ở LT-UA hai lần lấy lại spot của 3B (9766, 9786 s) nhận đúng hai thời gian 60,467 s và 132,954 s mà ở LT-U thuộc về hai lần lấy lại spot đầu tiên của Llama-2 (21601 s, 25208 s) → mọi lần lấy lại spot về sau (mọi mô hình) nhận thời gian khác.
- **ILP:** đầu vào khác lần đầu ở t = 10800 s, chỉ ô vùng 0 / Llama-3.2-3B (LT-UA 4 máy, LT-U 2 máy); δ của ILP cho Llama-2 trùng nhau tới 14400 s; δ Bloom khác từ 18000 s.
- **Llama-2:** 51 SCALE_EVENT đầu trùng; khác đầu tiên ở t = 14400 s, centralus: cùng lần giảm máy nhưng LT-U lúc 14400,039 s, LT-UA lúc 14402,019 s (bộ nhớ Llama-2 xuống dưới 30% muộn hơn 2 s – tải đã lệch từ 9785 s).
- **week (T48b):** khác với `lt`, luật tỉ lệ E kích hoạt 104 lần (Bloom 77, Llama-2 27); khác đầu tiên t = 78060 s (luật tỉ lệ giảm Bloom ở westus); Llama-2 khác đầu tiên 79549 s (LT-U) / 79561 s (LT-UA), eastus. Ở week, Llama-2 của LT-UA khác LT-U còn do chính luật tỉ lệ.

## 3. Kết luận

- **Không phải lỗi hành vi của LT-UA (không xếp loại B):** khi luật tỉ lệ không ra quyết định ở một mô hình, code LT-UA cho mô hình đó trùng LT-U; luật tỉ lệ ở mô hình khác (3B trên `lt`, Bloom/Llama-2 trên week) là hành vi đúng §6.4 sau D45.
- **Khác biệt Llama-2 trên `lt` (IH 309,75 so với 306,50; TTFT P95 9,11 so với 10,16 s) là lan truyền gián tiếp** từ 3 lần tăng máy 3B: qua bộ sinh số ngẫu nhiên dùng chung cho thời gian lấy lại spot (đã thấy), qua đầu vào ILP (đã thấy) và một đường lan trong vài giây chưa xác định.
- **Hạn chế cần ghi:** bộ sinh số ngẫu nhiên dùng chung làm mọi khác biệt nhỏ ở một mô hình lan ra cả hệ thống; với một seed, chênh vài phần trăm IH giữa LT-UA và LT-U ở mô hình không bị luật tỉ lệ tác động có thể chỉ là nhiễu. Chưa đo độ nhiễu (cần nhiều seed hoặc dãy số ngẫu nhiên tách theo mô hình) – đề xuất, chưa sửa code.
- **Cập nhật 03/12/2026:** D48 (`DECISIONS.md`) đã đo nhiễu theo seed trên `lt` (seed 0–4): LT-U với LT-UA tương đương trong mức nhiễu ở cả 3 chỉ số; xem `RESULTS.md` mục D48.

## 4. Kiểm seed (chỉ đọc, 02/12/2026, cho D48)

- `run.py:83` `random.seed(cfg.seed)`; `configs/config.yaml:28` `seed: 0`; runner thêm override `seed=<s>` khi s ≠ 0 (`experiments/runner.py:66`).
- Mọi chỗ rút số ngẫu nhiên trên đường chạy: `allocator.py:25` (thời gian lấy lại spot) và `region_cluster.py:107` (chọn mô hình có máy spot bị lấy lại) – đều dùng `random` chung, nên **seed đổi được dãy ngẫu nhiên**.
- `scheduler.py:312` dùng `np.random.choice` (không được seed) nhưng chỉ trong `RandomScheduler`; cả 25 ứng dụng dùng `token_jsq` (`configs/application_repo/applications/*.yaml`) → không nằm trên đường chạy. `global_router.py:117-124` (`inter_region_delay`) không được gọi.
