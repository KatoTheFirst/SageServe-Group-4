# Admit universal trên trace tuần, seed 0

Lượt mô phỏng chạy đủ 604.800 giây trên trace `composed_week_3regions_v2` tại commit `38fd9fe8ec7de20b057864aeab373dada56f84dd` của `feature/tuan_dat`. Dùng ARIMA ngoại tuyến, bảng θ v2, LT-UA chế độ `e`, `adaptive_pressure` và `queue_router` cho cả ba vùng. Thời gian chạy thực tế là 16.069 giây.

Đã đối chiếu SHA-256 của trace, bảng θ và 25 tệp dự báo với manifest của release `traces-v2`. SHA-256 trace là `fd328d7e232695bd8548751ca55dda3bfd2f907f4080b08e922db3bfc8b2c33f`. Log ghi đúng mốc kết thúc, đủ 168 giờ và 672 ô 15 phút cho mỗi mô hình.

## Kết quả

Trace có 6.925.789 IW và 2.191.728 NIW. Bảng dưới đây dùng đủ tuần từ giờ 0. [CSV kết quả](admission_week_seed0.csv).

| Mô hình | Giờ máy | TTFT P95 IW (s) | Vi phạm SLA IW (%) | IW còn lại | NIW còn lại | Thời gian NIW trung bình (phút) | NIW xong ngoài vùng ưu tiên đầu |
|---|---:|---:|---:|---:|---:|---:|---:|
| bloom-176b | 6.180,25 | 3,973523 | 14,281536 | 249 | 168 | 89,60 | 41.360 |
| llama2-70b | 1.990,75 | 2,445428 | 6,045995 | 239 | 32 | 4,63 | 55.017 |
| llama3.1-8b | 1.021,00 | 1,368563 | 0,000000 | 15 | 13 | 0,20 | 0 |
| llama3.2-3b | 1.021,25 | 1,153859 | 0,000000 | 0 | 18 | 0,49 | 0 |
| ALL | 10.213,25 | 2,915794 | 9,674922 | 503 | 231 | 23,73 | 96.377 |

Giờ máy tính từ số instance phục vụ lớn nhất của từng mô hình trong mỗi ô 15 phút. TTFT P95 và tỷ lệ vi phạm SLA tính trên IW đã hoàn tất. Khi kiểm tra SLA, trừ một giây định tuyến cố định khỏi TTFT. Thời gian NIW đo từ lúc đến đến khi hoàn tất hoặc đến cuối tuần, lấy mốc sớm hơn. Đây là một lượt `admit_universal` với một seed.

## Tái lập

Dùng trace và dự báo tuần theo [REPRODUCE.md](../../REPRODUCE.md). Chạy từ gốc repository bằng Git Bash.

```bash
python run.py \
  seed=0 \
  end_time=604800 \
  trace=random_trace \
  trace.filename=composed_week_3regions_v2 \
  controller=us3-4models \
  performance_model.db_path=data/perf_model_4models.csv \
  global_arbiter.arima_traces=traces/forecasts/composed_week_3regions_v2 \
  global_arbiter.theta_file=data/theta_tps_v2.csv \
  router.token_count=prompt1 \
  ltua.ratio_mode=e \
  long_term_scaling=True \
  global_router=batch_admission \
  global_router.admission_mode=universal \
  output_dir=results/admission_week_seed0/admit_universal \
  controller.regions.0.arbiter=adaptive_pressure \
  controller.regions.0.model_endpoints.0.model_endpoint_router=queue_router \
  controller.regions.0.model_endpoints.1.model_endpoint_router=queue_router \
  controller.regions.0.model_endpoints.2.model_endpoint_router=queue_router \
  controller.regions.0.model_endpoints.3.model_endpoint_router=queue_router \
  controller.regions.1.arbiter=adaptive_pressure \
  controller.regions.1.model_endpoints.0.model_endpoint_router=queue_router \
  controller.regions.1.model_endpoints.1.model_endpoint_router=queue_router \
  controller.regions.1.model_endpoints.2.model_endpoint_router=queue_router \
  controller.regions.1.model_endpoints.3.model_endpoint_router=queue_router \
  controller.regions.2.arbiter=adaptive_pressure \
  controller.regions.2.model_endpoints.0.model_endpoint_router=queue_router \
  controller.regions.2.model_endpoints.1.model_endpoint_router=queue_router \
  controller.regions.2.model_endpoints.2.model_endpoint_router=queue_router \
  controller.regions.2.model_endpoints.3.model_endpoint_router=queue_router
```

```bash
python experiments/chay_phan_tich.py results/admission_week_seed0/score.log \
  python -m experiments.peak_correction.score_admission_week \
  results/admission_week_seed0/admit_universal traces/composed_week_3regions_v2.csv \
  --out results/admission_week_seed0/admission_week_seed0.csv
```
