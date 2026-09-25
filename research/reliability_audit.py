"""Audit the entropy proxy against held-out-from-inference targets; never changes predictions."""
from __future__ import annotations
import argparse,csv,json
from collections import defaultdict
import numpy as np
from scipy.stats import spearmanr
from research.artifacts import ROOT,sha256,write_json
from research.compare_runs import read_run
from research.features import FrozenFeatures
from research.corruptions import Corruption,transform_truth,specification
from research.populations import labels_for
from research.evaluate import llp_ground_truth
from research.temporal import reliability,fusion
from research.statistics import paired_bootstrap

def corr(a,b):
    if np.std(a)<1e-12 or np.std(b)<1e-12:return None
    return float(spearmanr(a,b).statistic)

def main():
    parser=argparse.ArgumentParser();parser.add_argument("--sweep-run",required=True)
    parser.add_argument("--trial-id",help="Use the alpha/beta from an already-recorded reliability-fusion trial")
    args=parser.parse_args()
    record,metrics,diagnostics,path=read_run(args.sweep_run)
    if record["kind"] not in {"validation_sweep","component_validation_sweep","frozen_evaluation_matrix"} or record["config"]["dataset"]!="LLP":
        raise ValueError("Expected a completed LLP encoder matrix")
    alpha0,beta=.45,1;output_id=args.sweep_run
    if args.trial_id:
        trials=[r for r in record["config"]["trials"] if r["trial_id"]==args.trial_id]
        if len(trials)!=1 or trials[0]["config"]["fusion_rule"]!="reliability":
            raise ValueError("Select exactly one recorded reliability-fusion trial")
        alpha0,beta=trials[0]["config"]["alpha"],trials[0]["config"]["beta"]
        output_id+="-trial-"+args.trial_id
    elif record["kind"]!="validation_sweep":
        raise ValueError("Frozen/component studies require an explicit recorded trial")
    for name,digest in record.get("output_sha256",{}).items():
        if sha256(path/name)!=digest:raise ValueError("Source matrix output changed")
    labels=labels_for("LLP");by_id={row["clip_id"]:row for row in record["dataset_population"]}
    groups=defaultdict(list);hashes={};seen=set()
    for feature_record in diagnostics["feature_records"]:
        key=(feature_record["cell_id"],feature_record["clip_id"])
        if key in seen:raise ValueError("Duplicate cell/video feature record")
        seen.add(key)
        row=by_id[feature_record["clip_id"]];metadata=feature_record["features"]
        cache=ROOT/metadata["cache_path"].replace("\\","/")
        hashes[metadata["cache_path"]]=sha256(cache)
        if feature_record.get("cache_sha256") and hashes[metadata["cache_path"]]!=feature_record["cache_sha256"]:
            raise ValueError("Recorded feature cache changed")
        with np.load(cache,allow_pickle=False) as data:
            saved=json.loads(str(data["metadata"]))
            if saved["clip_id"]!=row["clip_id"] or saved["spec"]!=metadata["spec"] or saved["spec_hash"]!=metadata["spec_hash"]:
                raise ValueError("Feature identity/specification mismatch")
            a,v=data["audio_scores"],data["visual_scores"]
        if a.shape!=(10,len(labels)) or v.shape!=a.shape or not np.isfinite(a).all() or not np.isfinite(v).all():
            raise ValueError("Invalid ten-bin score arrays")
        spec=metadata.get("corruption",specification("clean",13))
        availability=Corruption(row,spec)
        ya,yv,yav=transform_truth(llp_ground_truth(row["clip_id"],labels),spec)
        ra=np.array([reliability(p) for p in a]);rv=np.array([reliability(p) for p in v])
        joint_a=np.mean((a-yav.T)**2,axis=1);joint_v=np.mean((v-yav.T)**2,axis=1)
        own_a=np.mean((a-ya.T)**2,axis=1);own_v=np.mean((v-yv.T)**2,axis=1)
        dynamic=[];static=[];alpha=[]
        for t in range(len(a)):
            available=(bool(availability.audio_available[t]),bool(availability.visual_available[t]))
            p,w,_=fusion(a[t],v[t],mode="reliability",alpha0=alpha0,beta=beta,available=available)
            dynamic.append(p);alpha.append(w)
            static.append(fusion(a[t],v[t],mode="fixed",alpha0=alpha0,available=available)[0])
        dloss=np.mean((np.array(dynamic)-yav.T)**2,axis=1)
        sloss=np.mean((np.array(static)-yav.T)**2,axis=1)
        both=availability.audio_available&availability.visual_available
        groups[feature_record["cell_id"]].append({"clip_id":row["clip_id"],"both":both.tolist(),
            "ra":ra.tolist(),"rv":rv.tolist(),"joint_preference_audio":(joint_v-joint_a).tolist(),
            "own_audio_squared_error":own_a.tolist(),"own_visual_squared_error":own_v.tolist(),
            "dynamic_minus_static_squared_error":float(np.mean(dloss-sloss)),
            "alpha":alpha})
    expected={(c["cell_id"],key) for c in record["config"]["cells"] for key in by_id}
    if seen!=expected:raise ValueError("Incomplete feature coverage")
    summaries=[];per_clip=[]
    for cell,rows in groups.items():
        mask=np.array([row["both"] for row in rows],dtype=bool).ravel()
        flatten=lambda key:np.array([row[key] for row in rows]).ravel()
        ra,rv=flatten("ra"),flatten("rv");preference=flatten("joint_preference_audio")
        valid=mask&(np.abs(preference)>1e-10)
        agreement=float(np.mean(np.sign(ra[valid]-rv[valid])==np.sign(preference[valid]))) if valid.any() else None
        advantage=[row["dynamic_minus_static_squared_error"] for row in rows]
        summaries.append({"cell":cell,"n_clips":len(rows),"n_both_available_bins":int(mask.sum()),
            "mean_alpha":float(flatten("alpha").mean()),
            "reliability_difference_vs_joint_preference_spearman":corr((ra-rv)[mask],preference[mask]) if mask.any() else None,
            "audio_reliability_vs_negative_own_error_spearman":corr(ra[mask],-flatten("own_audio_squared_error")[mask]) if mask.any() else None,
            "visual_reliability_vs_negative_own_error_spearman":corr(rv[mask],-flatten("own_visual_squared_error")[mask]) if mask.any() else None,
            "proxy_preferred_modality_agreement":agreement,
            **{"score_error_"+key:value for key,value in paired_bootstrap(advantage,np.zeros(len(rows))).items()}})
        per_clip.extend({"cell":cell,**row} for row in rows)
    report={"parent_run":args.sweep_run,"parent_run_sha256":sha256(path/"run.json"),
        "trial_id":args.trial_id,"fusion":{"alpha":alpha0,"beta":beta,"rule":"current full-vocabulary top-three entropy proxy"},
        "scope":"Exploratory reliability diagnostic; ground truth is used only in this post-hoc report",
        "interpretation":["Scores are uncalibrated; squared score error is descriptive, not a calibrated probability claim",
            "Lower dynamic-minus-static score error is better; this is not segment/event F1",
            "Own-modality correctness and usefulness for joint-event prediction are distinct targets",
            "Pooled rank correlations are descriptive; paired intervals resample clip-mean error differences",
            "Known absence bins are excluded from preference-correlation summaries",
            "A1 efficacy remains a held-out task-metric question"],
        "summary":summaries,"per_clip":per_clip,"feature_cache_sha256":hashes}
    destination=ROOT/"results/processed/reliability"/(output_id+".json")
    write_json(destination,report)
    (ROOT/"results/tables").mkdir(parents=True,exist_ok=True)
    with (ROOT/"results/tables"/(output_id+"-reliability.csv")).open("w",newline="",encoding="utf-8") as stream:
        writer=csv.DictWriter(stream,fieldnames=list(summaries[0]));writer.writeheader();writer.writerows(summaries)
    print(json.dumps({"parent_run":args.sweep_run,"summary":summaries}),flush=True)

if __name__=="__main__":main()
