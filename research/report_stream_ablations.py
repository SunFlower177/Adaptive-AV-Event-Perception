"""Stream-group paired reports for the predeclared CPU ablation replays."""
from __future__ import annotations
import argparse,csv,json,hashlib
from collections import defaultdict
import numpy as np
from research.artifacts import ROOT,sha256,write_json
from research.compare_runs import read_run
from research.check_integrity import verify_child_artifacts
from research.report_continuous import validate_collection
from research.stream_statistics import cluster_comparison,paired_recovery
from research.stream_ablations import variants

def main():
    parser=argparse.ArgumentParser();parser.add_argument("--runs",nargs="+",required=True);args=parser.parse_args()
    loaded=[read_run(key) for key in args.runs];parents=[];identities=[];quality=defaultdict(list)
    replicates=defaultdict(set);observations={};transitions=[];settings=None;protocol=None
    for record,metrics,_,path in loaded:
        config=record["config"]
        if record["kind"]!="continuous_ablation_replay":raise ValueError("Expected completed continuous ablation replays")
        parent,_,_,pp=read_run(config["parent_run"])
        if sha256(pp/"run.json")!=config["parent_run_sha256"]:raise ValueError("Ablation parent changed")
        parents.append(parent)
        if config["new_configs"]!=variants(parent["config"]["model_configs"]):raise ValueError("Ablation settings changed")
        if settings is None:settings=config["new_configs"];protocol=config["protocol_sha256"]
        if config["new_configs"]!=settings or config["protocol_sha256"]!=protocol:raise ValueError("Unmatched ablation configuration")
        for name,digest in record["output_sha256"].items():
            if sha256(path/name)!=digest:raise ValueError("Ablation output changed")
        index=json.loads((path/"predictions.json").read_text(encoding="utf-8"))
        _,errors=verify_child_artifacts(path,index)
        if errors:raise ValueError(errors)
        profile,order,seed=(config[k] for k in ("profile","order","realization_seed"))
        if (profile,order,seed)!=(parent["config"]["profile"],parent["config"]["order"],parent["config"]["realization_seed"]):
            raise ValueError("Ablation profile/order/seed differs from parent")
        replicate=order+"-seed"+str(seed);replicates[profile].add(replicate)
        identity={"run_id":record["run_id"],"sha256":sha256(path/"run.json"),"parent_run":config["parent_run"],
                  "parent_run_sha256":config["parent_run_sha256"],"profile":profile,"order":order,"seed":seed}
        identities.append(identity)
        by_clip=defaultdict(list)
        for row in metrics["per_clip"]:by_clip[(row["stream_id"],row["model"])].append(row["metrics"])
        expected_groups={g["stream_id"] for g in parent["config"]["stream_spec"]["streams"]}
        if set(by_clip)!={(g,m) for g in expected_groups for m in ("A4","A5",*settings)}:
            raise ValueError("Incomplete stream/model quality table")
        for (group,model),values in by_clip.items():
            if len(values)!=10:raise ValueError("Expected ten original clip slices per stream")
            quality[profile].append({"stream_id":group,"model":model,"replicate":replicate,
                "metrics":{k:float(np.mean([r[k] for r in values])) for k in values[0]}})
        transitions.extend(identity|row for row in metrics["transition_summaries"])
        if len(index["stream_artifacts"])!=len(expected_groups) or {r["stream_id"] for r in index["stream_artifacts"]}!=expected_groups:
            raise ValueError("Incomplete stream artifact coverage")
        for item in index["stream_artifacts"]:
            key=(profile,order,seed,item["stream_id"])
            if key in observations:raise ValueError("Duplicate stream replicate")
            observations[key]=[json.loads(line) for line in (path/item["path"]).read_text(encoding="utf-8").splitlines()]
    validate_collection(parents)
    comparisons=[]
    for profile,rows in quality.items():
        for candidate in settings:
            for metric in rows[0]["metrics"]:
                comparisons.append({"profile":profile,"scope":"mean_original_clip",
                    **cluster_comparison(rows,candidate[:2],candidate,metric,sorted(replicates[profile]))})
    recovery=[]
    for (profile,order,seed,group),staged in observations.items():
        if profile!="staged_noise_blur":continue
        clean=observations[("clean",order,13,group)]
        recovery.append({"stream_id":group,"replicate":order+"-seed"+str(seed),**paired_recovery(clean,staged)})
    grouped=defaultdict(list)
    for row in recovery:grouped[row["stream_id"]].append(row)
    expected=replicates["staged_noise_blur"]
    eligible={g for g,rows in grouped.items() if {r["replicate"] for r in rows if r["eligible"]}==expected}
    recovery_comparisons=[]
    for head in ("audio","video","combined"):
        rows=[]
        for sequence in recovery:
            if sequence["stream_id"] not in eligible:continue
            for row in sequence["records"]:
                if row["head"]!=head:continue
                rows.append({"stream_id":sequence["stream_id"],"replicate":sequence["replicate"],"model":row["model"],
                    "metrics":{"changed_class_bins":row["decision_changed_class_bins"],
                        "threshold_mean_absolute_displacement":row["threshold_mean_absolute_displacement"],
                        "decision_recovered_within_horizon":float(not row["decision_recovery"]["right_censored"]),
                        "threshold_recovered_within_horizon":float(not row["threshold_recovery"]["right_censored"])}})
        if rows:
            for candidate in settings:
                for metric in rows[0]["metrics"]:
                    recovery_comparisons.append({"head":head,
                        **cluster_comparison(rows,candidate[:2],candidate,metric,sorted(expected))})
    report_id="stream-ablations-"+hashlib.sha256(json.dumps(sorted((r["run_id"],r["sha256"]) for r in identities)).encode()).hexdigest()[:16]
    report={"source_runs":identities,"complete_declared_protocol":True,"quality_comparisons":comparisons,
        "transition_summaries":transitions,"recovery":recovery,"recovery_comparisons":recovery_comparisons,
        "recovery_excluded_groups":sorted(set(grouped)-eligible),"protocol_sha256":protocol,
        "interpretation":"Fixed-setting mechanism sensitivities; pointwise stream-group intervals, not extra tuning or independent causal controls",
        "timing_note":"All new predictions are CPU replay of exact cross-splice features; this report makes no latency claim"}
    target=ROOT/"results/processed/ablations"/(report_id+".json");write_json(target,report)
    for suffix,rows in (("quality",comparisons),("transitions",transitions),("recovery",recovery_comparisons)):
        if not rows:continue
        out=ROOT/"results/tables"/(report_id+"-"+suffix+".csv");out.parent.mkdir(parents=True,exist_ok=True)
        with out.open("w",encoding="utf-8",newline="") as stream:
            fields=list(dict.fromkeys(k for row in rows for k in row))
            writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader();writer.writerows(rows)
    print(json.dumps({"report":str(target),"complete_protocol":True,"new_selection":False}),flush=True)

if __name__=="__main__":main()
