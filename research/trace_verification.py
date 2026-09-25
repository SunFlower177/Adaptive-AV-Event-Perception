"""Reconstruct selected failure traces from saved arrays, refusing encoder inference."""
from __future__ import annotations
import argparse,hashlib,json
from pathlib import Path
import numpy as np
from research.artifacts import ROOT,sha256,write_json
from research.compare_runs import read_run
from research.sweep_resume import SEMANTIC_SOURCES
from research.engine import predict_offline
from research.temporal import contiguous_events
from research.corruptions import Corruption
from research.populations import labels_for

def interval_path(root,row,spec_hash,start,end):
    identity={"spec":spec_hash,"video":row["video_sha256"],"audio":row["audio_sha256"],
              "scope":{"refinement":[int(start),int(end)]}}
    return root/".cache/features"/(hashlib.sha256(json.dumps(identity,sort_keys=True).encode()).hexdigest()+".npz")

def verification_mode(events,attempts):
    if len(events)<=1:return "single_or_empty_event_bypass"
    if len(attempts)!=len(events):raise ValueError("Incomplete verifier trace")
    return "accepted_events" if any(r["accepted"] for r in attempts) else "all_rejected_best_score_fallback"

def main():
    parser=argparse.ArgumentParser();parser.add_argument("--comparison-report",type=Path,required=True)
    args=parser.parse_args()
    comparison=json.loads(args.comparison_report.read_text(encoding="utf-8"))
    run,_,diagnostics,path=read_run(comparison["parent_run"])
    if sha256(path/"run.json")!=comparison["parent_run_sha256"]:raise ValueError("Comparison parent changed")
    for name in SEMANTIC_SOURCES:
        if sha256(ROOT/name)!=run["source_snapshot"]["files"][name]:raise ValueError("Reconstruction semantics changed")
    for name,digest in run["output_sha256"].items():
        if sha256(path/name)!=digest:raise ValueError("Parent output changed")
    labels=labels_for("LLP");population={r["clip_id"]:r for r in run["dataset_population"]}
    configs={r["trial_id"]:r["config"] for r in run["config"]["trials"]}
    cells={r["cell_id"]:r["corruption"] for r in run["config"]["cells"]}
    records={(r["cell_id"],r["clip_id"]):r for r in diagnostics["feature_records"]}
    if len(records)!=len(diagnostics["feature_records"]):raise ValueError("Duplicate feature records")
    artifacts=json.loads((path/"predictions.json").read_text(encoding="utf-8"))["trial_artifacts"]
    traces=[];cache_hashes={}
    for selected in comparison["selected_cases"]:
        row=population[selected["clip_id"]];cell=selected["cell_id"];item=records[(cell,row["clip_id"])]
        meta=item["features"];cache=(ROOT/meta["cache_path"]).resolve()
        if not cache.is_relative_to((ROOT/".cache/features").resolve()):raise ValueError("Nonlocal segment cache")
        digest=sha256(cache)
        if item.get("cache_sha256") and digest!=item["cache_sha256"]:raise ValueError("Segment cache changed")
        cache_hashes[cache.relative_to(ROOT).as_posix()]=digest
        with np.load(cache,allow_pickle=False) as saved:
            metadata=json.loads(str(saved["metadata"]))
            if metadata["clip_id"]!=row["clip_id"] or metadata["spec_hash"]!=meta["spec_hash"] or metadata["spec"]!=meta["spec"]:
                raise ValueError("Segment cache identity mismatch")
            features={k:saved[k].copy() for k in saved.files if k!="metadata"}
        availability=Corruption(row,cells[cell])
        features["audio_available"]=availability.audio_available;features["visual_available"]=availability.visual_available
        used={}
        def refine(start,end):
            cache=interval_path(ROOT,row,meta["spec_hash"],start,end)
            if not cache.is_file():raise ValueError("Required saved interval missing; encoder inference is forbidden")
            digest=sha256(cache);cache_hashes[cache.relative_to(ROOT).as_posix()]=digest
            with np.load(cache,allow_pickle=False) as saved:
                interval_meta=json.loads(str(saved["metadata"]))
                if (interval_meta["start"],interval_meta["end"],interval_meta["scope"])!=(start,end,"offline_refinement"):
                    raise ValueError("Interval metadata mismatch")
                arrays={k:saved[k].copy() for k in saved.files if k!="metadata"}
            used[(start,end)]={"path":cache.relative_to(ROOT).as_posix(),"sha256":digest}
            return arrays,interval_meta
        entry={"selection":selected,"trials":{}}
        for trial in (comparison["reference"],comparison["candidate"]):
            match=[r for r in artifacts if (r["cell_id"],r["trial_id"])==(cell,trial)]
            if len(match)!=1:raise ValueError("Missing saved trial")
            target=(path/match[0]["predictions_path"]).resolve()
            if not target.is_relative_to(path.resolve()) or sha256(target)!=match[0]["predictions_sha256"]:
                raise ValueError("Saved predictions changed")
            saved=json.loads(target.read_text(encoding="utf-8"))
            expected={h:[record[row["source_id"]] for record in rows if row["source_id"] in record] for h,rows in saved.items()}
            if any(len(value)!=1 for value in expected.values()):raise ValueError("Missing or duplicate source")
            predicted,details=predict_offline(features,labels,configs[trial],refine=refine)
            if predicted!={h:value[0] for h,value in expected.items()}:
                raise ValueError("Reconstruction does not reproduce the saved final decisions")
            stage={h:contiguous_events(np.asarray(values,dtype=bool),labels)
                   for h,values in details["pre_refinement_decisions"].items()}
            entry["trials"][trial]={"stage1_events":stage,"final_events":predicted,
                "verification_mode":{h:verification_mode(stage[h],details["verification"][h]) for h in stage},
                "details":details,"saved_final_predictions_exactly_reproduced":True}
        entry["used_interval_caches"]=list(used.values());traces.append(entry)
    output=ROOT/"results/processed/failures"/(args.comparison_report.stem+"-verification-traces.json")
    write_json(output,{"comparison_report_sha256":sha256(args.comparison_report),"parent_run":comparison["parent_run"],
        "parent_run_sha256":sha256(path/"run.json"),"traces":traces,"cache_sha256":cache_hashes,
        "encoder_inference":False,"scope":"Post-hoc selected-case reconstruction, not an additional benchmark run",
        "interval_integrity_limit":"Interval hashes first durably recorded here; metadata/path checked and final outputs reproduced exactly"})
    print(json.dumps({"report":str(output),"cases":[{"clip_id":x["selection"]["clip_id"],
        "joint":{k:{"stage1_events":v["stage1_events"]["combined"],"final_events":v["final_events"]["combined"],
            "verification_mode":v["verification_mode"]["combined"],
            "attempts":[{"event":a["event"],"score":a["score"],"accepted":a["accepted"]} for a in v["details"]["verification"]["combined"]]}
                 for k,v in x["trials"].items()}} for x in traces]}),flush=True)
if __name__=="__main__":main()
