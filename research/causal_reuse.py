"""Reuse completed causal cells with matched inputs, parameters and prediction code."""
from __future__ import annotations
import ast,json,zipfile
from pathlib import Path
from research.artifacts import ROOT,sha256
from research.compare_runs import read_run
from research.check_integrity import verify_child_artifacts
from research.sweep_resume import validate_cell_index,SEMANTIC_SOURCES

def function_tree(source,name):
    tree=ast.parse(source)
    matches=[node for node in tree.body if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef)) and node.name==name]
    if len(matches)!=1:raise ValueError("Missing or ambiguous function: "+name)
    return ast.dump(matches[0],include_attributes=False)

def literal_assignment(source,name):
    matches=[node for node in ast.parse(source).body if isinstance(node,ast.Assign)
             and any(isinstance(target,ast.Name) and target.id==name for target in node.targets)]
    if len(matches)!=1:raise ValueError("Missing or ambiguous assignment: "+name)
    return ast.literal_eval(matches[0].value)

def prepare_causal_reuse(run_id,trials,cells,population,lock,lookup):
    record,metrics,diagnostics,path=read_run(run_id)
    config=record["config"]
    if record["kind"]!="causal_validation_sweep" or config["purpose"]!="development_selection":
        raise ValueError("Only completed development causal cells can be reused")
    if record["dataset_population"]!=population or record["checkpoints"]!=lock or config["trials"]!=trials:
        raise ValueError("Causal reuse population/encoder/scalar mismatch")
    requested={c["cell_id"]:c for c in cells}
    if any(requested.get(c["cell_id"])!=c for c in config["cells"]):
        raise ValueError("Completed causal corruption protocol differs")
    for name,digest in record.get("output_sha256",{}).items():
        if sha256(path/name)!=digest:raise ValueError("Completed causal output changed")
    snapshot=record["source_snapshot"]
    if sha256(path/"source.zip")!=snapshot["archive_sha256"]:
        raise ValueError("Completed causal source archive changed")
    for name in (*SEMANTIC_SOURCES,"research/streaming.py"):
        if sha256(ROOT/name)!=snapshot["files"][name]:
            raise ValueError("Causal prediction semantics changed: "+name)
    # Runner additions may manage reuse, but original prefix extraction/grid functions must agree.
    with zipfile.ZipFile(path/"source.zip") as archive:
        previous=archive.read("research/causal_sweep.py").decode("utf-8")
    current=(ROOT/"research/causal_sweep.py").read_text(encoding="utf-8")
    if literal_assignment(previous,"PREFIX_KEYS")!=literal_assignment(current,"PREFIX_KEYS"):
        raise ValueError("Prefix array allowlist changed")
    for name in ("load_prefix","causal_trials"):
        if function_tree(previous,name)!=function_tree(current,name):
            raise ValueError("Causal runner computation changed: "+name)
    index=json.loads((path/"predictions.json").read_text(encoding="utf-8"))["trial_artifacts"]
    progress={"completed_cells":len(config["cells"]),"trial_artifacts":index,"cell_metrics":metrics["cell_metrics"]}
    completed=validate_cell_index(progress,trials,cells)
    _,errors=verify_child_artifacts(path,{"trial_artifacts":index})
    if errors:raise ValueError(errors)
    records=diagnostics["feature_records"]
    expected={(cell,row["clip_id"]) for cell in completed for row in population}
    keys=[(row["cell_id"],row["clip_id"]) for row in records]
    if len(keys)!=len(set(keys)) or set(keys)!=expected:raise ValueError("Completed causal feature coverage differs")
    for item in records:
        key=(item["cell_id"],item["clip_id"])
        cache=(ROOT/item["cache_path"]).resolve()
        parent_cache=(ROOT/lookup[key]["cache_path"].replace("\\","/")).resolve()
        if cache!=parent_cache or not cache.is_relative_to((ROOT/".cache/features").resolve()) or sha256(cache)!=item["sha256"]:
            raise ValueError("Completed causal encoder cache differs")
    return {"parent_path":path,"parent_run":run_id,"parent_run_sha256":sha256(path/"run.json"),
            "completed_cells":completed,"progress":progress,"feature_records":records}
