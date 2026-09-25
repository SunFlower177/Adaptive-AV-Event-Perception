"""Decompose dynamic-gate score error into joint-positive and joint-negative targets."""
from __future__ import annotations
import argparse,csv,json
from collections import defaultdict
import numpy as np
from research.artifacts import ROOT,sha256,write_json
from research.compare_runs import read_run
from research.ablation_matrix import load_arrays
from research.corruptions import Corruption,transform_truth
from research.populations import labels_for
from research.evaluate import llp_ground_truth
from research.temporal import fusion
from research.statistics import paired_bootstrap

def loss_parts(dynamic,static,truth):
    d,s,y=np.asarray(dynamic),np.asarray(static),np.asarray(truth)
    if d.shape!=s.shape or d.shape!=y.shape or not np.isin(y,[0,1]).all():
        raise ValueError("Mismatched score/target arrays")
    if not np.isfinite(d).all() or not np.isfinite(s).all():raise ValueError("Nonfinite scores")
    difference=(d-y)**2-(s-y)**2
    parts={}
    for name,mask in (("all",np.ones(y.shape,dtype=bool)),("joint_positive",y==1),("joint_negative",y==0)):
        n=int(mask.sum());total=float(difference[mask].sum())
        parts[name]={"class_bins":n,"squared_error_difference_sum":total,
                     "mean_squared_error_difference":total/n if n else None}
    if not np.isclose(parts["all"]["squared_error_difference_sum"],
        parts["joint_positive"]["squared_error_difference_sum"]+parts["joint_negative"]["squared_error_difference_sum"],atol=1e-12):
        raise ValueError("Stratum sums do not recover overall loss")
    return parts

def main():
    parser=argparse.ArgumentParser();parser.add_argument("--parent-run",required=True)
    parser.add_argument("--trial-id",required=True);args=parser.parse_args()
    record,_,diag,path=read_run(args.parent_run);config=record["config"]
    if config["dataset"]!="LLP" or record["kind"] not in {"component_validation_sweep","frozen_evaluation_matrix"}:
        raise ValueError("Expected completed LLP component or frozen matrix")
    for name,digest in record["output_sha256"].items():
        if sha256(path/name)!=digest:raise ValueError("Parent output changed")
    selected=[t for t in config["trials"] if t["trial_id"]==args.trial_id]
    if len(selected)!=1 or selected[0]["config"]["fusion_rule"]!="reliability":raise ValueError("Expected one reliability trial")
    cfg=selected[0]["config"];by_id={r["clip_id"]:r for r in record["dataset_population"]}
    labels=labels_for("LLP");cells={c["cell_id"]:c["corruption"] for c in config["cells"]}
    expected={(cell,clip) for cell in cells for clip in by_id};seen=set();rows=[];hashes={}
    for entry in diag["feature_records"]:
        key=(entry["cell_id"],entry["clip_id"])
        if key in seen or key not in expected:raise ValueError("Duplicate/unexpected feature record")
        seen.add(key);row=by_id[key[1]];spec=cells[key[0]]
        arrays=load_arrays(entry,row,spec);hashes[entry["features"]["cache_path"]]=entry["cache_sha256"]
        a,v=arrays["audio_scores"],arrays["visual_scores"]
        availability=Corruption(row,spec);dynamic=[];static=[]
        for t in range(len(a)):
            available=bool(availability.audio_available[t]),bool(availability.visual_available[t])
            dynamic.append(fusion(a[t],v[t],mode="reliability",alpha0=cfg["alpha"],beta=cfg["beta"],available=available)[0])
            static.append(fusion(a[t],v[t],mode="fixed",alpha0=cfg["alpha"],available=available)[0])
        truth=transform_truth(llp_ground_truth(key[1],labels),spec)[2].T
        rows.extend({"cell":key[0],"clip_id":key[1],"source_id":row["source_id"],"stratum":name,**value}
                    for name,value in loss_parts(dynamic,static,truth).items())
    if seen!=expected:raise ValueError("Incomplete source cache coverage")
    grouped=defaultdict(list)
    for row in rows:grouped[(row["cell"],row["stratum"])].append(row)
    summaries=[]
    for (cell,stratum),values in grouped.items():
        eligible=[r for r in values if r["class_bins"]>0]
        n=sum(r["class_bins"] for r in eligible)
        summary={"cell":cell,"stratum":stratum,"population_clips":len(values),
            "eligible_clips":len(eligible),"class_bins":n,
            "pooled_class_bin_difference":sum(r["squared_error_difference_sum"] for r in eligible)/n if n else None}
        if eligible:
            ids=[r["source_id"] for r in eligible]
            if len(ids)!=len(set(ids)):raise ValueError("Repeated sources require clustering")
            summary|=paired_bootstrap([r["mean_squared_error_difference"] for r in eligible],np.zeros(len(eligible)))
        summaries.append(summary)
    report={"parent_run":args.parent_run,"parent_run_sha256":sha256(path/"run.json"),
        "generator_sha256":sha256(ROOT/"research/audit_reliability_strata.py"),"trial_id":args.trial_id,
        "alpha":cfg["alpha"],"beta":cfg["beta"],"scope":"Post-hoc score diagnostic; not selection or final event accuracy",
        "interpretation":["Negative difference favors dynamic fusion; uncalibrated squared-score error",
            "Pooled class-bin difference and equal-eligible-clip mean are different estimands",
            "Paired percentile intervals resample eligible videos within each cell; pointwise, not simultaneous",
            "Positive-target strata omit clips with no positive joint target; negative targets are not proven model-correctness probabilities",
            "All supplied categories enter the score analysis; candidate filtering and interval verification are absent",
            "Ground truth enters this report only; encoder scores and detector outputs are unchanged"],
        "summaries":summaries,"per_clip":rows,"feature_cache_sha256":hashes}
    prefix=args.parent_run+"-trial-"+args.trial_id+"-strata"
    target=ROOT/"results/processed/reliability"/(prefix+".json");write_json(target,report)
    fields=sorted(set().union(*(set(r) for r in summaries)))
    table=ROOT/"results/tables"/(prefix+".csv")
    with table.open("w",encoding="utf-8",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader();writer.writerows(summaries)
    print(json.dumps({"report":str(target),"cells":len(cells),"selected_summaries":[r for r in summaries
        if r["cell"] in {"clean-seed13","noise_0db-seed13","blur_severe-seed13"}]}),flush=True)
if __name__=="__main__":main()
