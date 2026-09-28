import copy
import json
import pytest
from research.report_primary_evidence import extract_rows, interval_values, load_report
from research.artifacts import sha256, write_json

PAIRS = [("A0-segment", "A1"), ("A0-segment", "A2"),
         ("control_static_threshold", "A2"), ("control_safeguarded_bbse", "A2"), ("A1", "A3")]


def fixture(kind="frozen_evaluation_matrix"):
    groups = sorted({g for pair in PAIRS for g in pair})
    record = {"run_id": "example", "status": "completed", "kind": kind,
              "dataset_population": [{"clip_id": "first"}, {"clip_id": "second"}],
              "config": {"dataset": "LLP", "backbone": "clip_clap", "split": "confirmation",
                         "purpose": "evaluation", "condition_scope": "robust",
                         "trials": [{"trial_id": g} for g in groups], "a3_confirmatory_reference": "A1"}}
    comparison = lambda a, b, f: {"reference": a, "candidate": b, "family": f, "metric": "avg_type",
                                 "mean_difference": .25, "ci95_low": .1, "ci95_high": .4, "n_pairs": 2}
    report = {"parent_run": "example", "n_clips": 2, "split": "confirmation", "primary_metric": "avg_type",
              "population_filter": None,
              "paired_comparisons": [comparison(a, b, f) for a, b in PAIRS for f in ("clean", "family_mean")],
              "simultaneous_primary_family_mean": {"n_pairs": 2, "n_contrasts": 5,
                  "contrasts": [{"reference": a, "candidate": b, "mean_difference": .25,
                                "simultaneous_low": -.2, "simultaneous_high": .7,
                                "degenerate_empirical_variance": False} for a, b in PAIRS]}}
    return record, report


def test_heldout_uses_simultaneous_not_pointwise_and_preserves_clean_tradeoff():
    record, report = fixture()
    rows = extract_rows(report, record)
    assert len(rows) == 5
    assert all(r["interval_sign"] == "unresolved" and r["ci95_low_pp"] == -.2 for r in rows)
    assert all(r["clean_ci95_low_pp"] == .1 and r["support_decision"] == "not adjudicated by this table" for r in rows)
    duplicate = copy.deepcopy(report)
    duplicate["simultaneous_primary_family_mean"]["contrasts"][4] = duplicate["simultaneous_primary_family_mean"]["contrasts"][0]
    with pytest.raises(ValueError, match="Missing or duplicate primary"):
        extract_rows(duplicate, record)
    with pytest.raises(ValueError, match="completed"):
        extract_rows(report, record | {"status": "running"})
    with pytest.raises(ValueError, match="full declared population"):
        extract_rows(report | {"population_filter": {"path": "subset.json"}}, record)


def test_development_and_causal_keep_exploratory_labels():
    record, report = fixture("component_validation_sweep")
    record["config"]["split"] = "development"
    report["selections"] = {row["trial_id"]: {} for row in record["config"]["trials"]}
    report["a3_confirmatory_reference"] = "A1"
    report["comparisons"] = report["paired_comparisons"]
    rows = extract_rows(report, record)
    assert rows[0]["ci95_low_pp"] == .1 and "selection uncertainty excluded" in rows[0]["interval_kind"]
    record["kind"] = "frozen_causal_matrix"
    report["comparisons"] = [row | {"reference": "A4", "candidate": "A5"}
                             for row in report["comparisons"][:2]]
    rows = extract_rows(report, record)
    assert len(rows) == 1 and rows[0]["setting"] == "cached causal prefix"
    assert rows[0]["reference"] == "A4" and rows[0]["candidate"] == "A5"


def test_degenerate_and_invalid_intervals():
    assert interval_values({"mean_difference": 1, "ci95_low": 1, "ci95_high": 1})[-1] == "empirically degenerate"
    with pytest.raises(ValueError, match="Invalid comparison interval"):
        interval_values({"mean_difference": float("nan"), "ci95_low": 0, "ci95_high": 1})
    with pytest.raises(ValueError, match="Invalid comparison interval"):
        interval_values({"mean_difference": 0, "ci95_low": 1, "ci95_high": -1})


def test_reader_rejects_changed_source_record_and_outputs(tmp_path, monkeypatch):
    import research.report_primary_evidence as module
    monkeypatch.setattr(module, "ROOT", tmp_path)
    record, report = fixture()
    directory = tmp_path / "results/raw/example"
    directory.mkdir(parents=True)
    artifact = directory / "metrics.json"
    write_json(artifact, {"unchanged": True})
    record["output_sha256"] = {"metrics.json": sha256(artifact)}
    write_json(directory / "run.json", record)
    report["parent_run_sha256"] = sha256(directory / "run.json")
    report_path = tmp_path / "report.json"
    write_json(report_path, report)
    identity, rows = load_report(report_path)
    assert len(rows) == 5 and identity["source_run"] == "example"
    write_json(artifact, {"changed": True})
    with pytest.raises(ValueError, match="Source output changed"):
        load_report(report_path)
    write_json(directory / "run.json", record | {"status": "running"})
    with pytest.raises(ValueError, match="Source run identity changed"):
        load_report(report_path)
