"""Descriptive paired reports for fixed-setting threshold ablations."""
from __future__ import annotations
import argparse,csv,json
import numpy as np
from research.artifacts import ROOT,sha256,write_json
from research.compare_runs import read_run
from research.check_integrity import verify_child_artifacts
from research.sweep_resume import validate_cell_index
from research.report_matrix import load_vectors
from research.statistics import paired_bootstrap
from research.threshold_ablations import FACTORS
from research.evaluate import events_to_array,llp_ground_truth
from research.corruptions import transform_truth
from research.populations import labels_for

def count_errors(y,p):
    truth,pred=np.asarray(y,dtype=bool),np.asarray(p,dtype=bool)
    if truth.shape!=pred.shape:raise ValueError("Prediction/target dimensions differ")
    positives=int(truth.sum());tp=int((truth&pred).sum());fp=int((~truth&pred).sum())
    return {"target_bins":positives,"true_positive_bins":tp,"false_positive_bins":fp,
            "false_negative_bins":positives-tp,"positive_bin_recall":tp/positives if positives else None}

def main():
    parser=argparse.ArgumentParser();parser.add_argument("--run-id",required=True);args=parser.parse_args()
    record,metrics,_,path=read_run(args.run_id);config=record["config"]
    if record["kind"]!="threshold_ablation_matrix" or config["purpose"]!="mechanism_ablation":
        raise ValueError("Requires a completed threshold ablation matrix")
    for name,digest in record["output_sha256"].items():
        if sha256(path/name)!=digest:raise ValueError("Completed output changed")
    index=json.loads((path/"predictions.json").read_text(encoding="utf-8"))["trial_artifacts"]
    validate_cell_index({"trial_artifacts":index,"cell_metrics":metrics["cell_metrics"],
        "completed_cells":len(config["cells"])},config["trials"],config["cells"])
    _,errors=verify_child_artifacts(path,{"trial_artifacts":index})
    if errors:raise ValueError(errors)
    trials={t["trial_id"]:t for t in config["trials"]}
    if set(trials)!={"anchor",*FACTORS}:raise ValueError("Incomplete declared factor set")
    population=record["dataset_population"]
    ids,names,vectors=load_vectors(path,index,config["cells"],trials,{r["clip_id"]:r["source_id"] for r in population})
    scores=[{"factor":factor,"metric":metric,"family":family,"mean":float(values.mean())}
        for factor in trials for metric in names for family,values in vectors[factor][metric].items()]
    comparisons=[{"reference":"anchor","candidate":factor,"metric":metric,"family":family,
        **paired_bootstrap(values,vectors["anchor"][metric][family])}
        for factor in FACTORS for metric in names for family,values in vectors[factor][metric].items()
        if metric=="avg_type" or family in {"clean","family_mean"}]
    labels=labels_for("LLP");cells={c["cell_id"]:c for c in config["cells"]};error_rows=[]
    for entry in index:
        predictions=json.loads((path/entry["predictions_path"]).read_text(encoding="utf-8"))
        by_head={h:{k:v for item in values for k,v in item.items()} for h,values in predictions.items()}
        expected={r["source_id"] for r in population}
        if any(set(rows)!=expected or len(predictions[h])!=len(population) for h,rows in by_head.items()):
            raise ValueError("Unmatched ablation prediction population")
        for row in population:
            truth=transform_truth(llp_ground_truth(row["clip_id"],labels),cells[entry["cell_id"]]["corruption"])
            for head,y in zip(("audio","video","combined"),truth):
                error_rows.append({"factor":entry["trial_id"],"cell_id":entry["cell_id"],"clip_id":row["clip_id"],
                    "head":head,**count_errors(y,events_to_array(by_head[head][row["source_id"]],labels))})
    report={"parent_run":args.run_id,"parent_run_sha256":sha256(path/"run.json"),"n_clips":len(ids),
        "anchor_group":trials["anchor"]["group"],"protocol_sha256":config["protocol_sha256"],
        "scores":scores,"comparisons":comparisons,"per_clip_error_counts":error_rows,
        "copied_controls":[t for t in config["trials"] if "reuse_parent_trial" in t],
        "interpretation":"Removed-factor minus frozen anchor; pointwise descriptive intervals, no multiplicity-adjusted efficacy claims or retuning",
        "family_note":"Mean over this reduced three-family diagnostic only; not the eight-family primary robustness metric",
        "recall_note":"Undefined for target-free clip/head; count CSV retains target counts, false positives and false negatives"}
    out=ROOT/"results/processed/ablations"/(args.run_id+".json");write_json(out,report)
    for suffix,rows in (("scores",scores),("paired",comparisons),("errors",error_rows)):
        destination=ROOT/"results/tables"/(args.run_id+"-"+suffix+".csv");destination.parent.mkdir(parents=True,exist_ok=True)
        with destination.open("w",encoding="utf-8",newline="") as stream:
            writer=csv.DictWriter(stream,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    print(json.dumps({"report":str(out),"n_clips":len(ids),"new_selection":False}),flush=True)

if __name__=="__main__":main()
