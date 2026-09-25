"""Frozen one-factor threshold ablations; reuse saved anchors and exact static controls."""
from __future__ import annotations
import argparse,datetime as dt,json,shutil,time
from pathlib import Path
import numpy as np
from research.artifacts import ROOT,RunRecord,sha256,write_json
from research.compare_runs import read_run
from research.check_integrity import verify_child_artifacts
from research.sweep_resume import SEMANTIC_SOURCES,validate_cell_index,copy_completed
from research.threshold_ablations import FACTORS,outer_clip_redundant,predict_ablations
from research.encoder_factory import prepare_encoder
from research.corruptions import Corruption,transform_truth
from research.populations import labels_for,population_for
from research.evaluate import evaluate_llp
from research.runtime import configure

def static_identity(config):
    if config["threshold_rule"]!="static":return None
    ignored={"variant","eta","delta","gamma"}
    if config["fusion_rule"]=="fixed":ignored.add("beta")
    return {k:v for k,v in config.items() if k not in ignored}

def planned_trials(base,source_trials):
    trials=[{"trial_id":"anchor","group":base["variant"],"factor":"identity","config":base,
             "reuse_parent_trial":base["variant"]}]
    target=static_identity(base|{"threshold_rule":"static"})
    matches=[t["trial_id"] for t in source_trials if static_identity(t["config"])==target]
    for factor in FACTORS:
        item={"trial_id":factor,"group":base["variant"],"factor":factor,"config":base}
        if factor=="without_outer_threshold_clip" and outer_clip_redundant(base):
            item|={"reuse_parent_trial":base["variant"],"reuse_reason":"Analytically inactive outer clip"}
        if factor=="matched_static_threshold" and matches:
            item|={"reuse_parent_trial":sorted(matches)[0],"reuse_reason":"Identical static rule, scores, candidates and verifier"}
        trials.append(item)
    return trials

def load_arrays(item,row,spec):
    meta=item["features"];cache=(ROOT/meta["cache_path"].replace("\\","/")).resolve()
    if not cache.is_relative_to((ROOT/".cache/features").resolve()) or sha256(cache)!=item["cache_sha256"]:
        raise ValueError("Parent segment cache identity changed")
    with np.load(cache,allow_pickle=False) as saved:
        metadata=json.loads(str(saved["metadata"]))
        if metadata["clip_id"]!=row["clip_id"] or metadata["spec"]!=meta["spec"] or metadata["spec_hash"]!=meta["spec_hash"]:
            raise ValueError("Parent segment metadata mismatch")
        arrays={k:saved[k].copy() for k in saved.files if k!="metadata"}
    corruption=Corruption(row,spec)
    arrays["audio_available"]=corruption.audio_available;arrays["visual_available"]=corruption.visual_available
    return arrays

def main():
    parser=argparse.ArgumentParser();parser.add_argument("--parent-run",required=True)
    parser.add_argument("--group",choices=["A2","A3"],default="A2")
    parser.add_argument("--a3-rationale",help="Required for the conditional A3 repeat; cite its completed incremental comparison")
    parser.add_argument("--protocol",type=Path,default=ROOT/"configs/ablation_protocol.json")
    parser.add_argument("--resume-from");parser.add_argument("--check-only",action="store_true")
    args=parser.parse_args();parent,metrics,diagnostics,path=read_run(args.parent_run);pc=parent["config"]
    if parent["kind"]!="frozen_evaluation_matrix" or (pc["dataset"],pc["split"],pc["backbone"],pc["purpose"])!=(
        "LLP","confirmation","clip_clap","evaluation"):
        raise ValueError("Ablations require the completed frozen LLP confirmation matrix")
    if args.group=="A3" and not args.a3_rationale:raise ValueError("Record evidence for the conditional A3 repeat")
    for name in SEMANTIC_SOURCES:
        if sha256(ROOT/name)!=parent["source_snapshot"]["files"][name]:raise ValueError("Parent inference semantics changed: "+name)
    for name,digest in parent["output_sha256"].items():
        if sha256(path/name)!=digest:raise ValueError("Parent output changed")
    index=json.loads((path/"predictions.json").read_text(encoding="utf-8"))["trial_artifacts"]
    validate_cell_index({"trial_artifacts":index,"cell_metrics":metrics["cell_metrics"],
        "completed_cells":len(pc["cells"])},pc["trials"],pc["cells"])
    _,errors=verify_child_artifacts(path,{"trial_artifacts":index})
    if errors:raise ValueError(errors)
    protocol_relative=args.protocol.resolve().relative_to(ROOT.resolve()).as_posix()
    if parent["source_snapshot"]["files"].get(protocol_relative)!=sha256(args.protocol):
        raise ValueError("Ablation protocol must be archived before the parent evaluation")
    protocol=json.loads(args.protocol.read_text(encoding="utf-8"))
    if tuple(r["id"] for r in protocol["threshold_factors"])!=FACTORS:raise ValueError("Unsupported ablation factors")
    desired={(r["name"],seed) for r in protocol["offline_conditions"] for seed in r["seeds"]}
    cells=[c for c in pc["cells"] if (c["corruption"]["name"],c["corruption"]["realization_seed"]) in desired]
    if {(c["corruption"]["name"],c["corruption"]["realization_seed"]) for c in cells}!=desired:
        raise ValueError("Parent lacks required ablation conditions")
    population=parent["dataset_population"];ids=json.loads((ROOT/protocol["offline_population"]).read_text(encoding="utf-8"))
    if [r["clip_id"] for r in population]!=ids:raise ValueError("Ablation population differs from frozen protocol")
    available,_=population_for("LLP","confirmation");by_id={r["clip_id"]:r for r in available}
    if any(by_id.get(r["clip_id"])!=r for r in population):raise ValueError("Available media changed")
    source_trials={r["trial_id"]:r for r in pc["trials"]}
    base=source_trials[args.group]["config"]
    if base["variant"]!=args.group or base["threshold_rule"]!="bounded" or base.get("score_scope")!="full_vocabulary":
        raise ValueError("Expected full-vocabulary bounded anchor")
    trials=planned_trials(base,pc["trials"]);labels=labels_for("LLP")
    lock,_=prepare_encoder(base,labels,cells[0]["corruption"])
    if lock!=parent["checkpoints"]:raise ValueError("Frozen encoders changed")
    lookup={(r["cell_id"],r["trial_id"]):r for r in index}
    records={(r["cell_id"],r["clip_id"]):r for r in diagnostics["feature_records"]}
    required={(c["cell_id"],r["clip_id"]) for c in cells for r in population}
    if len(records)!=len(diagnostics["feature_records"]) or not required<=records.keys():
        raise ValueError("Parent feature coverage mismatch")
    for cell in cells:
        for row in population:load_arrays(records[(cell["cell_id"],row["clip_id"])],row,cell["corruption"])
    config={"dataset":"LLP","split":"confirmation","purpose":"mechanism_ablation","parent_run":args.parent_run,
        "parent_run_sha256":sha256(path/"run.json"),"component_freeze_sha256":pc["component_freeze_sha256"],
        "protocol":str(args.protocol),"protocol_sha256":sha256(args.protocol),"cells":cells,"trials":trials,
        "a3_rationale":args.a3_rationale,"selection":"No retuning; removed-factor minus frozen anchor"}
    resume=None
    if args.resume_from:
        from research.cell_resume import prepare_cell_resume
        resume=prepare_cell_resume(args.resume_from,config,population,lock,expected_kind="threshold_ablation_matrix",
            semantic_sources=(*SEMANTIC_SOURCES,"research/ablation_matrix.py","research/threshold_ablations.py",
                              "research/encoder_factory.py","research/cell_resume.py"),workspace=ROOT)
    if args.check_only:
        print(json.dumps({"valid":True,"clips":len(population),"cells":len(cells),"trials":len(trials),
            "copied_trials":[t["trial_id"] for t in trials if "reuse_parent_trial" in t],
            "reused_cells":len(resume["completed_cells"]) if resume else 0,"encoder_inference":False}),flush=True);return
    if resume:config["resume"]={k:resume[k] for k in ("parent_run","parent_run_sha256")}
    configure();run_id="ablations-"+args.group.lower()+"-"+dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%S%f")
    new=[t["factor"] for t in trials if "reuse_parent_trial" not in t]
    with RunRecord(run_id,config,population=population,checkpoints=lock,seed=42,kind="threshold_ablation_matrix") as run:
        rows=[];artifacts=[];feature_records=[];reference=None
        if resume:
            copy_completed(resume,run.path);rows=list(resume["progress"]["cell_metrics"])
            artifacts=list(resume["progress"]["trial_artifacts"]);feature_records=list(resume["feature_records"])
            write_json(run.path/"progress.json",resume["progress"]);write_json(run.path/"feature_records.json",feature_records)
        for cell in cells:
            if resume and cell["cell_id"] in resume["completed_cells"]:continue
            spec=cell["corruption"];current_lock,extractor=prepare_encoder(base,labels,spec)
            if current_lock!=lock:raise ValueError("Encoder identity changed")
            if reference is not None and reference._model is not None:
                extractor._model=reference._model;extractor.text_a,extractor.text_v=reference.text_a,reference.text_v
            predictions={factor:{h:[] for h in ("audio","video","combined")} for factor in new}
            for i,row in enumerate(population):
                tick=time.perf_counter();item=records[(cell["cell_id"],row["clip_id"])]
                arrays=load_arrays(item,row,spec);intervals={}
                def refine(start,end):
                    key=(start,end)
                    if key not in intervals:intervals[key]=extractor.interval(row,start,end)
                    return intervals[key]
                outputs,_=predict_ablations(arrays,labels,base,new,refine=refine)
                for factor,heads in outputs.items():
                    for head,events in heads.items():predictions[factor][head].append({row["source_id"]:events})
                feature_records.append({"cell_id":cell["cell_id"],"clip_id":row["clip_id"],"features":item["features"],
                    "cache_sha256":item["cache_sha256"],"runtime_seconds":time.perf_counter()-tick,
                    "intervals":[{"start":k[0],"end":k[1],"metadata":v[1]} for k,v in intervals.items()]})
                if i%10==0 or i==len(population)-1:
                    print(json.dumps({"cell":cell["cell_id"],"finished_clips":i+1,"total":len(population)}),flush=True)
            if extractor._model is not None:reference=extractor
            for trial in trials:
                directory=run.path/"trials"/cell["cell_id"]/trial["trial_id"];directory.mkdir(parents=True,exist_ok=True)
                if "reuse_parent_trial" in trial:
                    entry=lookup[(cell["cell_id"],trial["reuse_parent_trial"])]
                    for kind in ("metrics","predictions"):
                        source=path/entry[kind+"_path"]
                        if sha256(source)!=entry[kind+"_sha256"]:raise ValueError("Reused parent artifact changed")
                        shutil.copy2(source,directory/(kind+".json"))
                    result=json.loads((directory/"metrics.json").read_text(encoding="utf-8"))
                else:
                    result=evaluate_llp(predictions[trial["factor"]],population,labels,
                                        truth_transform=lambda truth:transform_truth(truth,spec))
                    write_json(directory/"metrics.json",result);write_json(directory/"predictions.json",predictions[trial["factor"]])
                rows.append({"trial_id":trial["trial_id"],"group":args.group,"cell_id":cell["cell_id"],"family":cell["family"],
                    "condition":spec["name"],"realization_seed":spec["realization_seed"],"metrics":result["aggregate"],"n_clips":len(population)})
                artifacts.append({"trial_id":trial["trial_id"],"cell_id":cell["cell_id"],"status":"completed",
                    **{k+"_path":(directory/(k+".json")).relative_to(run.path).as_posix() for k in ("metrics","predictions")},
                    **{k+"_sha256":sha256(directory/(k+".json")) for k in ("metrics","predictions")}})
            write_json(run.path/"feature_records.json",feature_records)
            write_json(run.path/"progress.json",{"completed_cells":len(artifacts)//len(trials),
                "trial_artifacts":artifacts,"cell_metrics":rows})
        run.finish(metrics={"cell_metrics":rows,"n_clips":len(population)},predictions={"trial_artifacts":artifacts},
            diagnostics={"feature_records":feature_records,"segment_encoder_inference":False,
                "interval_policy":"Reuse exact verifier intervals; encode only newly requested intervals",
                "interpretation":"Fixed-setting mechanism comparisons, not additional hyperparameter selection"})
        print(json.dumps({"run_id":run_id,"status":"completed"}),flush=True)

if __name__=="__main__":main()
