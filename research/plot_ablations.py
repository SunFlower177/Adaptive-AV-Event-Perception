"""Plot existing frozen A2 ablation intervals without new statistical inference."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import numpy as np
from research.artifacts import ROOT, sha256, write_json
from research.compare_runs import read_run
from research.threshold_ablations import FACTORS

FACTOR_LABELS = (
    "No uncertainty gate",
    "No agreement gate",
    "Visual temporal similarity",
    "No temporal similarity",
    "One-step evidence (eta=1)",
    "No outer clip (identical)",
    "Matched static threshold",
)
FAMILIES = ("clean", "noise", "blur", "family_mean")
FAMILY_TITLES = ("Clean", "Noise, 0 dB (three seeds)", "Severe blur", "Reduced three-family mean")
HEAD_METRICS = (
    ("F_seg_a", "Audio: segment F1"),
    ("F_event_a", "Audio: event F1"),
    ("F_seg_v", "Visual: segment F1"),
    ("F_event_v", "Visual: event F1"),
    ("F_seg_av", "Audio-visual: segment F1"),
    ("F_event_av", "Audio-visual: event F1"),
)
COLORS = ("#2171b5",) * 5 + ("#777777", "#d95f0e")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    report = json.loads(args.report.read_text(encoding="utf-8"))
    run_id = report["parent_run"]
    record, _, _, path = read_run(run_id)
    if (record["kind"] != "threshold_ablation_matrix"
            or record["config"]["purpose"] != "mechanism_ablation"
            or report["anchor_group"] != "A2"
            or sha256(path / "run.json") != report["parent_run_sha256"]):
        raise ValueError("Expected the unchanged completed frozen A2 ablation source")
    for name, digest in record["output_sha256"].items():
        if sha256(path / name) != digest:
            raise ValueError("Ablation source output changed")
    if sha256(path / "source.zip") != record["source_snapshot"]["archive_sha256"]:
        raise ValueError("Ablation source archive changed")
    config = record["config"]
    if config["protocol_sha256"] != report["protocol_sha256"]:
        raise ValueError("Report and source protocol differ")
    expected_cells = {("clean", 13), ("noise_0db", 13), ("noise_0db", 37),
                      ("noise_0db", 73), ("blur_severe", 13)}
    cells = [(c["corruption"]["name"], c["corruption"]["realization_seed"]) for c in config["cells"]]
    if len(cells) != len(set(cells)) or set(cells) != expected_cells:
        raise ValueError("Figure annotations require the declared five cells")
    if {c["family"] for c in config["cells"]} != set(FAMILIES[:-1]):
        raise ValueError("Unexpected diagnostic families")
    population = record["dataset_population"]
    n = report["n_clips"]
    if n != len(population) or len({r["source_id"] for r in population}) != n:
        raise ValueError("Paired-video population mismatch")
    trials = {t["trial_id"]: t for t in config["trials"]}
    if len(trials) != len(config["trials"]) or set(trials) != {"anchor", *FACTORS}:
        raise ValueError("Incomplete declared factor set")
    copied = [t for t in config["trials"] if "reuse_parent_trial" in t]
    if copied != report["copied_controls"]:
        raise ValueError("Copied-control provenance differs")
    if trials["without_outer_threshold_clip"].get("reuse_parent_trial") != "A2":
        raise ValueError("Inactive-clip figure annotation requires the copied A2 identity")

    comparisons = {(r["candidate"], r["metric"], r["family"]): r for r in report["comparisons"]}
    scores = {(r["factor"], r["metric"], r["family"]): r["mean"] for r in report["scores"]}
    if len(comparisons) != len(report["comparisons"]) or len(scores) != len(report["scores"]):
        raise ValueError("Duplicate report rows")
    for key, row in comparisons.items():
        factor, metric, family = key
        if row["reference"] != "anchor" or factor not in FACTORS or family not in FAMILIES:
            raise ValueError("Unexpected ablation contrast")
        if (row["n_pairs"], row["bootstrap_samples"], row["seed"]) != (n, 2000, 42):
            raise ValueError("Stored interval metadata disagrees with annotation")
        values = [row[k] for k in ("mean_difference", "ci95_low", "ci95_high")]
        if not np.isfinite(values).all() or values[1] > values[2]:
            raise ValueError("Invalid stored interval")
        difference = scores[factor, metric, family] - scores["anchor", metric, family]
        if not np.isclose(values[0], difference, rtol=0, atol=1e-10):
            raise ValueError("Paired estimate disagrees with reported score means")
        if factor == "without_outer_threshold_clip" and values != [0., 0., 0.]:
            raise ValueError("Copied identity arm must have exactly zero paired effects")

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    directory = ROOT / "results/figures/ablations"
    directory.mkdir(parents=True, exist_ok=True)
    outputs, panels = [], []

    def panel(ax, metric, family, title):
        ax.axvline(0, color="#aaaaaa", linewidth=.8)
        for y, (factor, color) in enumerate(zip(FACTORS, COLORS)):
            row = comparisons[factor, metric, family]
            low, high = row["ci95_low"], row["ci95_high"]
            ax.plot([low, high], [y, y], color=color, linewidth=1.8)
            ax.scatter([row["mean_difference"]], [y], color=color, s=24, zorder=3)
            panels.append(dict(row))
        ax.set_yticks(range(len(FACTORS)), FACTOR_LABELS, fontsize=8)
        ax.set_ylim(len(FACTORS) - .5, -.5)
        ax.set_title(title, fontsize=10)
        ax.set_xlabel("Removed factor / control - A2 (percentage points)", fontsize=8)
        ax.grid(axis="x", alpha=.18)
        ax.spines[["top", "right"]].set_visible(False)

    def save(fig, suffix, title, footer):
        fig.suptitle(title + f" (n={n} unique-source clips)", fontsize=13)
        fig.text(.5, .015, footer, ha="center", fontsize=8)
        fig.tight_layout(rect=(0, .10, 1, .95))
        for ext in ("png", "pdf"):
            target = directory / (run_id + "-" + suffix + "." + ext)
            fig.savefig(target, dpi=180, bbox_inches="tight")
            outputs.append({"path": target.relative_to(ROOT).as_posix(), "sha256": sha256(target)})
        plt.close(fig)

    footer = (
        "Stored pointwise 95% paired-video bootstrap intervals: 2,000 samples, seed 42; descriptive, no multiplicity claim.\n"
        "All settings frozen. Positive values favor removing the factor or using the static control; no winner is promoted.\n"
        "The outer clip is analytically inactive and copied from A2. Realizations are averaged within video before resampling."
    )
    fig, axes = plt.subplots(2, 2, figsize=(13, 8))
    for ax, family, title in zip(axes.flat, FAMILIES, FAMILY_TITLES):
        panel(ax, "avg_type", family, title)
    save(fig, "type", "A2 threshold ablations: original Type@segment",
         footer + "\nThe reduced mean weights clean, noise and blur equally; it is not the eight-family primary robustness endpoint.")

    fig, axes = plt.subplots(3, 2, figsize=(13, 10))
    for ax, (metric, title) in zip(axes.flat, HEAD_METRICS):
        panel(ax, metric, "family_mean", title)
    save(fig, "heads", "A2 ablations: original per-video metrics, reduced family mean",
         footer + "\nAudio, visual and joint metrics use the original named conventions; dataset-pooled counts remain in separate tables.")

    target = ROOT / "results/processed/ablations" / (run_id + "-figures.json")
    write_json(target, {"source_report": args.report.resolve().relative_to(ROOT).as_posix(),
                        "source_report_sha256": sha256(args.report),
                        "source_run": run_id, "source_run_sha256": report["parent_run_sha256"],
                        "protocol_sha256": report["protocol_sha256"],
                        "generator_sha256": sha256(Path(__file__)), "outputs": outputs, "panels": panels,
                        "new_inference": False, "new_intervals": False,
                        "interpretation": report["interpretation"], "family_note": report["family_note"],
                        "copied_controls": copied})
    print(json.dumps({"figure_index": str(target), "outputs": outputs}), flush=True)


if __name__ == "__main__":
    main()
