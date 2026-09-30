"""Descriptive streaming examples from saved emissions; no model inference."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import numpy as np
from research.artifacts import ROOT, sha256, write_json
from research.compare_runs import read_run
from research.compare_saved_predictions import changed_counts, plot_case
from research.evaluate import llp_ground_truth, llp_clip_metrics
from research.populations import labels_for
from research.report_continuous import validate_payload, validate_observations
from research.check_integrity import verify_child_artifacts

MODELS = ("A4", "A5")
HEADS = ("audio", "video", "combined")


def select_cases(rows):
    eligible = [r for r in rows if r["target_bins"] > 0]
    selected = []
    for direction, sign in (("decline", 1), ("improvement", -1)):
        ordered = sorted((r for r in eligible if sign*r["candidate_minus_reference_f1"] < 0),
                         key=lambda r: (sign*r["candidate_minus_reference_f1"], r["clip_id"]))
        if ordered:
            selected.append({"direction": direction, **ordered[0]})
    return selected


def plot_context(path, rows, labels, truth, selected):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import ListedColormap, BoundaryNorm
    from matplotlib.patches import Patch
    start = selected["stream_start_bin"]
    pred = {m: np.asarray([r["models"][m]["prediction"]["combined"] for r in rows], bool).T
            for m in MODELS}
    changed = (pred["A4"][:, start:start+10] != pred["A5"][:, start:start+10]).sum(axis=1)
    label_index = min(range(len(labels)), key=lambda i: (-int(changed[i]), labels[i]))
    cmap = ListedColormap(["#f3f3f3", "#368b72", "#9865a8", "#d79935"])
    norm = BoundaryNorm([-.5, .5, 1.5, 2.5, 3.5], cmap.N)
    fig, axes = plt.subplots(4, 1, figsize=(13, 11),
                            gridspec_kw={"height_ratios": [3, 3, 1.7, .9]}, sharex=True)
    for ax, model in zip(axes[:2], MODELS):
        value = pred[model]
        codes = np.zeros_like(truth, dtype=int)
        codes[value & truth] = 1
        codes[value & ~truth] = 2
        codes[~value & truth] = 3
        ax.imshow(codes, aspect="auto", interpolation="nearest", cmap=cmap, norm=norm,
                  extent=[0, 100, len(labels)-.5, -.5])
        ax.set_yticks(range(len(labels)), labels, fontsize=7)
        ax.set_title(model, loc="left", fontsize=10)
        ax.axvspan(start, start+10, color="#3268a8", alpha=.12)
    xs = np.arange(100)+.5
    for model, color in (("A4", "#3579aa"), ("A5", "#c65139")):
        threshold = [r["models"][model]["threshold"]["combined"][label_index] for r in rows]
        score = []
        for r in rows:
            values = r["prefix_inputs"]["arrays"]
            alpha = r["models"][model]["alpha"]
            score.append(alpha*values["audio_scores"]["values"][label_index]
                         +(1-alpha)*values["visual_scores"]["values"][label_index])
        axes[2].plot(xs, threshold, label=model+" threshold", color=color)
        axes[2].plot(xs, score, label=model+" fused score", color=color, ls="--", alpha=.7)
    axes[2].set_ylabel("Score / threshold")
    axes[2].set_title("Largest changed class within selected clip: "+labels[label_index],
                      loc="left", fontsize=10)
    axes[2].legend(fontsize=7, ncol=4, loc="upper left")
    gates = np.asarray([[r["models"][m]["candidate_mask"]["combined"][label_index]
                         for r in rows] for m in MODELS])
    axes[3].imshow(gates, aspect="auto", interpolation="nearest", cmap="Greys", vmin=0, vmax=1,
                   extent=[0, 100, 1.5, -.5])
    axes[3].set_yticks([0, 1], ["A4 active", "A5 active"], fontsize=8)
    axes[3].set_xlabel("Synthetic stream time (seconds); one-second bins, emitted at right edge")
    for ax in axes:
        for boundary in range(10, 100, 10):
            ax.axvline(boundary, color="#999999", lw=.5, alpha=.5)
        for boundary in (30, 60, 90):
            ax.axvline(boundary, color="black", lw=.9, ls=":")
        ax.set_xlim(0, 100)
        ax.set_xticks(range(0, 101, 10))
    handles = [Patch(color=cmap(i), label=name) for i, name in enumerate(("TN", "TP", "FP", "FN"))]
    fig.legend(handles=handles, loc="upper right", ncol=4, fontsize=8)
    fig.suptitle(selected["stream_id"]+" / staged forward seed 13 / "+selected["direction"]+
                 "\nHighlighted clip: "+selected["clip_id"]+
                 "; joint F1 difference "+f'{selected["candidate_minus_reference_f1"]:+.3f} pp'+
                 "\nInput stages: clean [0,30), noise [30,60), blur [60,90), clean [90,100)",
                 fontsize=11, y=.995)
    fig.tight_layout(rect=(0, 0, 1, .99))
    outputs = []
    for extension in ("png", "pdf"):
        target = path.with_suffix("."+extension)
        fig.savefig(target, dpi=170, bbox_inches="tight")
        outputs.append(target.relative_to(ROOT).as_posix())
    plt.close(fig)
    return outputs, labels[label_index]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--continuous-report", type=Path, required=True)
    args = parser.parse_args()
    report = json.loads(args.continuous_report.read_text(encoding="utf-8"))
    if not report["complete_declared_protocol"]:
        raise ValueError("Complete reviewed stream protocol required")
    parents = [r for r in report["source_runs"]
               if (r["profile"], r["order"], r["seed"]) == ("staged_noise_blur", "forward", 13)]
    if len(parents) != 1:
        raise ValueError("Expected exactly the fixed representative run")
    record, metrics, diagnostics, path = read_run(parents[0]["run_id"])
    if sha256(path/"run.json") != parents[0]["sha256"]:
        raise ValueError("Parent changed")
    for name, digest in record["output_sha256"].items():
        if sha256(path/name) != digest:
            raise ValueError("Parent output changed: "+name)
    for name in ("research/evaluate.py", "eval_metrics.py", "research/populations.py"):
        if sha256(ROOT/name) != record["source_snapshot"]["files"][name]:
            raise ValueError("Evaluation semantics changed: "+name)
    predictions = json.loads((path/"predictions.json").read_text(encoding="utf-8"))
    checked, errors = verify_child_artifacts(path, predictions)
    if errors:
        raise ValueError(errors)
    streams = validate_payload(record, metrics, diagnostics, predictions)
    labels = labels_for("LLP")
    saved = {(r["clip_id"], r["model"]): r["metrics"] for r in metrics["per_clip"]}
    rows, inputs, context, reconstructed = [], {}, {}, 0
    for entry in predictions["stream_artifacts"]:
        observations = [json.loads(line) for line in (path/entry["path"]).read_text(encoding="utf-8").splitlines()]
        ids = streams[entry["stream_id"]]
        validate_observations(observations, ids)
        full_truth = []
        for i, clip_id in enumerate(ids):
            truth = llp_ground_truth(clip_id, labels)
            full_truth.append(truth[2])
            pair = {}
            for model in MODELS:
                pair[model] = tuple(np.asarray([r["models"][model]["prediction"][h]
                                   for r in observations[i*10:i*10+10]], dtype=np.int8).T for h in HEADS)
                values = llp_clip_metrics(pair[model], truth)
                if values != saved[(clip_id, model)]:
                    raise ValueError("Reconstructed clip metrics differ: "+clip_id)
                reconstructed += 1
            ref, cand, y = (pair["A4"][2].astype(bool), pair["A5"][2].astype(bool), truth[2].astype(bool))
            rows.append({"stream_id": entry["stream_id"], "clip_id": clip_id, "stream_start_bin": i*10,
                         **changed_counts(ref, cand, y),
                         "reference_f1": saved[(clip_id, "A4")]["F_seg_av"],
                         "candidate_f1": saved[(clip_id, "A5")]["F_seg_av"],
                         "candidate_minus_reference_f1": saved[(clip_id, "A5")]["F_seg_av"]-saved[(clip_id, "A4")]["F_seg_av"]})
            inputs[clip_id] = (y, ref, cand)
        context[entry["stream_id"]] = (observations, np.concatenate(full_truth, axis=1).astype(bool))
    chosen = select_cases(rows)
    name = record["run_id"]+"-illustrations"
    directory = ROOT/"results/figures/failures"/name
    directory.mkdir(parents=True, exist_ok=True)
    figures = []
    for row in chosen:
        stem = row["direction"]+"-"+row["clip_id"]
        figures += plot_case(directory/stem, {"reference": "A4", "candidate": "A5",
            "split": "continuous confirmation", "cell_id": "staged-forward-seed13"},
            labels, *inputs[row["clip_id"]], row)
        extra, category = plot_context(directory/(stem+"-context"),
            context[row["stream_id"]][0], labels, context[row["stream_id"]][1], row)
        figures += extra
        row["context_class"] = category
        category_index = labels.index(category)
        selected_rows = context[row["stream_id"]][0][row["stream_start_bin"]:row["stream_start_bin"]+10]
        row["context_class_details"] = {}
        for model in MODELS:
            scores, thresholds, active, predicted = [], [], [], []
            for observation in selected_rows:
                if observation["prefix_inputs"]["available"] != [True, True]:
                    raise ValueError("This illustration assumes both measured modalities are present")
                values = observation["prefix_inputs"]["arrays"]
                output = observation["models"][model]
                alpha = output["alpha"]
                scores.append(alpha*values["audio_scores"]["values"][category_index]
                              +(1-alpha)*values["visual_scores"]["values"][category_index])
                thresholds.append(output["threshold"]["combined"][category_index])
                active.append(bool(output["candidate_mask"]["combined"][category_index]))
                predicted.append(bool(output["prediction"]["combined"][category_index]))
            if predicted != [score > threshold and enabled
                             for score, threshold, enabled in zip(scores, thresholds, active)]:
                raise ValueError("Selected class decisions fail saved-score/threshold reconstruction")
            row["context_class_details"][model] = {
                "scores": scores, "thresholds": thresholds,
                "active_source_bins": [i for i, value in enumerate(active) if value],
                "predicted_source_bins": [i for i, value in enumerate(predicted) if value]}
    result = {"parent_run": record["run_id"], "parent_run_sha256": sha256(path/"run.json"),
              "complete_report": str(args.continuous_report), "complete_report_sha256": sha256(args.continuous_report),
              "generator_sha256": sha256(__file__), "child_files_verified": checked,
              "source_sha256": {str(ROOT/name): sha256(ROOT/name) for name in
                                ("data/AVVP/AVVP_eval_audio.csv", "data/AVVP/AVVP_eval_visual.csv")},
              "reconstructed_clip_model_metrics": reconstructed, "selected_cases": chosen,
              "all_clip_differences": rows, "figure_files": figures,
              "selection": "After complete aggregate review: largest signed gain/loss in original joint F1 among nonempty joint targets, staged forward seed 13, clip-ID ties; context class maximizes changed bins then label-name tie",
              "limits": ["Descriptive selected examples, not prevalence estimates or independent confirmatory results",
                         "Synthetic spliced streams and clean-reference corruption targets",
                         "Candidate masks and thresholds both affect decisions; figures do not isolate a causal mechanism",
                         "Raw input clean after second 90; buffered encoder input may recover later",
                         "No model inference, retuning or new statistical test"]}
    target = ROOT/"results/processed/failures"/(name+".json")
    write_json(target, result)
    print(json.dumps({"report": str(target), "reconstructed_metrics": reconstructed,
                      "selected_cases": chosen, "figure_files": figures}), flush=True)


if __name__ == "__main__":
    main()
