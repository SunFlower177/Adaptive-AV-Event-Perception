"""Render existing frozen mechanism summaries; no new inference or intervals."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import numpy as np
from research.artifacts import ROOT, sha256, write_json
from research.compare_runs import read_run

CONDITIONS = ("false_positive_history", "false_negative_history", "noise_0db", "blur_severe")
TITLES = ("False-positive history", "False-negative history", "Noise burst, 0 dB", "Severe blur burst")
RULES = ("original", "safeguarded_bbse", "oracle_clean_history", "bounded", "static")
LABELS = ("Original", "Safeguarded", "Oracle clean history", "Bounded", "Static")
COLORS = ("#555555", "#888888", "#8c6bb1", "#2171b5", "#d95f0e")
CONTRASTS = (("original", "bounded"), ("bounded", "static"),
             ("original", "safeguarded_bbse"), ("original", "oracle_clean_history"))
CONTRAST_LABELS = ("Bounded - Original", "Static - Bounded",
                   "Safeguarded - Original", "Oracle history - Original")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    report = json.loads(args.report.read_text(encoding="utf-8"))
    run_id = report["run_id"]
    record, _, _, source = read_run(run_id)
    if record["kind"] != "frozen_mechanism_confirmation" or sha256(source / "run.json") != report["run_sha256"]:
        raise ValueError("Expected unchanged completed frozen mechanism source")
    for name, digest in record["output_sha256"].items():
        if sha256(source / name) != digest:
            raise ValueError("Mechanism source output changed")
    summary = {(r["condition"], r["rule"]): r for r in report["summary"]}
    if len(summary) != len(report["summary"]) or set(summary) != {(c, r) for c in CONDITIONS for r in RULES}:
        raise ValueError("Expected all declared condition/rule summaries, without duplicates")
    for condition in CONDITIONS:
        counts = {summary[condition, r]["n_clips"] for r in RULES}
        if len(counts) != 1 or min(counts) < 1:
            raise ValueError("Unmatched or empty condition populations")
    contrasts = {(r["condition"], r["reference"], r["candidate"], r["metric"]): r
                 for r in report["paired_comparisons"]}
    if len(contrasts) != len(report["paired_comparisons"]):
        raise ValueError("Duplicate paired contrast")

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    directory = ROOT / "results/figures/mechanism"
    directory.mkdir(parents=True, exist_ok=True)
    outputs = []
    panels = []

    def save(fig, suffix):
        for ext in ("png", "pdf"):
            path = directory / (run_id + "-" + suffix + "." + ext)
            fig.savefig(path, dpi=180, bbox_inches="tight")
            outputs.append({"path": path.relative_to(ROOT).as_posix(), "sha256": sha256(path)})
        plt.close(fig)

    fig, axes = plt.subplots(3, 4, figsize=(14, 9.3))
    measures = (("future_decision_changes", "Changed future class-bins / clip", 1),
                ("threshold_displacement_auc", "Sum of max threshold displacement / clip", 1),
                ("recovery_censored", "Unrecovered by observed end (%)", 100))
    for j, (condition, title) in enumerate(zip(CONDITIONS, TITLES)):
        count = summary[condition, "original"]["n_clips"]
        for i, (metric, label, scale) in enumerate(measures):
            ax = axes[i, j]
            values = np.asarray([summary[condition, rule][metric] for rule in RULES], dtype=float)
            if not np.isfinite(values).all() or np.any(values < 0):
                raise ValueError("Invalid nonnegative mechanism summary")
            if metric == "recovery_censored" and np.any(values > 1):
                raise ValueError("Invalid censoring fraction")
            ax.barh(range(len(RULES)), values * scale, color=COLORS, height=.6)
            ax.set_yticks(range(len(RULES)), LABELS if j == 0 else [""] * len(RULES))
            ax.invert_yaxis()
            ax.set_xlim(0, 100 if scale == 100 else max(float(values.max()) * 1.16, .001))
            ax.set_xlabel(label, fontsize=8)
            ax.grid(axis="x", alpha=.18)
            ax.spines[["top", "right"]].set_visible(False)
            ax.tick_params(labelsize=8)
            if i == 0:
                ax.set_title(title + f"\n(n={count} eligible clips)", fontsize=10)
            panels.append({"figure": "state", "condition": condition, "metric": metric,
                           "n_clips": count, "rules": list(RULES), "unscaled_values": values.tolist()})
    fig.suptitle("State sensitivity after matched future inputs", fontsize=14)
    fig.text(.5, .015, "Means from the frozen confirmation diagnostic; fixed clean oracle candidates, no verifier.\n"
             "History injection has no target in bounded/static rules. Zero drift is structural there, not a quality result.\n"
             "Recovery requires decision equality and threshold distance <=0.001 through the observed suffix; no extrapolation.",
             ha="center", fontsize=8)
    fig.tight_layout(rect=(0, .09, 1, .95))
    save(fig, "state")

    fig, axes = plt.subplots(2, 2, figsize=(12, 6.5))
    for ax, condition, title in zip(axes.flat, CONDITIONS, TITLES):
        ax.axvline(0, color="#aaaaaa", linewidth=.8)
        for y, (reference, candidate) in enumerate(CONTRASTS):
            row = contrasts[condition, reference, candidate, "suffix_damaged_f1"]
            if (row["bootstrap_samples"], row["seed"], row["n_pairs"]) != (
                    2000, 42, summary[condition, "original"]["n_clips"]):
                raise ValueError("Interval metadata disagrees with fixed figure annotation")
            mean, low, high = (row[k] for k in ("mean_difference", "ci95_low", "ci95_high"))
            if not np.isfinite([mean, low, high]).all() or low > high:
                raise ValueError("Invalid stored interval")
            ax.plot([low, high], [y, y], color=COLORS[RULES.index(candidate)], linewidth=1.8)
            ax.scatter([mean], [y], color=COLORS[RULES.index(candidate)], s=25, zorder=3)
            panels.append({"figure": "accuracy", **row})
        ax.set_yticks(range(len(CONTRASTS)), CONTRAST_LABELS, fontsize=9)
        ax.set_ylim(len(CONTRASTS) - .5, -.5)
        ax.set_title(title + f" (n={summary[condition, 'original']['n_clips']})", fontsize=10)
        ax.set_xlabel("Candidate - reference suffix F1 (percentage points)", fontsize=9)
        ax.grid(axis="x", alpha=.18)
        ax.spines[["top", "right"]].set_visible(False)
    fig.suptitle("Does stable state retain useful candidate-conditional accuracy?", fontsize=13)
    fig.text(.5, .015, "Existing pointwise 95% paired-video bootstrap intervals (2,000 samples, seed 42); no multiplicity claim.\n"
             "Condition-specific eligible populations, frozen A2 scalars, fixed clean candidates; not deployable task accuracy.\n"
             "Positive Static - Bounded favors the simpler static control. Clean reference accuracy and recall remain in the tables.",
             ha="center", fontsize=8)
    fig.tight_layout(rect=(0, .11, 1, .94))
    save(fig, "accuracy")
    target = ROOT / "results/processed/mechanism" / (run_id + "-figures.json")
    write_json(target, {"source_report": args.report.resolve().relative_to(ROOT).as_posix(),
                        "source_report_sha256": sha256(args.report), "run_id": run_id,
                        "run_sha256": report["run_sha256"],
                        "generator_sha256": sha256(Path(__file__)),
                        "outputs": outputs, "panels": panels, "new_inference": False,
                        "new_intervals": False, "limits": report["limits"]})
    print(json.dumps({"figure_index": str(target), "figures": outputs}), flush=True)


if __name__ == "__main__":
    main()
