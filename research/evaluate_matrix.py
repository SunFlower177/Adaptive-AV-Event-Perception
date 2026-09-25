"""Batched frozen-configuration evaluation; completed cells can be resumed verbatim."""
from __future__ import annotations
import argparse,datetime as dt,json,time
from pathlib import Path
import numpy as np
import psutil
from research.artifacts import ROOT,RunRecord,sha256,write_json
from research.compare_runs import read_run
from research.component_search import predict_trials
from research.encoder_factory import prepare_encoder
from research.populations import labels_for,population_for
from research.evaluate import evaluate_llp
from research.evaluate_ave import evaluate_ave
from research.temporal import fusion
from research.corruptions import transform_truth
from research.sweep import condition_cells
from research.sweep_resume import SEMANTIC_SOURCES,validate_cell_index,copy_completed
from research.check_integrity import verify_child_artifacts
from research.runtime import configure

def matrix_cells(scope,dataset):
    cells=condition_cells("clean" if scope=="clean" else "robust")
    if scope=="representative":
        cells=[c for c in cells if c["corruption"]["name"] in {"clean","noise_0db","blur_severe"}
               and c["corruption"]["realization_seed"]==13]
    if dataset=="AVE" and any(c["family"]=="shift" for c in cells):
        raise ValueError("AVE joint labels cannot reconstruct audio-shifted targets")
    return cells

def resolved_trials(frozen,dataset,split,backbone,groups=None):
    if not frozen.get("no_confirmation_or_test_used") or frozen.get("supported_method") is not None:
        raise ValueError("Expected a development-only scalar freeze, not an efficacy declaration")
    selections=frozen["selections"]
    names=list(selections) if groups is None else list(groups)
    if not names or len(set(names))!=len(names) or not set(names)<=set(selections):
        raise ValueError("Unknown, duplicate or empty method list")
    return [{"trial_id":group,"group":group,"development_trial":selections[group]["robust"]["trial_id"],
             "config":selections[group]["robust"]["config"]|{"dataset":dataset,"split":split,"backbone":backbone}}
            for group in names]

def resume_cells(run_id,config,population,lock):
    if Path(run_id).name!=run_id:raise ValueError("Expected a run ID")
    path=ROOT/"results/raw"/run_id
    record=json.loads((path/"run.json").read_text(encoding="utf-8"))
    if record["kind"]!="frozen_evaluation_matrix" or record["status"] not in {"failed","interrupted","paused_by_user"}:
        raise ValueError("Resume requires a stopped incomplete matrix")
    try:
        process=psutil.Process(record["process_id"])
        if process.is_running() and str(ROOT).casefold() in " ".join(process.cmdline()).casefold():
            raise ValueError("Do not resume a live matrix producer")
    except (psutil.NoSuchProcess,psutil.AccessDenied):pass
    if record["dataset_population"]!=population or record["checkpoints"]!=lock:
        raise ValueError("Population/encoder identity changed")
    expected=dict(record["config"]);expected.pop("resume",None)
    current=dict(config)
    for key in ("expected_missing_ids","available_excluded_ids"):
        expected.pop(key,None);current.pop(key,None)
    if expected!=current:raise ValueError("Frozen evaluation configuration changed")
    for name in (*SEMANTIC_SOURCES,"research/evaluate_matrix.py","research/component_search.py",
                 "research/evaluate_ave.py","research/encoder_factory.py"):
        if sha256(ROOT/name)!=record["source_snapshot"]["files"][name]:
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
        cache=(ROOT/item["features"]["cache_path"].replace("\\","/")).resolve()
        if not cache.is_relative_to((ROOT/".cache/features").resolve()) or sha256(cache)!=item["cache_sha256"]:
            raise ValueError("Completed feature identity changed")
    return {"parent_path":path,"parent_run":run_id,"parent_run_sha256":sha256(path/"run.json"),
            "completed_cells":completed,"progress":progress,"feature_records":features}

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--component-freeze",type=Path,required=True)
    parser.add_argument("--dataset",choices=["LLP","AVE"],default="LLP")
    parser.add_argument("--split",choices=["confirmation","test"],required=True)
    parser.add_argument("--population",type=Path,required=True,help="Frozen JSON list of available IDs")
    parser.add_argument("--condition-scope",choices=["clean","robust","representative"],default="robust")
    parser.add_argument("--backbone",choices=["clip_clap","language_bind"],default="clip_clap")
    parser.add_argument("--groups",nargs="+",help="Explicit representative transfer subset; default all frozen groups")
    parser.add_argument("--resume-from")
    parser.add_argument("--check-only",action="store_true")
    args=parser.parse_args()
    frozen=json.loads(args.component_freeze.read_text(encoding="utf-8"))
    parent,_,_,parent_path=read_run(frozen["parent_run"])
    if sha256(parent_path/"run.json")!=frozen["parent_run_sha256"]:
        raise ValueError("Component freeze parent changed")
    if parent["kind"]!="component_validation_sweep" or parent["config"]["purpose"]!="development_selection":
        raise ValueError("A completed development component search is required")
    for name in SEMANTIC_SOURCES:
        if sha256(ROOT/name)!=frozen["source_semantic_hashes"][name]:
            raise ValueError("Frozen prediction semantics changed: "+name)
    source_trials={t["trial_id"]:t for t in parent["config"]["trials"]}
    for group,choices in frozen["selections"].items():
        choice=choices["robust"];original=source_trials[choice["trial_id"]]
        if original["group"]!=group or original["config"]!=choice["config"]:
            raise ValueError("Frozen setting differs from its measured development trial")
    if args.dataset=="AVE" and args.split!="test":raise ValueError("AVE transfer uses canonical test")
    cells=matrix_cells(args.condition_scope,args.dataset)
    trials=resolved_trials(frozen,args.dataset,args.split,args.backbone,args.groups)
    if args.dataset=="LLP" and args.backbone=="clip_clap" and args.groups:
        raise ValueError("Core LLP comparisons retain all frozen groups")
    available,missing=population_for(args.dataset,args.split);by_id={r["clip_id"]:r for r in available}
    selected=json.loads(args.population.read_text(encoding="utf-8"))
    if not selected or len(selected)!=len(set(selected)) or not set(selected)<=by_id.keys():
        raise ValueError("Unavailable, duplicate or out-of-split frozen IDs")
    population=[by_id[key] for key in selected]
    source_overlap=sorted({r["source_id"] for r in population}&{r["source_id"] for r in frozen["population"]})
    if args.dataset=="LLP" and source_overlap:
        raise ValueError("Held-out source overlaps the development freeze")
    labels=labels_for(args.dataset)
    lock,_=prepare_encoder(trials[0]["config"],labels,cells[0]["corruption"])
    if args.backbone=="clip_clap" and lock!=frozen["checkpoints"]:
        raise ValueError("Primary frozen encoder identity changed")
    config={"dataset":args.dataset,"split":args.split,"backbone":args.backbone,"purpose":"evaluation",
        "component_freeze":str(args.component_freeze),"component_freeze_sha256":sha256(args.component_freeze),
        "population_file":str(args.population),"population_file_sha256":sha256(args.population),
        "expected_missing_ids":missing,"available_excluded_ids":sorted(set(by_id)-set(selected)),
        "cells":cells,"condition_scope":args.condition_scope,"trials":trials,
        "selection":"None; all scalars transferred from frozen development choices",
        "a3_confirmatory_reference":frozen["a3_confirmatory_reference"],
        "development_source_overlap":source_overlap}
    resume=resume_cells(args.resume_from,config,population,lock) if args.resume_from else None
    if args.check_only:
        print(json.dumps({"valid":True,"clips":len(population),"trials":len(trials),"cells":len(cells),
            "reused_cells":len(resume["completed_cells"]) if resume else 0,"encoder_inference":False}),flush=True)
        return
    if resume:
        config["resume"]={key:resume[key] for key in ("parent_run","parent_run_sha256")}
    configure()
    run_id="matrix-"+args.dataset.lower()+"-"+args.split+"-"+dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%S%f")
    with RunRecord(run_id,config,population=population,checkpoints=lock,seed=42,kind="frozen_evaluation_matrix") as run:
        rows=[];index=[];records=[];reference=None
        if resume:
            copy_completed(resume,run.path)
            rows=list(resume["progress"]["cell_metrics"]);index=list(resume["progress"]["trial_artifacts"])
            records=list(resume["feature_records"])
            write_json(run.path/"progress.json",resume["progress"]);write_json(run.path/"feature_records.json",records)
        for cell in cells:
            if resume and cell["cell_id"] in resume["completed_cells"]:continue
            spec=cell["corruption"]
            current_lock,extractor=prepare_encoder(trials[0]["config"],labels,spec)
            if current_lock!=lock:raise ValueError("Encoder lock changed mid-run")
            if reference is not None and reference._model is not None:
                extractor._model=reference._model;extractor.text_a,extractor.text_v=reference.text_a,reference.text_v
            predictions={t["trial_id"]:{h:[] for h in ("audio","video","combined")} for t in trials}
            ave_scores={t["trial_id"]:{} for t in trials} if args.dataset=="AVE" else None
            for i,row in enumerate(population):
                tick=time.perf_counter();features,meta=extractor.segments(row);intervals={}
                def refine(start,end):
                    key=(start,end)
                    if key not in intervals:intervals[key]=extractor.interval(row,start,end)
                    return intervals[key]
                output=predict_trials(features,labels,trials,refine)
                for trial in trials:
                    name=trial["trial_id"];setting=trial["config"]
                    for head,events in output[name].items():predictions[name][head].append({row["source_id"]:events})
                    if ave_scores is not None:
                        combined=[]
                        for t,(a,v) in enumerate(zip(features["audio_scores"],features["visual_scores"])):
                            present=(bool(features.get("audio_available",np.ones(t+1))[t]),
                                     bool(features.get("visual_available",np.ones(t+1))[t]))
                            combined.append(fusion(a,v,mode=setting["fusion_rule"],alpha0=setting["alpha"],
                                                   beta=setting["beta"],available=present)[0])
                        ave_scores[name][row["source_id"]]={"audio":features["audio_scores"],
                            "video":features["visual_scores"],"combined":np.asarray(combined)}
                records.append({"cell_id":cell["cell_id"],"clip_id":row["clip_id"],"features":meta,
                    "runtime_seconds":time.perf_counter()-tick,
                    "cache_sha256":sha256(ROOT/meta["cache_path"]),
                    "intervals":[{"start":key[0],"end":key[1],"metadata":value[1]} for key,value in intervals.items()]})
                if i%10==0 or i==len(population)-1:
                    print(json.dumps({"cell":cell["cell_id"],"finished_clips":i+1,"total":len(population)}),flush=True)
            if extractor._model is not None:reference=extractor
            for trial in trials:
                name=trial["trial_id"];directory=run.path/"trials"/cell["cell_id"]/name
                metrics=(evaluate_llp(predictions[name],population,labels,truth_transform=lambda truth:transform_truth(truth,spec))
                         if args.dataset=="LLP" else evaluate_ave(predictions[name],population,labels,ave_scores[name]))
                write_json(directory/"metrics.json",metrics);write_json(directory/"predictions.json",predictions[name])
                rows.append({"trial_id":name,"group":trial["group"],"cell_id":cell["cell_id"],"family":cell["family"],
                    "condition":spec["name"],"realization_seed":spec["realization_seed"],
                    "metrics":metrics["aggregate"],"n_clips":len(population)})
                index.append({"trial_id":name,"cell_id":cell["cell_id"],"status":"completed",
                    "metrics_path":(directory/"metrics.json").relative_to(run.path).as_posix(),
                    "metrics_sha256":sha256(directory/"metrics.json"),
                    "predictions_path":(directory/"predictions.json").relative_to(run.path).as_posix(),
                    "predictions_sha256":sha256(directory/"predictions.json")})
            write_json(run.path/"feature_records.json",records)
            write_json(run.path/"progress.json",{"completed_cells":len(index)//len(trials),
                "trial_artifacts":index,"cell_metrics":rows})
        run.finish(metrics={"cell_metrics":rows,"n_clips":len(population)},
            predictions={"trial_artifacts":index},
            diagnostics={"feature_records":records,"no_heldout_selection":True,
                         "runtime_note":"Shared/cache inference throughput; not live deployment latency"})
        print(json.dumps({"run_id":run_id,"status":"completed","clips":len(population)}),flush=True)

if __name__=="__main__":main()
