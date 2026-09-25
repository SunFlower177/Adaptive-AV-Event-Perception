"""Reattribute saved burst recovery only after all exogenous current/previous inputs match."""
from __future__ import annotations
import argparse,csv,json
from collections import defaultdict,Counter
import numpy as np
from research.artifacts import ROOT,sha256,write_json
from research.compare_runs import read_run
from research.error_propagation import effect_metrics
from research.mechanism_static_control import accuracy_values
from research.statistics import paired_bootstrap

KEYS=("audio_scores","visual_scores","audio_features","visual_features")

def restored_suffix(clean,damaged,earliest):
    length=len(clean["audio_scores"])
    if any(clean[k].shape!=damaged[k].shape or len(clean[k])!=length for k in KEYS):
        raise ValueError("Unmatched counterfactual feature shapes")
    current=np.array([all(np.array_equal(clean[k][t],damaged[k][t]) for k in KEYS) for t in range(length)])
    exogenous=current.copy()
    for t in range(1,length):
        exogenous[t]&=all(np.array_equal(clean[k][t-1],damaged[k][t-1]) for k in ("audio_features","visual_features"))
    starts=[t for t in range(earliest,length-2) if exogenous[t:].all()]
    return (starts[0] if starts else None),current,exogenous

def cached(meta,clip_id,hashes):
    cache=(ROOT/meta["cache_path"].replace("\\","/")).resolve()
    if not cache.is_relative_to((ROOT/".cache/features").resolve()):raise ValueError("Nonlocal feature cache")
    hashes[cache.relative_to(ROOT).as_posix()]=sha256(cache)
    with np.load(cache,allow_pickle=False) as stored:
        metadata=json.loads(str(stored["metadata"]))
        if metadata["clip_id"]!=clip_id or metadata["spec"]!=meta["spec"] or metadata["spec_hash"]!=meta["spec_hash"]:
            raise ValueError("Counterfactual cache metadata changed")
        arrays={key:stored[key].copy() for key in KEYS}
    if any(not np.isfinite(v).all() for v in arrays.values()):raise ValueError("Nonfinite counterfactual cache")
    return arrays

def main():
    parser=argparse.ArgumentParser();parser.add_argument("--parent-run",required=True)
    parser.add_argument("--static-run",required=True);args=parser.parse_args()
    parent,metrics,diagnostics,path=read_run(args.parent_run);static,_,_,sp=read_run(args.static_run)
    if not parent["kind"].startswith("mechanism_real") or static["kind"]!="mechanism_reanalysis":
        raise ValueError("Requires saved real-burst and static reanalysis outputs")
    if static["config"]["parent_run_sha256"]!=sha256(path/"run.json"):raise ValueError("Static comparator has a different parent")
    for record,directory in ((parent,path),(static,sp)):
        for name,digest in record.get("output_sha256",{}).items():
            if sha256(directory/name)!=digest:raise ValueError("Completed source output changed")
    predictions=json.loads((path/"predictions.json").read_text(encoding="utf-8"))
    statics=json.loads((sp/"predictions.json").read_text(encoding="utf-8"))["new_static"]
    trajectories={(r["clip_id"],r["condition"],r["rule"]):r for r in diagnostics["records"] if "clean_scores" in r}
    effects={(r["clip_id"],r["condition"],r["rule"]):r for r in metrics["per_clip_condition"]}
    keys=sorted({(clip,condition) for clip,condition,rule in trajectories if condition in {"noise_0db","blur_severe"}})
    rows=[];inputs=[];hashes={}
    for clip,condition in keys:
        original=trajectories[(clip,condition,"original")]
        clean=cached(original["clean_feature_record"],clip,hashes)
        damaged=cached(original["corrupt_feature_record"],clip,hashes)
        first=effects[(clip,condition,"original")];old_after=first["after_bin"]
        after,current,exogenous=restored_suffix(clean,damaged,old_after)
        inputs.append({"clip_id":clip,"condition":condition,"original_after_bin":old_after,"audited_after_bin":after,
            "current_equal":current.tolist(),"including_previous_equal":exogenous.tolist(),
            "eligible":after is not None})
        if after is None:continue
        for rule in (*parent["config"]["rules"],"static"):
            if rule=="static":
                saved=statics[clip+"/"+condition];anchor=np.asarray(saved["anchor"])
                clean_tau=damaged_tau=np.broadcast_to(anchor,np.asarray(saved["clean"]).shape)
            else:
                saved=predictions[clip+"/"+rule+"/"+condition];d=trajectories[(clip,condition,rule)]
                clean_tau=np.asarray(d["clean_threshold"]);damaged_tau=np.asarray(d["intervened_threshold"])
            cy=np.asarray(saved["clean"],dtype=bool);dy=np.asarray(saved["intervened"],dtype=bool)
            truth=np.asarray(saved["truth"],dtype=bool)
            rows.append({"clip_id":clip,"source_id":first["source_id"],"condition":condition,"rule":rule,
                "original_after_bin":old_after,"after_bin":after,
                **effect_metrics(cy,dy,clean_tau,damaged_tau,truth,after),**accuracy_values(cy,dy,truth,after)})
    if not rows:raise ValueError("No comparable restored suffixes")
    names=("future_decision_changes","threshold_displacement_auc","max_threshold_displacement","future_fp_delta",
           "future_fn_delta","recovery_censored","clean_conditional_f1","suffix_damaged_f1","suffix_f1_change")
    grouped=defaultdict(dict)
    for row in rows:
        key=(row["condition"],row["rule"])
        if row["clip_id"] in grouped[key]:raise ValueError("Duplicate recovery row")
        grouped[key][row["clip_id"]]=row
    summary=[{"condition":c,"rule":r,"n_clips":len(items),**{name:float(np.mean([v[name] for v in items.values()])) for name in names}}
             for (c,r),items in sorted(grouped.items())]
    comparisons=[]
    for condition in sorted({c for c,_ in grouped}):
        for ref,candidate in (("original","bounded"),("bounded","static"),("original","oracle_clean_history")):
            a,b=grouped[(condition,ref)],grouped[(condition,candidate)]
            if set(a)!=set(b):raise ValueError("Unmatched recovery populations")
            ids=sorted(a)
            for metric in names:
                comparisons.append({"condition":condition,"reference":ref,"candidate":candidate,"metric":metric,
                    **paired_bootstrap([b[x][metric] for x in ids],[a[x][metric] for x in ids])})
    out_id=args.parent_run+"-restored-input-audit"
    starts=[{"condition":condition,"after_bin":start,"n_clips":count}
            for (condition,start),count in sorted(Counter((r["condition"],r["audited_after_bin"]) for r in inputs).items(),
                                                   key=lambda x:(x[0][0],-1 if x[0][1] is None else x[0][1]))]
    report={"parent_run":args.parent_run,"parent_run_sha256":sha256(path/"run.json"),
        "static_run":args.static_run,"static_run_sha256":sha256(sp/"run.json"),
        "generator_sha256":sha256(ROOT/"research/audit_mechanism_recovery.py"),"inputs":inputs,
        "per_clip_condition":rows,"summary":summary,"paired_comparisons":comparisons,"audited_suffix_counts":starts,
        "feature_cache_sha256":hashes,"encoder_inference":False,"prediction_inference":False,
        "cache_provenance_limit":"Legacy cache content hashes first recorded at this audit; metadata/spec checked against original records",
        "scope":"Saved default-parameter joint-head trajectories with fixed clean candidates; at least three observed suffix bins required; exact starts recorded",
        "interpretation":"Scores and temporal factors restored before measuring persistent state; static drift is zero by construction, not proof of better accuracy"}
    target=ROOT/"results/processed/mechanism"/(out_id+".json");write_json(target,report)
    for suffix,values in (("summary",summary),("paired",comparisons),("per-clip",rows)):
        destination=ROOT/"results/tables"/(out_id+"-"+suffix+".csv")
        with destination.open("w",encoding="utf-8",newline="") as stream:
            writer=csv.DictWriter(stream,fieldnames=list(values[0]));writer.writeheader();writer.writerows(values)
    lines=["# Saved-trajectory recovery audit","","No encoder or prediction inference. Previous embeddings are included in the restored-input criterion.","",
           "| Condition | Rule | Clips | Changed future bins | Threshold displacement AUC | Damaged-suffix conditional F1 |",
           "| --- | --- | ---: | ---: | ---: | ---: |"]
    for r in summary:lines.append(f"| {r['condition']} | {r['rule']} | {r['n_clips']} | {r['future_decision_changes']:.4f} | {r['threshold_displacement_auc']:.6f} | {r['suffix_damaged_f1']:.4f} |")
    lines+=["","These are candidate-conditional default-setting diagnostics, not held-out task results. Both old and audited suffix analyses are retained.",""]
    target.with_suffix(".md").write_text("\n".join(lines),encoding="utf-8")
    print(json.dumps({"report":str(target),"suffixes":starts,"summary":summary}),flush=True)

if __name__=="__main__":main()
