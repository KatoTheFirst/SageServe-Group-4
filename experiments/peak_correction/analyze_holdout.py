"""Summarize the four completed Tuesday runs using the T48b instance-hour and latency definitions."""
import argparse
from pathlib import Path

import pandas as pd

from analyze_s4 import ROUTING_DELAY, analyze, concat, sla_of
from experiments.peak_correction.run_holdout import MODES, TRACE


def summarize(root, out, trace_name=TRACE, modes=MODES):
    trace = pd.read_csv(f"traces/{trace_name}.csv", usecols=["request_id", "workload_type", "scenario"])
    scenario = trace.set_index("request_id", verify_integrity=True).scenario
    niw_arrivals = trace.workload_type.eq("dev").sum()
    iw_arrivals = trace.workload_type.eq("prod").sum()
    per_model, summary, per_tier, peaks = [], [], [], []
    for mode in modes:
        path = root / mode
        last = pd.read_csv(path / "simulator.csv").iloc[-1]
        if last.event != "end" or last.time < 86400:
            raise ValueError(f"{mode}: incomplete simulator run")
        expected_files = {f"{h}.csv" for h in range(24)}
        for kind in ("summary", "memory", "global_router"):
            if {f.name for f in (path / kind).glob("*.csv")} != expected_files:
                raise ValueError(f"{mode}: expected 24 hourly {kind} files")
        models, per15, _ = analyze(path, skip_hours=1)
        per_model.append(models.rename_axis("model").reset_index().assign(mode=mode))
        responses = concat(str(path / "global_router/*.csv"))
        if responses.request_id.duplicated().any():
            raise ValueError(f"{mode}: duplicate completion IDs")
        responses["tier"] = responses.request_id.map(scenario)
        if responses.tier.isna().any():
            raise ValueError(f"{mode}: completion missing from trace")
        iw = responses.loc[responses.workload_type == "prod"].copy()
        iw["miss"] = iw.ttft - ROUTING_DELAY > sla_of(iw)
        tiers = iw.groupby("tier").agg(done=("miss", "size"), misses=("miss", "sum"),
                                      miss_fraction=("miss", "mean"), ttft_p95_s=("ttft", lambda t: t.quantile(.95)))
        per_tier.append(tiers.reset_index().assign(mode=mode))
        niw = responses.loc[(responses.workload_type == "dev") & (responses.completion_time <= 86400)]
        llama = models.loc["llama2-70b"]
        summary.append({
            "mode": mode, "total_ih": models.instance_hours.sum(), "llama2_ih": llama.instance_hours,
            "total_ih_before_end_tick": per15.loc[per15.bin < 96, "instance"].sum() / 4,
            "llama2_iw_ttft_q3_s": llama.iw_ttft_q3, "llama2_iw_ttft_p95_s": llama.iw_ttft_p95,
            "llama2_iw_sla_miss_pct": llama["iw_sla_miss_%"], "iw_completed": len(iw),
            "iw_pending_at_end": iw_arrivals - iw.completion_time.le(86400).sum(),
            "niw_arrivals": niw_arrivals, "niw_done_on_time_by_end": niw.response_time.le(86400).sum(),
            "niw_pending_at_end": niw_arrivals - len(niw),
        })
        if mode != "reactive":
            log = pd.read_csv(path / "ilp_peak_log.csv")
            log = log.loc[log.hour.between(1, 23)].copy()
            if len(log) != 368 or log.actual_iw_peak_tpm.isna().any() or log.duplicated(["model", "region", "hour"]).any():
                raise ValueError(f"{mode}: incomplete ILP peak log")
            log["covered"] = log.corrected_iw_peak_tpm >= log.actual_iw_peak_tpm
            peaks.append(log.assign(mode=mode))

    out.mkdir(parents=True, exist_ok=True)
    table = pd.DataFrame(summary).set_index("mode")
    ref = table.loc["reactive"]
    table["total_ih_saving_pct"] = 100 * (1 - table.total_ih / ref.total_ih)
    table["llama2_ih_saving_pct"] = 100 * (1 - table.llama2_ih / ref.llama2_ih)
    table["llama2_ttft_p95_change_pct"] = 100 * (table.llama2_iw_ttft_p95_s / ref.llama2_iw_ttft_p95_s - 1)
    table["meets_ih_and_p95_criteria"] = ((table.total_ih < ref.total_ih)
                                          & (table.llama2_iw_ttft_p95_s <= 1.10 * ref.llama2_iw_ttft_p95_s))
    logs = pd.concat(peaks)
    for col in ["actual_iw_peak_tpm", "raw_iw_peak_tpm"]:
        spread = logs.groupby(["model", "region", "hour"])[col].agg(["min", "max"])
        if (spread["max"] - spread["min"]).abs().max() > 1e-6:
            raise ValueError(f"Runs disagree on {col}")
    table.to_csv(out / "holdout_summary.csv")
    pd.concat(per_model).to_csv(out / "holdout_models.csv", index=False)
    pd.concat(per_tier).to_csv(out / "holdout_tiers.csv", index=False)
    logs.groupby("mode").agg(covered=("covered", "sum"), observations=("covered", "size"),
                             coverage=("covered", "mean")).to_csv(out / "holdout_peak_coverage.csv")
    print(table.round(3).to_string())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs", type=Path, default=Path("results/peak_section3"))
    parser.add_argument("--out", type=Path, default=Path("results/peak_section3/analysis"))
    args = parser.parse_args()
    summarize(args.runs, args.out)
