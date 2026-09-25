"""Add a static-state comparator to saved mechanism inputs without rerunning encoders/rules."""
from __future__ import annotations
import argparse,datetime as dt,json,csv
from collections import defaultdict
import numpy as np
from research.artifacts import ROOT,RunRecord,sha256,write_json
from research.compare_runs import read_run
from research.error_propagation import effect_metrics
from research.statistics import paired_bootstrap

def accuracy_values(clean,damaged,truth,after):
    def measures(y,gt):
        tp=int((y&gt).sum());fp=int((y&~gt).sum());fn=int((~y&gt).sum())
        return {"f1":100*2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else 100.,
                "recall":100*tp/(tp+fn) if tp+fn else None}
    entire=measures(clean,truth);suffix_clean=measures(clean[after:],truth[after:])
    suffix_damaged=measures(damaged[after:],truth[after:])
    return {"clean_conditional_f1":entire["f1"],"clean_conditional_recall":entire["recall"],
            "suffix_clean_f1":suffix_clean["f1"],"suffix_damaged_f1":suffix_damaged["f1"],
            "suffix_f1_change":suffix_damaged["f1"]-suffix_clean["f1"]}

def derive_static(trajectory,truth,after):
    clean=np.asarray(trajectory["clean_scores"]);damaged=np.asarray(trajectory["intervened_scores"])
    thresholds=np.asarray(trajectory["clean_threshold"])
    anchor=thresholds[0]
    if clean.shape!=damaged.shape or clean.shape!=truth.shape or thresholds.shape!=truth.shape:
        raise ValueError("Saved mechanism trajectory shapes differ")
    if not np.isfinite(clean).all() or not np.isfinite(damaged).all() or not np.isfinite(anchor).all():
        raise ValueError("Nonfinite saved mechanism input")
    tau=np.broadcast_to(anchor,clean.shape).copy()
    cy=clean>tau;dy=damaged>tau
    return cy,dy,anchor,effect_metrics(cy,dy,tau,tau,truth,after)|accuracy_values(cy,dy,truth,after)

def main():
    parser=argparse.ArgumentParser();group=parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--parent-run");group.add_argument("--report-run",help="Regenerate reports only; no rule evaluation")
    args=parser.parse_args()
    if args.report_run:return report_from_run(args.report_run)
    parent,metrics,diagnostics,path=read_run(args.parent_run)
    if not parent["kind"].startswith("mechanism_real"):raise ValueError("Expected saved real-corruption mechanism inputs")
    for name,digest in parent.get("output_sha256",{}).items():
        if sha256(path/name)!=digest:raise ValueError("Parent output identity changed")
    predictions=json.loads((path/"predictions.json").read_text(encoding="utf-8"))
    trajectories={(r["clip_id"],r["condition"]):r for r in diagnostics["records"]
                  if r.get("rule")=="original" and "clean_scores" in r}
    config={"dataset":"LLP","split":parent["config"]["split"],"purpose":"mechanism_reanalysis",
        "parent_run":args.parent_run,"parent_run_sha256":sha256(path/"run.json"),
        "source_outputs_sha256":{n:sha256(path/n) for n in ("metrics.json","predictions.json","diagnostics.json")},
        "new_control":"Static at each saved original trajectory's initial threshold; no scalar search",
        "reused_rules":"Existing predictions/effect rows are read, never recomputed",
        "candidate_policy":parent["config"]["candidate_policy"],
        "limitations":"Fixed clean candidates and default scalar pilot; not a tuned held-out deployment comparison"}
    run_id="mechanism-static-reanalysis-"+dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%S%f")
    with RunRecord(run_id,config,population=parent["dataset_population"],checkpoints=parent["checkpoints"],
                   seed=42,kind="mechanism_reanalysis") as run:
        rows=[];static_predictions={};anchors=[]
        for row in metrics["per_clip_condition"]:
            key=row["clip_id"]+"/"+row["rule"]+"/"+row["condition"]
            saved=predictions[key]
            cy=np.asarray(saved["clean"],dtype=bool);dy=np.asarray(saved["intervened"],dtype=bool)
            truth=np.asarray(saved["truth"],dtype=bool);after=row["after_bin"]
            rows.append(row|accuracy_values(cy,dy,truth,after)|{"origin":"saved_parent_predictions"})
            if row["rule"]!="original":continue
            trajectory=trajectories[(row["clip_id"],row["condition"])]
            sy,py,anchor,values=derive_static(trajectory,truth,after)
            anchors.extend(anchor.tolist())
            rows.append({k:row[k] for k in ("clip_id","source_id","condition","after_bin","injection")}|
                        {"rule":"static","origin":"new_static_from_saved_scores"}|values)
            static_predictions[row["clip_id"]+"/"+row["condition"]]={
                "clean":sy.astype(int).tolist(),"intervened":py.astype(int).tolist(),
                "truth":truth.astype(int).tolist(),"anchor":anchor.tolist()}
        grouped=defaultdict(dict)
        for row in rows:
            key=(row["condition"],row["rule"])
            if row["clip_id"] in grouped[key]:raise ValueError("Duplicate mechanism observation")
            grouped[key][row["clip_id"]]=row
        names=("future_decision_changes","threshold_displacement_auc","future_fp_delta","future_fn_delta",
               "recovery_censored","clean_conditional_f1","clean_conditional_recall",
               "suffix_clean_f1","suffix_damaged_f1","suffix_f1_change")
        summary=[]
        for (condition,rule),items in sorted(grouped.items()):
            summary.append({"condition":condition,"rule":rule,"n_clips":len(items),**{
                name:float(np.mean([r[name] for r in items.values() if r[name] is not None]))
                for name in names}})
        comparisons=[]
        for condition in sorted({c for c,_ in grouped}):
            for reference,candidate in (("original","static"),("bounded","static"),("original","bounded")):
                first,second=grouped[(condition,reference)],grouped[(condition,candidate)]
                if set(first)!=set(second):raise ValueError("Unmatched counterfactual populations")
                for name in names:
                    ids=sorted(x for x in first if first[x][name] is not None and second[x][name] is not None)
                    if not ids:continue
                    comparisons.append({"condition":condition,"reference":reference,"candidate":candidate,"metric":name,
                        **paired_bootstrap([second[x][name] for x in ids],[first[x][name] for x in ids])})
        result={"per_clip_condition":rows,"summary":summary,"paired_comparisons":comparisons,
                "n_clips":len(parent["dataset_population"]),"new_static_trajectories":len(static_predictions),
                "scope":"Default-scalar fixed-clean-candidate mechanism diagnosis; no encoder/rule rerun",
                "interpretation":"Static stability is structural. Compare conditional accuracy too; held-out task evidence is still required"}
        run.finish(metrics=result,predictions={"new_static":static_predictions,"parent_run":args.parent_run},
                   diagnostics={"anchor_values":sorted(set(anchors)),"encoder_inference_performed":False,
                                "existing_rule_inference_performed":False})
    return report_from_run(run_id)

def report_from_run(run_id):
    record,result,_,path=read_run(run_id)
    if record["kind"]!="mechanism_reanalysis":raise ValueError("Expected a completed mechanism reanalysis")
    summary=result["summary"];comparisons=result["paired_comparisons"]
    report={"run_id":run_id,"run_sha256":sha256(path/"run.json"),"source_config":record["config"],
            "summary":summary,"paired_comparisons":comparisons,"interpretation":result["interpretation"]}
    write_json(ROOT/"results/processed/mechanism"/(run_id+".json"),report)
    for suffix,values in (("summary",summary),("paired",comparisons)):
        target=ROOT/"results/tables"/(run_id+"-"+suffix+".csv")
        with target.open("w",encoding="utf-8",newline="") as stream:
            writer=csv.DictWriter(stream,fieldnames=list(values[0]));writer.writeheader();writer.writerows(values)
    print(json.dumps({"run_id":run_id,"new_static_trajectories":result["new_static_trajectories"],
                      "summary":summary}),flush=True)
    return report

if __name__=="__main__":main()
