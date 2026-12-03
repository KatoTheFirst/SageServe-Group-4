# Ghi chú T48: chạy lại toàn bộ thí nghiệm (ghi ngày 19/11/2026, khi dọn ổ theo CLEANUP_PLAN_4)

## Chỗ trên ổ

- **Ổ ghi: D.** Đầu ra đầy đủ của một bộ v2.1 khoảng 108 GB: thí nghiệm 1 ngày khoảng 72 GB, `sens`/`sens2` khoảng 6,7 GB, week khoảng 29,5 GB. Không giữ được cả bộ đầy đủ cùng lúc, nên phải làm gọn ngay trong lúc chạy.
- **Chạy theo từng đợt.** Mỗi đợt `compare_runs` với mốc v2.1 xong thì **làm gọn ngay** theo quy tắc nhóm B:
  - **Xóa:** `region_routers/`, `request_nodes/`, `arbiters/` (giữ `arbiters/` cho `lt` và `nov2024`, vì `reactive_behavior.py` cần).
  - **Giữ:** `.hydra/`, `summary/`, `detailed/`, `memory/`, `global_router/`, `run.log`, `sage_env.txt`, các csv nhỏ, `.out`.
  - Lệnh mẫu: `find <đợt> -mindepth 1 -type d \( -name region_routers -o -name request_nodes -o -name arbiters \) -prune -exec rm -rf {} +`
- **Giữ đỉnh ≤ 60 GB trên D cho T48.** Tỉ lệ thật khi dọn ngày 19/11: bản gọn còn khoảng 51% (week 50%, sched 81%, nov2024 70% vì giữ arbiters).
  - Bộ đầy đủ khoảng 108 GB; sau khi gọn khoảng 52 GB trên D (`sens`/`sens2` ghi ra E như hiện nay).
  - **Thứ tự:** chạy **week trước tiên**, một mình một đợt: 29,5 GB khi đầy đủ, làm gọn còn khoảng 15 GB. Sau đó các đợt lớn (oracle, oracle_smooth, niw1, scale5…), các đợt nhỏ (chiron, s4, s4load) để cuối.
  - Nếu để week chạy cuối thì đỉnh khoảng 29,5 + 0,52 × 72 ≈ 67 GB, vượt 60.
  - **D trống sau dọn: 89 GB.** Đỉnh ước tính ≤ 67 GB (trường hợp xấu: week chạy cuối); chạy week trước tiên thì đỉnh khoảng 55 GB, nằm trong mốc 60 GB. **Vẫn chạy week trước tiên.**
- Trước mỗi đợt, kiểm chỗ trống bằng `df -h /d`. Nếu còn dưới (dung lượng đợt × 1,2) thì không khởi động.
- **Không làm gọn** mốc v2.1 `v21/lt`, `v21/s4` (nhóm A), vì `compare_runs` của D36/T48 so với chúng.

## Danh sách chạy lại

- Mọi thí nghiệm trong `experiments/configs/` (runner T38).
- **Thêm `s4load`** (kiểm mức tải Table 1, D18). Số hiện có trong RESULTS dòng 19 chạy bằng code v2, commit 27345e2 (trước v2.1-fix), lúc chưa có `sage_env.txt`. Cấu hình bị các sửa D30 tác động: dùng `basic_arbiter` (Reactive) nên chịu sửa cooldown; trace có 199.213 yêu cầu NIW nên chịu sửa NIW < 60%.
  - **Chạy qua runner:** `python experiments/runner.py --config experiments/configs/s4load.yaml --out <gốc T48>`. Config thêm ngày 19/11; `--dry-run --ref E:/SageServe_results_p5` cho TRÙNG override với `.hydra` của bài cũ (bài cũ không có `sage_env.txt` nên chỉ so được override). Cần `traces/diag_fork_s4_westus_load.csv`: không có trong Release, `python fetch_traces.py --v2` tự sinh và kiểm sha256 (khoảng 4 phút). `ram_gb` 3,4 là ước, chưa đo.
  - Bài cũ ở `E:/SageServe_results_p5/s4load`, đã làm gọn ngày 20/11 (vẫn tính lại được số của RESULTS dòng 19).

## Điều kiện bắt đầu và dừng (người dùng, 20/11)

- **Chỉ bắt đầu T48 khi ổ D trống ≥ 70 GB.** Chạy **week trước tiên**.
- Ổ D còn dùng cho việc khác (snapshot TTTN), nên dung lượng trống có thể giảm giữa chừng. **Kiểm `df -h /d` trước mỗi đợt.** Nếu D trống **dưới 15 GB** thì **dừng trước đợt kế tiếp và báo người dùng**; không tự xóa gì để lấy chỗ.

## Sau khi T48 xong

- Khi RESULTS đã dùng số `s4load` mới (v2.1): **xóa toàn bộ `E:/SageServe_results_p5`** (beta, oracle, oracle_smooth, s4load; tất cả là số v2).
- Lúc đó **sửa RESULTS một lần** ở ba chỗ:
  - Dòng 3: bỏ "`$RESULTS_ROOT/p5` nằm ở ổ E".
  - Dòng 11: bỏ "`$RESULTS_ROOT/p5`" khỏi "số v2 cũ ở …".
  - Dòng 19: thay số kiểm mức tải v2 bằng số v2.1 và bỏ ghi chú "code v2, chạy lại ở T48".
- Sau khi sửa, chạy `doi_chieu` (0 sai) rồi mới xóa. Lưu `summary/` và `.hydra/` vào `_archive_summaries` trước khi xóa, như các lần dọn trước.

## Cập nhật sau Tuần 9 (21/11)

**Code:**
- T43 chạy trên **eb02974** (main 998a693 + D37/D37b/D38 + log `LTUA_RATIO`).
- PR Tuần 9 thêm a8b5a1f (đọc log CBC, không đổi kết quả) và f0e31b4 (script phân tích).
- T48 chạy trên main **sau khi PR Tuần 9 gộp**. Ghi hash vào đây; `INDEX.csv` của runner có `code_commit` từng bài.
- Main đã khác v2.1 có chủ đích: PR #8 (D36: routing/LT-U/NIW, ILP đúng đầu giờ), D37/D37b (ILP), D38 (LT-UA). Vì vậy `compare_runs` T48 với v2.1 **sẽ ra KHÁC**; đó là kết quả mới, không phải lỗi tái lập. Kiểm tái lập của T48 là chạy lại 1–2 bài T48 trên cùng commit.

**Danh sách bài T48:**
- Mọi config trong `experiments/configs/`: s4, lt, oracle, chiron, sched, nov2024, burst, h100, niw, scale5, week, sens, sens2, s4load.
- `t43_dev` / `t43_v2_6h` chỉ khi cần so với Tuần 9.
- Week chạy đầu tiên.
- Siloed 3 vùng chưa có controller (xem T43).

**Định nghĩa chỉ số:**
- Theo RESULTS v2.1 (`analyze_s4.py`): instance-hours = max số instance mỗi 15 phút / 4, bỏ giờ 0; TTFT/E2E P95; vi phạm IW = TTFT − 1 s so với SLA của trace (IW-F 1 s, IW-N 60 s); NIW > 24 h.
- Bảng tổng hợp: `python experiments/bang_ket_qua.py <repo> <ra> <bài...>` qua `chay_phan_tich.py` (RAM < 70%). Bảng có thêm GPU-giờ (× 8), sự kiện scale, `LTUA_RATIO`, min/max instance.

**Thời gian ước tính:**
- lt_ua 1 ngày trên main mất 1259,3 s, so với 2843,5 s trên code v2.1 (cùng máy, chạy một mình), nhanh khoảng 2,26 lần.
- D37b: mỗi lần giải ILP tối đa 300 s. Ở cỡ (4, 3, 1) mỗi lần khoảng 0,03 s.

**Ổ D:** chỉ bắt đầu khi D trống **≥ 70 GB**; kiểm `df` trước mỗi đợt; **dưới 15 GB thì dừng trước đợt kế tiếp và báo người dùng**. **Lúc 21/11 tối D trống 68 GB, DƯỚI mốc 70 GB.** Tuần 9 thêm `D:/SageServe_results/t43` 2,6 GB, `t48_do_tg` 2,8 GB (2 bài lt_ua đo thời gian), `w9_kiem_log` 0,2 GB (kiểm log). Trước T48 cần được duyệt làm gọn hoặc xóa các thư mục này (đã ghi vào "Chờ tôi xóa"). **Đã dọn 21/11 20:59 (người dùng duyệt): D trống 72 GB, đạt mốc ≥ 70 GB.**

## Trace DEV-1D (T41/T43): chỗ cố định

- Trace: `E:/SageServe_Chuyên đề TT&MMT/traces/azure_trace_dev_1day.csv`, sha256 `d85b328e45354fdbc6c986ad3ede7381882d454461bbc7a904351d4d084b1f71` (35.000 request).
- Dự báo: `E:/SageServe_Chuyên đề TT&MMT/traces/forecasts/azure_trace_dev_1day/` (25 file).
- sha256 của trace và 25 file dự báo ở `sha256_dev1d.txt` cùng thư mục này.
- Cả hai nằm trong `traces/` (bị gitignore, không lên repo). `experiments/configs/t43_dev.yaml` đọc đúng đường dẫn này.
- File Azure gốc đã xóa (21/11). Tải lại theo `docs/E2E_DEV_V1.md` mục Tái lập: 134.217.728 byte đầu của Code và 33.554.432 byte đầu của Conversation, cắt sau dòng cuối. Kiểm sha256: Code `d724e5c269ef62984e49ee88d00d3dee03582648b0ee392c40e834438e4df985`, Conversation `118de99691339dc4700e25b39750dfb11ff8ccd85168428e9a64a71214015246`. Sau đó chạy `preprocess_traces.py ... --duration_hours 24 --target_requests 35000 --seed 42`.

---

# T48 Phần 1: chuẩn bị (23/11/2026, CHƯA chạy; ghi TRƯỚC khi có số)

## Code

**group4/main = f96b6ca** (gộp PR #12, 22/11). Worktree ghim: `E:/SageServe_wt_t48` (f96b6ca). Chưa nối trace (làm ở Phần 2, theo cách ghi trong `_worktree_w9/GHI_CHU_WORKTREE.md`).

**Các PR từ v2.1-fix (2c70582) tới main, có đổi hành vi mô phỏng không:**

| PR / commit | Nội dung | Đổi mô phỏng? | File mô phỏng |
|---|---|---|---|
| #2 phần sau 2c70582 (bb3269d, e5e781b) | chấm lại RESULTS, θ177 | không (chỉ thêm `data/theta_tps_v2_177.csv`) | – |
| 7fdd205 | thêm `optimizer.py` (chưa dùng) | không | – |
| #3 | tài liệu, `doi_chieu`, `chay_phan_tich` | không | – |
| 85aa1ab | `global_arbiter` dùng `Optimizer` thay `MilpLongTermAllocation` | **không với lt_ua v2.1**: cùng mô hình ILP; δ trùng log v2.1 24/24 giờ (kiểm 18/11). Các bài khác chưa kiểm | `global_arbiter.py`, `long_term_allocation.py` |
| #5 (T38) | runner; kiểm/xóa batch theo danh tính | không (`compare_runs` TRÙNG 9 bài, `test_t38_identity`) | `instance.py` |
| #7 (T41) | `results/e2e_v1`, tài liệu | không | – |
| #6 (T6 tien_dat) | `task6_ltua/` | không (thư mục riêng) | – |
| **#8 (T39, D36)** | ILP đúng đầu giờ kể cả khi chưa có request; router chọn vùng phục vụ đầu tiên < 70% rồi vùng ít tải nhất; JSQ tính token prefill+decode còn lại; NIW gửi về vùng phát tín hiệu, priority 0 đúng 10 h, xếp hàng theo `priority_at`; LT-U chỉ giảm khi `scaling_level >= 1`; tổng dự báo toàn cục `reindex(phút, 0)` | **CÓ, mọi chiến lược** | `global_router.py` (+87), `simulator.py` (+86), `instance.py`, `model_endpoint_router.py`, `request.py`, `scheduler.py`, `task.py`, `global_arbiter.py`, `arbiter.py` |
| #9 | config s4load, `fetch_traces` | không | – |
| #11 (T42) | `task7_forecast_v2/` | **không** (không file mô phỏng nào import) | – |
| **#10 (Tuần 9)** | D37 gapRel; D37b timeLimit 300 s; D38 LT-UA; log `LTUA_RATIO` | **CÓ, chỉ LT-UA** (D38). D37/D37b: δ trùng 34/34 bài 4×3×1 nên dự kiến không đổi ở cỡ mô phỏng. Log không đổi kết quả (`compare_runs` TRÙNG) | `arbiter.py`, `optimizer.py`, `long_term_allocation.py` |
| **#12 (T44, D39)** | min/max instance **trong ILP** (`instance_bounds`: sàn 2; trần chỉ ở `us1-4models*`: Unified 20, Siloed 16/4); deployment 2–3 tính cả pending, tách khi còn ≥ 1 ready mỗi bên; cooldown theo request; viết lại khung arbiter; log `SCALE_EVENT`; `initialize` chia deployment theo sàn/trần | **CÓ, mọi chiến lược** | `arbiter.py` (±654), `optimizer.py`, `global_arbiter.py`, `model_endpoint_router.py`, `region_cluster.py`, `region_router.py`, `global_router.py`, `initialize.py`, `configs/controller/us1-4models*.yaml` |

**Hệ quả:** `compare_runs` T48 với v2.1 sẽ ra KHÁC ở mọi bài. Mọi khác biệt được giải thích bằng bậc thang dưới đây.

## Danh sách bài T48 (dry-run trên f96b6ca: 87 bài)

| Config | Số bài | `end_time` | `ram_gb` |
|---|---:|---:|---:|
| **week (chạy trước tiên)** | 4 | 604.800 | 3,7 |
| oracle | 12 | 86.400 | 2,6 |
| niw | 8 | 86.400 | 3,4 |
| sched | 8 | 86.400 | 1,3 |
| burst | 4 | 86.400 | 2,6 |
| h100 | 4 | 86.400 | 2,0 |
| lt | 4 | 86.400 | 2,6 |
| nov2024 | 4 | 86.400 | 2,6 |
| scale5 | 4 | 86.400 | 2,6 |
| s4 | 2 | 86.400 | 2,2 |
| chiron | 1 | 86.400 | 2,6 |
| s4load | 1 | 86.400 | 3,4 |
| sens | 21 | 10.800 | 1,3 |
| sens2 | 10 | 10.800 | 1,3 |

**Không có trong 13 YAML + s4load (cần quyết):**
- `theta177` (D32, phụ lục v2.1 đã chạy; RESULTS dòng 84): không có config runner.
- `kiem_doc_lap` (kiểm tái lập): đề xuất chạy lại 1–2 bài T48 trên cùng commit sau cùng.
- β và `reactive_literal`: RESULTS ghi "số v2, không chạy lại ở v2.1", nên không chạy.
- Siloed 3 vùng: không có controller.

**Thời gian ước tính** (theo 1259 s / bài-ngày, đo lt_ua trên 998a693, chạy một mình):
- 52 bài 1 ngày + 31 bài sens 3 h (= 3,9 bài-ngày) + 4 bài week (= 28 bài-ngày) = **83,9 bài-ngày ≈ 29,3 h nếu chạy nối tiếp**.
- Chạy song song theo RAM (v2.1 chạy được 1–5 bài cùng lúc): ước **11–14 h**. v2.1: nhóm A + B 57 bài mất 20 h với code chậm 2843 s/bài-ngày, quy đổi còn khoảng 9 h; week thêm khoảng 2,5–4 h.
- Chưa đo tốc độ trên f96b6ca (PR #12 viết lại arbiter) nên có thể lệch. Thêm bậc thang: 4–8 bài 1 ngày.

**Dung lượng:**

| | GB |
|---|---:|
| Đầu ra đầy đủ: bài 1 ngày trên D (theo v2.1: burst 5,97, chiron 2,43, h100 5,44, lt 5,51, niw 12,48, nov2024 5,24, oracle 16,45, s4 0,59, scale5 7,49, sched 2,81, s4load khoảng 0,8) | 65,2 |
| Đầu ra đầy đủ: week | 29,5 |
| Đầu ra đầy đủ: sens/sens2 | 6,7 |
| Sau làm gọn (tỉ lệ thật 21/11: còn khoảng 51%): bài 1 ngày | khoảng 33 |
| Sau làm gọn: week | khoảng 15 |
| Bậc thang (chỉ bậc 1, 4–8 bài, đã gọn) | 2,5–5 |
| **Tổng trên D sau khi làm gọn** | **khoảng 51–53** |
| **Đỉnh trên D** (week trước, rồi config lớn, config nhỏ cuối) | **khoảng 55** |

- **Đề xuất:** sens/sens2 ghi ra E như v2.1 (E trống 21 GB).
- **Ổ D bây giờ: trống 72 GB (≥ 70 GB, đạt điều kiện bắt đầu).** Ở đỉnh còn khoảng 17 GB, sát mốc dừng 15 GB. Nếu snapshot TTTN chiếm thêm thì sẽ phải dừng giữa chừng (theo luật đã ghi).

## Bậc thang giải thích khác biệt (lt 1 ngày, Llama-2 + Bloom; Reactive / LT-I / LT-U / LT-UA)

- Bậc 0: số v2.1 có sẵn (`D:/SageServe_results/v21/lt`).
- Bậc 1: commit ngay trước khi gộp PR #10 = **2f8a1b8** (có PR #8 và #11, chưa có D37/D38).
- Bậc 2: main hiện tại **f96b6ca** (dùng luôn 4 bài lt của bộ T48).

**Lưu ý:** sau khi lệnh được viết, PR #12 đã gộp **sau** PR #10. Bậc 1 → 2 vì vậy gồm **cả PR #10 và PR #12**, không chỉ D38.
- **Đề xuất thêm bậc 1b = 33e06f0** (sau PR #10, trước PR #12) để tách D38 khỏi PR #12. Thêm 4 bài 1 ngày.
- Chờ người dùng quyết; mặc định chạy đúng 3 bậc như lệnh.

**Dự đoán, ghi TRƯỚC khi chạy:**

- **0 → 1 (PR #8; PR #11 không đổi gì):** cả 4 chiến lược đổi, **kể cả Reactive**, vì router mới (vùng < 70% rồi vùng ít tải), JSQ theo token, NIW về vùng phát tín hiệu và priority theo 10 h.
  - Đổi nhiều nhất: TTFT/E2E P95 và vi phạm IW; phân bổ instance theo vùng.
  - Instance-hours đổi ít hơn.
  - LT-I/LT-U còn đổi thêm vì ILP chạy đúng đầu giờ (v2.1 lệch ≤ 1,9 s, nên tác động nhỏ) và vì tổng dự báo toàn cục điền 0 cho phút thiếu.
  - Không dự đoán được chiều thay đổi; chỉ dự đoán **chỗ** đổi.
- **1 → 1b (PR #10), nếu chạy:** Reactive, LT-I, LT-U **TRÙNG** (`compare_runs` 0 khác biệt). Lý do: D37/D37b không đổi δ ở 4×3×1 (34/34), log chỉ ghi. **Chỉ LT-UA đổi** (D38: tăng thêm khi tải ≥ 5× dự báo lúc `changes < 0`; trên v2 6 h có 10 lần tăng).
- **1b → 2 (PR #12) / hoặc 1 → 2 nếu không chạy 1b:** **cả 4 chiến lược đổi.**
  - Reactive đổi vì luật deployment 2–3 tính cả pending, luật tách và cooldown theo request.
  - LT-I/U/UA đổi thêm vì mục tiêu ILP có sàn 2 (log lt_ua v2.1 giờ 0 có mục tiêu 1 instance, nay bị nâng lên 2).
  - us3-4models không có trần, nên không có tác động từ trần.
  - Dự đoán instance-hours của LT-* tăng nhẹ (sàn cao hơn). Chiều thay đổi của Reactive: không dự đoán.
- **Khác biệt vượt dự đoán** (ví dụ Reactive đổi ở 1 → 1b, hoặc LT-* giảm instance-hours ở 1b → 2): ghi lại, chạy tiếp, không sửa code (Phần 2).

## Tiêu chí đánh giá (ghi TRƯỚC khi chạy; không thêm/bớt sau khi thấy số)

- **Mọi dòng bảng T48 theo đúng quy tắc RESULTS (Pha 1):**
  - BẮT BUỘC: đúng hướng và thứ tự. MONG MUỐN: biên độ trong 0,5x–2x con số bài báo.
  - ✔ đạt cả hai; ½ đạt hướng nhưng trượt biên độ hoặc chỉ đạt một phần; ✘ sai hướng.
  - Loại nguyên nhân: A trace, B code, C bài báo thiếu thông tin hoặc mâu thuẫn, D giới hạn không khắc phục được.
- **Luật riêng giữ nguyên:**
  - **D18 (s4load):** TTFT P95 Unified ≥ 0,5x Table 1 (Bloom ≥ 6,45 s **và** Llama-2 ≥ 17,25 s) thì nguyên nhân là mức tải, loại C; ngược lại loại D, dừng. Cách hiểu "cả hai mô hình phải đạt" theo RESULTS dòng 19.
  - **D21/D21a (reactive_literal ≥ 5x):** không áp vì không chạy lại literal.
- **Định nghĩa chỉ số:** RESULTS v2.1 (`analyze_s4.py`, bỏ giờ 0; vi phạm IW = TTFT − 1 s so với SLA trace; NIW > 24 h). Công cụ: `experiments/bang_ket_qua.py`, chạy qua `chay_phan_tich.py` với RAM < 70%.
- **So với v2.1:** `compare_runs` sẽ ra KHÁC (đã biết). Mỗi dòng RESULTS ghi số T48 cạnh số v2.1, phần trăm đổi, và bậc gây đổi (theo bậc thang lt; các thí nghiệm khác suy theo cùng cơ chế, ghi là "suy ra").
- **Chưa sửa RESULTS.md**; báo người dùng trước.


# T48 Phần 2: ghi chú trong lúc chạy

## TokenJSQ ở 2f8a1b8: số token decode lấy từ đâu (chỉ đọc, 23/11/2026; không sửa code)

**Câu hỏi:** bậc 0 → 1 đổi cách TokenJSQ tính tải của instance. "Toàn bộ token decode" là số token đầu ra thật của request trong trace, hay một ước lượng?

**Trả lời:** số token đầu ra **thật, biết trước**, lấy nguyên từ trace. Không có ước lượng nào.

**Chuỗi code ở 2f8a1b8** (thay đổi TokenJSQ nằm trong commit b199333 "Complete SageServe scaling and request routing policies", vào main qua PR #8):

- `trace.py:39`: `request_dict["token_size"] = max(request_dict["token_size"], 1)`. Cột `token_size` của trace là `GeneratedTokens` của trace Azure (`compose_trace.py:88`: `rename(columns={"ContextTokens": "prompt_size", "GeneratedTokens": "token_size"})`).
- `request.py:344-345`: `token_task = self.create_task(task_type=TaskType.TOKEN, token_size=self.token_size - 1)`.
- `scheduler.py:394-395` (TokenJSQScheduler.schedule): `instance = min(self.instances, key=lambda instance: instance.sched_pending_tokens)`.
- `scheduler.py:402-403`:
  ```
  token_task.track_remaining_tokens = True
  instance.sched_pending_tokens += prompt_task.prompt_size + token_task.token_size
  ```
- `task.py:205-206` (TokenTask.complete_iteration): `if self.track_remaining_tokens: self.instance.sched_pending_tokens -= self.processing_tokens`. Tải của instance giảm dần theo số token decode đã chạy.

Như vậy khi chọn instance, router đã biết trước request sẽ sinh bao nhiêu token. Hệ thống thật không có thông tin này lúc request đến.

**v2.1 (v2.1-fix), để so:** `scheduler.py:403`: `instance.sched_pending_tokens += prompt_task.prompt_size + 1`. `task.py:218` trừ 1 khi decode xong. Tức là chỉ đếm prefill cộng 1 token, không dùng độ dài đầu ra. Đây là cách của mã gốc Splitwise-sim.

**Bài báo:**
- §6.1 "Routing Logic", tr. 13: "For both IW and NIW requests, the Model Router routes requests arriving at a region to the least loaded deployment endpoint for that model, based on the effective memory utilized. **Requests are sent to the instance with the minimum remaining tokens to process, based on the "Join The Shortest Queue Logic" [16].** A local queue is maintained at the instance as well, and its scheduler batches inference requests in a first-come, first-served manner."
- Cũng §6.1, tr. 13, mức vùng: "the region routing logic checks the effective memory utilization of all the available regions hosting the model and routes the request to the region with memory utilization less than a given threshold". Bộ nhớ hiệu dụng là "ratio of the sum of the effective memory utilized to the effective memory available across all instances for a model in a region".
- Router vùng và router endpoint dùng bộ nhớ hiệu dụng (KV cache của request đang chạy). Đây là đại lượng quan sát được, không cần biết trước độ dài đầu ra. Riêng mức instance dùng "remaining tokens to process". Bài báo không nói số token decode còn lại lấy từ đâu (độ dài thật, ước lượng, hay chỉ prefill).

**Phân loại: C.** Bài báo không nói rõ "remaining tokens" có gồm token decode không, và nếu có thì lấy từ đâu. Cả hai cách đều đọc được từ câu §6.1:
- v2.1 (prompt + 1): chỉ đếm cái quan sát được, bỏ qua độ dài decode.
- 2f8a1b8 (prompt + độ dài đầu ra thật): đúng nghĩa "remaining tokens" hơn, nhưng dùng thông tin tương lai mà router thật không có. Đây là giả định lạc quan cho cân bằng tải.

Không xếp B, vì không có câu nào của bài báo mà code làm trái.

Ghi kèm cho RESULTS, khi được duyệt: "JSQ dùng độ dài đầu ra thật (oracle) từ bậc 1".

**Hệ quả cho bậc thang:** đây là một trong ba thay đổi của bậc 0 → 1 không thuộc ILP. Hai thay đổi còn lại là sắp hàng đợi theo `queue_key`/`priority_at`, và router viết lại. Phân bổ ILP của LT-I giống hệt 24/24 giờ. Nhưng TTFT P95 Llama-2 của LT-I tăng 60,31 → 109,81 s, và 99,7% phần tăng số IW > 60,3 s nằm ở giờ 8, 11, 12 (cả 3 vùng).

Theo quyết định người dùng (23/11), **không chạy bài cắt bỏ**. Vì vậy chưa biết thay đổi TokenJSQ góp bao nhiêu vào phần tăng. Mọi câu về nguyên nhân chỉ ghi "khả dĩ".

Số và script: `_worktree_t48/bac_thang.py`; kết quả ở `D:/SageServe_results/t48/_phan_tich/bac_thang/`.


## Kết quả bậc thang (23/11/2026 19:08; chỉ đọc, không sửa code)

Bảng đầy đủ theo mô hình: `D:/SageServe_results/t48/_phan_tich/bac_thang/bac_thang_theo_mo_hinh.csv`, `_phan_tich/bac_thang.txt`. Bậc 0 tính lại khớp RESULTS v2.1 4/4 (Llama-2, IH và TTFT P95).

**Điều kiện dừng 1 → 1b: ĐẠT.** `compare_runs` b1 với b1b: Reactive, LT-I, LT-U TRÙNG; LT-UA KHÁC (đúng dự đoán, D38).

**Đối chiếu dự đoán ghi trước:**
- 0 → 1: cả 4 chiến lược đổi, kể cả Reactive. Đúng.
- 1 → 1b: chỉ LT-UA đổi (IH tổng 1657,5 → 1703,75, +2,8%). Đúng.
- 1b → 2: cả 4 đổi. Đúng.
- 1b → 2, "IH của LT-* tăng nhẹ (sàn ILP 2)": **sai.** IH tổng 4 mô hình: LT-I 1565,5 → 1428,0 (−8,8%), LT-U 1694,0 → 1685,5 (−0,5%), LT-UA 1703,75 → 1692,5 (−0,7%). Llama-2: LT-I 302,5 → 303,25, LT-U 306,5 → 306,25, LT-UA 303,25 → 306,5. Đây là khác biệt vượt dự đoán; ghi lại, chạy tiếp, không sửa code.

**Cooldown D39 (bậc 2, SCALE_EVENT, `_worktree_t48/khoang_scale.py`):** khoảng cách request → request trên cùng endpoint nhỏ nhất: Reactive 15,008 s (695 khoảng), LT-U 15,001 s (293), LT-UA 15,004 s (601). 0 khoảng ≤ 15 s; 0 sự kiện request trong 15 s sau sự kiện ILP. LT-I chỉ có sự kiện `hourly` (376). Khớp D30 và §7.1 ("cooldown period of 15s between scaling events").

### LT-I bậc 1b → 2: ILP muốn tăng nhưng không áp được (ứng viên loại B)

**Số:**
- Bloom: IH 984,0 → 845,75; NIW xong 108 618 → 62 446 (−42,5%); TTFT P95 4,69 → 5,61 s; IW vi phạm 132 145 → 152 960.
- Llama-2: TTFT P95 109,81 → 74,94 s; NIW gần như không đổi.
- NIW Bloom mất gần hết ở vùng eastus (75 412 → 29 248), các giờ đến 8–21.

**Chỗ đổi:** phân bổ ILP khác ở 14/24 giờ, đều là Bloom, chủ yếu eastus. Từ giờ 15 số Bloom eastus chỉ tăng đúng +3 mỗi giờ (21, 24, 27, …, 42), trong khi bậc 1b là 32, 45, 38, 47, 57, 60.

`_worktree_t48/ilp_ap_dung.py` so δ dương của "ILP forecast at time T" với số SCALE_EVENT `hourly up` thực áp tại T:
- Bloom: ILP muốn tăng 225, áp 76, thiếu 149. Riêng eastus: muốn 189, áp 43, thiếu 146.
- Llama-2: muốn 21, áp 21.
- Ví dụ t = 54000: eastus Bloom δ = +24, chỉ 3 sự kiện up (pending 0 → 3).
- Ghi kèm, chưa giải thích: lượt giảm áp nhiều hơn ILP muốn (Bloom: muốn giảm 64, down 100).

**Cơ chế (đọc code f96b6ca, `arbiter.py:130-174`, `_scale_up`):**
- Deployment có 2–3 instance tính cả pending: `size(app) = len(app.instances) + app.pending_instances` (`arbiter.py:17-19`); `MIN_DEPLOYMENT_INSTANCES = 2`, `MAX_DEPLOYMENT_INSTANCES = 3` (`model_endpoint_router.py:12-13`).
- Khi deployment cuối đủ 3, muốn tăng phải tách: `if len(last.instances) < 2: return False` (`arbiter.py:142-143`). Tức là cần ít nhất 2 instance **ready**.
- Một lần tách chuyển 1 instance ready sang deployment mới, kèm 1 instance pending (size 2, 1 ready). Lần sau thêm pending vào đó (size 3, 1 ready). Lần sau nữa phải tách, nhưng chỉ còn 1 ready, nên `return False`.
- Ở cùng một mốc giờ không instance nào kịp ready (lấy lại spot 1–5 phút, khởi động 10 phút). Vì vậy mỗi endpoint chỉ tăng được khoảng 3 instance mỗi lần ILP chạy; phần δ còn lại bị bỏ.
- LT-I không co giãn trong giờ (`GlobalArbiterAwareShortTermArbiter.scale` chỉ ghi log), nên phần thiếu không được bù đến giờ sau.

**Đối chiếu:**
- Bài báo §6.4: LT-I "instantly scale to the instance count recommended by the scaler every hour".
- D39 tự ghi "LT-I có thể đổi nhiều instance cùng mốc giờ". Nhưng luật tách "chỉ tách khi còn ít nhất một instance ready mỗi bên" (cũng D39) chặn đúng việc đó.
- Luật "ít nhất một ready mỗi bên" là lựa chọn chính sách của nhóm, bài báo không nêu (luật 4: chính sách, không phải chặn lỗi).

**Phân loại: B (ứng viên).** Code làm trái §6.4 với LT-I và trái chính D39. Không sửa trong lúc chạy (Phần 2).

Ảnh hưởng suy ra, chưa đo: mọi bài LT-I của bộ T48 bị cấp thiếu Bloom ở giờ tải tăng; tiết kiệm IH của LT-I ở T48 phần lớn đến từ NIW không phục vụ. Reactive, LT-U, LT-UA tăng theo request mỗi 15 s, nên cũng bị chặn tạm cho đến khi có instance ready, nhưng nhẹ hơn (IH các chiến lược này đổi ≤ 0,7% ở bậc 1b → 2).

**Thời gian mỗi bài lt 1 ngày:**
- f96b6ca: 1563,8 / 1615,0 / 1613,9 / 1585,2 s.
- 2f8a1b8: 1644,9 / 1710,4 / 1646,0 / 1645,2 s.
- 33e06f0: 1705,9 / 1776,0 / 1705,3 / 1720,2 s.
- Đợt 4 bài mất 59 / 61 / 84 phút; đợt lt chậm vì cổng RAM để 2 bài chạy cùng lúc.


## Dừng T48 và sửa D40 (23/11/2026)

- 19:27 dừng T48 theo lệnh người dùng: điều phối 8704, runner 9916, run.py 6644. Bài dở `t48/week/reactive/seed0` → `seed0_dung_1927`, không xóa gì. Không còn tiến trình mô phỏng.
- D40 ghi trước khi sửa (30a9b16). Bản sửa cc0659d: `arbiter.py`, tách deployment theo quyết định `hourly` chỉ cần 1 instance ready; test hồi quy. Kết quả ghi vào D40 (a76663e).
- Chạy lại bậc 2 ở `D:/SageServe_results/t48_d40/lt`. Tiêu chí D40 đạt 5/5. Reactive, LT-U, LT-UA TRÙNG bậc 2 cũ; LT-I sửa TRÙNG LT-I bậc 1b.
- Lượt giảm thừa 36 = 3 vùng × 12 lần giảm 20 → 8 ở t = 0 (`start_with_8_each`). Không phải lỗi.
- PR #13 (feature/hoang_an → main): https://github.com/KatoTheFirst/SageServe-Group-4/pull/13. T48 chỉ chạy lại khi PR đã merge và người dùng gõ "chạy T48".

## Chạy T48 trên main a5d1967 (23/11/2026 22:24)

- Main a5d1967 (merge PR #13): `git diff a5d1967 a76663e` rỗng. Worktree `E:/SageServe_wt_t48m` (link: `_worktree_t48/junction_t48m.txt`, `hardlink_t48m.txt`), điều phối `_worktree_t48/t48m_hang.py`, ra `D:/SageServe_results/t48m`, `E:/SageServe_results_t48m`, `D:/SageServe_results/t48m_kiem`. Đợt lt dùng lại `t48_d40` (cc0659d, cây sạch, code trùng main trừ DECISIONS.md).
- **Sai sót:** khởi động khi ổ D trống 57 GB, dưới mốc 70 GB ghi ở trên; người dùng cho chạy tiếp. Lần sau điều kiện khởi động chưa đạt thì báo trước.
- Dọn trong lúc chạy (người dùng duyệt): xóa `D:/SageServe_results/t48/week/reactive/seed0_dung_1927` (839 MB). Còn lại file `week/reactive/seed0.out` (log runner của bài đó), chưa xóa. Bậc thang b1, b1b, b2 (`t48/lt`) đã làm gọn nhóm B lúc chạy (giữ arbiters như quy tắc cho lt); xóa thêm `arbiters/` (12 × ~310 MB ≈ 3,7 GB, `bac_thang.py` không đọc) chờ người dùng quyết.

### Việc sau T48
- Commit `experiments/configs/theta177.yaml` (hiện chỉ có trong worktree, không trong git) vào PR kết quả T48, kèm dry-run `runner.py --ref` để xác nhận override khớp `.hydra` của v2.1 theta177.
- 24/11 14:55–14:59 (người dùng duyệt): chuyển `D:/SageServe_results/theta_bench` (12 930 file, 3,94 GB) và `t43` (15 308 file, 2,20 GB) sang `C:/SageServe_tam/`. Không có hardlink/junction. Manifest sha256 `_worktree_t48/manifest_<tên>_di.sha256`, nhật ký `_worktree_t48/nhat_ky_chuyen_tam.txt`; bản trên C khớp đủ, đã xóa nguồn. D 42,0 → 47,6 GB; C còn 10,5 GB. Các file lẻ `D:/SageServe_results/t43_*.runner.out`, `theta_bench_*.log` nằm ngoài hai thư mục, để nguyên.
- **Sau T48:** chuyển về bằng `python _worktree_t48/chuyen_tam.py ve theta_bench` và `... ve t43` (so bản trên C với manifest lúc đi, chép về, kiểm sha256, rồi mới xóa trên C).
- 25/11 05:38 D trống 19,5 GB (< 20, đợt nov2024): xóa `arbiters/` của b1, b1b (8 thư mục, 2,61 GB) như đã duyệt; giữ b2 (`t48/lt`, bằng chứng D40). D → 22,1 GB. `bac_thang.py` (`--lti 0 1` và `--lti 1b 2`) chạy trước và sau khi xóa: 6/6 file trùng từng byte (`D:/SageServe_results/t48_bac/_kiem_gon/truoc`, `sau`).
- 25/11 10:31 DỪNG trước `kiem_s4` (D 13,9 GB < 15). Theo duyệt (mục 3): `kiem_s4` chuyển đích sang `E:/SageServe_results_t48m_kiem` (sửa một dòng DOT trong `t48m_hang.py`), chạy `--tu kiem_s4`: xong 10:39, KIỂM TÁI LẬP unified TRÙNG. **HẾT T48 10:39:36**: 17/17 đợt, 0 crash, 0 bài chạy lại. Kiểm tái lập: lt_ua TRÙNG, s4 unified TRÙNG.
- 25/11 10:40–10:44: chuyển `theta_bench`, `t43` từ C về D: bản trên C khớp manifest lúc đi, bản trên D khớp sha256 đủ 12 930 + 15 308 file; đã xóa bản trên C. Thư mục rỗng `C:/SageServe_tam` còn lại (lệnh gỡ bị kiểm tra an toàn chặn, để người dùng tự gỡ). D trống 7,8 GB.
