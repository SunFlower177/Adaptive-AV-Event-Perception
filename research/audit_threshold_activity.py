"""Reconstruct selected bounded-state activity from saved inputs, without encoders."""
from __future__ import annotations
import argparse,csv,json
from collections import defaultdict
import numpy as np
from research.artifacts import ROOT,sha256,write_json
from research.compare_runs import read_run
from research.ablation_matrix import load_arrays
from research.sweep_resume import SEMANTIC_SOURCES
from research.engine import predict_offline
from research.evaluate import llp_ground_truth
from research.populations import labels_for
from research.corruptions import transform_truth
from research.compare_saved_predictions import changed_counts

def main():
    parser=argparse.ArgumentParser();parser.add_argument("--run-id",required=True)
    parser.add_argument("--bounded-trial",required=True);parser.add_argument("--static-trial",required=True)
    args=parser.parse_args();record,_,diag,path=read_run(args.run_id);config=record["config"]
    if config["dataset"]!="LLP" or record["kind"] not in {"component_validation_sweep","frozen_evaluation_matrix"}:
        raise ValueError("Expected completed LLP offline matrix")
    for source in SEMANTIC_SOURCES:
        if sha256(ROOT/source)!=record["source_snapshot"]["files"][source]:raise ValueError("Frozen diagnostic semantics changed")
    for name,digest in record["output_sha256"].items():
        if sha256(path/name)!=digest:raise ValueError("Source output changed")
    trials={t["trial_id"]:t["config"] for t in config["trials"]}
    base,static=trials[args.bounded_trial],trials[args.static_trial]
    if base["threshold_rule"]!="bounded" or static["threshold_rule"]!="static":raise ValueError("Wrong state controls")
    for key in ("alpha","threshold_stage1","fusion_rule","candidate_filter","filter_threshold","score_scope"):
        if base[key]!=static[key]:raise ValueError("Unmatched threshold-control inputs/scalars: "+key)
    if base["fusion_rule"]!="fixed":raise ValueError("This diagnostic isolates A2 threshold activity")
    cells={c["cell_id"]:c["corruption"] for c in config["cells"]}
    population={r["clip_id"]:r for r in record["dataset_population"]};labels=labels_for("LLP")
    expected={(cell,clip) for cell in cells for clip in population};seen=set();rows=[];pool=defaultdict(lambda:defaultdict(list));hashes={}
    for item in diag["feature_records"]:
        key=(item["cell_id"],item["clip_id"])
        if key not in expected or key in seen:raise ValueError("Duplicate or unexpected feature")
        seen.add(key);row=population[key[1]];arrays=load_arrays(item,row,cells[key[0]])
        hashes[item["features"]["cache_path"]]=item["cache_sha256"]
        _,active=predict_offline(arrays,labels,base|{"verification":"none"})
        _,fixed=predict_offline(arrays,labels,static|{"verification":"none"})
        truth=transform_truth(llp_ground_truth(key[1],labels),cells[key[0]])
        for head,y in zip(("audio","video","combined"),truth):
            a=np.asarray(active["pre_refinement_decisions"][head],dtype=bool)
            b=np.asarray(fixed["pre_refinement_decisions"][head],dtype=bool)
            mask=np.asarray(active["candidate_mask"][head],dtype=bool)
            if not np.array_equal(mask,fixed["candidate_mask"][head]):raise ValueError("Candidate policy mismatch")
            present=arrays["audio_available"] if head=="audio" else arrays["visual_available"] if head=="video" else arrays["audio_available"]|arrays["visual_available"]
            support=present[:,None]&mask[None,:]
            scores=np.asarray(active["scores"][head])
            tau=np.asarray(active["thresholds"][head]);displacement=tau-base["threshold_stage1"]
            if np.any(np.abs(displacement)>base["delta"]+1e-12):raise ValueError("Bounded displacement contract violated")
            if not np.array_equal(a,(scores>tau)&support):raise ValueError("Reconstructed dynamic decisions inconsistent")
            if not np.array_equal(b,(scores>base["threshold_stage1"])&support):raise ValueError("Static control is inconsistent")
            data={"absolute_displacement":np.abs(displacement)[support],
                  "signed_displacement":displacement[support],"update_gate":np.asarray(active["gates"][head])[support],
                  "static_score_margin":np.abs(scores-base["threshold_stage1"])[support]}
            counts=changed_counts(b.T,a.T,y)
            rows.append({"cell":key[0],"clip_id":key[1],"head":head,"candidate_available_class_bins":int(support.sum()),**counts})
            for name,value in data.items():pool[(key[0],head)][name].append(value)
    if seen!=expected:raise ValueError("Incomplete source feature coverage")
    summaries=[]
    for (cell,head),parts in pool.items():
        selected=[r for r in rows if (r["cell"],r["head"])==(cell,head)]
        count_keys=("class_bins","candidate_available_class_bins","target_bins","changed_bins","gained_tp","lost_tp","added_fp","removed_fp")
        summary={"cell":cell,"head":head,"clips":len(selected),
            "changed_clips":sum(r["changed_bins"]>0 for r in selected),
            **{k:sum(r[k] for r in selected) for k in count_keys}}
        for name,values in parts.items():
            value=np.concatenate(values)
            for statistic,number in (("mean",np.mean(value) if len(value) else None),
                ("p50",np.quantile(value,.5) if len(value) else None),
                ("p95",np.quantile(value,.95) if len(value) else None),
                ("p99",np.quantile(value,.99) if len(value) else None),
                ("max",np.max(value) if len(value) else None)):
                summary[name+"_"+statistic]=float(number) if number is not None else None
        summaries.append(summary)
    report={"parent_run":args.run_id,"parent_run_sha256":sha256(path/"run.json"),
        "bounded_trial":args.bounded_trial,"static_trial":args.static_trial,
        "generator_sha256":sha256(ROOT/"research/audit_threshold_activity.py"),
        "scope":"Stage-1 reconstruction at selected settings; no encoder or interval-verifier execution",
        "interpretation":["Quantiles pool candidate-admissible, physically available class bins within a cell",
            "Initial zero-history bin is included; empty admissible populations produce null statistics",
            "Changed-bin totals retain all supplied classes, with admissible denominator saved separately",
            "Cell/seed repetitions are correlated; these pooled quantiles are descriptive, not independent-sample confidence intervals",
            "Final saved event scores remain the task criterion; stage-1 changes do not predict verifier behavior"],
        "summaries":summaries,"per_clip":rows,"feature_cache_sha256":hashes}
    prefix=args.run_id+"-"+args.bounded_trial+"-threshold-activity"
    target=ROOT/"results/processed/failures"/(prefix+".json");write_json(target,report)
    with (ROOT/"results/tables"/(prefix+".csv")).open("w",encoding="utf-8",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(summaries[0]));writer.writeheader();writer.writerows(summaries)
    print(json.dumps({"report":str(target),"cells":len(cells),
        "representative":[r for r in summaries if r["head"]=="combined" and r["cell"] in {"clean-seed13","noise_0db-seed13","blur_severe-seed13"}]}),flush=True)
if __name__=="__main__":main()
