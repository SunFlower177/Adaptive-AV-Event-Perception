"""Explicit immutable development-only scalar freeze after complete baseline review."""
from __future__ import annotations
import argparse,json,datetime as dt
from pathlib import Path
from research.artifacts import ROOT,sha256,write_json
from research.compare_runs import read_run
from research.sweep import aggregate_selection,condition_cells
from research.check_integrity import verify_child_artifacts
from research.sweep_resume import validate_cell_index

def selections(record,metrics):
    config=record["config"]
    if record["status"]!="completed" or record["kind"]!="validation_sweep":
        raise ValueError("Requires a completed baseline sweep")
    if config["purpose"]!="development_selection" or config["split"]!="development" or config["dataset"]!="LLP":
        raise ValueError("Never select from smoke, confirmation or test")
    if config["condition_scope"]!="robust" or config["cells"]!=condition_cells("robust"):
        raise ValueError("Requires the entire declared robustness grid")
    ranking=aggregate_selection(metrics["cell_metrics"],config["cells"])
    if ranking!=metrics["ranking"]:raise ValueError("Recorded ranking disagrees with cell metrics")
    trials={r["trial_id"]:r["config"] for r in config["trials"]}
    selected={}
    for scope in ("full_vocabulary","candidate_subset"):
        choices=[r for r in ranking if trials[r["trial_id"]]["score_scope"]==scope]
        if len(choices)!=27:raise ValueError("Missing equal-budget normalization trials")
        robust=choices[0]
        clean=sorted(choices,key=lambda r:(-r["clean_type_segment"],r["trial_id"]))[0]
        selected[scope]={criterion:{"trial_id":row["trial_id"],"config":trials[row["trial_id"]],
            "development_scores":row} for criterion,row in (("robust",robust),("clean",clean))}
    return selected

def main():
    parser=argparse.ArgumentParser();parser.add_argument("--parent-run",required=True)
    parser.add_argument("--output",type=Path,default=ROOT/"configs/frozen/static_baseline.json")
    args=parser.parse_args()
    record,metrics,_,path=read_run(args.parent_run)
    chosen=selections(record,metrics)
    for name,digest in record.get("output_sha256",{}).items():
        if sha256(path/name)!=digest:raise ValueError("Parent output changed")
    index=json.loads((path/"predictions.json").read_text(encoding="utf-8"))["trial_artifacts"]
    validate_cell_index({"trial_artifacts":index,"cell_metrics":metrics["cell_metrics"],"completed_cells":28},
                        record["config"]["trials"],record["config"]["cells"])
    _,errors=verify_child_artifacts(path,{"trial_artifacts":index})
    if errors:raise ValueError(errors)
    base=chosen["full_vocabulary"]["robust"]["config"]
    document={"parent_run":args.parent_run,"parent_run_sha256":sha256(path/"run.json"),
        "selection":"Declared equal-family Type@segment F1; deterministic trial-ID tie break",
        "main_normalization":"full vocabulary for fixed score coordinates across offline/causal methods",
        "comparison_policy":"Retain independently tuned candidate-relative engineering control, regardless of which scores higher",
        "primary_config":base,"selections":chosen,"population":record["dataset_population"],
        "checkpoints":record["checkpoints"],"source_semantic_hashes":record["source_snapshot"]["files"],
        "no_confirmation_or_test_used":True}
    if args.output.exists():
        if json.loads(args.output.read_text(encoding="utf-8"))!=document:
            raise ValueError("Refusing silent replacement of a frozen baseline")
    else:write_json(args.output,document)
    print(json.dumps({"baseline_freeze":str(args.output),"sha256":sha256(args.output),
                      "selections":{scope:{key:value["trial_id"] for key,value in choices.items()}
                                    for scope,choices in chosen.items()}}),flush=True)

if __name__=="__main__":main()
