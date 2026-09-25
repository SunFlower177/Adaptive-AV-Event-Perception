"""Resume complete synthetic streams without re-encoding their observations."""
from __future__ import annotations
import json,shutil
from pathlib import Path
import psutil
from research.artifacts import sha256
from research.check_integrity import verify_child_artifacts
from research.sweep_resume import SEMANTIC_SOURCES

SOURCES=(*SEMANTIC_SOURCES,"research/streaming.py","research/run_continuous.py","research/stream_records.py",
         "research/continuous_resume.py","research/transition_metrics.py","research/evaluate_ave.py")

def validate_progress(progress,groups,order):
    group_map={g["stream_id"]:g for g in groups}
    artifacts=progress["stream_artifacts"];ids=[a["stream_id"] for a in artifacts]
    if len(ids)!=len(set(ids)) or len(ids)!=progress["completed_streams"] or not set(ids)<=group_map.keys():
        raise ValueError("Invalid completed-stream index")
    models={"A4","A5","A4_oracle_reset","A5_oracle_reset"}
    expected={(group,model) for group in ids for model in models}
    keys=[(r["stream_id"],r["model"]) for r in progress["per_stream"]]
    if len(keys)!=len(set(keys)) or set(keys)!=expected:raise ValueError("Incomplete stream metric records")
    clips=[(r["stream_id"],r["model"],r["clip_id"]) for r in progress["per_clip"]]
    wanted={(g,m,clip) for g,m in expected for clip in group_map[g]["clip_ids"]}
    if len(clips)!=len(set(clips)) or set(clips)!=wanted:raise ValueError("Incomplete clip slices")
    timing=[(r["stream_id"],r["model"],r["emission_time"]) for r in progress["timings"]]
    if len(timing)!=len(set(timing)) or set(timing)!={(g,m,t) for g,m in expected for t in range(1,101)}:
        raise ValueError("Incomplete component timing records")
    wall=[(r["stream_id"],r["emission_time"]) for r in progress["replay_wall_timings"]]
    if len(wall)!=len(set(wall)) or set(wall)!={(g,t) for g in ids for t in range(1,101)}:
        raise ValueError("Incomplete replay wall timing records")
    opens=[(r["stream_id"],r["clip_id"]) for r in progress["source_open_timings"]]
    if len(opens)!=len(set(opens)) or set(opens)!={(g,c) for g in ids for c in group_map[g]["clip_ids"]}:
        raise ValueError("Incomplete source-open records")
    summaries=[(r["stream_id"],r["model"],r["head"]) for r in progress["transition_summaries"]]
    if len(summaries)!=len(set(summaries)) or set(summaries)!={(g,m,h) for g,m in expected for h in ("audio","video","combined")}:
        raise ValueError("Incomplete transition summaries")
    if any((r["stream_id"],r["model"]) not in expected for r in progress["transition_events"]):
        raise ValueError("Unexpected transition event stream/model")
    return set(ids)

def prepare_continuous_resume(run_id,config,population,lock,groups,workspace):
    if Path(run_id).name!=run_id:raise ValueError("Expected a stopped run ID")
    path=workspace/"results/raw"/run_id
    record=json.loads((path/"run.json").read_text(encoding="utf-8"))
    if record["kind"]!="continuous_stream_"+config["purpose"] or record["status"] not in {"failed","interrupted","paused_by_user"}:
        raise ValueError("Resume requires a stopped incomplete continuous run")
    try:
        process=psutil.Process(record["process_id"])
        if process.is_running() and str(workspace).casefold() in " ".join(process.cmdline()).casefold():
            raise ValueError("Do not resume a live continuous producer")
    except psutil.NoSuchProcess:pass
    except psutil.AccessDenied:raise ValueError("Cannot verify that the previous producer stopped")
    previous=dict(record["config"]);previous.pop("resume",None)
    if previous!=config or record["dataset_population"]!=population or record["checkpoints"]!=lock:
        raise ValueError("Continuous configuration, population or encoders changed")
    if sha256(path/"source.zip")!=record["source_snapshot"]["archive_sha256"]:raise ValueError("Source archive changed")
    for name in SOURCES:
        if sha256(workspace/name)!=record["source_snapshot"]["files"][name]:raise ValueError("Continuous semantics changed: "+name)
    for name,digest in record.get("output_sha256",{}).items():
        if sha256(path/name)!=digest:raise ValueError("Stopped output changed: "+name)
    progress=json.loads((path/"progress.json").read_text(encoding="utf-8"))
    completed=validate_progress(progress,groups,config["order"])
    _,errors=verify_child_artifacts(path,progress)
    if errors:raise ValueError(errors)
    by_id={g["stream_id"]:g for g in groups}
    for item in progress["stream_artifacts"]:
        rows=[json.loads(line) for line in (path/item["path"]).read_text(encoding="utf-8").splitlines()]
        clips=by_id[item["stream_id"]]["clip_ids"]
        if config["order"]=="reverse":clips=list(reversed(clips))
        if len(rows)!=100 or any(r["emission_time"]!=t+1 or r["source_clip"]!=clips[t//10]
                               or r["source_bin"]!=t%10 for t,r in enumerate(rows)):
            raise ValueError("Incomplete or misordered immutable stream emissions")
    return {"parent_path":path,"parent_run":run_id,"parent_run_sha256":sha256(path/"run.json"),
            "progress":progress,"completed_streams":completed}

def copy_streams(resume,destination):
    for item in resume["progress"]["stream_artifacts"]:
        target=(destination/item["path"]).resolve()
        if not target.is_relative_to(destination.resolve()) or target.exists():raise ValueError("Unsafe resume destination")
        target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(resume["parent_path"]/item["path"],target)
        if sha256(target)!=item["sha256"]:raise ValueError("Copied stream identity changed")
