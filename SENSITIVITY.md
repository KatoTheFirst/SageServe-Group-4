# SENSITIVITY – Pha 3 (T48b, main `421cdcd`, 03/12/2026)

Số T48b: bản cắt `sens`, `sens2` chạy lại trên `421cdcd` (`E:/SageServe_results_t48b/full/sens`, `.../sens2`); chữ của SENSITIVITY T48 với số T48b, câu không còn đúng đã sửa chữ (cách làm như RESULTS T48b). SENSITIVITY T48 đầy đủ ở git `421cdcd`. `SENSITIVITY.csv`, `SENSITIVITY.png` sinh lại từ số T48b (03/12/2026): `python experiments/analyze_sensitivity.py E:/SageServe_t48b_view/sens --out SENSITIVITY.csv` (bản nhìn junction tới `full/sens`), rồi `plot_sensitivity.py`.

**Kết quả thay đổi:** thứ tự yếu tố (độ rộng khoảng cách, điểm) T48: d) θ 21,7, e) Mức tải 11,4, a) Dao động phút 7,7, b) Khởi động 3,1, d) ε 2,3, c) Cooldown Reactive 2,2, d) β 0,0; T48b: d) θ 21,6, a) Dao động phút 6,7, d) ε 3,2, e) Mức tải 2,9, b) Khởi động 2,4, c) Cooldown Reactive 1,7, d) β 0,0. θ vẫn chi phối; mức tải không còn đứng thứ hai. sens2: ngoài cửa sổ LT-UA lại trùng LT-U, tắt luật giảm không đổi kết quả (điều kiện v2.1 đúng trở lại). Bản cắt H100 vẫn hơn A100.

---

## Chi tiết (số T48b)

Số T48b (main `421cdcd`, 03/12/2026); số v2.1 ghi trong ngoặc ở phần chữ, bảng v2.1 và T48 đầy đủ trong git history của file này.

**Số T48b** (main `421cdcd`; kết quả ở `E:/SageServe_results_t48b/full/sens`, `.../sens2`; T48: main `a5d1967`, `E:/SageServe_results_t48m/sens*`, chạy bằng `runner.py --config experiments/configs/sens.yaml` và `sens2.yaml`; xong 25/11/2026, 31 bài, 0 lỗi). Số v2 cũ có trong git history của file này.

Bản cắt 12–15h của `composed_day_3regions_v2`, A100, θ `data/theta_tps_v2.csv`, bỏ giờ đầu, mỗi lần đổi một yếu tố. Số đầy đủ: `SENSITIVITY.csv`.
Chạy: `python experiments/make_sens_traces.py` (sinh `traces/sens_*.csv`; sha256 sens_flat 9d90fa80…, sens_spike 68846dae…, sens_rate50 7e1316bc…, sens_rate150 13f5f69c…, sens_burst_in d2d3372c…, sens_burst_out 61afbf20…), rồi `PY=<python> bash experiments/run_sens.sh sens E:/SageServe_results_t48m/sens` (21 bài, ~3 giờ mô phỏng mỗi bài; biến `SAGE_SPIN_UP`, `SAGE_WAIT`, `SAGE_BETA` đặt trong script). Phân tích (chạy ở gốc repo): `python experiments/analyze_sensitivity.py E:/SageServe_t48b_view/sens --out SENSITIVITY.csv` (T48b; T48: `E:/SageServe_results_t48m/sens`); biểu đồ: `python experiments/plot_sensitivity.py SENSITIVITY.csv SENSITIVITY.png`.

![Độ nhạy](SENSITIVITY.png)

## Khoảng cách Reactive − LT-UA

| Yếu tố | Mức | Reactive IH | LT-UA IH | Khoảng cách tổng | Llama-2 | Bloom | Lãng phí R → U (instance-hours) |
|---|---|---:|---:|---:|---:|---:|---:|
| Gốc | | 196,00 | 163,00 | **16,8%** | 14,1% | 21,7% | 3,04 → 2,19 (−28%) |
| d) θ | −30% | 196,00 | 188,50 | **3,8%** | −1,6% | +6,8% | 3,04 → 3,11 (+2%) |
| d) θ | +30% | 196,00 | 146,25 | **25,4%** | 15,6% | 34,9% | 3,04 → 1,00 (−67%) |
| a) Dao động phút | phẳng | 200,00 | 155,50 | 22,3% | 22,6% | 27,0% | 2,96 → 1,64 (−45%) |
| a) Dao động phút | gai 1,77× | 211,50 | 161,75 | 23,5% | 15,0% | 31,8% | 3,70 → 1,82 (−51%) |
| b) Khởi động | 300 s | 195,00 | 165,00 | 15,4% | 12,7% | 19,9% | 1,54 → 1,19 (−22%) |
| b) Khởi động | 1200 s | 192,25 | 158,00 | 17,8% | 13,0% | 23,9% | 4,83 → 3,53 (−27%) |
| c) Cooldown Reactive | chờ instance sẵn sàng | 192,00 | 163,00 | 15,1% | – | – | 2,18 → 2,19 |
| d) ε | 0,63 | 196,00 | 169,25 | 13,6% | 10,9% | 17,8% | 3,04 → 0,88 (−71%) |
| d) ε | 1,0 | 196,00 | 164,00 | 16,3% | 10,9% | 22,1% | 3,04 → 2,80 (−8%) |
| d) β | 7% / 13% | 196,00 | 163,00 | 16,8% | 14,1% | 21,7% | không đổi |
| e) Mức tải | ×0,5 | 121,75 | 97,75 | 19,7% | 22,7% | 26,4% | 1,31 → 0,20 (−85%) |
| e) Mức tải | ×1,5 | 273,75 | 224,75 | 17,9% | 14,0% | 22,3% | 5,25 → 4,14 (−21%) |

Dòng c) chỉ chạy Reactive. LT-UA lấy từ dòng gốc vì LT-UA không dùng cooldown Reactive.

## Kết luận

- **θ vẫn chi phối:** khoảng cách dao động 21,6 điểm, hơn gấp 3 yếu tố đứng sau (v2: 21,3 điểm, gần gấp 3 lần). Mức tải nay chỉ đứng thứ tư (2,9 điểm; ×0,5 cho 19,7%), sau dao động phút và ε (v2.1: dao động phút 14,0 và khởi động 12,0 điểm). Các yếu tố đứng sau θ:
  - Dao động phút: 6,7 điểm. Không đơn điệu: cả dạng phẳng lẫn dạng gai đều cho khoảng cách lớn hơn gốc.
  - Thời gian khởi động: 2,4 điểm (v2: dưới 3 điểm).

  Cooldown 1,7 điểm; mức tải 2,9; ε 3,2. β không đổi kết quả vì phần cộng thêm rất nhỏ so với đỉnh dự báo (ví dụ ±10 TPM trên 122.000 TPM).
- **Đổi so với v2:** IH gốc 191,50 → 196,00, LT-UA đổi cùng cỡ nhưng ngược chiều (167,00 → 163,00).
- **Đổi so với v2.1 (T48b):** Reactive gốc 200,75 → 196,00 IH, LT-UA 166,00 → 163,00; khoảng cách gốc 17,3% → 16,8%, khởi động 1200 s 27,8% → 17,8%, phút phẳng / gai 31,3% → 22,3% / 23,5%, mức tải ×0,5 19,7% → 19,7%. Ở các mức khởi động dài và phút phẳng/gai (ở v2.1 là các mức làm Reactive tăng giờ máy mạnh nhất; ở T48b Reactive khởi động 1200 s còn thấp hơn gốc), khoảng cách T48b nhỏ hơn v2.1, khả dĩ do luật deployment 2–3 instance tính cả instance đang chờ và cooldown theo request (D39). Khoảng cách ở tải ×0,5 nay không còn giảm (T48 giảm mạnh, giải thích khả dĩ khi đó: sàn 2 instance mỗi endpoint trong mục tiêu ILP (D39)). Hai giải thích này suy theo bậc thang `lt` (1b → 2 đổi cả bốn chiến lược), chưa đo riêng trên bản cắt.
- **Theo luật Pha 3 (D11):**
  - (a) vẫn không chi phối và trace đạt T6, nên **không sửa trace**.
  - θ chi phối nên đã kiểm lại Pha 2: `benchmark_theta.py` đúng định nghĩa §2.1, nhưng bài báo không cho mức latency mục tiêu, tải đo hay bảng θ. **Loại C:** giữ θ đo được, không chỉnh để tăng tiết kiệm.

  Bằng chứng ghi trong D11 là số v2 (“các yếu tố khác dưới 5 điểm”). Ở T48b, thời gian khởi động 2,4 điểm và dao động phút 6,7 điểm. Quyết định không đổi.
- **Giới hạn:** bản cắt 12–15h không có giờ 5–9, là các giờ khó nhất, nên SLA gần như không đổi ở mọi mức θ. Không suy từ đây rằng θ +30% an toàn: θ đo theo tỉ lệ cả ngày (Bloom 528, Llama-2 1315, cao hơn v2 37% và 35%) từng cho TTFT P95 Llama-2 7073 s trên trace v1.

## Lệch còn lại

**Burst.** Kết quả T48b ở `E:/SageServe_results_t48b/full/sens2` (T48: `E:/SageServe_results_t48m/sens2`). Chạy: `PY=<python> bash experiments/run_sens.sh sens2 E:/SageServe_results_t48m/sens2` (10 bài, gồm `SAGE_NO_DOWN=1` cho LT-UA tắt luật giảm). Phân tích: `python experiments/analyze_burst_cut.py E:/SageServe_results_t48m/sens2`. Một burst ×8 dài 10 phút:

| Vị trí | Chiến lược | IH | Vi phạm Llama-2 | Vi phạm Bloom | Bộ nhớ Llama-2 hồi về < 70% |
|---|---|---:|---:|---:|---:|
| Trong 20 phút cuối giờ | Reactive | 289,25 | 36,80% | 44,77% | 1168 s |
| | LT-U | 162,50 | 60,73% | 61,90% | 4800 s |
| | **LT-UA** | 302,25 | **35,99%** | **50,17%** | **1054 s** |
| Ngoài 20 phút cuối giờ | Reactive | 289,50 | 30,76% | 43,15% | 966 s |
| | LT-U | 163,25 | 66,72% | 65,35% | 6600 s |
| | LT-UA | 163,25 | 66,72% | 65,35% | 6600 s |

- LT-UA hơn LT-U đúng như §7.2.7 khi burst rơi vào cửa sổ. Khi burst nằm ngoài, LT-UA lại trùng LT-U như v2, v2.1 (bảng); bản trước khác, khả dĩ do D38 (LT-UA tăng thêm khi tải vượt xa dự báo, cả ngoài cửa sổ 20 phút cuối giờ), nay cách so E chỉ áp trong cửa sổ. Bài báo không cho thời điểm burst: **loại C**.
- Vi phạm cao hơn Reactive là hệ quả của thiết kế: LT-I, LT-U không vượt mục tiêu ILP (§7.2.7).
- Tắt luật ≤ 0,5× nay không đổi kết quả (LT-UA tắt luật giảm: 35,99% trong cửa sổ, 66,72% ngoài cửa sổ; v2.1: không đổi).

**A100 và H100.** Bản cắt: A100 16,8%, H100 19,1% (Llama-2 15,9%, Bloom 25,9%), A100 nay kém H100 (chênh có dấu −2,3 điểm), như v2.1 ( A100 17,3%, H100 18,6%, A100 không hơn). Tăng thời gian khởi động A100 lên 1200 s cho 17,8%, tức khoảng cách **tăng** so với gốc (v2: 11,2%, không tăng). Điều này hợp với lý giải của Phụ lục A (“longer model loading times”): lãng phí khi tăng máy của Reactive lên 4,83 instance-hours (gốc 3,04). Bài báo không cho thời gian tải A100: **loại C**.

**Cuối tuần:** cần bài `week` của Pha 4, sẽ ghi vào `RESULTS.md`.
