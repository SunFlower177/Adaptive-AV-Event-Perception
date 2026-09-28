"""Summarize completed saved-output failure audits without inference or new intervals."""
from __future__ import annotations
import argparse, csv, datetime as dt, json, math
from pathlib import Path
from research.artifacts import ROOT, sha256, write_json

HEADS = {"audio": "a", "video": "v", "combined": "av"}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--offline-run", required=True)
    parser.add_argument("--causal-run", required=True)
    parser.add_argument("--output-name", required=True)
    args = parser.parse_args()
    for value in (args.offline_run, args.causal_run, args.output_name):
        if Path(value).name != value or "/" in value or "\\" in value:
            raise ValueError("Expected a local identifier")
    sources, runs = {}, {}
    def load(path):
        path = Path(path)
        if not path.is_absolute():
            path = ROOT / path
        if not path.resolve().is_relative_to(ROOT.resolve()):
            raise ValueError("Nonlocal artifact")
        sources[path.relative_to(ROOT).as_posix()] = sha256(path)
        return json.loads(path.read_text(encoding="utf-8"))
    for run_id in (args.offline_run, args.causal_run):
        run = load(ROOT / "results/raw" / run_id / "run.json")
        if run["status"] != "completed":
            raise ValueError("Incomplete source")
        for name, expected in run["output_sha256"].items():
            if sha256(ROOT / "results/raw" / run_id / name) != expected:
                raise ValueError("Source output changed: " + name)
        runs[run_id] = run
    a, b = (runs[r] for r in (args.offline_run, args.causal_run))
    population = {r["clip_id"] for r in a["dataset_population"]}
    if (population != {r["clip_id"] for r in b["dataset_population"]} or
            a["config"]["split"] != b["config"]["split"]):
        raise ValueError("Mismatched populations")
    n = len(population)
    def report(run_id, suffix):
        data = load(ROOT / "results/processed/failures" / (run_id + suffix + ".json"))
        if data["parent_run"] != run_id or data["parent_run_sha256"] != sha256(ROOT / "results/raw" / run_id / "run.json"):
            raise ValueError("Parent identity changed")
        if data.get("n_clips", n) != n:
            raise ValueError("Population size mismatch")
        return data
    diagnostics, pooled, durations = {}, [], []
    for run_id, trials in ((args.offline_run, ("A0-segment", "A1", "A2", "A3")),
                           (args.causal_run, ("A4", "A5"))):
        for trial in trials:
            data = report(run_id, "-clean-seed13-" + trial)
            diagnostics[trial] = data
            metric_path = ROOT / "results/raw" / run_id / "trials/clean-seed13" / trial / "metrics.json"
            metrics = load(metric_path)
            index = json.loads((ROOT / "results/raw" / run_id / "predictions.json").read_text(encoding="utf-8"))["trial_artifacts"]
            matched = [r for r in index if r["cell_id"] == "clean-seed13" and r["trial_id"] == trial]
            if len(matched) != 1 or sha256(metric_path) != matched[0]["metrics_sha256"]:
                raise ValueError("Saved metric identity changed")
            for head, suffix in HEADS.items():
                row = {"trial": trial, "head": head,
                       "original_video_averaged_segment_f1": metrics["aggregate"]["F_seg_" + suffix],
                       "original_video_averaged_event_f1": metrics["aggregate"]["F_event_" + suffix],
                       **data["aggregate"][head]}
                for level in ("segment", "event"):
                    counts = {key: sum(r[key] for r in data["per_class"] if r["head"] == head and r["level"] == level)
                              for key in ("tp", "fp", "fn")}
                    tp, fp, fn = (counts[key] for key in ("tp", "fp", "fn"))
                    expected = 100 * 2 * tp / (2 * tp + fp + fn) if tp + fp + fn else 100.
                    if not math.isclose(expected, row[level + "_f1_micro_dataset"], abs_tol=1e-10):
                        raise ValueError("Pooled F1/count mismatch")
                    row.update({level + "_" + k: v for k, v in counts.items()})
                    row[level + "_precision_percent"] = 100 * tp / (tp + fp) if tp + fp else None
                    row[level + "_recall_percent"] = 100 * tp / (tp + fn) if tp + fn else None
                pooled.append(row)
            durations.extend({"trial": trial, **row} for row in data["duration_summary"])
    changes, cases, traces = [], [], []
    for run_id, reference, candidate in ((args.offline_run, "A0-segment", "A1"),
                                         (args.offline_run, "control_static_threshold", "A2"),
                                         (args.causal_run, "A4", "A5")):
        data = report(run_id, "-compare-" + candidate + "-vs-" + reference)
        if (data["reference"], data["candidate"]) != (reference, candidate):
            raise ValueError("Comparison identity mismatch")
        changes.extend({"reference": reference, "candidate": candidate, **row} for row in data["summary"])
        cases.extend({"reference": reference, "candidate": candidate, **row} for row in data["selected_cases"])
        if run_id == args.offline_run:
            trace = report(run_id, "-compare-" + candidate + "-vs-" + reference + "-verification-traces")
            if trace["encoder_inference"]:
                raise ValueError("Unexpected encoder inference")
            for item in trace["traces"]:
                entry = {"reference": reference, "candidate": candidate, "selection": item["selection"], "trials": {}}
                for trial, values in item["trials"].items():
                    if not values["saved_final_predictions_exactly_reproduced"]:
                        raise ValueError("Failed reconstruction")
                    entry["trials"][trial] = {
                        "joint_stage1_events": values["stage1_events"]["combined"],
                        "joint_final_events": values["final_events"]["combined"],
                        "joint_verification_mode": values["verification_mode"]["combined"],
                        "joint_attempts": [{k: v[k] for k in ("event", "score", "accepted")}
                                           for v in values["details"]["verification"]["combined"]]}
                traces.append(entry)
    stages = {trial: report(args.offline_run, "-clean-seed13-" + trial + "-stages")["pooled_counts"]
              for trial in ("A0-segment", "A1", "A2", "control_static_threshold")}
    modes = report(args.offline_run, "-clean-seed13-verification-modes")
    if modes["encoder_inference"] or not modes["all_saved_final_outputs_reproduced_exactly"]:
        raise ValueError("Verification audit did not reproduce saved outputs")
    # Independent consistency checks across stage, pooled-count, and paired-change reports.
    for row in pooled:
        if row["trial"] in stages:
            stage = stages[row["trial"]][row["head"]]
            if (row["segment_tp"], row["segment_fp"], row["segment_fn"]) != (
                    stage["final_true_positive_bins"], stage["final_false_positive_bins"], stage["final_false_negative_bins"]):
                raise ValueError("Stage/diagnostic count mismatch")
    for row in changes:
        if row["cell_id"] != "clean-seed13":
            continue
        def counts(trial):
            if trial in stages:
                s = stages[trial][row["head"]]
                return s["final_true_positive_bins"], s["final_false_positive_bins"]
            match = next(v for v in pooled if v["trial"] == trial and v["head"] == row["head"])
            return match["segment_tp"], match["segment_fp"]
        rtp, rfp = counts(row["reference"]); ctp, cfp = counts(row["candidate"])
        if (ctp - rtp, cfp - rfp) != (row["gained_tp"] - row["lost_tp"], row["added_fp"] - row["removed_fp"]):
            raise ValueError("Paired-change/pooled-count mismatch")
    result = {"generated_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
              "generator_sha256": sha256(__file__), "source_sha256": sources,
              "n_clips": n, "split": a["config"]["split"], "encoder_inference": False,
              "new_statistical_intervals": False, "clean_pooled_metrics": pooled,
              "paired_changes": changes, "selected_cases": cases, "selected_joint_traces": traces,
              "clean_stage_counts": stages, "clean_verification_modes": modes["summary"],
              "clean_duration_summary": durations,
              "limits": ["Post-hoc descriptive analysis; no method selection",
                         "Clean pooled metrics supplement and do not replace original video-averaged metrics",
                         "Selected cases show both signs and do not estimate population frequency",
                         "All-cell counts repeat videos across conditions; not independent evidence units",
                         "Duration recall is mean target-event bin recall, not event detection recall",
                         "Interval-cache hashes were first catalogued by the reconstruction audits",
                         "Cached causal diagnostics do not measure live latency or recovery"]}
    target = ROOT / "results/processed/failures" / (args.output_name + ".json")
    write_json(target, result)
    for suffix, rows in (("metrics", pooled), ("changes", changes), ("duration", durations)):
        path = ROOT / "results/tables" / (args.output_name + "-" + suffix + ".csv")
        with path.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
            writer.writeheader(); writer.writerows(rows)
    lines = ["# Saved-output failure evidence: " + a["config"]["split"], "",
             f"Clean population: {n} clips. Descriptive; no new inference or statistical intervals.", "",
             "Original metrics average per-video class-macro scores. Pooled metrics sum class counts over the dataset.",
             "Changing aggregation changes the estimand; pooled gains do not override the frozen primary outcome.", "",
             "| Trial | Head | Original segment F1 | Pooled segment F1 | Original event F1 | Pooled event F1 |",
             "| --- | --- | ---: | ---: | ---: | ---: |"]
    for r in pooled:
        lines.append(f"| {r['trial']} | {r['head']} | {r['original_video_averaged_segment_f1']:.4f} | {r['segment_f1_micro_dataset']:.4f} | {r['original_video_averaged_event_f1']:.4f} | {r['event_f1_micro_dataset']:.4f} |")
    lines += ["", "## Clean paired changes", "",
              "| Candidate minus reference | Head | Changed bins | Changed clips | TP gained/lost | FP added/removed | Original segment F1 change (pp) |",
              "| --- | --- | ---: | ---: | --- | --- | ---: |"]
    for r in changes:
        if r["cell_id"] == "clean-seed13":
            lines.append(f"| {r['candidate']} minus {r['reference']} | {r['head']} | {r['changed_bins']} | {r['changed_clips']} | {r['gained_tp']}/{r['lost_tp']} | {r['added_fp']}/{r['removed_fp']} | {r['mean_candidate_minus_reference_f1']:+.4f} |")
    lines += ["", "## Selected clean cases", "",
              "Largest decrease and increase in original joint segment F1 among clips with joint targets; deterministic clip-ID ties.", "",
              "| Candidate minus reference | Direction | Clip | Joint F1 change (pp) |",
              "| --- | --- | --- | ---: |"]
    for r in cases:
        lines.append(f"| {r['candidate']} minus {r['reference']} | {r['direction']} | {r['clip_id']} | {r['candidate_minus_reference_f1']:+.4f} |")
    lines += ["", "## Limits", "", *["- " + v for v in result["limits"]], "",
              "Full-precision tables, stage counts, duration summaries and exact-case traces are indexed in " + target.relative_to(ROOT).as_posix() + ".", ""]
    (ROOT / "results/tables" / (args.output_name + ".md")).write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps({"output": target.relative_to(ROOT).as_posix(), "sources": len(sources),
                      "pooled_rows": len(pooled), "change_rows": len(changes), "selected_cases": len(cases),
                      "model_inference": False, "count_consistency_checks": "passed"}))


if __name__ == "__main__":
    main()
