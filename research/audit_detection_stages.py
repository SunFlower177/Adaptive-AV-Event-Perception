"""Attribute saved offline false negatives to availability, candidates, thresholds or verification."""
from __future__ import annotations
import argparse,csv,json
import numpy as np
from research.artifacts import ROOT,sha256,write_json
from research.compare_runs import read_run
from research.sweep_resume import SEMANTIC_SOURCES
from research.populations import labels_for
from research.corruptions import Corruption,transform_truth
from research.engine import predict_offline
from research.evaluate import llp_ground_truth,events_to_array,llp_clip_metrics

def decompose(truth,stage1,final,candidates,present):
    y,first,last=np.asarray(truth,dtype=bool),np.asarray(stage1,dtype=bool),np.asarray(final,dtype=bool)
    mask=np.asarray(candidates,dtype=bool)[:,None];available=np.asarray(present,dtype=bool)[None,:]
    if y.shape!=first.shape or y.shape!=last.shape or mask.shape[0]!=y.shape[0] or available.shape[1]!=y.shape[1]:
        raise ValueError("Mismatched stage decomposition shapes")
    if np.any(last&~first):raise ValueError("Verifier introduced bins absent from stage 1")
    if np.any(first&~(mask&available)):raise ValueError("Stage 1 violated candidate/availability constraints")
    missed=y&~last
    unavailable=missed&~available
    filtered=missed&available&~mask
    below=missed&available&mask&~first
    removed=missed&first
    counts={"target_bins":int(y.sum()),"final_true_positive_bins":int((y&last).sum()),
        "final_false_negative_bins":int(missed.sum()),"known_unavailable_target_bins":int(unavailable.sum()),
        "candidate_excluded_target_bins":int(filtered.sum()),"stage1_threshold_missed_bins":int(below.sum()),
        "verification_removed_target_bins":int(removed.sum()),
        "stage1_false_positive_bins":int((first&~y).sum()),"final_false_positive_bins":int((last&~y).sum())}
    if sum(counts[k] for k in ("known_unavailable_target_bins","candidate_excluded_target_bins",
                              "stage1_threshold_missed_bins","verification_removed_target_bins"))!=counts["final_false_negative_bins"]:
        raise AssertionError("Stage attribution is not an exhaustive partition")
    return counts,y&mask&available

def main():
    parser=argparse.ArgumentParser();parser.add_argument("--run-id",required=True)
    parser.add_argument("--trial-id",required=True);parser.add_argument("--cell-id",required=True)
    args=parser.parse_args()
    record,_,diagnostics,path=read_run(args.run_id)
    if record["config"]["dataset"]!="LLP" or record["kind"] not in {
        "validation_sweep","component_validation_sweep","frozen_evaluation_matrix"}:
        raise ValueError("Requires a completed matched offline LLP matrix")
    for source in SEMANTIC_SOURCES:
        if sha256(ROOT/source)!=record["source_snapshot"]["files"][source]:
            raise ValueError("Stage reconstruction semantics changed: "+source)
    for name,digest in record.get("output_sha256",{}).items():
        if sha256(path/name)!=digest:raise ValueError("Parent output changed")
    trials=[r for r in record["config"]["trials"] if r["trial_id"]==args.trial_id]
    cells=[r for r in record["config"]["cells"] if r["cell_id"]==args.cell_id]
    if len(trials)!=1 or len(cells)!=1:raise ValueError("Missing trial/cell")
    setting=trials[0]["config"];spec=cells[0]["corruption"]
    index=json.loads((path/"predictions.json").read_text(encoding="utf-8"))["trial_artifacts"]
    entries=[r for r in index if (r["trial_id"],r["cell_id"])==(args.trial_id,args.cell_id)]
    if len(entries)!=1:raise ValueError("Missing or duplicate saved predictions")
    target=(path/entries[0]["predictions_path"]).resolve()
    if not target.is_relative_to(path.resolve()) or sha256(target)!=entries[0]["predictions_sha256"]:
        raise ValueError("Prediction artifact identity changed")
    predictions=json.loads(target.read_text(encoding="utf-8"))
    heads=("audio","video","combined")
    by_head={h:{key:value for row in predictions[h] for key,value in row.items()} for h in heads}
    population=record["dataset_population"];expected={r["source_id"] for r in population}
    if len(expected)!=len(population) or any(set(by_head[h])!=expected or len(predictions[h])!=len(population) for h in heads):
        raise ValueError("Unmatched saved prediction population")
    features=[r for r in diagnostics["feature_records"] if r["cell_id"]==args.cell_id]
    lookup={r["clip_id"]:r for r in features}
    if len(lookup)!=len(features) or set(lookup)!={r["clip_id"] for r in population}:
        raise ValueError("Unmatched feature coverage")
    labels=labels_for("LLP");rows=[];ceilings=[];hashes={}
    for row in population:
        item=lookup[row["clip_id"]];meta=item["features"]
        cache=(ROOT/meta["cache_path"].replace("\\","/")).resolve()
        if not cache.is_relative_to((ROOT/".cache/features").resolve()):raise ValueError("Nonlocal cache")
        digest=sha256(cache);hashes[cache.relative_to(ROOT).as_posix()]=digest
        if item.get("cache_sha256") and digest!=item["cache_sha256"]:raise ValueError("Recorded cache changed")
        with np.load(cache,allow_pickle=False) as saved:
            metadata=json.loads(str(saved["metadata"]))
            if metadata["clip_id"]!=row["clip_id"] or metadata["spec"]!=meta["spec"] or metadata["spec_hash"]!=meta["spec_hash"]:
                raise ValueError("Cache metadata mismatch")
            arrays={key:saved[key].copy() for key in saved.files if key!="metadata"}
        availability=Corruption(row,spec)
        arrays["audio_available"]=availability.audio_available;arrays["visual_available"]=availability.visual_available
        _,details=predict_offline(arrays,labels,setting|{"verification":"none"})
        truth=transform_truth(llp_ground_truth(row["clip_id"],labels),spec);oracle=[]
        for head,y in zip(heads,truth):
            present={"audio":availability.audio_available,"video":availability.visual_available,
                     "combined":availability.audio_available|availability.visual_available}[head]
            if head=="combined" and setting["fusion_rule"] in {"audio","visual"}:
                present=availability.audio_available if setting["fusion_rule"]=="audio" else availability.visual_available
            stage=np.asarray(details["pre_refinement_decisions"][head]).T
            final=events_to_array(by_head[head][row["source_id"]],labels)
            counts,ideal=decompose(y,stage,final,details["candidate_mask"][head],present);oracle.append(ideal)
            rows.append({"clip_id":row["clip_id"],"source_id":row["source_id"],"head":head,**counts})
        ceilings.append({"clip_id":row["clip_id"],"metrics":llp_clip_metrics(tuple(oracle),truth)})
    counts={head:{key:sum(r[key] for r in rows if r["head"]==head) for key in rows[0] if key not in {"clip_id","source_id","head"}}
            for head in heads}
    # Candidate oracle is a segment-level upper bound; event F1 is not monotone under adding true bins.
    ceiling={key:float(np.mean([r["metrics"][key] for r in ceilings]))
             for key in ("F_seg_a","F_seg_v","F_seg_av","avg_type","avg_event")}
    output_id=args.run_id+"-"+args.cell_id+"-"+args.trial_id+"-stages"
    report={"parent_run":args.run_id,"parent_run_sha256":sha256(path/"run.json"),"trial_id":args.trial_id,
        "cell_id":args.cell_id,"predictions_sha256":sha256(target),"n_clips":len(population),
        "per_clip":rows,"pooled_counts":counts,"candidate_oracle_segment_metrics":ceiling,
        "feature_cache_sha256":hashes,"generator_sha256":sha256(ROOT/"research/audit_detection_stages.py"),
        "scope":"Post-hoc target-bin attribution from saved final predictions and reconstructed stage-1 scores; no encoder inference",
        "oracle_note":"Ground truth is used to construct the availability/candidate-constrained segment upper bound; not a deployable method or event-F1 upper bound",
        "interpretation":"Offline A1/A2/A3 share fixed candidates; candidate-excluded targets cannot be repaired by their fusion/threshold rule alone"}
    destination=ROOT/"results/processed/failures"/(output_id+".json");write_json(destination,report)
    out=ROOT/"results/tables"/(output_id+".csv");out.parent.mkdir(parents=True,exist_ok=True)
    with out.open("w",encoding="utf-8",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    print(json.dumps({"report":str(destination),"pooled_counts":counts,"candidate_oracle_segment_metrics":ceiling}),flush=True)

if __name__=="__main__":main()
