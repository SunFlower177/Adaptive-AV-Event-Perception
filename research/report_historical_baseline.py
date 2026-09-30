"""Saved-output historical LLP test comparison, separate from innovation evidence."""
from __future__ import annotations
import argparse
import csv
import json
from pathlib import Path
import numpy as np
from research.artifacts import ROOT, sha256, write_json
from research.compare_runs import read_run
from research.check_integrity import verify_child_artifacts
from research.evaluate import evaluate_llp
from research.populations import labels_for
from research.statistics import paired_bootstrap

NAMES = ("A0-release", "A0-fixed", "A0-segment", "Candidate-relative")


def source_population(record):
    rows = record["dataset_population"]
    result = {r["clip_id"]: (r["source_id"], r["video_sha256"], r["audio_sha256"]) for r in rows}
    if (not rows or len(result) != len(rows)
            or len({r["source_id"] for r in rows}) != len(rows)):
        raise ValueError("Historical paired comparison needs unique clips and source videos")
    return result


def validate_fixed(release, fixed, raw_audio, release_config, fixed_config, release_id, release_digest):
    if (release_config["variant"] != "A0-release" or fixed_config["variant"] != "A0-fixed"
            or fixed_config.get("parent_run") != release_id
            or fixed_config.get("parent_run_sha256") != release_digest):
        raise ValueError("A0-fixed must identify its exact A0-release parent")
    expected = release_config | {"variant": "A0-fixed"}
    reduced = {k: v for k, v in fixed_config.items()
               if k not in {"parent_run", "parent_run_sha256", "execution"}}
    if expected != reduced:
        raise ValueError("Re-export changed historical inference settings")
    if set(release) != {"audio", "video", "combined"} or set(fixed) != set(release):
        raise ValueError("Historical output heads differ")
    if release["audio"] != release["video"]:
        raise ValueError("Release artifact does not preserve the historical audio-export bug")
    if fixed["audio"] != raw_audio:
        raise ValueError("Fixed audio differs from preserved parser outputs")
    if any(fixed[h] != release[h] for h in ("video", "combined")):
        raise ValueError("Re-export changed a non-audio head")


def validate_normalization_pair(full, candidate):
    expected = full | {"variant": candidate["variant"], "score_scope": "candidate_subset"}
    if full["score_scope"] != "full_vocabulary" or expected != candidate:
        raise ValueError("Normalization comparison includes unmatched settings")


def verify_run(run_id):
    record, metrics, diagnostics, path = read_run(run_id)
    if not record.get("output_sha256"):
        raise ValueError("Test report requires original writer output hashes")
    for name, digest in record["output_sha256"].items():
        if sha256(path / name) != digest:
            raise ValueError("Source output changed: " + name)
    if sha256(path / "source.zip") != record["source_snapshot"]["archive_sha256"]:
        raise ValueError("Source archive changed")
    predictions = json.loads((path / "predictions.json").read_text(encoding="utf-8"))
    for index in (predictions, diagnostics):
        _, errors = verify_child_artifacts(path, index)
        if errors:
            raise ValueError(errors)
    return record, metrics, diagnostics, predictions, path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--release", required=True)
    parser.add_argument("--fixed", required=True)
    parser.add_argument("--matrix", required=True)
    parser.add_argument("--protocol", type=Path,
                        default=ROOT / "configs/historical_baseline_test_protocol_20260930.json")
    args = parser.parse_args()
    protocol = json.loads(args.protocol.read_text(encoding="utf-8"))
    for name, digest in protocol["input_sha256"].items():
        if sha256(ROOT / name) != digest:
            raise ValueError("Frozen historical report input changed: " + name)
    if args.matrix != protocol["matched_matrix"]:
        raise ValueError("Matrix differs from the declared historical report")
    release, rm, rd, rp, rpath = verify_run(args.release)
    fixed, fm, fd, fp, fpath = verify_run(args.fixed)
    matrix, _, _, index, mpath = verify_run(args.matrix)
    if release["kind"] != "baseline_evaluation" or fixed["kind"] != "baseline_reexport":
        raise ValueError("Expected completed historical test evaluation and exact re-export")
    if matrix["kind"] != "frozen_evaluation_matrix" or matrix["config"]["backbone"] != "clip_clap":
        raise ValueError("Expected completed primary CLIP+CLAP matrix")
    for record in (release, fixed, matrix):
        if tuple(record["config"][k] for k in ("dataset", "split", "purpose")) != ("LLP", "test", "evaluation"):
            raise ValueError("Report requires evaluation on LLP test")
    if release["config"]["config_file_sha256"] != sha256(ROOT / protocol["release_config"]):
        raise ValueError("Historical parser settings differ from the declared config")
    for record in (release, fixed, matrix):
        for name in ("research/evaluate.py", "eval_metrics.py"):
            if record["source_snapshot"]["files"].get(name) != sha256(ROOT / name):
                raise ValueError("Metric implementation differs from a source run")
    population = source_population(release)
    if source_population(fixed) != population or source_population(matrix) != population:
        raise ValueError("Historical and matched runs differ in source/media population")
    ids = json.loads((ROOT / protocol["population"]).read_text(encoding="utf-8"))
    if len(ids) != len(set(ids)) or set(ids) != set(population):
        raise ValueError("Population differs from the declared annotation-valid subset")
    if not release["checkpoints"] == fixed["checkpoints"] == matrix["checkpoints"]:
        raise ValueError("Encoder checkpoints differ")
    relative_protocol = args.protocol.resolve().relative_to(ROOT).as_posix()
    if release["source_snapshot"]["files"].get(relative_protocol) != sha256(args.protocol):
        raise ValueError("Historical reporting protocol must predate the release test run")
    if len(rd.get("clip_artifacts", [])) != len(population):
        raise ValueError("Missing original parser clip checkpoints")
    validate_fixed(rp, fp, rd["audio_before_export"], release["config"], fixed["config"],
                   args.release, sha256(rpath / "run.json"))
    if fd.get("new_encoder_inference") is not False:
        raise ValueError("Fixed export must not rerun the encoders")
    trials = {t["trial_id"]: t["config"] for t in matrix["config"]["trials"]}
    trial_ids = protocol["matrix_trials"]
    validate_normalization_pair(*(trials[t] for t in trial_ids))
    views = {NAMES[0]: (rm, rp, release["config"], args.release),
             NAMES[1]: (fm, fp, fixed["config"], args.fixed)}
    for name, trial_id in zip(NAMES[2:], trial_ids):
        entries = [e for e in index["trial_artifacts"]
                   if e["trial_id"] == trial_id and e["cell_id"] == "clean-seed13"]
        if len(entries) != 1:
            raise ValueError("Expected exactly one clean matched trial")
        entry = entries[0]
        metrics = json.loads((mpath / entry["metrics_path"]).read_text(encoding="utf-8"))
        pred = json.loads((mpath / entry["predictions_path"]).read_text(encoding="utf-8"))
        views[name] = (metrics, pred, trials[trial_id], args.matrix)
    labels = labels_for("LLP")
    rows, vectors, reconstructed = [], {}, 0
    ordered = sorted(population)
    for name, (metrics, predictions, config, run_id) in views.items():
        rebuilt = evaluate_llp(predictions, release["dataset_population"], labels)
        stored = {r["clip_id"]: r for r in metrics["per_clip"]}
        actual = {r["clip_id"]: r for r in rebuilt["per_clip"]}
        if actual != stored or rebuilt["aggregate"] != metrics["aggregate"]:
            raise ValueError("Saved events fail exact metric reconstruction: " + name)
        reconstructed += len(ordered) * 3
        vectors[name] = {metric: [stored[i]["metrics"][metric] for i in ordered]
                         for metric in metrics["aggregate"]}
        rows.append({"protocol": name, "run_id": run_id, "n_clips": len(ordered), **metrics["aggregate"]})
    metric_names = set(vectors[NAMES[0]])
    if any(set(v) != metric_names for v in vectors.values()):
        raise ValueError("Metric definitions differ")
    bootstrap = protocol["intervals"]
    comparisons = [{"reference": a, "candidate": b, "metric": metric,
                    **paired_bootstrap(vectors[b][metric], vectors[a][metric],
                                       samples=bootstrap["samples"], seed=bootstrap["seed"])}
                   for a, b in protocol["contrasts"] for metric in sorted(metric_names)]
    output_id = args.release + "-comparison"
    report = {"release_run": args.release, "fixed_run": args.fixed, "matrix_run": args.matrix,
              "run_sha256": {r["run_id"]: sha256(p / "run.json")
                             for r, p in ((release, rpath), (fixed, fpath), (matrix, mpath))},
              "protocol": relative_protocol, "protocol_sha256": sha256(args.protocol),
              "generator_sha256": sha256(Path(__file__)),
              "n_clips": len(ordered), "rows": rows, "paired_comparisons": comparisons,
              "head_metric_records_reconstructed": reconstructed,
              "exact_audio_export_derivation_verified": True, "normalization_settings_matched": True,
              "configs": {n: v[2] for n, v in views.items()}, "new_encoder_inference": False,
              "interval_scope": bootstrap, "limits": protocol["limits"]}
    target = ROOT / "results/processed/baseline" / (output_id + ".json")
    write_json(target, report)
    for suffix, values in (("scores", rows), ("paired", comparisons)):
        output = ROOT / "results/tables" / (output_id + "-" + suffix + ".csv")
        with output.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(values[0]))
            writer.writeheader()
            writer.writerows(values)

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.7))
    x = np.arange(len(rows))
    for ax, granularity, keys in zip(axes, ("Segment", "Event"),
                                     (("F_seg_a", "F_seg_v", "F_seg_av"),
                                      ("F_event_a", "F_event_v", "F_event_av"))):
        for i, (key, head) in enumerate(zip(keys, ("Audio", "Visual", "Audio-visual"))):
            ax.bar(x + (i - 1) * .23, [r[key] for r in rows], width=.22, label=head)
        ax.set_xticks(x, ("Released\nexport", "Corrected\naudio", "Matched\nsegment", "Candidate\nrelative"), fontsize=9)
        ax.set_ylim(0, 100)
        ax.set_ylabel("Original per-video F1 (%)")
        ax.set_title(granularity)
        ax.legend(frameon=False, fontsize=8)
        ax.spines[["top", "right"]].set_visible(False)
    fig.suptitle(f"Historical baseline engineering comparison: {len(ordered)} available LLP test clips")
    fig.text(.5, .015, "Clean only; fixed-to-segment bundles input, decoder, normalization and scalar changes.\n"
             "Corrected audio uses saved parser outputs. Availability-conditioned results are not exact paper-number reproduction.",
             ha="center", fontsize=8)
    fig.tight_layout(rect=(0, .1, 1, .94))
    outputs = []
    for ext in ("png", "pdf"):
        output = ROOT / "results/figures" / (output_id + "." + ext)
        fig.savefig(output, dpi=180, bbox_inches="tight")
        outputs.append({"path": output.relative_to(ROOT).as_posix(), "sha256": sha256(output)})
    plt.close(fig)
    write_json(target.with_name(output_id + "-figures.json"),
               {"source_report": target.relative_to(ROOT).as_posix(), "source_report_sha256": sha256(target),
                "outputs": outputs, "generator_sha256": sha256(Path(__file__)), "new_inference": False})
    print(json.dumps({"report": str(target), "n_clips": len(ordered),
                      "reconstructed_head_records": reconstructed, "new_inference": False}), flush=True)


if __name__ == "__main__":
    main()
