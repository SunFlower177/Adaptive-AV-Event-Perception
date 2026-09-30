"""Export a compact, source-indexed streaming evidence table without new inference."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import re
from statistics import fmean, median
from research.artifacts import ROOT, sha256, write_json


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--continuous-report", type=Path, required=True)
    parser.add_argument("--ablation-report", type=Path, required=True)
    parser.add_argument("--output-name", required=True)
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", args.output_name):
        raise ValueError("Expected a simple local output name")
    continuous = json.loads(args.continuous_report.read_text(encoding="utf-8"))
    controls = json.loads(args.ablation_report.read_text(encoding="utf-8"))
    if not continuous["complete_declared_protocol"] or not controls["complete_declared_protocol"]:
        raise ValueError("Complete protocols required")
    expected_parents = {(r["run_id"], r["sha256"]) for r in continuous["source_runs"]}
    actual_parents = {(r["parent_run"], r["parent_run_sha256"]) for r in controls["source_runs"]}
    if expected_parents != actual_parents or len(actual_parents) != len(controls["source_runs"]):
        raise ValueError("Control reports do not match the raw stream parents")
    primary = [r for r in continuous["quality_comparisons"]
               if r["scope"] == "mean_original_clip" and r["metric"] == "avg_type"]
    ablations = [r for r in controls["quality_comparisons"]
                 if r["scope"] == "mean_original_clip" and r["metric"] == "avg_type"]
    timing, transitions, recovery = [], [], []
    for profile in ("clean", "staged_noise_blur"):
        for model in ("A4", "A5", "four_model_replay"):
            rows = [r for r in continuous["timing_per_stream"]
                    if (r["profile"], r["model"]) == (profile, model)]
            timing.append({"profile": profile, "model": model, "stream_replicates": len(rows),
                           "mean_component_ms": 1000*fmean(r["processing_mean_seconds"] for r in rows),
                           "median_stream_p95_ms": 1000*median(r["processing_p95_seconds"] for r in rows),
                           "max_stream_p95_ms": 1000*max(r["processing_p95_seconds"] for r in rows),
                           "fraction_over_one_second": fmean(r["fraction_processing_over_one_second"] for r in rows)})
        for model in ("A4", "A5"):
            rows = [r for r in continuous["transition_summaries"]
                    if (r["profile"], r["model"], r["head"]) == (profile, model, "combined")]
            total = lambda key: sum(r[key] for r in rows)
            n, reactive = total("n_events"), total("n_detected_nonpreactive")
            transitions.append({"profile": profile, "model": model, "head": "combined",
                "event_records": n, "missed_fraction": total("n_missed_events")/n,
                "detected_preactive_fraction_of_all_events": total("n_detected_preactive")/n,
                "conditional_nonpreactive_onset_delay_bins": sum(
                    (r["detected_nonpreactive_mean_onset_delay_bins"] or 0)*r["n_detected_nonpreactive"]
                    for r in rows)/reactive if reactive else None,
                "negative_bin_false_positive_rate": total("false_positive_class_bins")/total("negative_class_bins"),
                "offset_censored": total("n_offset_censored"), "offset_eligible": total("n_offset_eligible")})
    for model in ("A4", "A5"):
        for head in ("audio", "video", "combined"):
            rows = [r for s in continuous["recovery"] if s["eligible"]
                    for r in s["records"] if (r["model"], r["head"]) == (model, head)]
            recovery.append({"model": model, "head": head, "sequences": len(rows),
                             "decision_recovered": sum(not r["decision_recovery"]["right_censored"] for r in rows),
                             "threshold_recovered": sum(not r["threshold_recovery"]["right_censored"] for r in rows)})
    memory = {}
    for model in ("A4", "A5"):
        rows = [r for r in continuous["memory_per_stream"] if r["model"] == model]
        memory[model] = {"array_payload_min_bytes": min(r["max_algorithm_array_bytes"] for r in rows),
                         "array_payload_max_bytes": max(r["max_algorithm_array_bytes"] for r in rows)}
    memory["process_rss_max_bytes"] = max(r["max_sampled_process_rss"] for r in continuous["memory_per_stream"])
    memory["gpu_allocated_max_bytes"] = max(r["peak_gpu_allocated_bytes"] for r in continuous["source_runs"])
    memory["gpu_reserved_max_bytes"] = max(r["peak_gpu_reserved_bytes"] for r in continuous["source_runs"])
    horizons = sorted({(r["restored_start_bin"], r["horizon_bins"]) for r in continuous["recovery"] if r["eligible"]})
    minimum_suffix = sorted({r["minimum_observed_suffix"] for r in continuous["recovery"] if r["eligible"]})
    tolerance = sorted({r["threshold_tolerance"] for r in continuous["recovery"] if r["eligible"]})
    summary = {"restored_start_and_horizon_pairs": horizons, "minimum_suffix_bins": minimum_suffix,
               "threshold_tolerance": tolerance, "source_sha256": {p.as_posix(): sha256(p) for p in (args.continuous_report, args.ablation_report)},
               "generator_sha256": sha256(__file__), "main_type_rows": primary, "ablation_type_rows": ablations,
               "timing_rows": timing, "memory": memory, "recovery_counts": recovery,
               "joint_transition_rows": transitions, "new_confidence_intervals": False,
               "recovery_eligible_sequences": sum(s["eligible"] for s in continuous["recovery"]),
               "recovery_excluded_groups": continuous["recovery_excluded_groups_missing_restored_replicates"],
               "limits": ["Only one predeclared primary continuous contrast; other intervals are pointwise diagnostics",
                          "Stream/order/seed repetitions are correlated; descriptive counts are not independent samples",
                          "Recovery means clean-counterfactual agreement, not correctness",
                          "Timing excludes camera/transport; memory RSS includes all four models and logging",
                          "No retuning, equivalence or noninferiority claim"]}
    target = ROOT/"results/processed"/(args.output_name+".json")
    write_json(target, summary)
    lines = ["# Streaming evidence", "", "Generated from complete stored reports; no new inference, tuning or intervals.", ""]
    def table(title, headers, rows):
        lines.extend(["## "+title, "", "| "+" | ".join(headers)+" |",
                      "| "+" | ".join("---" for _ in headers)+" |"])
        lines.extend("| "+" | ".join(map(str, row))+" |" for row in rows)
        lines.append("")
    def quality_rows(rows):
        return [[r["profile"], r["candidate"]+" - "+r["reference"],
                 f'{r["reference_mean"]:.5f}', f'{r["candidate_mean"]:.5f}',
                 f'{r["mean_difference"]:+.5f}', f'[{r["ci95_low"]:+.5f}, {r["ci95_high"]:+.5f}]']
                for r in rows]
    headers = ["Profile", "Contrast", "Reference Type F1", "Candidate Type F1", "Difference (pp)", "95% CI (pp)"]
    table("Original clip Type@segment", headers, quality_rows(primary))
    lines.extend(["Primary: staged A5 minus A4. Paired bootstrap uses "+str(primary[0]["n_pairs"])+" complete stream groups,",
                  "averaging order/seed replicates before resampling. Other rows are secondary.", ""])
    table("Fixed component controls", headers, quality_rows(ablations))
    lines.extend(["Controls have pointwise intervals. These are fixed-setting diagnostics, not selection.",
                  "Retain near-zero interval endpoints when assessing whether zero is included.",
                  "An interval containing zero does not establish equivalence or noninferiority.", ""])
    table("Observed processing", ["Profile", "Model", "Stream replicates", "Mean ms", "Median stream p95 ms", "Largest stream p95 ms", "Fraction >1s"],
          [[r["profile"], r["model"], r["stream_replicates"], f'{r["mean_component_ms"]:.3f}',
            f'{r["median_stream_p95_ms"]:.3f}', f'{r["max_stream_p95_ms"]:.3f}', r["fraction_over_one_second"]]
           for r in timing])
    lines.extend(["A4/A5 costs include shared encoding and that model. Four-model replay also includes",
                  "all model steps and serialization/logging. Median stream p95 is not a pooled p95.",
                  "Add one-second observation accumulation; no camera/transport latency was measured.", ""])
    table("Joint event transitions", ["Profile", "Model", "Event records", "Missed %", "Preactive % of all events", "Conditional onset bins", "Negative-bin FP %", "Offset censored/eligible"],
          [[r["profile"], r["model"], r["event_records"], f'{100*r["missed_fraction"]:.3f}',
            f'{100*r["detected_preactive_fraction_of_all_events"]:.3f}',
            f'{r["conditional_nonpreactive_onset_delay_bins"]:.3f}',
            f'{100*r["negative_bin_false_positive_rate"]:.3f}',
            str(r["offset_censored"])+"/"+str(r["offset_eligible"])] for r in transitions])
    lines.extend(["Pooled descriptive event records repeat streams across orders/seeds. Conditional delay",
                  "excludes misses and preactive events; lower delay alone does not establish better detection.", ""])
    table("Observed clean-counterfactual recovery", ["Model", "Head", "Sequences", "Decision recovered", "Threshold recovered"],
          [[r[k] for k in ("model", "head", "sequences", "decision_recovered", "threshold_recovered")] for r in recovery])
    lines.extend([str(summary["recovery_eligible_sequences"])+" eligible pairs; observed (zero-based restored start, suffix length)="+str(horizons)+".",
                  "Minimum matching suffix bins="+str(minimum_suffix)+"; threshold tolerance="+str(tolerance)+".",
                  "Non-recovery is right-censored, not an estimate of eventual recovery.",
                  "Return to clean behavior does not establish correctness.", "",
                  "Memory payload bytes: A4="+str(memory["A4"]["array_payload_max_bytes"])+
                  "; A5="+str(memory["A5"]["array_payload_max_bytes"])+".",
                  "Peak sampled shared process RSS="+str(memory["process_rss_max_bytes"])+
                  " bytes; GPU allocated="+str(memory["gpu_allocated_max_bytes"])+
                  ", reserved="+str(memory["gpu_reserved_max_bytes"])+" bytes.",
                  "Array payload excludes Python/encoder overhead; process RSS includes four models,",
                  "buffers, accumulated records and previous postprocessing. It is not per-model RSS.", ""])
    path=ROOT/"results/tables"/(args.output_name+".md")
    path.write_text("\n".join(lines).rstrip()+"\n",encoding="utf-8")
    print(json.dumps({"summary":str(target),"table":str(path),"new_inference":False}),flush=True)


if __name__ == "__main__":
    main()
