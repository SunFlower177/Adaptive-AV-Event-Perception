"""CPU-only causal scalar search using recorded prefix-local encoder arrays."""
from __future__ import annotations
import argparse,datetime as dt,itertools,json
from pathlib import Path
import numpy as np
import yaml
from research.artifacts import ROOT,RunRecord,sha256,write_json
from research.compare_runs import read_run
from research.corruptions import Corruption,transform_truth
from research.evaluate import evaluate_llp
from research.populations import labels_for
from research.streaming import CausalAV2A,predict_causal
from research.sweep import aggregate_selection,condition_cells

PREFIX_KEYS=("audio_scores","visual_scores","audio_features","visual_features",
             "observed_audio_end","observed_visual_time","emission_times")

def causal_trials(base):
    if base["variant"]!="A4":raise ValueError("Causal scalar control must be A4")
    trials=[]
    for alpha,tau in itertools.product([.25,.45,.65],[.65,.75,.85]):
        config=dict(base)|{"alpha":alpha,"threshold_stage1":tau}
        CausalAV2A(["placeholder_a","placeholder_b"],config)
        trials.append({"trial_id":f"A4-a{alpha:.2f}-t{tau:.2f}","config":config})
    return trials

def load_prefix(cache,expected_metadata,row,corruption):
    """An offline cache is a container; whole-clip arrays are never returned."""
    with np.load(cache,allow_pickle=False) as saved:
        metadata=json.loads(str(saved["metadata"]))
        if metadata["clip_id"]!=row["clip_id"] or metadata["spec"]!=expected_metadata["spec"]:
            raise ValueError("Recorded feature identity/specification mismatch")
        if metadata["spec_hash"]!=expected_metadata["spec_hash"]:
            raise ValueError("Recorded feature specification hash mismatch")
        arrays={key:saved[key].copy() for key in PREFIX_KEYS}
    t=len(arrays["emission_times"])
    if any(len(value)!=t or not np.isfinite(value).all() for value in arrays.values()):
        raise ValueError("Invalid prefix feature arrays")
    if np.any(np.diff(arrays["emission_times"])<=0) or any(
        np.any(arrays[key]>arrays["emission_times"]+1e-9)
        for key in ("observed_audio_end","observed_visual_time")):
        raise ValueError("Future or non-monotone observations")
    availability=Corruption(row,corruption)
    arrays["audio_available"]=availability.audio_available.copy()
    arrays["visual_available"]=availability.visual_available.copy()
    if len(arrays["audio_available"])!=t:raise ValueError("Availability length mismatch")
    return arrays

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--spec",type=Path,required=True)
    parser.add_argument("--parent-run",required=True)
    parser.add_argument("--limit",type=int,help="Integration smoke only")
    parser.add_argument("--reuse-completed",help="Copy matching completed causal cells instead of recomputing")
    parser.add_argument("--check-reuse-only",action="store_true",help="Validate completed-cell reuse without inference")
    args=parser.parse_args()
    spec=json.loads(args.spec.read_text(encoding="utf-8"))
    if spec["search"]!="causal_static_9":raise ValueError("Unknown predeclared causal grid")
    parent,_,diagnostics,parent_path=read_run(args.parent_run)
    if parent["kind"]!="validation_sweep" or parent["config"]["split"]!="development":
        raise ValueError("Expected a completed development-only encoder sweep")
    # Verify hashes that existed at parent completion; older records may lack them.
    for name,digest in parent.get("output_sha256",{}).items():
        if sha256(parent_path/name)!=digest:raise ValueError("Parent output identity changed")
    base=yaml.safe_load((ROOT/spec["base_config"]).read_text(encoding="utf-8"))
    ids=json.loads((ROOT/spec["population"]).read_text(encoding="utf-8"))
    population=parent["dataset_population"]
    if ids!=[row["clip_id"] for row in population]:
        raise ValueError("Parent population must equal the complete frozen development population")
    if base["split"]!="development" or base["dataset"]!="LLP":
        raise ValueError("Development-only causal selection")
    if args.limit is not None:
        if not 1<=args.limit<=len(population):raise ValueError("Invalid smoke size")
        population=population[:args.limit]
    cells=condition_cells(spec["condition_scope"])
    parent_cells={c["cell_id"]:c for c in parent["config"]["cells"]}
    if any(parent_cells.get(c["cell_id"])!=c for c in cells):
        raise ValueError("Requested corruption cell missing or changed in parent")
    lookup={}
    for item in diagnostics["feature_records"]:
        key=(item["cell_id"],item["clip_id"])
        if key in lookup:raise ValueError("Repeated parent feature record")
        lookup[key]=item["features"]
    trials=causal_trials(base);labels=labels_for("LLP")
    config=spec|{"dataset":"LLP","split":"development",
        "purpose":"smoke" if args.limit else "development_selection",
        "spec_sha256":sha256(args.spec),"population_sha256":sha256(ROOT/spec["population"]),
        "trials":trials,"cells":cells,"parent_run":args.parent_run,
        "parent_run_sha256":sha256(parent_path/"run.json"),"limit":args.limit,
        "selection_status":"development causal ranking only; freeze in a separate recorded step",
        "input_policy":"Only seven prefix-array keys plus common known availability; no global context or refinement"}
    reuse=None
    if args.reuse_completed:
        if args.limit:raise ValueError("Full completed cells cannot be reused in a subset smoke")
        from research.causal_reuse import prepare_causal_reuse
        reuse=prepare_causal_reuse(args.reuse_completed,trials,cells,population,parent["checkpoints"],lookup)
        config["reuse_completed"]={key:reuse[key] for key in ("parent_run","parent_run_sha256")}
    if args.check_reuse_only:
        if reuse is None:raise ValueError("Reuse validation requires --reuse-completed")
        print(json.dumps({"valid":True,"completed_cells":len(reuse["completed_cells"]),
                          "remaining_cells":len(cells)-len(reuse["completed_cells"]),
                          "reused_trials":len(reuse["progress"]["trial_artifacts"]),"encoder_inference":False}),flush=True)
        return
    run_id="sweep-causal-"+spec["condition_scope"]+"-"+dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%S%f")
    with RunRecord(run_id,config,population=population,checkpoints=parent["checkpoints"],
                   seed=42,kind="causal_validation_sweep") as run:
        all_metrics=[];artifacts=[];feature_records=[]
        if reuse:
            from research.sweep_resume import copy_completed
            copy_completed(reuse,run.path)
            all_metrics=list(reuse["progress"]["cell_metrics"])
            artifacts=list(reuse["progress"]["trial_artifacts"])
            feature_records=list(reuse["feature_records"])
            write_json(run.path/"progress.json",reuse["progress"])
            write_json(run.path/"feature_records.json",feature_records)
        for cell in cells:
            if reuse and cell["cell_id"] in reuse["completed_cells"]:continue
            predictions={trial["trial_id"]:{head:[] for head in ("audio","video","combined")} for trial in trials}
            for row in population:
                metadata=lookup[(cell["cell_id"],row["clip_id"])]
                cache=(ROOT/metadata["cache_path"].replace("\\","/")).resolve()
                if not cache.is_relative_to((ROOT/".cache/features").resolve()):
                    raise ValueError("Expected a local recorded feature cache")
                features=load_prefix(cache,metadata,row,cell["corruption"])
                if metadata["spec"]["labels"]!=labels or metadata["spec"]["audio_window_seconds"]!=base["audio_window_seconds"]:
                    raise ValueError("Causal feature/config mismatch")
                for trial in trials:
                    events,_=predict_causal(features,labels,trial["config"])
                    for head in predictions[trial["trial_id"]]:
                        predictions[trial["trial_id"]][head].append({row["source_id"]:events[head]})
                feature_records.append({"cell_id":cell["cell_id"],"clip_id":row["clip_id"],
                    "cache_path":cache.relative_to(ROOT).as_posix(),"sha256":sha256(cache)})
            for trial in trials:
                metrics=evaluate_llp(predictions[trial["trial_id"]],population,labels,
                    truth_transform=lambda truth:transform_truth(truth,cell["corruption"]))
                directory=run.path/"trials"/cell["cell_id"]/trial["trial_id"]
                write_json(directory/"metrics.json",metrics)
                write_json(directory/"predictions.json",predictions[trial["trial_id"]])
                all_metrics.append({"trial_id":trial["trial_id"],"cell_id":cell["cell_id"],
                    "family":cell["family"],"condition":cell["corruption"]["name"],
                    "realization_seed":cell["corruption"]["realization_seed"],
                    "metrics":metrics["aggregate"],"n_clips":len(population)})
                artifacts.append({"trial_id":trial["trial_id"],"cell_id":cell["cell_id"],
                    "metrics_path":(directory/"metrics.json").relative_to(run.path).as_posix(),
                    "metrics_sha256":sha256(directory/"metrics.json"),
                    "predictions_path":(directory/"predictions.json").relative_to(run.path).as_posix(),
                    "predictions_sha256":sha256(directory/"predictions.json"),"status":"completed"})
            write_json(run.path/"feature_records.json",feature_records)
            write_json(run.path/"progress.json",{"completed_cells":len(artifacts)//len(trials),
                "trial_artifacts":artifacts,"cell_metrics":all_metrics})
            print(json.dumps({"cell":cell["cell_id"],"clips":len(population),"trials":len(trials)}),flush=True)
        ranking=aggregate_selection(all_metrics,cells)
        run.finish(metrics={"ranking":ranking,"cell_metrics":all_metrics,"n_clips":len(population)},
            predictions={"trial_artifacts":artifacts},
            diagnostics={"feature_records":feature_records,"encoder_inference_performed":False,
                "input_policy":config["input_policy"],"not_a_latency_benchmark":True,
                "prefix_equivalence_limit":"Raw push/offline equivalence separately tested; this run replays only prefix-local arrays"})
        print(json.dumps({"run_id":run_id,"status":"completed","trials":len(trials),
                          "top":ranking[0]}),flush=True)

if __name__=="__main__":main()
