"""Derive A0-fixed from saved original parser outputs; no duplicate encoder execution."""
import argparse,datetime as dt,json
from research.artifacts import ROOT,RunRecord,sha256
from research.evaluate import export_predictions,evaluate_llp

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--parent",required=True)
    args=parser.parse_args()
    if args.parent!=__import__("pathlib").Path(args.parent).name:raise ValueError("Invalid parent ID")
    path=ROOT/"results/raw"/args.parent
    parent=json.loads((path/"run.json").read_text())
    if parent["status"]!="completed" or parent["config"]["variant"] not in {"A0-release","A0-fixed"}:
        raise ValueError("Expected a completed historical parser run")
    for name,digest in parent.get("output_sha256",{}).items():
        if sha256(path/name)!=digest:raise ValueError("Historical parent output changed")
    old=json.loads((path/"predictions.json").read_text())
    details=json.loads((path/"diagnostics.json").read_text())
    if "audio_before_export" not in details:raise ValueError("Parent does not preserve raw parser audio outputs")
    if details.get("clip_artifacts"):
        from research.baseline_resume import validate_entries
        validate_entries(path,details["clip_artifacts"],parent["dataset_population"])
    predictions=export_predictions(old["combined"],old["video"],details["audio_before_export"],variant="A0-fixed")
    config=parent["config"]|{"variant":"A0-fixed","parent_run":args.parent,
        "parent_run_sha256":sha256(path/"run.json"),
        "execution":"audio-export correction from preserved original parser outputs; no new inference"}
    run_id="a0-fixed-reexport-"+dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%S%f")
    with RunRecord(run_id,config,population=parent["dataset_population"],
                   checkpoints=parent["checkpoints"],seed=parent["seed"],kind="baseline_reexport") as run:
        metrics=evaluate_llp(predictions,parent["dataset_population"],details["labels"])
        run.finish(metrics=metrics,predictions=predictions,diagnostics={
            "parent_run":args.parent,"parent_predictions_sha256":sha256(path/"predictions.json"),
            "parent_diagnostics_sha256":sha256(path/"diagnostics.json"),
            "parser_runtime_from_parent_seconds":details["mean_compute_seconds"],
            "new_encoder_inference":False})
        print(json.dumps({"run_id":run_id,"status":"completed","metrics":metrics["aggregate"]}),flush=True)

if __name__=="__main__":main()
