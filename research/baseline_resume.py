"""Exact per-clip historical baseline checkpoints, including global random state."""
from __future__ import annotations
import json,random,shutil
from pathlib import Path
import numpy as np
from research.artifacts import ROOT,sha256
from research.check_integrity import verify_child_artifacts

SOURCES=("research/run_baseline.py","research/baseline_resume.py","research/encoders.py",
 "research/evaluate.py","research/compat.py","dataset.py","data_transforms.py","backbones.py",
 "video_parser_optmizer.py","label_shift.py","eval_metrics.py","utils.py")

def capture_rng():
    import torch
    state=np.random.get_state()
    return {"python":random.getstate(),"numpy":[state[0],state[1].tolist(),*state[2:]],
        "torch_cpu":torch.get_rng_state().tolist(),
        "torch_cuda":[s.tolist() for s in torch.cuda.get_rng_state_all()] if torch.cuda.is_initialized() else None}

def restore_rng(saved):
    import torch
    def tuples(value):return tuple(map(tuples,value)) if isinstance(value,list) else value
    random.setstate(tuples(saved["python"]))
    state=saved["numpy"];np.random.set_state((state[0],np.asarray(state[1],dtype=np.uint32),*state[2:]))
    torch.set_rng_state(torch.tensor(saved["torch_cpu"],dtype=torch.uint8))
    if saved["torch_cuda"] is not None:
        if len(saved["torch_cuda"])!=torch.cuda.device_count():raise ValueError("CUDA generator count changed")
        torch.cuda.set_rng_state_all([torch.tensor(s,dtype=torch.uint8) for s in saved["torch_cuda"]])

def validate_entries(path,entries,population):
    _,errors=verify_child_artifacts(path,{"clip_artifacts":entries})
    if errors:raise ValueError(errors)
    ids=[r["clip_id"] for r in entries]
    if len(ids)!=len(set(ids)) or ids!=[r["clip_id"] for r in population[:len(ids)]] or len(ids)>len(population):
        raise ValueError("Completed baseline clips must form the exact population prefix")
    for entry,row in zip(entries,population):
        saved=json.loads((path/entry["path"]).read_text(encoding="utf-8"))
        if saved["clip_id"]!=row["clip_id"] or saved["source_id"]!=row["source_id"]:
            raise ValueError("Completed baseline clip identity mismatch")
        if any(set(saved[head])!={row["source_id"]} for head in ("combined","video","audio")):
            raise ValueError("Incomplete historical modality output")
        if set(saved["rng_after"])!={"python","numpy","torch_cpu","torch_cuda"}:
            raise ValueError("Incomplete baseline random state")
    return entries

def prepare_resume(run_id,config,population,lock,workspace=ROOT):
    import psutil
    if Path(run_id).name!=run_id:raise ValueError("Expected stopped baseline run ID")
    path=workspace/"results/raw"/run_id
    record=json.loads((path/"run.json").read_text(encoding="utf-8"))
    if record["kind"]!="baseline_"+config["purpose"] or record["status"] not in {"failed","interrupted","paused_by_user"}:
        raise ValueError("Resume requires a stopped incomplete historical run")
    try:
        process=psutil.Process(record["process_id"])
        if process.is_running() and str(workspace).casefold() in " ".join(process.cmdline()).casefold():
            raise ValueError("Cannot resume a live baseline producer")
    except psutil.NoSuchProcess:pass
    except psutil.AccessDenied:raise ValueError("Cannot verify stopped producer")
    previous=dict(record["config"]);previous.pop("resume",None)
    if previous!=config or record["dataset_population"]!=population or record["checkpoints"]!=lock:
        raise ValueError("Baseline config/population/checkpoint mismatch")
    if sha256(path/"source.zip")!=record["source_snapshot"]["archive_sha256"]:raise ValueError("Source archive changed")
    for name in SOURCES:
        if sha256(workspace/name)!=record["source_snapshot"]["files"][name]:raise ValueError("Baseline semantics changed")
    for name,digest in record.get("output_sha256",{}).items():
        if sha256(path/name)!=digest:raise ValueError("Stopped baseline output changed")
    progress=json.loads((path/"progress.json").read_text(encoding="utf-8"))
    entries=validate_entries(path,progress["clip_artifacts"],population)
    return {"path":path,"entries":entries,"run_id":run_id,"run_sha256":sha256(path/"run.json")}

def copy_completed(resume,destination):
    for entry in resume["entries"]:
        target=(destination/entry["path"]).resolve()
        if not target.is_relative_to(destination.resolve()) or target.exists():raise ValueError("Unsafe baseline copy destination")
        target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(resume["path"]/entry["path"],target)
