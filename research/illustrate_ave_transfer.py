"""Canonical AVE error counts and fixed illustrative cases from saved decoding."""
from __future__ import annotations
import argparse
import csv
import json
from pathlib import Path
import textwrap
import numpy as np
from research.artifacts import ROOT, sha256, write_json
from research.compare_runs import read_run
from research.check_integrity import verify_child_artifacts
from research.sweep_resume import validate_cell_index
from research.populations import labels_for
from research.evaluate_ave import event_counts, f1_counts

PAIRS = (("A0-segment", "A1"), ("control_static_threshold", "A2"), ("A1", "A3"))


def changed_accuracy(reference, candidate, truth):
    a, b, y = (np.asarray(v) for v in (reference, candidate, truth))
    if a.shape != b.shape or a.shape != y.shape or a.shape != (10,):
        raise ValueError("Expected matching ten-bin canonical labels")
    return {"changed_bins": int((a != b).sum()),
            "gained_correct": int(((a != y) & (b == y)).sum()),
            "lost_correct": int(((a == y) & (b != y)).sum()),
            "changed_wrong_to_wrong": int(((a != b) & (a != y) & (b != y)).sum()),
            "candidate_minus_reference_accuracy": float(100*((b == y).mean()-(a == y).mean()))}


def plot_case(path, labels, truth, reference, candidate, row):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import ListedColormap
    from matplotlib.patches import Patch
    values = np.asarray([truth, reference, candidate])
    background = len(labels)
    colors = ["#d9e6f5", "#e9e9e9", "#c8e3d6", "#f0cb91"]
    codes = np.zeros_like(values)
    codes[0] = np.where(values[0] == background, 1, 0)
    for i in (1, 2):
        codes[i] = np.where(values[i] == truth, np.where(truth == background, 1, 2), 3)
    fig, ax = plt.subplots(figsize=(14, 4))
    ax.imshow(codes, cmap=ListedColormap(colors), vmin=0, vmax=3, aspect="auto", interpolation="nearest")
    names = list(labels)+["background"]
    for i in range(3):
        for t in range(10):
            ax.text(t, i, textwrap.fill(names[values[i, t]].replace("_", " "), 16),
                    ha="center", va="center", fontsize=7)
    ax.set_yticks([0, 1, 2], ["Joint target", row["reference"], row["candidate"]], fontsize=9)
    ax.set_xticks(range(10))
    ax.set_xlabel("One-second source bin")
    ax.set_title(row["clip_id"]+" / clean / "+row["direction"]+
                 "\nCanonical accuracy difference "+f'{row["candidate_minus_reference_accuracy"]:+.1f} pp'+
                 "; selected extreme, descriptive", fontsize=11)
    ax.set_xticks(np.arange(-.5, 10, 1), minor=True)
    ax.set_yticks(np.arange(-.5, 3, 1), minor=True)
    ax.grid(which="minor", color="white", linewidth=2)
    ax.tick_params(which="minor", length=0)
    fig.legend(handles=[Patch(color=colors[i], label=name) for i, name in enumerate(
        ("Joint event target", "Correct background / background target", "Correct event", "Incorrect prediction"))],
        loc="lower center", ncol=4, fontsize=8)
    fig.tight_layout(rect=(0, .08, 1, 1))
    outputs = []
    for extension in ("png", "pdf"):
        target = path.with_suffix("."+extension)
        fig.savefig(target, dpi=180, bbox_inches="tight")
        outputs.append(target.relative_to(ROOT).as_posix())
    plt.close(fig)
    return outputs


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-id", required=True)
    args = parser.parse_args()
    run, metrics, _, path = read_run(args.run_id)
    config = run["config"]
    if run["kind"] != "frozen_evaluation_matrix" or config["dataset"] != "AVE":
        raise ValueError("Complete frozen AVE matrix required")
    for name, digest in run["output_sha256"].items():
        if sha256(path/name) != digest:
            raise ValueError("Source output changed")
    canonical_path = ROOT/"configs/ave_canonical_test.json"
    if sha256(canonical_path) != run["source_snapshot"]["files"]["configs/ave_canonical_test.json"]:
        raise ValueError("Canonical targets changed since evaluation")
    predictions = json.loads((path/"predictions.json").read_text(encoding="utf-8"))
    index = predictions["trial_artifacts"]
    validate_cell_index({"trial_artifacts": index, "cell_metrics": metrics["cell_metrics"],
                         "completed_cells": len(config["cells"])}, config["trials"], config["cells"])
    checked, errors = verify_child_artifacts(path, predictions)
    if errors:
        raise ValueError(errors)
    labels = labels_for("AVE")
    canonical = json.loads(canonical_path.read_text(encoding="utf-8"))
    if canonical["background_index"] != len(labels):
        raise ValueError("Vocabulary mismatch")
    targets = {r["source_id"]: np.asarray(r["segment_class_indices"], dtype=int)
               for r in canonical["targets"]}
    expected = {r["clip_id"]: r["source_id"] for r in run["dataset_population"]}
    data, historical, child_hashes = {}, [], {}
    reconstructed = 0
    for entry in index:
        item = json.loads((path/entry["metrics_path"]).read_text(encoding="utf-8"))
        rows = {r["clip_id"]: r for r in item["per_clip"]}
        if len(rows) != len(item["per_clip"]) or {k:r["source_id"] for k,r in rows.items()} != expected:
            raise ValueError("Source population mismatch")
        for row in rows.values():
            truth = targets[row["source_id"]]
            for head, values in row["decoded"].items():
                output = np.asarray(values, dtype=int)
                if output.shape != (10,) or ((output < 0) | (output > len(labels))).any():
                    raise ValueError("Invalid canonical decoding")
                gt = np.arange(len(labels))[:, None] == truth[None, :]
                dense = np.arange(len(labels))[:, None] == output[None, :]
                counts = [(dense & gt).sum(), (dense & ~gt).sum(), (~dense & gt).sum()]
                derived = {head+"_canonical_accuracy": float(100*np.mean(output == truth)),
                           head+"_segment_f1_macro_clip": 100*f1_counts(counts),
                           head+"_event_f1_macro_clip": 100*f1_counts(event_counts(dense, gt))}
                if any(value != row["metrics"][key] for key, value in derived.items()):
                    raise ValueError("Saved decoding does not reproduce metrics")
                reconstructed += 1
        data[(entry["trial_id"], entry["cell_id"])] = rows
        child_hashes[entry["metrics_path"]] = entry["metrics_sha256"]
        delta = [r["metrics"]["combined_canonical_accuracy"]-
                 r["metrics"]["combined_historical_first_event_accuracy"] for r in rows.values()]
        historical.append({"group": entry["trial_id"], "cell_id": entry["cell_id"],
                           "n_clips": len(rows), "canonical_minus_historical_mean_pp": float(np.mean(delta)),
                           "clips_with_different_accuracy": sum(x != 0 for x in delta),
                           "maximum_absolute_difference_pp": float(max(abs(x) for x in delta))})
    summaries, per_clip, selected, figures = [], [], [], []
    directory = ROOT/"results/figures/failures"/(args.run_id+"-canonical")
    directory.mkdir(parents=True, exist_ok=True)
    for reference, candidate in PAIRS:
        for cell in config["cells"]:
            cell_id = cell["cell_id"]
            a, b = data[(reference, cell_id)], data[(candidate, cell_id)]
            rows = [{"reference": reference, "candidate": candidate, "cell_id": cell_id,
                     "clip_id": key, "source_id": source,
                     **changed_accuracy(a[key]["decoded"]["combined"], b[key]["decoded"]["combined"], targets[source])}
                    for key, source in sorted(expected.items())]
            per_clip += rows
            summaries.append({"reference": reference, "candidate": candidate, "cell_id": cell_id,
                              "n_clips": len(rows), "changed_clips": sum(r["changed_bins"] > 0 for r in rows),
                              **{k:sum(r[k] for r in rows) for k in
                                 ("changed_bins", "gained_correct", "lost_correct", "changed_wrong_to_wrong")},
                              "mean_accuracy_difference_pp": float(np.mean(
                                  [r["candidate_minus_reference_accuracy"] for r in rows]))})
            if cell_id == "clean-seed13" and candidate in {"A1", "A2"}:
                for direction, sign in (("decline", 1), ("improvement", -1)):
                    eligible = [r for r in rows if sign*r["candidate_minus_reference_accuracy"] < 0
                                and np.any(targets[r["source_id"]] != len(labels))]
                    eligible.sort(key=lambda r: (sign*r["candidate_minus_reference_accuracy"], r["clip_id"]))
                    if eligible:
                        row = {"direction": direction, **eligible[0]}
                        selected.append(row)
                        figures += plot_case(directory/(candidate+"-"+direction+"-"+row["clip_id"]), labels,
                            targets[row["source_id"]], a[row["clip_id"]]["decoded"]["combined"],
                            b[row["clip_id"]]["decoded"]["combined"], row)
    name = args.run_id+"-canonical-diagnostics"
    report = {"parent_run": args.run_id, "parent_run_sha256": sha256(path/"run.json"),
              "generator_sha256": sha256(__file__), "canonical_sha256": sha256(canonical_path),
              "child_files_verified": checked, "metric_head_records_reconstructed": reconstructed,
              "child_metric_sha256": child_hashes, "summaries": summaries, "per_clip": per_clip,
              "canonical_historical_differences": historical, "selected_cases": selected, "figure_files": figures,
              "selection": "Clean A1-versus-A0-segment and A2-versus-static largest signed canonical accuracy gain/loss; nonempty joint targets; clip-ID ties. A3-versus-A1 aggregate counts retained.",
              "limits": ["Selected illustrations, not prevalence or confirmatory inference",
                         "Audio/video heads use joint-event targets, not complete unimodal labels",
                         "Canonical versus historical discrepancy combines different target/decoding conventions",
                         "No new encoder/detector inference, calibration or test tuning"]}
    write_json(ROOT/"results/processed/failures"/(name+".json"), report)
    for suffix, rows in (("changes", summaries), ("historical", historical)):
        with (ROOT/"results/tables"/(name+"-"+suffix+".csv")).open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
    print(json.dumps({"report": name, "reconstructed_head_records": reconstructed,
                      "selected_cases": selected, "figures": figures}), flush=True)


if __name__ == "__main__":
    main()
