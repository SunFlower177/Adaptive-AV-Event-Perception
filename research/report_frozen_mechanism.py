"""Report frozen confirmation mechanisms with matched static accuracy controls."""
from __future__ import annotations
import argparse,csv,json
from collections import defaultdict,Counter
import numpy as np
from research.artifacts import ROOT,sha256,write_json
from research.compare_runs import read_run
from research.check_integrity import verify_child_artifacts
from research.statistics import paired_bootstrap
from research.frozen_mechanism import RULES

METRICS=("future_decision_changes","threshold_displacement_auc","max_threshold_displacement",
    "future_fp_delta","future_fn_delta","recovery_censored","clean_conditional_f1","clean_conditional_recall",
    "suffix_clean_f1","suffix_damaged_f1","suffix_f1_change")

def summarize(rows):
    grouped=defaultdict(dict)
    for row in rows:
        key=(row["condition"],row["rule"])
        if row["clip_id"] in grouped[key]:raise ValueError("Duplicate mechanism observation")
        grouped[key][row["clip_id"]]=row
    summary=[];comparisons=[]
    conditions=sorted({c for c,_ in grouped})
    for condition in conditions:
        expected=set(grouped[(condition,"original")])
        if not expected or any(set(grouped[(condition,r)])!=expected for r in RULES):
            raise ValueError("Unmatched mechanism rule populations")
        for rule in RULES:
            values=list(grouped[(condition,rule)].values())
            out={"condition":condition,"rule":rule,"n_clips":len(values)}
            for metric in METRICS:
                observed=[r[metric] for r in values if r[metric] is not None]
                out[metric]=float(np.mean(observed)) if observed else None
                if metric=="clean_conditional_recall":out["recall_eligible_clips"]=len(observed)
            summary.append(out)
        for reference,candidate in (("original","bounded"),("bounded","static"),
            ("original","safeguarded_bbse"),("original","oracle_clean_history")):
            a,b=grouped[(condition,reference)],grouped[(condition,candidate)]
            for metric in METRICS:
                ids=sorted(x for x in expected if a[x][metric] is not None and b[x][metric] is not None)
                if not ids:continue
                comparisons.append({"condition":condition,"reference":reference,"candidate":candidate,
                    "metric":metric,**paired_bootstrap([b[x][metric] for x in ids],[a[x][metric] for x in ids])})
    return summary,comparisons

def main():
    parser=argparse.ArgumentParser();parser.add_argument("--run-id",required=True);args=parser.parse_args()
    record,metrics,diagnostics,path=read_run(args.run_id)
    if record["kind"]!="frozen_mechanism_confirmation":raise ValueError("Expected frozen confirmation mechanism run")
    for name,digest in record["output_sha256"].items():
        if sha256(path/name)!=digest:raise ValueError("Mechanism output changed")
    index=json.loads((path/"predictions.json").read_text(encoding="utf-8"))
    _,errors=verify_child_artifacts(path,index)
    if errors:raise ValueError(errors)
    ids=[r["clip_id"] for r in index["stream_artifacts"]]
    if ids!=[r["clip_id"] for r in record["dataset_population"]]:raise ValueError("Incomplete mechanism population")
    rows=metrics["per_clip_condition"];summary,comparisons=summarize(rows)
    starts=Counter((name,item["after_bin"]) for row in diagnostics["restoration"] for name,item in row["conditions"].items())
    excluded=Counter((r["condition"],r["reason"]) for r in diagnostics["exclusions"])
    report={"run_id":args.run_id,"run_sha256":sha256(path/"run.json"),
        "generator_sha256":sha256(ROOT/"research/report_frozen_mechanism.py"),"source_config":record["config"],
        "summary":summary,"paired_comparisons":comparisons,
        "restoration_starts":[{"condition":c,"after_bin":t,"clips":n} for (c,t),n in sorted(starts.items(),key=str)],
        "exclusions":[{"condition":c,"reason":reason,"clips":n} for (c,reason),n in sorted(excluded.items())],
        "interpretation":"Frozen confirmation mechanism diagnostic with oracle clean candidates; not deployable task accuracy",
        "limits":["Pointwise paired video bootstrap intervals; single fixed corruption realization",
            "Clean accuracy/recall are candidate-conditional and condition-specific eligible populations",
            "Static/bounded immunity to binary-history injection is structural, not empirical robustness",
            "Zero drift alone does not establish useful adaptation; compare static suffix accuracy",
            "Censored recovery is not assigned a finite observed recovery time"]}
    target=ROOT/"results/processed/mechanism"/(args.run_id+"-summary.json");write_json(target,report)
    for suffix,values in (("summary",summary),("paired",comparisons),("per-clip",rows)):
        if not values:continue
        target=ROOT/"results/tables"/(args.run_id+"-"+suffix+".csv")
        with target.open("w",encoding="utf-8",newline="") as stream:
            writer=csv.DictWriter(stream,fieldnames=list(values[0]));writer.writeheader();writer.writerows(values)
    print(json.dumps({"run_id":args.run_id,"summary":summary,"exclusions":report["exclusions"]}),flush=True)

if __name__=="__main__":main()
