"""Verified reuse of paused sweep cells; never silently restarts completed work."""
from __future__ import annotations
import json,shutil
from pathlib import Path
from research.artifacts import ROOT,sha256
from research.check_integrity import verify_child_artifacts

SEMANTIC_SOURCES=("research/features.py","research/causal_features.py","research/corruptions.py",
    "research/engine.py","research/temporal.py","research/evaluate.py","research/encoders.py",
    "eval_metrics.py","data_transforms.py","backbones.py")

def validate_cell_index(progress,trials,cells):
    expected_trials={r["trial_id"] for r in trials}
    expected_cells={r["cell_id"] for r in cells}
    keys=[(r["cell_id"],r["trial_id"]) for r in progress["trial_artifacts"]]
    metric_keys=[(r["cell_id"],r["trial_id"]) for r in progress["cell_metrics"]]
    if len(keys)!=len(set(keys)) or len(metric_keys)!=len(set(metric_keys)) or set(keys)!=set(metric_keys):
        raise ValueError("Duplicate or mismatched completed artifact/metric index")
    completed={cell for cell,_ in keys}
    if not completed<=expected_cells or len(completed)!=progress["completed_cells"]:
        raise ValueError("Completed cell count/identity mismatch")
    if any({trial for current,trial in keys if current==cell}!=expected_trials for cell in completed):
        raise ValueError("A preserved cell is missing trials")
    return completed

def prepare_resume(run_id,config,population,lock):
    if Path(run_id).name!=run_id:raise ValueError("Expected a parent run ID")
    path=ROOT/"results/raw"/run_id
    record=json.loads((path/"run.json").read_text(encoding="utf-8"))
    if record["status"]!="paused_by_user" or record["kind"]!="validation_sweep":
        raise ValueError("Only an explicitly checkpointed paused sweep can be resumed")
    if record["dataset_population"]!=population or record["checkpoints"]!=lock:
        raise ValueError("Checkpoint population or encoder identity changed")
    for name in ("spec_sha256","population_sha256","trials","cells","limit","purpose"):
        if record["config"][name]!=config[name]:raise ValueError("Checkpoint config changed: "+name)
    for name in SEMANTIC_SOURCES:
        if sha256(ROOT/name)!=record["source_snapshot"]["files"][name]:
            raise ValueError("Prediction/evaluation source changed: "+name)
    for name,digest in record["output_sha256"].items():
        if sha256(path/name)!=digest:raise ValueError("Checkpoint output identity changed: "+name)
    progress=json.loads((path/"progress.json").read_text(encoding="utf-8"))
    completed=validate_cell_index(progress,config["trials"],config["cells"])
    _,errors=verify_child_artifacts(path,{"trial_artifacts":progress["trial_artifacts"]})
    if errors:raise ValueError(errors)
    checkpoint=(ROOT/record["pause_checkpoint"]).resolve()
    if not checkpoint.is_relative_to((ROOT/"results/processed/checkpoints").resolve()):
        raise ValueError("Unexpected checkpoint location")
    recovery=json.loads((checkpoint/"recovery_index.json").read_text(encoding="utf-8"))
    if recovery["parent_run_sha256"]!=sha256(path/"run.json"):
        raise ValueError("Recovery catalog belongs to a different terminal record")
    catalog=checkpoint/"completed_feature_caches.json"
    if sha256(catalog)!=recovery["completed_feature_caches_sha256"]:
        raise ValueError("Recovery catalog changed")
    features=json.loads(catalog.read_text(encoding="utf-8"))
    expected={(cell,row["clip_id"]) for cell in completed for row in population}
    keys=[(r["cell_id"],r["clip_id"]) for r in features]
    if set(keys)!=expected or len(keys)!=len(expected):raise ValueError("Incomplete recovered feature coverage")
    for item in features:
        cache=(ROOT/item["features"]["cache_path"].replace("\\","/")).resolve()
        if not cache.is_relative_to((ROOT/".cache/features").resolve()) or sha256(cache)!=item["cache_sha256"]:
            raise ValueError("Recovered feature identity changed")
    return {"parent_path":path,"parent_run":run_id,"parent_run_sha256":sha256(path/"run.json"),
            "recovery_index_sha256":sha256(checkpoint/"recovery_index.json"),
            "completed_cells":completed,"progress":progress,"feature_records":features}

def copy_completed(resume,destination):
    source=resume["parent_path"]
    for entry in resume["progress"]["trial_artifacts"]:
        for kind in ("metrics","predictions"):
            name=entry[kind+"_path"];target=(destination/name).resolve()
            if not target.is_relative_to(destination.resolve()) or target.exists():
                raise ValueError("Unsafe/existing resume destination")
            target.parent.mkdir(parents=True,exist_ok=True)
            shutil.copy2(source/name,target)
            if sha256(target)!=entry[kind+"_sha256"]:raise ValueError("Copied artifact identity mismatch")
