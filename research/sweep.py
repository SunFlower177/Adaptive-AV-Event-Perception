"""Recorded development sweeps sharing encoders and exact interval caches."""
from __future__ import annotations
import argparse,datetime as dt,itertools,json,time
from pathlib import Path
import numpy as np
import yaml
from research.artifacts import ROOT,RunRecord,sha256,write_json
from research.assets import checkpoint_lock
from research.populations import population_for,labels_for
from research.features import FrozenFeatures
from research.corruptions import CorruptedFeatures,specification,transform_truth,CONDITIONS
from research.engine import predict_offline,verify_events,validate_config
from research.evaluate import evaluate_llp
from research.runtime import configure

FAMILIES={
 "clean":["clean"],"noise":["noise_10db","noise_0db"],
 "audio_dropout":["audio_dropout_30","audio_dropout_50"],
 "audio_failure":["audio_unavailable","audio_silence"],
 "blur":["blur_moderate","blur_severe"],"occlusion":["occlusion_30","occlusion_50"],
 "visual_dropout":["visual_dropout_30"],"shift":["audio_shift_minus1","audio_shift_plus1"]}
STOCHASTIC={"noise_10db","noise_0db","audio_dropout_30","audio_dropout_50",
            "occlusion_30","occlusion_50","visual_dropout_30"}

def static_trials(base,include_candidate=True):
    trials=[]
    for scope in (["full_vocabulary","candidate_subset"] if include_candidate else ["full_vocabulary"]):
        for alpha,tau1,tau2 in itertools.product([.25,.45,.65],[.65,.75,.85],[.65,.75,.85]):
            config=dict(base)|{"variant":"engineering_candidate_normalization" if scope=="candidate_subset" else "A0-segment",
                "score_scope":scope,"alpha":alpha,"threshold_stage1":tau1,"threshold_stage2":tau2}
            validate_config(config)
            trials.append({"trial_id":f"{scope}-a{alpha:.2f}-t{tau1:.2f}-r{tau2:.2f}","config":config})
    return trials

def condition_cells(scope):
    cells=[]
    for family,names in FAMILIES.items():
        for name in names:
            if scope=="clean" and name!="clean":continue
            for seed in ([13,37,73] if name in STOCHASTIC else [13]):
                cells.append({"cell_id":f"{name}-seed{seed}","family":family,
                              "corruption":specification(name,seed)})
    return cells

def aggregate_selection(rows,expected_cells):
    """Equal family weights; average realizations within severity before families."""
    expected={cell["cell_id"] for cell in expected_cells}
    groups={}
    for row in rows:
        key=row["trial_id"]
        if row["cell_id"] in groups.setdefault(key,{}):raise ValueError("Repeated selection cell")
        groups[key][row["cell_id"]]=row
    result=[]
    for trial,cells in groups.items():
        if set(cells)!=expected:raise ValueError("Incomplete selection grid")
        families={}
        for row in cells.values():
            family=families.setdefault(row["family"],{})
            family.setdefault(row["condition"],[]).append(row["metrics"]["avg_type"])
        scores={family:float(np.mean([np.mean(v) for v in conditions.values()]))
                for family,conditions in families.items()}
        result.append({"trial_id":trial,"family_mean_type_segment":float(np.mean(list(scores.values()))),
                       "family_scores":scores,"clean_type_segment":scores["clean"]})
    return sorted(result,key=lambda row:(-row["family_mean_type_segment"],row["trial_id"]))

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--spec",type=Path,required=True)
    parser.add_argument("--limit",type=int,help="Integration smoke only; never selects final parameters")
    parser.add_argument("--resume-from",help="Reuse verified completed cells from a checkpointed paused run")
    parser.add_argument("--check-resume-only",action="store_true",help="Read-only validation; no experiment or encoder inference")
    args=parser.parse_args()
    if args.check_resume_only and not args.resume_from:raise ValueError("Resume validation requires a parent")
    spec=json.loads(args.spec.read_text(encoding="utf-8"))
    ids=json.loads((ROOT/spec["population"]).read_text(encoding="utf-8"))
    available,_=population_for("LLP","development")
    by_id={row["clip_id"]:row for row in available}
    if len(ids)!=len(set(ids)) or not ids or not set(ids)<=by_id.keys():
        raise ValueError("Expected a verified, frozen development-only population")
    if args.limit is not None:
        if args.limit<=0 or args.limit>len(ids):raise ValueError("Invalid smoke population")
        ids=ids[:args.limit]
    population=[by_id[key] for key in ids]
    if spec["search"]!="static_baseline_27_per_normalization":
        raise ValueError("Unknown predeclared search")
    base=yaml.safe_load((ROOT/spec["base_config"]).read_text(encoding="utf-8"))
    if base["dataset"]!="LLP" or base["split"]!="development":raise ValueError("Development-only sweep")
    trials=static_trials(base,spec["include_candidate_control"])
    cells=condition_cells(spec["condition_scope"])
    config=spec|{"purpose":"smoke" if args.limit else "development_selection",
                "dataset":"LLP","split":"development","trials":trials,"cells":cells,"limit":args.limit,
                "spec_sha256":sha256(args.spec),"population_sha256":sha256(ROOT/spec["population"]),
                "selected_population_size":len(population),
                "selection_status":"exploratory clean engineering screen" if spec["condition_scope"]=="clean" else
                                   "development-only candidate ranking; freeze explicitly after review"}
    lock=checkpoint_lock();labels=labels_for("LLP");resume=None
    if args.resume_from:
        from research.sweep_resume import prepare_resume
        resume=prepare_resume(args.resume_from,config,population,lock)
        config["resume"]={key:resume[key] for key in ("parent_run","parent_run_sha256","recovery_index_sha256")}
        config["resume"]["reused_cells"]=sorted(resume["completed_cells"])
    if args.check_resume_only:
        print(json.dumps({"resume_valid":True,"completed_cells":len(resume["completed_cells"]),
                          "remaining_cells":len(cells)-len(resume["completed_cells"]),
                          "verified_features":len(resume["feature_records"]),"encoder_inference":False}),flush=True)
        return
    configure()
    run_id="sweep-static-"+spec["condition_scope"]+"-"+dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%S%f")
    with RunRecord(run_id,config,population=population,checkpoints=lock,seed=42,kind="validation_sweep") as run:
        all_metrics=[];artifact_index=[];feature_records=[];reference=None
        if resume is not None:
            from research.sweep_resume import copy_completed
            copy_completed(resume,run.path)
            all_metrics=list(resume["progress"]["cell_metrics"])
            artifact_index=list(resume["progress"]["trial_artifacts"])
            feature_records=list(resume["feature_records"])
            write_json(run.path/"progress.json",resume["progress"])
            write_json(run.path/"feature_records.json",feature_records)
        for cell in cells:
            if resume is not None and cell["cell_id"] in resume["completed_cells"]:continue
            corruption=cell["corruption"];condition=corruption["name"]
            extractor=FrozenFeatures(labels,lock,base["audio_window_seconds"]) if condition=="clean" else \
                CorruptedFeatures(labels,lock,base["audio_window_seconds"],corruption)
            if reference is not None:
                extractor._model=reference.model
                extractor.text_a,extractor.text_v=reference.text_a,reference.text_v
            predictions={trial["trial_id"]:{head:[] for head in ("audio","video","combined")} for trial in trials}
            for i,row in enumerate(population):
                started=time.perf_counter()
                features,feature_record=extractor.segments(row)
                interval_cache={};stage_cache={}
                def refine(start,end):
                    key=(start,end)
                    if key not in interval_cache:interval_cache[key]=extractor.interval(row,start,end)
                    return interval_cache[key]
                for trial in trials:
                    setting=trial["config"]
                    stage_config={key:value for key,value in setting.items() if key!="threshold_stage2"}
                    stage_config|={"verification":"none"}
                    stage_key=json.dumps(stage_config,sort_keys=True)
                    if stage_key not in stage_cache:
                        stage_cache[stage_key]=predict_offline(features,labels,stage_config)
                    pre_events,details=stage_cache[stage_key]
                    for head in predictions[trial["trial_id"]]:
                        events,_=verify_events(pre_events[head],head,labels,
                            np.asarray(details["candidate_mask"][head],dtype=bool),setting,refine)
                        predictions[trial["trial_id"]][head].append({row["source_id"]:events})
                feature_records.append({"cell_id":cell["cell_id"],"clip_id":row["clip_id"],"features":feature_record,
                    "intervals":[{"start":key[0],"end":key[1],"metadata":value[1]} for key,value in interval_cache.items()],
                    "runtime_seconds":time.perf_counter()-started})
                if i%10==0 or i==len(population)-1:
                    print(json.dumps({"cell":cell["cell_id"],"finished_clips":i+1,"total":len(population),
                                      "last_clip_seconds":time.perf_counter()-started}),flush=True)
            if reference is None:reference=extractor
            for trial in trials:
                metrics=evaluate_llp(predictions[trial["trial_id"]],population,labels,
                    truth_transform=lambda truth:transform_truth(truth,corruption))
                name=cell["cell_id"]+"/"+trial["trial_id"]
                directory=run.path/"trials"/name
                write_json(directory/"metrics.json",metrics)
                write_json(directory/"predictions.json",predictions[trial["trial_id"]])
                result={"trial_id":trial["trial_id"],"cell_id":cell["cell_id"],"family":cell["family"],
                        "condition":condition,"realization_seed":corruption["realization_seed"],
                        "metrics":metrics["aggregate"],"n_clips":len(population)}
                all_metrics.append(result)
                artifact_index.append({"trial_id":trial["trial_id"],"cell_id":cell["cell_id"],
                    "metrics_path":(directory/"metrics.json").relative_to(run.path).as_posix(),
                    "metrics_sha256":sha256(directory/"metrics.json"),
                    "predictions_path":(directory/"predictions.json").relative_to(run.path).as_posix(),
                    "predictions_sha256":sha256(directory/"predictions.json"),"status":"completed"})
            write_json(run.path/"feature_records.json",feature_records)
            write_json(run.path/"progress.json",{"completed_cells":len(artifact_index)//len(trials),
                "trial_artifacts":artifact_index,"cell_metrics":all_metrics})
        ranking=aggregate_selection(all_metrics,cells)
        run.finish(metrics={"cell_metrics":all_metrics,"ranking":ranking,
            "selection_interpretation":config["selection_status"],"n_clips":len(population)},
            predictions={"trial_artifacts":artifact_index},
            diagnostics={"feature_records":feature_records,"feature_spec":FrozenFeatures(labels,lock,base["audio_window_seconds"]).spec,
                "interval_cache":"Exact per-row interval encodings shared across trials",
                "not_full_benchmark":True,"no_confirmation_or_test_data_used":True})
        print(json.dumps({"run_id":run_id,"status":"completed","clips":len(population),
                          "top_by_scope":{scope:next(row for row in ranking if row["trial_id"].startswith(scope))
                                          for scope in ["full_vocabulary","candidate_subset"]
                                          if any(row["trial_id"].startswith(scope) for row in ranking)}}),flush=True)

if __name__=="__main__":main()
