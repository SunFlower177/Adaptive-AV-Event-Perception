"""Declared A1/A2/A3 comparison, reusing completed static controls and encoder caches."""
from __future__ import annotations
import argparse,datetime as dt,json,shutil,time
from pathlib import Path
import numpy as np
from research.artifacts import ROOT,RunRecord,sha256,write_json
from research.component_trials import component_trials
from research.compare_runs import read_run
from research.corruptions import CorruptedFeatures,transform_truth
from research.engine import predict_offline,verify_events
from research.evaluate import evaluate_llp
from research.features import FrozenFeatures
from research.populations import labels_for,population_for
from research.runtime import configure
from research.sweep import aggregate_selection,condition_cells
from research.sweep_resume import SEMANTIC_SOURCES

def predict_trials(features,labels,trials,refine):
    """Share only stage-1 configurations that differ in verification threshold."""
    stage_cache={};output={}
    for trial in trials:
        setting=trial["config"]
        stage_config={k:v for k,v in setting.items() if k!="threshold_stage2"}|{"verification":"none"}
        key=json.dumps(stage_config,sort_keys=True)
        if key not in stage_cache:stage_cache[key]=predict_offline(features,labels,stage_config)
        events,details=stage_cache[key]
        output[trial["trial_id"]]={}
        for head,head_events in events.items():
            if setting["verification"]=="offline":
                head_events,_=verify_events(head_events,head,labels,np.array(details["candidate_mask"][head],dtype=bool),
                                             setting,refine)
            output[trial["trial_id"]][head]=head_events
    return output

def parent_controls(frozen,parent):
    selected=frozen["selections"]
    choices=[
        ("A0-selected","A0-segment",selected["full_vocabulary"]["robust"]["trial_id"]),
        ("A0-default","A0-default","full_vocabulary-a0.45-t0.75-r0.75"),
        ("A0-candidate","engineering_candidate_normalization",selected["candidate_subset"]["robust"]["trial_id"])]
    by_id={r["trial_id"]:r["config"] for r in parent["config"]["trials"]}
    return [{"trial_id":name,"group":group,"config":by_id[source],"inherited_parent_trial":source}
            for name,group,source in choices]

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--baseline-freeze",type=Path,required=True)
    parser.add_argument("--condition-scope",choices=["clean","robust"],default="robust")
    parser.add_argument("--limit",type=int,help="New component integration only; never final selection")
    parser.add_argument("--resume-from",help="Reuse completed cells from a stopped identical component search")
    parser.add_argument("--check-resume-only",action="store_true")
    args=parser.parse_args()
    frozen=json.loads(args.baseline_freeze.read_text(encoding="utf-8"))
    parent,_,_,parent_path=read_run(frozen["parent_run"])
    if sha256(parent_path/"run.json")!=frozen["parent_run_sha256"]:
        raise ValueError("Frozen baseline parent identity changed")
    for name in SEMANTIC_SOURCES:
        if sha256(ROOT/name)!=frozen["source_semantic_hashes"][name]:
            raise ValueError("Baseline prediction semantics changed: "+name)
    base=frozen["primary_config"];population=frozen["population"];labels=labels_for("LLP")
    available,_=population_for("LLP","development");by_id={r["clip_id"]:r for r in available}
    if any(by_id.get(row["clip_id"])!=row for row in population):
        raise ValueError("Frozen development media changed")
    if args.limit is not None:
        if not 1<=args.limit<=len(population):raise ValueError("Invalid integration size")
        population=population[:args.limit]
    cells=condition_cells(args.condition_scope)
    new_trials=component_trials(base);inherited=parent_controls(frozen,parent)
    if args.limit is not None:
        # A subset cannot copy full-population metrics; omit old controls rather than rerun them.
        inherited=[]
    trials=inherited+new_trials
    parent_index=json.loads((parent_path/"predictions.json").read_text(encoding="utf-8"))["trial_artifacts"]
    lookup={(r["cell_id"],r["trial_id"]):r for r in parent_index}
    config={"dataset":"LLP","split":"development","purpose":"smoke" if args.limit else "development_selection",
        "condition_scope":args.condition_scope,"cells":cells,"trials":trials,"limit":args.limit,
        "baseline_freeze":str(args.baseline_freeze),"baseline_freeze_sha256":sha256(args.baseline_freeze),
        "parent_run":frozen["parent_run"],"parent_run_sha256":frozen["parent_run_sha256"],
        "static_fusion_control":"A0-selected is the best tuned fixed gate; copied exactly, not rerun",
        "selection":"Same equal-family criterion; select within declared groups; no confirmation/test data"}
    lock=frozen["checkpoints"];resume=None
    if args.resume_from:
        from research.cell_resume import prepare_cell_resume
        resume=prepare_cell_resume(args.resume_from,config,population,lock,
            expected_kind="component_validation_sweep",
            semantic_sources=(*SEMANTIC_SOURCES,"research/component_search.py","research/component_trials.py","research/cell_resume.py"),
            workspace=ROOT)
        config["resume"]={key:resume[key] for key in ("parent_run","parent_run_sha256")}
    if args.check_resume_only:
        if resume is None:raise ValueError("Resume validation requires a stopped parent")
        print(json.dumps({"valid":True,"completed_cells":len(resume["completed_cells"]),
                          "remaining_cells":len(cells)-len(resume["completed_cells"]),"encoder_inference":False}),flush=True)
        return
    configure()
    run_id="sweep-components-"+args.condition_scope+"-"+dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%S%f")
    with RunRecord(run_id,config,population=population,checkpoints=lock,seed=42,kind="component_validation_sweep") as run:
        all_metrics=[];artifacts=[];feature_records=[];reference=None
        if resume:
            from research.sweep_resume import copy_completed
            copy_completed(resume,run.path)
            all_metrics=list(resume["progress"]["cell_metrics"])
            artifacts=list(resume["progress"]["trial_artifacts"])
            feature_records=list(resume["feature_records"])
            write_json(run.path/"progress.json",resume["progress"])
            write_json(run.path/"feature_records.json",feature_records)
        for cell in cells:
            if resume and cell["cell_id"] in resume["completed_cells"]:continue
            spec=cell["corruption"];condition=spec["name"]
            extractor=FrozenFeatures(labels,lock,base["audio_window_seconds"]) if condition=="clean" else \
                CorruptedFeatures(labels,lock,base["audio_window_seconds"],spec)
            if reference is not None and reference._model is not None:
                extractor._model=reference._model
                extractor.text_a,extractor.text_v=reference.text_a,reference.text_v
            predictions={t["trial_id"]:{h:[] for h in ("audio","video","combined")} for t in new_trials}
            for i,row in enumerate(population):
                tick=time.perf_counter()
                cache=extractor.cache_path(row,"segments_and_offline_global")
                if not cache.is_file():raise ValueError("Expected parent encoder cache missing: "+str(cache))
                features,meta=extractor.segments(row)
                if not meta["cache_hit"]:raise AssertionError("Completed segment extraction must not rerun")
                interval_cache={}
                def refine(start,end):
                    key=(start,end)
                    if key not in interval_cache:interval_cache[key]=extractor.interval(row,start,end)
                    return interval_cache[key]
                events_by_trial=predict_trials(features,labels,new_trials,refine)
                for trial in new_trials:
                    for head,events in events_by_trial[trial["trial_id"]].items():
                        predictions[trial["trial_id"]][head].append({row["source_id"]:events})
                feature_records.append({"cell_id":cell["cell_id"],"clip_id":row["clip_id"],"features":meta,
                    "cache_sha256":sha256(cache),"runtime_seconds":time.perf_counter()-tick,
                    "intervals":[{"start":k[0],"end":k[1],"metadata":v[1]} for k,v in interval_cache.items()]})
                if i%10==0 or i==len(population)-1:
                    print(json.dumps({"cell":cell["cell_id"],"finished_clips":i+1,"total":len(population)}),flush=True)
            if extractor._model is not None:reference=extractor
            for trial in trials:
                directory=run.path/"trials"/cell["cell_id"]/trial["trial_id"]
                if "inherited_parent_trial" in trial:
                    entry=lookup[(cell["cell_id"],trial["inherited_parent_trial"])]
                    for kind in ("metrics","predictions"):
                        source=parent_path/entry[kind+"_path"]
                        if sha256(source)!=entry[kind+"_sha256"]:raise ValueError("Inherited control artifact changed")
                        directory.mkdir(parents=True,exist_ok=True);shutil.copy2(source,directory/(kind+".json"))
                    metrics=json.loads((directory/"metrics.json").read_text(encoding="utf-8"))
                else:
                    metrics=evaluate_llp(predictions[trial["trial_id"]],population,labels,
                        truth_transform=lambda truth:transform_truth(truth,spec))
                    write_json(directory/"metrics.json",metrics)
                    write_json(directory/"predictions.json",predictions[trial["trial_id"]])
                if metrics["n_clips"]!=len(population):raise ValueError("Control/new method population mismatch")
                all_metrics.append({"trial_id":trial["trial_id"],"group":trial["group"],"cell_id":cell["cell_id"],
                    "family":cell["family"],"condition":condition,"realization_seed":spec["realization_seed"],
                    "metrics":metrics["aggregate"],"n_clips":len(population)})
                artifacts.append({"trial_id":trial["trial_id"],"cell_id":cell["cell_id"],
                    "metrics_path":(directory/"metrics.json").relative_to(run.path).as_posix(),
                    "metrics_sha256":sha256(directory/"metrics.json"),
                    "predictions_path":(directory/"predictions.json").relative_to(run.path).as_posix(),
                    "predictions_sha256":sha256(directory/"predictions.json"),"status":"completed"})
            write_json(run.path/"feature_records.json",feature_records)
            write_json(run.path/"progress.json",{"completed_cells":len(artifacts)//len(trials),
                "trial_artifacts":artifacts,"cell_metrics":all_metrics})
        ranking=aggregate_selection(all_metrics,cells)
        run.finish(metrics={"ranking":ranking,"cell_metrics":all_metrics,"n_clips":len(population)},
            predictions={"trial_artifacts":artifacts},
            diagnostics={"feature_records":feature_records,"frozen_baseline":frozen,
                "primary_static_controls_reused":bool(inherited),"not_confirmatory_evidence":True,
                "segment_encoder_cache_only":True,"interval_policy":"Reuse exact intervals; encode only newly requested intervals"})
        print(json.dumps({"run_id":run_id,"status":"completed","new_trials":len(new_trials),
                          "inherited_controls":len(inherited)}),flush=True)

if __name__=="__main__":main()
