"""Audit finite score ceilings caused by candidate-relative sample standardization."""
from __future__ import annotations
import argparse,csv,json,math
from collections import defaultdict,Counter
import numpy as np
from research.artifacts import ROOT,sha256,write_json
from research.compare_runs import read_run
from research.check_integrity import verify_child_artifacts
from research.sweep_resume import SEMANTIC_SOURCES
from research.engine import predict_offline
from research.corruptions import Corruption
from research.populations import labels_for

def score_ceiling(classes):
    if classes<0 or int(classes)!=classes:raise ValueError("Nonnegative integer class count required")
    if classes==0:return None
    if classes==1:return .5  # Research guard; raw sample standard deviation is undefined.
    return 1/(1+math.exp(-(classes-1)/math.sqrt(classes)))

def geometric_flags(classes,stage1,stage2,stage_events):
    cap=score_ceiling(classes)
    return {"score_ceiling":cap,"no_candidates":classes==0,
        "stage1_cannot_seed":classes>0 and cap<stage1-1e-10,
        "verifier_cannot_accept":classes>0 and cap<stage2-1e-10,
        "forced_best_event_fallback":classes>0 and cap<stage2-1e-10 and stage_events>1,
        "singleton_shortcut":stage_events==1}

def load_features(item,row,spec,hashes,legacy):
    meta=item["features"];cache=(ROOT/meta["cache_path"].replace("\\","/")).resolve()
    if not cache.is_relative_to((ROOT/".cache/features").resolve()):raise ValueError("Cache outside feature directory")
    digest=sha256(cache);hashes[cache.relative_to(ROOT).as_posix()]=digest
    if item.get("cache_sha256") and item["cache_sha256"]!=digest:raise ValueError("Recorded cache changed")
    if not item.get("cache_sha256"):legacy.add(cache.relative_to(ROOT).as_posix())
    with np.load(cache,allow_pickle=False) as saved:
        metadata=json.loads(str(saved["metadata"]))
        if metadata["clip_id"]!=row["clip_id"] or metadata["spec"]!=meta["spec"] or metadata["spec_hash"]!=meta["spec_hash"]:
            raise ValueError("Cache specification changed")
        arrays={key:saved[key].copy() for key in saved.files if key!="metadata"}
    corruption=Corruption(row,spec)
    arrays["audio_available"]=corruption.audio_available;arrays["visual_available"]=corruption.visual_available
    return arrays

def main():
    parser=argparse.ArgumentParser();parser.add_argument("--run-id",required=True)
    parser.add_argument("--trials",nargs="+",required=True);args=parser.parse_args()
    record,_,diagnostics,path=read_run(args.run_id)
    if record["kind"]!="validation_sweep" or record["config"]["dataset"]!="LLP":raise ValueError("Completed LLP normalization grid required")
    for name in SEMANTIC_SOURCES:
        if sha256(ROOT/name)!=record["source_snapshot"]["files"][name]:raise ValueError("Parent inference semantics changed")
    for name,digest in record["output_sha256"].items():
        if sha256(path/name)!=digest:raise ValueError("Parent output changed")
    trials={r["trial_id"]:r["config"] for r in record["config"]["trials"]}
    if len(args.trials)!=len(set(args.trials)) or not set(args.trials)<=trials.keys():raise ValueError("Invalid trial list")
    if any(trials[t]["score_scope"]!="candidate_subset" or trials[t]["threshold_rule"]!="original" for t in args.trials):
        raise ValueError("Audit is specific to candidate-relative original thresholds")
    index=json.loads((path/"predictions.json").read_text(encoding="utf-8"))["trial_artifacts"]
    selected=[r for r in index if r["trial_id"] in args.trials]
    _,errors=verify_child_artifacts(path,{"trial_artifacts":selected})
    if errors:raise ValueError(errors)
    lookup={(r["cell_id"],r["trial_id"]):r for r in selected}
    cells=record["config"]["cells"];population=record["dataset_population"];labels=labels_for("LLP")
    if len(lookup)!=len(selected) or set(lookup)!={(c["cell_id"],t) for c in cells for t in args.trials}:
        raise ValueError("Incomplete trial-cell coverage")
    records={(r["cell_id"],r["clip_id"]):r for r in diagnostics["feature_records"]}
    if len(records)!=len(diagnostics["feature_records"]) or set(records)!={(c["cell_id"],r["clip_id"]) for c in cells for r in population}:
        raise ValueError("Incomplete feature coverage")
    rows=[];hashes={};legacy=set()
    for cell in cells:
        saved={}
        for trial in args.trials:
            entry=lookup[(cell["cell_id"],trial)]
            pred=json.loads((path/entry["predictions_path"]).read_text(encoding="utf-8"))
            saved[trial]={h:{key:value for item in pred[h] for key,value in item.items()} for h in ("audio","video","combined")}
            if any(set(values)!={r["source_id"] for r in population} for values in saved[trial].values()):
                raise ValueError("Prediction population mismatch")
        for row in population:
            features=load_features(records[(cell["cell_id"],row["clip_id"])],row,cell["corruption"],hashes,legacy)
            for trial in args.trials:
                config=trials[trial]
                events,trace=predict_offline(features,labels,config|{"verification":"none"})
                for head in ("audio","video","combined"):
                    classes=sum(trace["candidate_mask"][head])
                    flags=geometric_flags(classes,config["threshold_stage1"],config["threshold_stage2"],len(events[head]))
                    final=saved[trial][head][row["source_id"]]
                    if flags["stage1_cannot_seed"] and (events[head] or final):raise AssertionError("Observed activation violates score ceiling")
                    if flags["forced_best_event_fallback"] and len(final)!=1:raise AssertionError("Expected exactly one retained fallback event")
                    rows.append({"trial_id":trial,"cell_id":cell["cell_id"],"clip_id":row["clip_id"],"head":head,
                        "candidate_count":classes,"stage1_events":len(events[head]),"final_events":len(final),**flags})
        print(json.dumps({"cell":cell["cell_id"],"audited_clips":len(population),"encoder_inference":False}),flush=True)
    grouped=defaultdict(list)
    for row in rows:grouped[(row["trial_id"],row["cell_id"],row["head"])].append(row)
    count_keys=("no_candidates","stage1_cannot_seed","verifier_cannot_accept","forced_best_event_fallback","singleton_shortcut")
    summary=[{"trial_id":t,"cell_id":c,"head":h,"n_clips":len(values),
        "mean_candidate_count":float(np.mean([r["candidate_count"] for r in values])),
        **{k:sum(r[k] for r in values) for k in count_keys},
        "candidate_count_histogram":dict(sorted(Counter(r["candidate_count"] for r in values).items()))}
        for (t,c,h),values in sorted(grouped.items())]
    report={"parent_run":args.run_id,"parent_run_sha256":sha256(path/"run.json"),"trials":args.trials,
        "generator_sha256":sha256(ROOT/"research/audit_normalization_geometry.py"),"summary":summary,"per_clip":rows,
        "ceilings":[{"classes":k,"score_ceiling":score_ceiling(k)} for k in range(1,26)],
        "feature_cache_sha256":hashes,"cache_hashes_first_recorded_here":sorted(legacy),
        "scope":"Candidate-relative sigmoid sample-z-score geometry; stage1 reconstructed from saved arrays; final predictions unchanged",
        "interpretation":"A low class count can prevent initial activation or force verifier fallback. This is a normalization property, not a new method or proof of poor aggregate performance",
        "limits":"Single-class 0.5 is a research guard; released raw sample standard deviation is undefined. Full-vocabulary normalization uses catalogue size, not candidate-mask size",
        "encoder_inference":False}
    stem=args.run_id+"-normalization-geometry"
    write_json(ROOT/"results/processed/failures"/(stem+".json"),report)
    for suffix,values in (("summary",summary),("per-clip",rows)):
        target=ROOT/"results/tables"/(stem+"-"+suffix+".csv")
        with target.open("w",encoding="utf-8",newline="") as stream:
            writer=csv.DictWriter(stream,fieldnames=list(values[0]));writer.writeheader();writer.writerows(values)
    print(json.dumps({"report":stem,"clean_summary":[r for r in summary if r["cell_id"]=="clean-seed13"]}),flush=True)

if __name__=="__main__":main()
