"""Catalog surviving caches from a failed matrix without invoking an encoder."""
from __future__ import annotations
import argparse,json
import numpy as np
from research.artifacts import ROOT,sha256,write_json
from research.encoder_factory import prepare_encoder
from research.populations import labels_for
from research.trace_verification import interval_path

def main():
    parser=argparse.ArgumentParser();parser.add_argument("--failed-run",required=True)
    parser.add_argument("--cell",default="clean-seed13")
    parser.add_argument("--allow-incomplete",action="store_true",help="Catalog present partial-cell caches and record missing IDs")
    args=parser.parse_args()
    path=ROOT/"results/raw"/args.failed_run
    run=json.loads((path/"run.json").read_text(encoding="utf-8"))
    if run["status"] not in {"failed","interrupted"} or run["kind"]!="frozen_evaluation_matrix":raise ValueError("Expected stopped incomplete matrix")
    for name,digest in run["output_sha256"].items():
        if sha256(path/name)!=digest:raise ValueError("Failed-run artifact changed")
    cells=[c for c in run["config"]["cells"] if c["cell_id"]==args.cell]
    if len(cells)!=1:raise ValueError("Unknown cell")
    labels=labels_for(run["config"]["dataset"])
    lock,extractor=prepare_encoder(run["config"]["trials"][0]["config"],labels,cells[0]["corruption"])
    if lock!=run["checkpoints"]:raise ValueError("Encoder identity changed")
    records=[];intervals=[];missing=[]
    for row in run["dataset_population"]:
        cache=extractor.cache_path(row,"segments_and_offline_global")
        if not cache.is_file():
            if not args.allow_incomplete:raise ValueError("Incomplete surviving segment cache: "+row["clip_id"])
            missing.append(row["clip_id"]);continue
        with np.load(cache,allow_pickle=False) as saved:
            metadata=json.loads(str(saved["metadata"]))
            if metadata["clip_id"]!=row["clip_id"] or metadata["spec"]!=extractor.spec or metadata["spec_hash"]!=extractor.spec_hash:
                raise ValueError("Segment cache identity mismatch")
            for key in ("audio_scores","visual_scores"):
                if saved[key].shape!=(10,len(labels)) or not np.isfinite(saved[key]).all():raise ValueError("Invalid segment scores")
        records.append({"clip_id":row["clip_id"],"path":cache.relative_to(ROOT).as_posix(),"sha256":sha256(cache)})
        for start in range(10):
            for end in range(start+1,11):
                target=interval_path(ROOT,row,extractor.spec_hash,start,end)
                if not target.is_file():continue
                with np.load(target,allow_pickle=False) as saved:
                    meta=json.loads(str(saved["metadata"]))
                    if (meta["start"],meta["end"],meta["scope"])!=(start,end,"offline_refinement"):raise ValueError("Interval metadata mismatch")
                    for key in ("audio_scores","visual_scores"):
                        if saved[key].shape!=(len(labels),) or not np.isfinite(saved[key]).all():raise ValueError("Invalid interval scores")
                intervals.append({"clip_id":row["clip_id"],"start":start,"end":end,
                    "path":target.relative_to(ROOT).as_posix(),"sha256":sha256(target)})
    assert extractor._model is None
    suffix=("-"+args.cell+"-partial-cache-recovery.json") if args.allow_incomplete else "-cache-recovery.json"
    output=ROOT/"results/processed/resumption"/(args.failed_run+suffix)
    report={"parent_run":args.failed_run,"parent_run_sha256":sha256(path/"run.json"),"cell":args.cell,
        "segment_records":records,"interval_records":intervals,"encoder_inference":False,
        "completed_scored_cells":0 if not (path/"progress.json").exists() else None,
        "integrity_note":"First durable cache content catalog after failure; fixed input/encoder namespace and stored metadata verified",
        "profiling_limit":"Unflushed combined per-clip timings and interval-attempt lists from the failed process are unavailable"}
    if args.allow_incomplete:
        report["missing_segment_clip_ids"]=missing
        report["completed_scored_cells"]=json.loads((path/"progress.json").read_text())["completed_cells"] if (path/"progress.json").is_file() else 0
    if output.exists() and json.loads(output.read_text(encoding="utf-8"))!=report:raise ValueError("Recovery catalog changed")
    if not output.exists():write_json(output,report)
    print(json.dumps({"catalog":str(output),"segment_caches":len(records),"interval_caches":len(intervals),"missing_segments":len(missing),"encoder_inference":False}),flush=True)
if __name__=="__main__":main()
