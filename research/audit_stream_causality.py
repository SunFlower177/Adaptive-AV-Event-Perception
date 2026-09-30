"""Check frozen streaming prefix invariance against saved future corruptions."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from research.artifacts import ROOT, sha256, write_json
from research.report_continuous import validate_collection, validate_observations

MODELS = ("A4", "A5", "A4_oracle_reset", "A5_oracle_reset")


def audit_pair(clean, staged, prefix_bins=30):
    if len(clean) != len(staged) or not 0 < prefix_bins < len(clean):
        raise ValueError("Invalid paired horizon")
    for index, (left, right) in enumerate(zip(clean, staged)):
        for key in ("emission_time", "source_clip", "source_bin"):
            if left[key] != right[key]:
                raise ValueError("Unmatched stream ordering")
        if index < prefix_bins:
            if left["prefix_inputs"] != right["prefix_inputs"]:
                raise ValueError("Pre-corruption observations differ")
            for model in MODELS:
                if left["models"][model] != right["models"][model]:
                    raise ValueError("Future-suffix invariance failed: " + model)
    changed = sum(a["prefix_inputs"] != b["prefix_inputs"]
                  for a, b in zip(clean[prefix_bins:], staged[prefix_bins:]))
    if not changed:
        raise ValueError("Vacuous suffix: no observed input differs")
    return {"prefix_bins": prefix_bins, "prefix_inputs_equal": True,
            "all_four_prefix_outputs_and_states_equal": True,
            "changed_suffix_observations": changed,
            "suffix_prediction_changed_emissions": {
                model: sum(a["models"][model]["prediction"] != b["models"][model]["prediction"]
                           for a, b in zip(clean[prefix_bins:], staged[prefix_bins:]))
                for model in MODELS}}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    report = json.loads(args.report.read_text(encoding="utf-8"))
    if not report["complete_declared_protocol"]:
        raise ValueError("Require the complete raw streaming report")
    records, indexed, inputs = [], {}, {args.report.as_posix(): sha256(args.report)}
    for identity in report["source_runs"]:
        path = ROOT / "results/raw" / identity["run_id"]
        if sha256(path / "run.json") != identity["sha256"]:
            raise ValueError("Terminal identity changed")
        record = json.loads((path / "run.json").read_text(encoding="utf-8"))
        if record["status"] != "completed":
            raise ValueError("Incomplete source run")
        records.append(record)
        index_path = path / "predictions.json"
        if sha256(index_path) != record["output_sha256"]["predictions.json"]:
            raise ValueError("Prediction index changed")
        entries = json.loads(index_path.read_text(encoding="utf-8"))["stream_artifacts"]
        config = record["config"]
        groups = {group["stream_id"]: group["clip_ids"] for group in config["stream_spec"]["streams"]}
        if len(entries) != len(groups) or {e["stream_id"] for e in entries} != set(groups):
            raise ValueError("Incomplete stream coverage")
        for entry in entries:
            file = path / entry["path"]
            if sha256(file) != entry["sha256"]:
                raise ValueError("Stream bytes changed")
            rows = [json.loads(line) for line in file.read_text(encoding="utf-8").splitlines()]
            clips = groups[entry["stream_id"]]
            validate_observations(rows, clips if config["order"] == "forward" else list(reversed(clips)))
            key = (config["profile"], config["order"], config["realization_seed"], entry["stream_id"])
            indexed[key] = rows
            inputs[file.relative_to(ROOT).as_posix()] = entry["sha256"]
        inputs[(path / "run.json").relative_to(ROOT).as_posix()] = identity["sha256"]
    validate_collection(records)
    pairs = []
    for (profile, order, seed, group), staged in indexed.items():
        if profile != "staged_noise_blur":
            continue
        result = audit_pair(indexed[("clean", order, 13, group)], staged)
        pairs.append({"stream_id": group, "order": order, "seed": seed, **result})
    target = ROOT / "results/processed/streaming" / (args.report.stem + "-prefix-audit.json")
    if target.exists():
        raise ValueError("Existing audit must be preserved; inspect before repeating")
    write_json(target, {"source_sha256": inputs, "generator_sha256": sha256(__file__),
                        "pairs": pairs, "pairs_verified": len(pairs),
                        "encoder_inference": False,
                        "claim": "Exact invariance of observations, predictions and saved state through bin29 under later staged noise/blur, for all four frozen models",
                        "limits": "Finite saved-counterfactual test; not proof for every possible suffix or a live camera/transport implementation"})
    print(json.dumps({"audit": str(target), "pairs": len(pairs), "all_prefixes_equal": True,
                      "every_suffix_nonvacuous": True, "encoder_inference": False}), flush=True)


if __name__ == "__main__":
    main()
