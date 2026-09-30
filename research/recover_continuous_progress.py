"""Validate and promote a complete pending continuous checkpoint after write failure."""
from __future__ import annotations
import argparse
import datetime as dt
import json
from pathlib import Path
import shutil
import psutil
from research.artifacts import ROOT, sha256, write_json
from research.continuous_resume import SOURCES, validate_progress
from research.check_integrity import verify_child_artifacts
from research.report_continuous import validate_observations


def check_extension(previous, pending):
    if set(previous) != set(pending):
        raise ValueError("Checkpoint fields changed")
    if pending["completed_streams"] != previous["completed_streams"] + 1:
        raise ValueError("Expected exactly one additional complete stream")
    for key, old in previous.items():
        new = pending[key]
        if key == "completed_streams":
            continue
        if key in {"peak_gpu_allocated_bytes", "peak_gpu_reserved_bytes"}:
            if new < old:
                raise ValueError("Peak memory decreased")
        elif isinstance(old, list):
            if new[:len(old)] != old:
                raise ValueError("Existing checkpoint entries changed: " + key)
        elif new != old:
            raise ValueError("Existing checkpoint metadata changed: " + key)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    if Path(args.run_id).name != args.run_id or args.run_id in {".", ".."}:
        raise ValueError("Expected a local run ID")
    path = ROOT / "results/raw" / args.run_id
    record = json.loads((path / "run.json").read_text(encoding="utf-8"))
    if record["status"] != "failed" or record["kind"] not in {"continuous_stream_smoke", "continuous_stream_evaluation"}:
        raise ValueError("Only a failed continuous run may be recovered")
    try:
        process = psutil.Process(record["process_id"])
        if process.is_running() and str(ROOT).casefold() in " ".join(process.cmdline()).casefold():
            raise ValueError("Producer is still alive")
    except psutil.NoSuchProcess:
        pass
    except psutil.AccessDenied as exc:
        raise ValueError("Cannot establish producer is stopped") from exc
    entries = [json.loads(line) for line in (ROOT / "results/manifest.jsonl").read_text(encoding="utf-8").splitlines()]
    entry = next(row for row in reversed(entries) if row["run_id"] == args.run_id)
    if entry["status"] != "failed" or entry["run_sha256"] != sha256(path / "run.json"):
        raise ValueError("Terminal manifest identity mismatch")
    if sha256(path / "source.zip") != record["source_snapshot"]["archive_sha256"]:
        raise ValueError("Source archive changed")
    for name in SOURCES:
        if sha256(ROOT / name) != record["source_snapshot"]["files"][name]:
            raise ValueError("Continuous semantics changed: " + name)
    for name, digest in record["output_sha256"].items():
        if sha256(path / name) != digest:
            raise ValueError("Failed output identity changed: " + name)
    previous = json.loads((path / "progress.json").read_text(encoding="utf-8"))
    pending = json.loads((path / "progress.json.tmp").read_text(encoding="utf-8"))
    check_extension(previous, pending)
    config = record["config"]
    groups = config["stream_spec"]["streams"]
    if config["limit_streams"]:
        groups = groups[:config["limit_streams"]]
    before = validate_progress(previous, groups, config["order"])
    after = validate_progress(pending, groups, config["order"])
    if not before < after:
        raise ValueError("Completed stream set did not extend")
    checked, errors = verify_child_artifacts(path, pending)
    if errors:
        raise ValueError(errors)
    by_id = {group["stream_id"]: group for group in groups}
    for item in pending["stream_artifacts"]:
        clips = by_id[item["stream_id"]]["clip_ids"]
        if config["order"] == "reverse":
            clips = list(reversed(clips))
        rows = [json.loads(line) for line in (path / item["path"]).read_text(encoding="utf-8").splitlines()]
        validate_observations(rows, clips)
    audit = {
        "recorded_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "run_id": args.run_id, "failed_run_sha256": sha256(path / "run.json"),
        "previous_progress_sha256": sha256(path / "progress.json"),
        "pending_progress_sha256": sha256(path / "progress.json.tmp"),
        "previous_completed_streams": len(before), "recovered_completed_streams": len(after),
        "child_files_verified": checked, "previous_entries_unchanged": True,
        "observation_structure_verified": True, "encoder_inference": False,
        "quality_inspected": False,
        "provenance_limit": "Pending checkpoint bytes first hashed at recovery; child hashes were recorded by the failed producer",
        "scope": "Promote complete pending progress only; preserve failed terminal record, logs, both checkpoint snapshots and every completed emission/timing",
        "command": ["python", "-m", "research.recover_continuous_progress", "--run-id", args.run_id, "--apply"],
    }
    if args.apply:
        backup = ROOT / "results/processed/resumption" / (args.run_id + "-progress-recovery")
        backup.mkdir(parents=True, exist_ok=False)
        for name in ("run.json", "progress.json", "progress.json.tmp"):
            shutil.copy2(path / name, backup / name)
        audit["backup"] = backup.relative_to(ROOT).as_posix()
        audit_path = backup / "recovery.json"
        write_json(audit_path, audit | {"status": "validated_before_promotion"})
        write_json(path / "progress.json", pending)
        if sha256(path / "progress.json") != audit["pending_progress_sha256"]:
            raise ValueError("Promoted checkpoint bytes differ")
        if sha256(path / "run.json") != audit["failed_run_sha256"]:
            raise ValueError("Failed terminal record changed")
        write_json(audit_path, audit | {"status": "promoted"})
    print(json.dumps({"valid": True, "applied": args.apply, "copied_streams": len(after), "encoder_inference": False}), flush=True)


if __name__ == "__main__":
    main()
