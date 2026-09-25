"""Separate zero-filled shift boundaries from interior-bin segment diagnostics."""
from __future__ import annotations
import argparse,csv,json
from collections import defaultdict
import numpy as np
from research.artifacts import ROOT,sha256,write_json
from research.compare_runs import read_run
from research.check_integrity import verify_child_artifacts
from research.evaluate import llp_ground_truth,events_to_array
from research.corruptions import transform_truth,shift_array
from research.populations import labels_for
from research.statistics import paired_bootstrap
from research.report_ablations import count_errors

def shift_regions(offset,length=10):
    if offset not in {-1,1}:raise ValueError("Declared boundary audit uses one-second shifts")
    interior=shift_array(np.ones(length,dtype=bool),offset)
    return {"boundary":~interior,"interior":interior}

def interior_scores(predicted,truth,mask):
    from eval_metrics import segment_level
    if not mask.any():raise ValueError("Empty interior")
    a,v,event,av=segment_level(*(p[:,mask] for p in predicted),*(y[:,mask] for y in truth))
    return {"F_seg_a":100*a,"F_seg_v":100*v,"F_seg_av":100*av,"avg_type":100*(a+v+av)/3,"avg_event":100*event}

def main():
    parser=argparse.ArgumentParser();parser.add_argument("--run-id",required=True)
    parser.add_argument("--trials",nargs="+",required=True);parser.add_argument("--reference",required=True)
    args=parser.parse_args();record,_,_,path=read_run(args.run_id);config=record["config"]
    if config["dataset"]!="LLP" or record["kind"] not in {"validation_sweep","component_validation_sweep",
        "frozen_evaluation_matrix","frozen_causal_matrix"}:raise ValueError("Requires a completed LLP matrix")
    trials={r["trial_id"]:r for r in config["trials"]}
    if args.reference not in args.trials or not set(args.trials)<=trials.keys() or len(args.trials)!=len(set(args.trials)):
        raise ValueError("Invalid reference or trial list")
    cells=[c for c in config["cells"] if "audio_shift" in c["corruption"]]
    if len(cells)!=2 or {c["corruption"]["audio_shift"] for c in cells}!={-1,1}:
        raise ValueError("Both predeclared shifts are required")
    for name,digest in record.get("output_sha256",{}).items():
        if sha256(path/name)!=digest:raise ValueError("Parent output changed")
    selected={c["cell_id"]:c for c in cells}
    index=json.loads((path/"predictions.json").read_text(encoding="utf-8"))["trial_artifacts"]
    index=[r for r in index if r["trial_id"] in args.trials and r["cell_id"] in selected]
    keys=[(r["trial_id"],r["cell_id"]) for r in index]
    if len(keys)!=len(set(keys)) or set(keys)!={(t,c) for t in args.trials for c in selected}:
        raise ValueError("Incomplete or duplicate shift comparison cells")
    _,errors=verify_child_artifacts(path,{"trial_artifacts":index})
    if errors:raise ValueError(errors)
    labels=labels_for("LLP");population=record["dataset_population"];expected={r["source_id"] for r in population}
    if len(expected)!=len(population):raise ValueError("Repeated source requires a different cluster protocol")
    rows=[];counts=[];whole=[]
    for entry in index:
        saved=json.loads((path/entry["predictions_path"]).read_text(encoding="utf-8"))
        heads={h:{k:v for item in saved[h] for k,v in item.items()} for h in ("audio","video","combined")}
        if any(set(values)!=expected or len(saved[h])!=len(population) for h,values in heads.items()):
            raise ValueError("Unmatched shift prediction population")
        spec=selected[entry["cell_id"]]["corruption"];regions=shift_regions(spec["audio_shift"])
        full=json.loads((path/entry["metrics_path"]).read_text(encoding="utf-8"))
        whole.append({"trial_id":entry["trial_id"],"cell_id":entry["cell_id"],"metrics":full["aggregate"]})
        for row in population:
            predicted=tuple(events_to_array(heads[h][row["source_id"]],labels) for h in ("audio","video","combined"))
            truth=transform_truth(llp_ground_truth(row["clip_id"],labels),spec)
            if truth[0][:,regions["boundary"]].any() or truth[2][:,regions["boundary"]].any():
                raise ValueError("Zero-filled boundary has nonzero audio/joint target")
            prefix={"trial_id":entry["trial_id"],"cell_id":entry["cell_id"],"clip_id":row["clip_id"],"source_id":row["source_id"]}
            rows.append(prefix|{"metrics":interior_scores(predicted,truth,regions["interior"])})
            for region,mask in regions.items():
                for head,p,y in zip(("audio","video","combined"),predicted,truth):
                    counts.append(prefix|{"region":region,"head":head,"scored_bins":int(mask.sum()),
                        **count_errors(y[:,mask],p[:,mask])})
    grouped=defaultdict(list)
    for row in rows:grouped[(row["trial_id"],row["cell_id"])].append(row)
    ids=sorted(r["clip_id"] for r in population);vectors={}
    for key,values in grouped.items():
        by_id={r["clip_id"]:r["metrics"] for r in values}
        vectors[key]={metric:np.asarray([by_id[clip][metric] for clip in ids]) for metric in values[0]["metrics"]}
    scores=[{"trial_id":trial,"cell_id":cell,"scope":"interior_only","metric":metric,"mean":float(values.mean())}
            for (trial,cell),data in vectors.items() for metric,values in data.items()]
    comparisons=[]
    for candidate in args.trials:
        if candidate==args.reference:continue
        for metric in next(iter(vectors.values())):
            left=np.mean([vectors[(args.reference,c)][metric] for c in selected],axis=0)
            right=np.mean([vectors[(candidate,c)][metric] for c in selected],axis=0)
            comparisons.append({"reference":args.reference,"candidate":candidate,"metric":metric,"scope":"mean_shift_interior",
                                **paired_bootstrap(right,left)})
    totals=defaultdict(list)
    for row in counts:totals[(row["trial_id"],row["cell_id"],row["region"],row["head"])].append(row)
    summary=[{"trial_id":trial,"cell_id":cell,"region":region,"head":head,"n_clips":len(values),
        **{name:sum(r[name] for r in values) for name in ("target_bins","true_positive_bins","false_positive_bins","false_negative_bins")},
        "mean_false_positive_class_bins_per_clip":float(np.mean([r["false_positive_bins"] for r in values])),
        "fraction_clips_with_any_false_positive":float(np.mean([r["false_positive_bins"]>0 for r in values]))}
        for (trial,cell,region,head),values in sorted(totals.items())]
    import hashlib
    suffix=hashlib.sha256(json.dumps({"trials":args.trials,"reference":args.reference},sort_keys=True).encode()).hexdigest()[:10]
    stem=args.run_id+"-shift-boundaries-"+suffix
    report={"parent_run":args.run_id,"parent_run_sha256":sha256(path/"run.json"),"trials":args.trials,
        "reference":args.reference,"n_clips":len(ids),"interior_scores":scores,"interior_comparisons":comparisons,
        "original_full_metrics":whole,"pooled_region_counts":summary,"per_clip_interior":rows,"per_clip_counts":counts,
        "generator_sha256":sha256(ROOT/"research/report_shift_boundaries.py"),
        "interpretation":"Post-hoc descriptive sensitivity; excludes filled bins only from scoring, preserves original model inputs/history/candidates",
        "metric_note":"Original segment metric on nine bins; no restricted event metric or claim of unchanged estimand",
        "boundary_note":"Audio/joint target is empty in filled bins; report false positives directly instead of calling true-negative-only scores event detection"}
    target=ROOT/"results/processed/evaluation"/(stem+".json");write_json(target,report)
    for name,values in (("interior",scores),("paired",comparisons),("counts",summary)):
        if not values:continue
        out=ROOT/"results/tables"/(stem+"-"+name+".csv");out.parent.mkdir(parents=True,exist_ok=True)
        with out.open("w",encoding="utf-8",newline="") as stream:
            writer=csv.DictWriter(stream,fieldnames=list(values[0]));writer.writeheader();writer.writerows(values)
    print(json.dumps({"report":str(target),"n_clips":len(ids),"encoder_inference":False}),flush=True)

if __name__=="__main__":main()
