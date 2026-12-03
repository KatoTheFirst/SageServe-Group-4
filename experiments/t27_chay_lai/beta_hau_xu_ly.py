"""Tái tạo bước hậu xử lý β của báo cáo T27 (không có trong notebook nộp), theo đúng mô tả ở mục 4 báo cáo:
β(t) = 0,10 × [tổng prompt token NIW của (mô hình, vùng) trong giờ t−1] / 60; đỉnh sau β = đỉnh dự báo + β.

Dùng: python -I beta_hau_xu_ly.py <trace.csv> <forecast_comparison_detail.csv> <thư mục ra>
Ra: niw_hourly_buffer.csv, forecast_detail_with_niw_buffer.csv, buffer_comparison_by_method.csv (cùng cột với file đã nộp).
"""
import os, sys
import pandas as pd

trace, detail, out = sys.argv[1:4]
os.makedirs(out, exist_ok=True)
d = pd.read_csv(trace, usecols=["client_tenant", "model_type", "workload_type", "arrival_timestamp", "prompt_size"])
niw = d[d.workload_type == "dev"].copy()
niw["hour"] = (niw.arrival_timestamp // 3600).astype(int)
h = niw.groupby(["model_type", "client_tenant", "hour"], as_index=False).prompt_size.sum()
h["niw_tpm"] = h.prompt_size / 60
h["beta_tpm"] = 0.1 * h.niw_tpm
h.to_csv(f"{out}/niw_hourly_buffer.csv", index=False)

r = pd.read_csv(detail)
r["forecast_hour"] = r.origin_minute // 60
r["niw_source_hour"] = r.forecast_hour - 1
key = h.rename(columns={"model_type": "model", "client_tenant": "region", "hour": "niw_source_hour"})
r = r.merge(key[["model", "region", "niw_source_hour", "niw_tpm"]], on=["model", "region", "niw_source_hour"], how="left")
r["niw_tpm"] = r.niw_tpm.fillna(0.0)
r["beta_new_tpm"] = 0.1 * r.niw_tpm
r["buffered_peak_new_tpm"] = r.pred_peak_tpm + r.beta_new_tpm
r["under_peak_after"] = r.buffered_peak_new_tpm < r.actual_peak_tpm
r["under_peak_before"] = r.pred_peak_tpm < r.actual_peak_tpm
r["peak_ape_after_pct"] = 100 * (r.buffered_peak_new_tpm - r.actual_peak_tpm).abs() / r.actual_peak_tpm
r["extra_provision_pct"] = 100 * r.beta_new_tpm / r.pred_peak_tpm
r.to_csv(f"{out}/forecast_detail_with_niw_buffer.csv", index=False)

g = r.groupby("method")
c = pd.DataFrame({"n": g.size(), "mape_pct": g.mape_pct.mean(), "rmse_tpm": g.rmse_tpm.mean(),
                  "peak_ape_before_pct": g.peak_ape_pct.mean(), "peak_ape_after_pct": g.peak_ape_after_pct.mean(),
                  "under_before_count": g.under_peak_before.sum(), "under_after_count": g.under_peak_after.sum(),
                  "avg_beta_tpm": g.beta_new_tpm.mean(), "avg_extra_pct": g.extra_provision_pct.mean(),
                  "avg_train_sec": g.train_sec.mean(), "avg_predict_sec": g.predict_sec.mean()})
c["under_before_pct"] = 100 * c.under_before_count / c.n
c["under_after_pct"] = 100 * c.under_after_count / c.n
c.reset_index().to_csv(f"{out}/buffer_comparison_by_method.csv", index=False)
print(c.drop(columns=["avg_train_sec", "avg_predict_sec"]).round(2).to_string())
