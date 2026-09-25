"""Measure verifier modes from recorded clean arrays; never invoke an encoder."""
from __future__ import annotations
import argparse,collections,csv,json
import numpy as np
from research.artifacts import ROOT,sha256,write_json
from research.compare_runs import read_run
from research.sweep_resume import SEMANTIC_SOURCES
from research.trace_verification import interval_path,verification_mode
from research.engine import predict_offline
from research.temporal import contiguous_events
from research.populations import labels_for
from research.corruptions import Corruption

def main():
    parser=argparse.ArgumentParser();parser.add_argument("--run-id",required=True)
    parser.add_argument("--trials",nargs="+",required=True);parser.add_argument("--cell",default="clean-seed13")
    args=parser.parse_args()
    if len(set(args.trials))!=len(args.trials):raise ValueError("Duplicate trials")
    run,_,diagnostics,path=read_run(args.run_id)
    if run["kind"] not in {"component_validation_sweep","frozen_evaluation_matrix"} or run["config"]["dataset"]!="LLP":
        raise ValueError("Requires a completed offline LLP matrix")
    for name in SEMANTIC_SOURCES:
        if sha256(ROOT/name)!=run["source_snapshot"]["files"][name]:raise ValueError("Reconstruction source changed")
    for name,digest in run["output_sha256"].items():
        if sha256(path/name)!=digest:raise ValueError("Parent output changed")
    trials={r["trial_id"]:r["config"] for r in run["config"]["trials"]}
    if not set(args.trials)<=trials.keys():raise ValueError("Unknown trial")
    cells=[r for r in run["config"]["cells"] if r["cell_id"]==args.cell]
    if len(cells)!=1:raise ValueError("Unknown cell")
    spec=cells[0]["corruption"];population=run["dataset_population"];labels=labels_for("LLP")
    features=[r for r in diagnostics["feature_records"] if r["cell_id"]==args.cell]
    lookup={r["clip_id"]:r for r in features}
    if len(lookup)!=len(features) or set(lookup)!={r["clip_id"] for r in population}:raise ValueError("Feature coverage mismatch")
    index=json.loads((path/"predictions.json").read_text(encoding="utf-8"))["trial_artifacts"]
    expected={};input_hashes={}
    for trial in args.trials:
        matches=[r for r in index if (r["cell_id"],r["trial_id"])==(args.cell,trial)]
        if len(matches)!=1:raise ValueError("Incomplete saved trial")
        target=(path/matches[0]["predictions_path"]).resolve()
        if not target.is_relative_to(path.resolve()) or sha256(target)!=matches[0]["predictions_sha256"]:raise ValueError("Prediction file changed")
        values=json.loads(target.read_text(encoding="utf-8"))
        expected[trial]={h:{k:v for row in rows for k,v in row.items()} for h,rows in values.items()}
        if any(set(x)!={r["source_id"] for r in population} for x in expected[trial].values()):raise ValueError("Unmatched prediction IDs")
        input_hashes[target.relative_to(ROOT).as_posix()]=sha256(target)
    rows=[];hashes={}
    for item in population:
        feature_record=lookup[item["clip_id"]];meta=feature_record["features"]
        cache=(ROOT/meta["cache_path"]).resolve()
        if not cache.is_relative_to((ROOT/".cache/features").resolve()):raise ValueError("Nonlocal cache")
        digest=sha256(cache)
        if feature_record.get("cache_sha256") and digest!=feature_record["cache_sha256"]:raise ValueError("Segment cache changed")
        hashes[cache.relative_to(ROOT).as_posix()]=digest
        with np.load(cache,allow_pickle=False) as saved:
            identity=json.loads(str(saved["metadata"]))
            if identity["clip_id"]!=item["clip_id"] or identity["spec"]!=meta["spec"] or identity["spec_hash"]!=meta["spec_hash"]:raise ValueError("Cache identity mismatch")
            arrays={k:saved[k].copy() for k in saved.files if k!="metadata"}
        availability=Corruption(item,spec)
        arrays["audio_available"]=availability.audio_available;arrays["visual_available"]=availability.visual_available
        intervals={}
        def refine(start,end):
            key=(start,end)
            if key not in intervals:
                target=interval_path(ROOT,item,meta["spec_hash"],start,end)
                if not target.is_file():raise ValueError("Saved interval missing; encoder execution is forbidden")
                hashes[target.relative_to(ROOT).as_posix()]=sha256(target)
                with np.load(target,allow_pickle=False) as saved:
                    metadata=json.loads(str(saved["metadata"]))
                    if (metadata["start"],metadata["end"],metadata["scope"])!=(start,end,"offline_refinement"):raise ValueError("Interval metadata mismatch")
                    intervals[key]=({k:saved[k].copy() for k in saved.files if k!="metadata"},metadata)
            return intervals[key]
        for trial in args.trials:
            predictions,details=predict_offline(arrays,labels,trials[trial],refine=refine)
            if predictions!={h:values[item["source_id"]] for h,values in expected[trial].items()}:
                raise ValueError("Reconstructed final outputs differ from saved run")
            for head,values in details["pre_refinement_decisions"].items():
                events=contiguous_events(np.asarray(values,dtype=bool),labels)
                attempts=details["verification"][head]
                rows.append({"clip_id":item["clip_id"],"trial":trial,"head":head,
                    "verification_mode":verification_mode(events,attempts),"stage1_events":len(events),
                    "accepted_before_fallback":sum(r["accepted"] for r in attempts),
                    "final_events":len(predictions[head]),
                    "maximum_verifier_score":max((r["score"] for r in attempts),default=None)})
    summary=[]
    for trial in args.trials:
        for head in ("audio","video","combined"):
            selected=[r for r in rows if r["trial"]==trial and r["head"]==head]
            counter=collections.Counter(r["verification_mode"] for r in selected)
            summary.append({"trial":trial,"head":head,"n_clips":len(selected),
                **{mode:counter[mode] for mode in ("single_or_empty_event_bypass","accepted_events","all_rejected_best_score_fallback")},
                "mean_stage1_events":float(np.mean([r["stage1_events"] for r in selected])),
                "mean_final_events":float(np.mean([r["final_events"] for r in selected]))})
    stem=args.run_id+"-"+args.cell+"-verification-modes"
    report={"parent_run":args.run_id,"parent_run_sha256":sha256(path/"run.json"),"trials":args.trials,
        "cell_id":args.cell,"summary":summary,"per_clip":rows,"prediction_sha256":input_hashes,"feature_cache_sha256":hashes,
        "all_saved_final_outputs_reproduced_exactly":True,"encoder_inference":False,
        "interpretation":"Descriptive frequency; fallback prevalence is not evidence that removing it improves task accuracy",
        "integrity_limit":"Segment hashes checked where originally recorded; interval hashes first durably catalogued in this audit"}
    write_json(ROOT/"results/processed/failures"/(stem+".json"),report)
    for suffix,data in (("summary",summary),("per-clip",rows)):
        with (ROOT/"results/tables"/(stem+"-"+suffix+".csv")).open("w",encoding="utf-8",newline="") as stream:
            writer=csv.DictWriter(stream,fieldnames=list(data[0]));writer.writeheader();writer.writerows(data)
    print(json.dumps({"report":stem,"summary":summary}),flush=True)
if __name__=="__main__":main()
