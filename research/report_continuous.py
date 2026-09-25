"""Stream-group quality, observed processing costs and paired clean-suffix recovery."""
from __future__ import annotations
import argparse,csv,json,hashlib
from collections import defaultdict
import numpy as np
from research.artifacts import ROOT,sha256,write_json
from research.compare_runs import read_run
from research.check_integrity import verify_child_artifacts
from research.stream_statistics import cluster_comparison,latency_summary,paired_recovery

def validate_collection(records,allow_partial=False):
    if not records:raise ValueError("No continuous runs")
    first=records[0];config=first["config"];seen=set()
    for record in records:
        current=record["config"]
        if record["kind"] not in {"continuous_stream_smoke","continuous_stream_evaluation"}:
            raise ValueError("Unexpected continuous run kind")
        for key in ("stream_spec_sha256","model_configs","split","purpose","limit_streams"):
            if current.get(key)!=config.get(key):raise ValueError("Unmatched continuous "+key)
        if record["dataset_population"]!=first["dataset_population"] or record["checkpoints"]!=first["checkpoints"]:
            raise ValueError("Unmatched continuous population/encoders")
        key=(current["profile"],current["order"],current["realization_seed"])
        if key in seen:raise ValueError("Duplicate profile/order/seed run")
        seen.add(key)
    expected={(profile,order,seed) for profile in ("clean","staged_noise_blur")
              for order in ("forward","reverse") for seed in ((13,) if profile=="clean" else (13,37,73))}
    complete=seen==expected and config["purpose"]=="evaluation" and config.get("limit_streams") is None
    if not complete and not allow_partial:raise ValueError("Full report requires both orders and all declared profile seeds")
    return complete

def main():
    parser=argparse.ArgumentParser();parser.add_argument("--runs",nargs="+",required=True)
    parser.add_argument("--allow-partial",action="store_true",help="Label incomplete integration reports explicitly")
    args=parser.parse_args()
    loaded=[read_run(key) for key in args.runs]
    complete=validate_collection([x[0] for x in loaded],args.allow_partial)
    quality=defaultdict(list);replicates=defaultdict(set);timing=[];memory=[];transition=[]
    observations={};identities=[];clip_quality=defaultdict(list)
    for record,metrics,diagnostics,path in loaded:
        config=record["config"];profile=config["profile"];order=config["order"];seed=config["realization_seed"]
        replicate=order+"-seed"+str(seed);replicates[profile].add(replicate)
        for name,digest in record["output_sha256"].items():
            if sha256(path/name)!=digest:raise ValueError("Continuous output identity changed")
        predictions=json.loads((path/"predictions.json").read_text(encoding="utf-8"))
        _,errors=verify_child_artifacts(path,predictions)
        if errors:raise ValueError(errors)
        identity={"run_id":record["run_id"],"sha256":sha256(path/"run.json"),"profile":profile,"order":order,"seed":seed}
        identities.append(identity)
        for row in metrics["per_stream"]:
            quality[profile].append(row|{"replicate":replicate})
            memory.append(identity|{k:row[k] for k in ("stream_id","model","max_algorithm_array_bytes","max_sampled_process_rss")})
        # Original ten-bin metrics averaged within the same stream group before clustering.
        by_clip=defaultdict(list)
        for row in metrics["per_clip"]:by_clip[(row["stream_id"],row["model"])].append(row["metrics"])
        for (stream_id,model),values in by_clip.items():
            if len(values)!=10:raise ValueError("Missing clip slice in a complete stream")
            clip_quality[profile].append({"stream_id":stream_id,"model":model,"replicate":replicate,
                "metrics":{key:float(np.mean([v[key] for v in values])) for key in values[0]}})
        transition.extend(identity|row for row in metrics["transition_summaries"])
        by_timing=defaultdict(list)
        for row in diagnostics["timings"]:by_timing[(row["stream_id"],row["model"])].append(row)
        for (stream_id,model),values in by_timing.items():
            values=sorted(values,key=lambda r:r["emission_time"])
            timing.append(identity|{"stream_id":stream_id,"model":model,"cost_scope":"shared encoder + this model",
                **latency_summary([v["serial_component_seconds"] for v in values],[v["emission_time"] for v in values])})
        by_wall=defaultdict(list)
        for row in diagnostics["replay_wall_timings"]:by_wall[row["stream_id"]].append(row)
        for stream_id,values in by_wall.items():
            values=sorted(values,key=lambda r:r["emission_time"])
            timing.append(identity|{"stream_id":stream_id,"model":"four_model_replay","cost_scope":"all models + serialization/logging",
                **latency_summary([v["four_model_replay_wall_seconds"] for v in values],[v["emission_time"] for v in values])})
        for item in predictions["stream_artifacts"]:
            key=(profile,order,seed,item["stream_id"])
            observations[key]=[json.loads(line) for line in (path/item["path"]).read_text(encoding="utf-8").splitlines()]
        identity["model_load_seconds"]=diagnostics["model_load_seconds"]
        identity["source_open_total_seconds"]=sum(r["seconds"] for r in diagnostics["source_open_timings"])
        identity["peak_gpu_allocated_bytes"]=diagnostics["peak_gpu_allocated_bytes"]
        identity["peak_gpu_reserved_bytes"]=diagnostics["peak_gpu_reserved_bytes"]
    comparisons=[]
    for scope,collections in (("whole_stream",quality),("mean_original_clip",clip_quality)):
        for profile,rows in collections.items():
            # Recall may be undefined on empty heads; it is reported separately, not zero-imputed.
            names=[key for key in rows[0]["metrics"] if all(r["metrics"][key] is not None for r in rows)]
            for reference,candidate in (("A4","A5"),("A4","A4_oracle_reset"),("A5","A5_oracle_reset")):
                for metric in names:
                    comparisons.append({"scope":scope,"profile":profile,
                        **cluster_comparison(rows,reference,candidate,metric,sorted(replicates[profile]))})
    recovery=[]
    for (profile,order,seed,group),staged in observations.items():
        if profile!="staged_noise_blur":continue
        clean=observations.get(("clean",order,13,group))
        if clean is None:continue
        recovery.append({"stream_id":group,"order":order,"seed":seed,**paired_recovery(clean,staged)})
    recovery_comparisons=[];recovery_excluded=[]
    by_recovery=defaultdict(list)
    for sequence in recovery:by_recovery[sequence["stream_id"]].append(sequence)
    expected_staged=replicates.get("staged_noise_blur",set())
    eligible_groups={group for group,sequences in by_recovery.items()
        if {row["order"]+"-seed"+str(row["seed"]) for row in sequences if row["eligible"]}==expected_staged}
    recovery_excluded=sorted(set(by_recovery)-eligible_groups)
    for head in ("audio","video","combined"):
        rows=[]
        for sequence in recovery:
            if sequence["stream_id"] not in eligible_groups:continue
            for row in sequence["records"]:
                if row["head"]!=head:continue
                rows.append({"stream_id":sequence["stream_id"],"replicate":sequence["order"]+"-seed"+str(sequence["seed"]),
                    "model":row["model"],"metrics":{
                        "changed_class_bins":row["decision_changed_class_bins"],
                        "threshold_mean_absolute_displacement":row["threshold_mean_absolute_displacement"],
                        "decision_recovered_within_horizon":float(not row["decision_recovery"]["right_censored"]),
                        "threshold_recovered_within_horizon":float(not row["threshold_recovery"]["right_censored"])}})
        if rows:
            for metric in rows[0]["metrics"]:
                recovery_comparisons.append({"head":head,**cluster_comparison(
                    rows,"A4","A5",metric,sorted(expected_staged))})
    report_id="continuous-"+hashlib.sha256(json.dumps(sorted((r["run_id"],r["sha256"]) for r in identities)).encode()).hexdigest()[:16]
    report={"source_runs":identities,"complete_declared_protocol":complete,"split":loaded[0][0]["config"]["split"],
        "quality_comparisons":comparisons,"timing_per_stream":timing,"memory_per_stream":memory,
        "transition_summaries":transition,"recovery":recovery,"recovery_comparisons":recovery_comparisons,
        "recovery_excluded_groups_missing_restored_replicates":recovery_excluded,
        "primary":"A5 minus A4, staged-profile original clip Type@segment F1, stream-group bootstrap",
        "intervals":"Pointwise stream-cluster intervals; order and seed replicates averaged before resampling",
        "latency":"Warm component processing and simulated one-second cadence; source opening and initialization separate; no camera/transport measurement",
        "memory":"Sampled process RSS includes four models, record/log buffers and prior postprocessing; not isolated model RSS",
        "recovery_note":"Clean counterfactual, not correctness; threshold recovery requires maximum class displacement <=0.001",
        "scope":"Synthetic 100-second concatenations; no natural long-video or new category-name discovery claim"}
    target=ROOT/"results/processed/streaming"/(report_id+".json");write_json(target,report)
    for suffix,rows in (("quality",comparisons),("timing",timing),("memory",memory),("transitions",transition),("recovery",recovery_comparisons)):
        if not rows:continue
        output=ROOT/"results/tables"/(report_id+"-"+suffix+".csv");output.parent.mkdir(parents=True,exist_ok=True)
        keys=sorted(set().union(*(set(r) for r in rows)))
        with output.open("w",encoding="utf-8",newline="") as stream:
            writer=csv.DictWriter(stream,fieldnames=keys);writer.writeheader();writer.writerows(rows)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig,axes=plt.subplots(1,2,figsize=(10,3.8))
    for i,profile in enumerate(quality):
        selected=[r for r in comparisons if r["scope"]=="mean_original_clip" and r["profile"]==profile
                  and r["reference"]=="A4" and r["candidate"]=="A5" and r["metric"]=="avg_type"][0]
        mean=selected["mean_difference"]
        axes[0].errorbar([i],[mean],yerr=[[mean-selected["ci95_low"]],[selected["ci95_high"]-mean]],fmt="o")
    axes[0].set_xticks(range(len(quality)),[key.replace("_","\n") for key in quality])
    axes[0].axhline(0,color="grey",lw=1);axes[0].set_ylabel("A5 - A4 Type@segment F1 (pp)")
    for model in ("A4","A5"):
        values=sorted(row["processing_p95_seconds"] for row in timing if row["model"]==model)
        axes[1].plot(values,np.arange(1,len(values)+1)/len(values),label=model)
    axes[1].set_xlabel("Per-stream p95 component processing (s)");axes[1].set_ylabel("Empirical CDF across stream replicates")
    axes[1].legend();fig.suptitle("Complete streaming protocol" if complete else "PARTIAL / INTEGRATION ONLY")
    fig.tight_layout()
    directory=ROOT/"results/figures";directory.mkdir(parents=True,exist_ok=True)
    for extension in ("png","pdf"):fig.savefig(directory/(report_id+"."+extension),dpi=180,bbox_inches="tight")
    plt.close(fig)
    print(json.dumps({"report":str(target),"complete_protocol":complete,"runs":len(loaded),
                      "paired_recovery_sequences":len(recovery)}),flush=True)

if __name__=="__main__":main()
