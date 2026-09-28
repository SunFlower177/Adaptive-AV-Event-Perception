"""Generate a primary-comparison table from explicit, complete saved reports."""
from __future__ import annotations
import argparse, csv, datetime as dt, json, math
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
    if len(pairs) != (1 if kind == "frozen_causal_matrix" else 5):
        raise ValueError("Primary table requires the full declared method/control family")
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
            "support_decision": "not adjudicated by this table"})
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


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--reports", nargs="+", type=Path, required=True)
    args = parser.parse_args()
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
    write_json(ROOT / "results/processed/primary-evidence.json", result)
    target = ROOT / "results/tables/primary-evidence.csv"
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
        lines += ["", "Source: " + identity["path"] + "; SHA-256 " + identity["sha256"] + ".", ""]
    lines += ["## Interpretation limits", "", *["- " + item for item in result["limits"]], ""]
    (ROOT / "results/tables/primary-evidence.md").write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps({"sources": len(identities), "comparisons": len(rows),
                      "output": "results/tables/primary-evidence.md", "model_inference": False}))


if __name__ == "__main__":
    main()
