"""Verified reuse of complete cells in stopped component/evaluation runs."""
from pathlib import Path
import json
import psutil
from research.artifacts import sha256
from research.sweep_resume import validate_cell_index
from research.check_integrity import verify_child_artifacts

def prepare_cell_resume(run_id,config,population,lock,*,expected_kind,semantic_sources,workspace):
    if Path(run_id).name!=run_id:raise ValueError("Expected a run ID")
    path=workspace/"results/raw"/run_id
    record=json.loads((path/"run.json").read_text(encoding="utf-8"))
    if record["kind"]!=expected_kind or record["status"] not in {"failed","interrupted","paused_by_user"}:
        raise ValueError("Resume requires a stopped incomplete cell sweep")
    try:
        process=psutil.Process(record["process_id"])
        if process.is_running() and str(workspace).casefold() in " ".join(process.cmdline()).casefold():
            raise ValueError("Do not resume a live cell-sweep producer")
    except (psutil.NoSuchProcess,psutil.AccessDenied):pass
    if record["dataset_population"]!=population or record["checkpoints"]!=lock:
        raise ValueError("Population/encoder identity changed")
    expected=dict(record["config"]);expected.pop("resume",None)
    current=dict(config)
    for key in ("expected_missing_ids","available_excluded_ids"):
        expected.pop(key,None);current.pop(key,None)
    if expected!=current:raise ValueError("Frozen evaluation configuration changed")
    snapshot=record["source_snapshot"]
    if sha256(path/"source.zip")!=snapshot["archive_sha256"]:
        raise ValueError("Stopped run source archive changed")
    for name,digest in record.get("output_sha256",{}).items():
        if sha256(path/name)!=digest:raise ValueError("Stopped run output identity changed")
    for name in semantic_sources:
        if sha256(workspace/name)!=record["source_snapshot"]["files"][name]:
            raise ValueError("Evaluation semantics changed: "+name)
    progress=json.loads((path/"progress.json").read_text(encoding="utf-8"))
    completed=validate_cell_index(progress,config["trials"],config["cells"])
    _,errors=verify_child_artifacts(path,{"trial_artifacts":progress["trial_artifacts"]})
    if errors:raise ValueError(errors)
    features=json.loads((path/"feature_records.json").read_text(encoding="utf-8"))
    expected_features={(cell,row["clip_id"]) for cell in completed for row in population}
    keys=[(row["cell_id"],row["clip_id"]) for row in features]
    if len(keys)!=len(set(keys)) or set(keys)!=expected_features:
        raise ValueError("Completed feature coverage mismatch")
    for item in features:
        cache=(workspace/item["features"]["cache_path"].replace("\\","/")).resolve()
        if not cache.is_relative_to((workspace/".cache/features").resolve()) or sha256(cache)!=item["cache_sha256"]:
            raise ValueError("Completed feature identity changed")
    return {"parent_path":path,"parent_run":run_id,"parent_run_sha256":sha256(path/"run.json"),
            "completed_cells":completed,"progress":progress,"feature_records":features}
