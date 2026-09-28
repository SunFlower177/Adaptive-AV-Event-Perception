"""Descriptive strong-label selection shifts; no media inference or test tuning."""
from __future__ import annotations
import csv, json
from collections import Counter
import numpy as np
from research.artifacts import ROOT, sha256, write_json
from research.audit import dataset_manifest, llp_labels
from research.annotation_eligibility import interval_issues
from research.evaluate import llp_ground_truth

HEADS = ("audio", "visual", "joint")


def describe(targets, labels):
    values = np.asarray(targets)
    if values.ndim != 4 or values.shape[1:] != (3, len(labels), 10) or not len(values):
        raise ValueError("Expected nonempty clip/head/class/ten-bin annotations")
    if not np.isin(values, [0, 1]).all() or not np.array_equal(values[:, 2], values[:, 0] * values[:, 1]):
        raise ValueError("Expected binary annotations and exact joint intersection")
    summaries, classes = [], []
    for h, head in enumerate(HEADS):
        y = values[:, h].astype(np.int8)
        padded = np.pad(y, ((0, 0), (0, 0), (1, 1)))
        edges = np.diff(padded, axis=2)
        lengths = Counter()
        for clip in range(len(y)):
            for c in range(len(labels)):
                starts, ends = np.flatnonzero(edges[clip, c] == 1), np.flatnonzero(edges[clip, c] == -1)
                if len(starts) != len(ends):
                    raise ValueError("Unmatched binary event boundaries")
                lengths.update(map(int, ends - starts))
        events = sum(lengths.values())
        bins = int(y.sum())
        if sum(length * count for length, count in lengths.items()) != bins:
            raise ValueError("Event durations do not reconstruct positive bins")
        summaries.append({
            "head": head, "n_clips": len(y), "positive_clip_fraction": float(y.any(axis=(1, 2)).mean()),
            "positive_class_bins_per_clip": bins / len(y),
            "positive_classes_per_clip": float(y.any(axis=2).sum(axis=1).mean()),
            "events_per_clip": events / len(y), "n_events": events,
            "mean_event_duration_bins": bins / events if events else None,
            "event_duration_counts": {str(n): lengths[n] for n in range(1, 11)}})
        for c, label in enumerate(labels):
            classes.append({"head": head, "label": label, "n_clips": len(y),
                "positive_clip_fraction": float(y[:, c].any(axis=1).mean()),
                "positive_bins_per_clip": float(y[:, c].sum(axis=1).mean())})
    return summaries, classes


def main():
    manifest, _ = dataset_manifest()
    lookup = {r["clip_id"]: r for r in manifest["rows"] if r["dataset"] == "LLP"}
    split_path = ROOT / "configs/llp_development_split.json"
    split = json.loads(split_path.read_text(encoding="utf-8"))
    planned = {name: split[name] for name in ("development", "confirmation")}
    planned["test"] = [r["clip_id"] for r in manifest["rows"] if r["dataset"] == "LLP" and r["split"] == "test"]
    labels = llp_labels()
    inputs, issues = {split_path.relative_to(ROOT).as_posix(): sha256(split_path)}, []
    for head in ("audio", "visual"):
        path = ROOT / ("data/AVVP/AVVP_eval_" + head + ".csv")
        inputs[path.relative_to(ROOT).as_posix()] = sha256(path)
        with path.open(encoding="utf-8", newline="") as f:
            issues.extend({"head": head, **row} for row in interval_issues(list(csv.DictReader(f, delimiter="\t")), labels))
    invalid = {r["filename"] for r in issues}
    summaries, classes, contrasts, populations = [], [], [], {}
    for name, ids in planned.items():
        available_path = ROOT / "configs" / ("llp_" + name + "_available.json")
        valid_path = ROOT / "configs" / ("llp_" + name + "_annotation_valid.json")
        acquired = set(json.loads(available_path.read_text(encoding="utf-8")))
        scored = json.loads(valid_path.read_text(encoding="utf-8"))
        for path in (available_path, valid_path):
            inputs[path.relative_to(ROOT).as_posix()] = sha256(path)
        if len(ids) != len(set(ids)) or not acquired <= set(ids):
            raise ValueError("Invalid declared/acquired population")
        eligible = [key for key in ids if key not in invalid]
        have = [key for key in eligible if key in acquired]
        missing = [key for key in eligible if key not in acquired]
        if set(have) != set(scored) or len(have) != len(scored):
            raise ValueError("Strict eligibility disagrees with the frozen scoring population")
        if len({lookup[k]["source_id"] for k in eligible}) != len(eligible):
            raise ValueError("Repeated sources require a separate availability analysis")
        populations[name] = {"declared_clips": len(ids), "acquired_clips": len(acquired),
            "declared_annotation_eligible": len(eligible), "acquired_annotation_eligible": len(have),
            "missing_annotation_eligible": len(missing),
            "annotation_excluded_ids": sorted(set(ids) & invalid)}
        by_population = {}
        for group, members in (("declared_eligible", eligible), ("acquired_eligible", have), ("missing_eligible", missing)):
            targets = np.asarray([llp_ground_truth(key, labels) for key in members], dtype=np.int8)
            summary, per_class = describe(targets, labels)
            summaries.extend({"split": name, "population": group, **r} for r in summary)
            classes.extend({"split": name, "population": group, **r} for r in per_class)
            by_population[group] = {(r["head"], r["label"]): r for r in per_class}
        for key, reference in by_population["declared_eligible"].items():
            current = by_population["acquired_eligible"][key]
            contrasts.append({"split": name, "head": key[0], "label": key[1],
                "declared_eligible_positive_clip_fraction": reference["positive_clip_fraction"],
                "acquired_eligible_positive_clip_fraction": current["positive_clip_fraction"],
                "positive_clip_prevalence_change_pp": 100 * (current["positive_clip_fraction"] - reference["positive_clip_fraction"]),
                "positive_bins_per_clip_change": current["positive_bins_per_clip"] - reference["positive_bins_per_clip"]})
    result = {"input_sha256": inputs, "dataset_annotation_sha256": manifest["annotation_sha256"],
        "generator_sha256": sha256(__file__), "populations": populations, "summaries": summaries,
        "per_class": classes, "acquired_minus_declared": contrasts, "no_predictions_used": True,
        "interpretation": "Finite-population descriptive annotation shift; neither random missingness nor a performance-bias estimate",
        "limits": ["Both populations apply the same strict interval eligibility before comparison",
                  "Durations are maximal positive one-second runs within each clip, not natural source-event lifetimes",
                  "Overlapping category/head rows are not independent observations",
                  "Mean event duration weights events; other listed means weight clips",
                  "Availability effects on unobserved model performance remain unidentified",
                  "No weighting, replacement, parameter choice or new exclusion follows from these label summaries"]}
    write_json(ROOT / "results/processed/populations/strong-annotation-availability.json", result)
    for name, rows in (("contrasts", contrasts), ("class-coverage", classes)):
        target = ROOT / "results/tables" / ("llp-strong-availability-" + name + ".csv")
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(rows)
    lines = ["# Strong-annotation availability audit", "",
             "Descriptive comparison within the declared populations. Both sides apply the same strict annotation eligibility.", "",
             "| Split | Declared eligible | Acquired eligible | Missing eligible |",
             "| --- | ---: | ---: | ---: |"]
    for name, p in populations.items():
        lines.append(f"| {name} | {p['declared_annotation_eligible']} | {p['acquired_annotation_eligible']} | {p['missing_annotation_eligible']} |")
    lines += ["", "## Event occupancy and duration", "",
              "Each pair is declared eligible / acquired eligible. Durations count maximal positive runs within each ten-second clip.", "",
              "| Split | Head | Clips with an event (%) | Positive class-bins per clip | Mean event duration (bins) |",
              "| --- | --- | ---: | ---: | ---: |"]
    for name in planned:
        for head in HEADS:
            pair = {r["population"]: r for r in summaries if r["split"] == name and r["head"] == head}
            a, b = pair["declared_eligible"], pair["acquired_eligible"]
            lines.append(f"| {name} | {head} | {100*a['positive_clip_fraction']:.3f} / {100*b['positive_clip_fraction']:.3f} | {a['positive_class_bins_per_clip']:.3f} / {b['positive_class_bins_per_clip']:.3f} | {a['mean_event_duration_bins']:.3f} / {b['mean_event_duration_bins']:.3f} |")
    lines += ["", "## Largest class-prevalence shifts", "",
              "Three largest absolute acquired-minus-declared changes per split, selected descriptively across class/head rows.", "",
              "| Split | Head | Class | Change (percentage points) |",
              "| --- | --- | --- | ---: |"]
    for name in planned:
        selected = sorted((r for r in contrasts if r["split"] == name),
                          key=lambda r: (-abs(r["positive_clip_prevalence_change_pp"]), r["head"], r["label"]))[:3]
        for row in selected:
            lines.append(f"| {name} | {row['head']} | {row['label']} | {row['positive_clip_prevalence_change_pp']:+.3f} |")
    lines += ["", "## Limits", "", *["- " + item for item in result["limits"]], "",
              "Source identities and full-precision values: ../processed/populations/strong-annotation-availability.json", ""]
    (ROOT / "results/tables/llp-strong-availability.md").write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps({"populations": populations, "summaries": summaries}))


if __name__ == "__main__":
    main()
