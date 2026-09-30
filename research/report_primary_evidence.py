"""Generate primary-comparison tables and figures from complete saved reports."""
from __future__ import annotations
import argparse, csv, datetime as dt, json, math, re
from pathlib import Path
from research.artifacts import ROOT, sha256, write_json
from research.report_matrix import primary_contrasts


def one(rows, reference, candidate, family, metric=None):
    selected = [r for r in rows if (r["reference"], r["candidate"], r.get("family")) ==
                (reference, candidate, family) and (metric is None or r.get("metric") == metric)]
    if len(selected) != 1:
        raise ValueError("Missing or duplicate comparison: " + str((reference, candidate, family, metric)))
    return selected[0]


def interval_values(row, simultaneous=False):
    keys = ("simultaneous_low", "simultaneous_high") if simultaneous else ("ci95_low", "ci95_high")
    mean, low, high = (float(row[k]) for k in ("mean_difference", *keys))
    if not all(math.isfinite(v) for v in (mean, low, high)) or low > high:
        raise ValueError("Invalid comparison interval")
    # Zero empirical spread cannot establish certainty, even without a legacy flag.
    degenerate = bool(row.get("degenerate_empirical_variance")) or low == high
    sign = ("empirically degenerate" if degenerate else
            "positive" if low > 0 else "negative" if high < 0 else "unresolved")
    return mean, low, high, sign


def extract_rows(report, record):
    if record["status"] != "completed":
        raise ValueError("Only completed source runs can enter the evidence table")
    kind, config = record["kind"], record["config"]
    split = config["split"]
    if report["parent_run"] != record["run_id"]:
        raise ValueError("Report belongs to another run")
    if report["n_clips"] != len(record["dataset_population"]) or report.get("population_filter") is not None:
        raise ValueError("Primary table requires the full declared population; report sensitivities separately")
    simultaneous = False
    if kind == "component_validation_sweep":
        if split != "development" or config["condition_scope"] != "robust":
            raise ValueError("Expected complete robust development selection")
        pairs = primary_contrasts(report["selections"], report["a3_confirmatory_reference"])
        metric = "avg_type"
        comparisons = report["comparisons"]
        primary = [one(comparisons, a, b, "family_mean") for a, b in pairs]
        interval_kind = "exploratory pointwise; selection uncertainty excluded"
    elif kind == "frozen_evaluation_matrix":
        if config["purpose"] != "evaluation" or report["split"] != split:
            raise ValueError("Expected frozen held-out evaluation")
        pairs = primary_contrasts([t["trial_id"] for t in config["trials"]], config["a3_confirmatory_reference"])
        metric = "avg_type" if config["dataset"] == "LLP" else "combined_canonical_accuracy"
        if report["primary_metric"] != metric:
            raise ValueError("Unexpected primary metric")
        comparisons = report["paired_comparisons"]
        block = report["simultaneous_primary_family_mean"]
        if block["n_pairs"] != report["n_clips"] or block["n_contrasts"] != len(pairs):
            raise ValueError("Incomplete simultaneous family")
        primary = block["contrasts"]
        if len(primary) != len(pairs) or {(r["reference"], r["candidate"]) for r in primary} != set(pairs):
            raise ValueError("Missing or duplicate primary contrasts")
        primary = [next(r for r in primary if (r["reference"], r["candidate"]) == pair) for pair in pairs]
        interval_kind = "approximate simultaneous 95%; declared offline contrast family"
        simultaneous = True
    elif kind == "frozen_causal_matrix":
        pairs, metric, comparisons = [("A4", "A5")], "avg_type", report["comparisons"]
        primary = [one(comparisons, "A4", "A5", "family_mean", metric)]
        interval_kind = ("exploratory pointwise; selection uncertainty excluded" if split == "development"
                         else "pointwise 95%; separate single causal contrast")
    else:
        raise ValueError("Unsupported evidence source: " + kind)
    representative_languagebind = (
        kind == "frozen_evaluation_matrix" and config.get("dataset") == "LLP"
        and config.get("backbone") == "language_bind" and split == "confirmation"
        and config.get("condition_scope") == "representative"
        and {t["trial_id"] for t in config["trials"]} == {"A0-segment", "A1"}
        and pairs == [("A0-segment", "A1")])
    if len(pairs) != (1 if kind == "frozen_causal_matrix" else 5) and not representative_languagebind:
        raise ValueError("Primary table requires the full declared method/control family or the representative LanguageBind pair")
    if representative_languagebind:
        interval_kind = "approximate simultaneous 95%; one declared LanguageBind transfer contrast"
    rows = []
    for (reference, candidate), comparison in zip(pairs, primary):
        clean = one(comparisons, reference, candidate, "clean",
                    None if kind == "component_validation_sweep" else metric)
        if clean["n_pairs"] != report["n_clips"] or (not simultaneous and comparison["n_pairs"] != report["n_clips"]):
            raise ValueError("Comparison population mismatch")
        effect, low, high, sign = interval_values(comparison, simultaneous)
        clean_effect, clean_low, clean_high, _ = interval_values(clean)
        rows.append({
            "source_run": record["run_id"], "dataset": config.get("dataset", "LLP"),
            "backbone": config.get("backbone", "clip_clap"), "split": split,
            "setting": "cached causal prefix" if kind == "frozen_causal_matrix" else "offline",
            "condition_scope": config["condition_scope"], "n_clips": report["n_clips"],
            "metric": metric, "reference": reference, "candidate": candidate,
            "effect_pp": effect, "ci95_low_pp": low, "ci95_high_pp": high,
            "interval_kind": interval_kind, "interval_sign": sign,
            "clean_effect_pp": clean_effect, "clean_ci95_low_pp": clean_low,
            "clean_ci95_high_pp": clean_high,
            "support_decision": "not adjudicated by this table", "selection_scope": None})
        if representative_languagebind:
            rows[-1]["selection_scope"] = (
                "A0-segment/A1 group scope chosen after CLIP+CLAP results and before LanguageBind accuracy; "
                "all scalars transferred unchanged, same confirmation sources")
    return rows


def load_report(path):
    path = path.resolve()
    if not path.is_relative_to(ROOT.resolve()):
        raise ValueError("Report must be in this workspace")
    report = json.loads(path.read_text(encoding="utf-8"))
    run_id = report["parent_run"]
    if Path(run_id).name != run_id:
        raise ValueError("Invalid source run ID")
    directory = ROOT / "results/raw" / run_id
    source = directory / "run.json"
    if sha256(source) != report["parent_run_sha256"]:
        raise ValueError("Source run identity changed")
    record = json.loads(source.read_text(encoding="utf-8"))
    for name, expected in record["output_sha256"].items():
        if sha256(directory / name) != expected:
            raise ValueError("Source output changed: " + name)
    identity = {"path": path.relative_to(ROOT).as_posix(), "sha256": sha256(path),
                "source_run": run_id, "source_run_sha256": sha256(source)}
    return identity, extract_rows(report, record)


def render_figures(identities, rows):
    """Plot saved interval endpoints directly; never recompute or select effects."""
    import textwrap
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    directory = ROOT / "results/figures"
    directory.mkdir(parents=True, exist_ok=True)
    names = {"control_static_threshold": "Static threshold",
             "control_safeguarded_bbse": "Safeguarded BBSE"}
    artifacts = []
    for identity in identities:
        values = [r for r in rows if r["source_run"] == identity["source_run"]]
        first = values[0]
        labels = [names.get(r["candidate"], r["candidate"]) + " minus " +
                  names.get(r["reference"], r["reference"]) for r in values]
        metric = "Type@segment F1" if first["metric"] == "avg_type" else "Joint canonical accuracy"
        backbone = {"clip_clap": "CLIP + CLAP", "languagebind": "LanguageBind", "language_bind": "LanguageBind"}.get(first["backbone"], first["backbone"])
        primary_label = ("Approximate simultaneous 95% intervals" if "simultaneous" in first["interval_kind"]
                         else "Pointwise 95% intervals")
        lower = min(0., *[r[key] for r in values for key in ("effect_pp", "ci95_low_pp", "clean_effect_pp", "clean_ci95_low_pp")])
        upper = max(0., *[r[key] for r in values for key in ("effect_pp", "ci95_high_pp", "clean_effect_pp", "clean_ci95_high_pp")])
        padding = max(upper - lower, .1) * .12
        note = ("Exploratory development estimates; selection uncertainty excluded." if first["split"] == "development"
                else "Primary coverage is as labeled; clean intervals are pointwise. Interval sign alone does not establish support.")
        if first.get("selection_scope"):
            note += " " + first["selection_scope"] + "."
        if first["setting"] == "cached causal prefix":
            note += " Cached prefix replay does not measure live latency."
        if any(r["interval_sign"] == "empirically degenerate" for r in values):
            note += " Zero-width empirical intervals do not establish population certainty."
        with plt.rc_context({"pdf.fonttype": 42, "ps.fonttype": 42, "font.size": 10}):
            fig, axes = plt.subplots(1, 2, sharey=True, figsize=(11.8, max(4.0 if first.get("selection_scope") else 3.2, .5 * len(values) + 1.7)))
            for ax, prefix, title, color in zip(axes, ("", "clean_"),
                    ("Family mean change\n" + primary_label, "Clean change\nPointwise 95% intervals"),
                    ("#285780", "#317870")):
                for position, row in enumerate(values):
                    lo, hi, effect = row[prefix + "ci95_low_pp"], row[prefix + "ci95_high_pp"], row[prefix + "effect_pp"]
                    ax.hlines(position, lo, hi, color=color, linewidth=1.8)
                    ax.vlines([lo, hi], position - .065, position + .065, color=color, linewidth=1.2)
                    ax.plot(effect, position, "o", color=color, markersize=5)
                ax.axvline(0, color="#777777", linewidth=1, linestyle="--", zorder=0)
                ax.set_xlim(lower - padding, upper + padding)
                ax.set_ylim(len(values) - .5, -.5)
                ax.set_yticks(range(len(values)), labels)
                ax.set_title(title, fontsize=10, pad=10)
                ax.set_xlabel("Change in " + metric + " (percentage points)")
                ax.grid(axis="x", color="#dddddd", linewidth=.6)
                ax.set_axisbelow(True)
                ax.spines[["top", "right"]].set_visible(False)
            fig.suptitle(first["dataset"] + " / " + backbone + " / " + first["split"] +
                         " (n=" + str(first["n_clips"]) + ")\n" + first["setting"].capitalize() +
                         "; " + first["condition_scope"] + " condition scope", fontsize=12, y=.98)
            fig.text(.02, .025, textwrap.fill(note, width=130), fontsize=9, va="bottom")
            fig.subplots_adjust(left=.195 if len(values) > 1 else .105, right=.985,
                                bottom=.23 if len(values) > 1 else .25,
                                top=.77 if len(values) > 1 else .70, wspace=.08)
            for extension in ("png", "pdf"):
                path = directory / ("primary-evidence-" + identity["source_run"] + "." + extension)
                metadata = ({"Creator": "AV2A research", "Title": identity["source_run"],
                             "CreationDate": None, "ModDate": None} if extension == "pdf"
                            else {"Software": "AV2A research", "Title": identity["source_run"]})
                fig.savefig(path, dpi=180, metadata=metadata)
                artifacts.append({"source_run": identity["source_run"], "path": path.relative_to(ROOT).as_posix(),
                                  "sha256": sha256(path), "format": extension})
            plt.close(fig)
    return artifacts


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--reports", nargs="+", type=Path, required=True)
    parser.add_argument("--output-name", default="primary-evidence",
                        help="Basename for summary JSON/CSV/Markdown; use a new name to preserve earlier reviews")
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", args.output_name):
        parser.error("--output-name must be a simple alphanumeric basename")
    identities, rows = [], []
    for path in args.reports:
        identity, values = load_report(path)
        if any(r["source_run"] == identity["source_run"] for r in identities):
            raise ValueError("Repeated source run")
        identities.append(identity)
        rows.extend(values)
    result = {"generated_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
              "generator_sha256": sha256(__file__), "sources": identities, "rows": rows,
              "interpretation": "Explicit completed sources only; no pooling across splits, no automatic method promotion",
              "limits": [
                  "Development estimates exclude selection uncertainty",
                  "Offline held-out primary intervals are simultaneous only within each declared contrast family",
                  "Clean tradeoff intervals are pointwise; absence of resolved harm is not proof of noninferiority",
                  "Representative conditions do not establish full-matrix robustness",
                  "Cached causal prefix comparisons do not measure live latency",
                  "Support also requires mechanism, static-control, transfer and streaming evidence as applicable",
                  "Missing experiments are absent, not assigned zero or inferred from available runs"]}
    result["figures"] = render_figures(identities, rows)
    write_json(ROOT / "results/processed" / (args.output_name + ".json"), result)
    target = ROOT / "results/tables" / (args.output_name + ".csv")
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    lines = ["# Primary comparison evidence from saved reports", "",
             "Effects are candidate minus reference in percentage points. Interval signs are not support decisions.", ""]
    for identity in identities:
        values = [r for r in rows if r["source_run"] == identity["source_run"]]
        first = values[0]
        lines += ["## " + first["dataset"] + " / " + first["backbone"] + " / " + first["split"] + " / " + first["setting"], "",
                  f"Scope: {first['condition_scope']}; n={first['n_clips']}; metric={first['metric']}.",
                  "Primary interval: " + first["interval_kind"] + ". Clean intervals are pointwise.", "",
                  "| Candidate minus reference | Family mean effect [95% interval] | Interval sign | Clean effect [95% pointwise interval] |",
                  "| --- | ---: | --- | ---: |"]
        for row in values:
            lines.append(f"| {row['candidate']} minus {row['reference']} | {row['effect_pp']:+.4f} [{row['ci95_low_pp']:+.4f}, {row['ci95_high_pp']:+.4f}] | {row['interval_sign']} | {row['clean_effect_pp']:+.4f} [{row['clean_ci95_low_pp']:+.4f}, {row['clean_ci95_high_pp']:+.4f}] |")
        if first.get("selection_scope"):
            lines += ["", "Selection scope: " + first["selection_scope"] + "."]
        lines += ["", "Source: " + identity["path"] + "; SHA-256 " + identity["sha256"] + ".", ""]
        for figure in result["figures"]:
            if figure["source_run"] == identity["source_run"]:
                lines += ["[" + figure["format"].upper() + " figure](../figures/" + Path(figure["path"]).name + ")", ""]
    lines += ["## Interpretation limits", "", *["- " + item for item in result["limits"]], ""]
    (ROOT / "results/tables" / (args.output_name + ".md")).write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps({"sources": len(identities), "comparisons": len(rows),
                      "output": "results/tables/" + args.output_name + ".md", "model_inference": False}))


if __name__ == "__main__":
    main()
