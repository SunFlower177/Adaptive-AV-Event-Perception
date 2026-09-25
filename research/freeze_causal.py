"""Freeze causal controls from completed development searches, never held-out scores."""
from __future__ import annotations
import argparse,json
from pathlib import Path
import yaml
from research.artifacts import ROOT,sha256,write_json
from research.compare_runs import read_run
from research.causal_sweep import causal_trials
from research.sweep import aggregate_selection,condition_cells
from research.sweep_resume import validate_cell_index,SEMANTIC_SOURCES
from research.check_integrity import verify_child_artifacts

def choose(record,metrics,components):
    config=record["config"]
    if record["status"]!="completed" or record["kind"]!="causal_validation_sweep":
        raise ValueError("Requires completed causal development selection")
    if (config["purpose"],config["dataset"],config["split"],config["condition_scope"])!=(
            "development_selection","LLP","development","robust") or config["cells"]!=condition_cells("robust"):
        raise ValueError("Full development robustness search required")
    if components.get("no_confirmation_or_test_used") is not True:
        raise ValueError("Offline scalars must be frozen using development only")
    if components["population"]!=record["dataset_population"] or components["checkpoints"]!=record["checkpoints"]:
        raise ValueError("Development population/encoder mismatch")
    trials=config["trials"]
    if len(trials)!=9 or trials!=causal_trials(trials[0]["config"]):
        raise ValueError("Causal grid differs from the predeclared nine settings")
    ranking=aggregate_selection(metrics["cell_metrics"],config["cells"])
    if ranking!=metrics["ranking"]:raise ValueError("Ranking differs from saved cell scores")
    configs={row["trial_id"]:row["config"] for row in trials}
    selected=ranking[0];clean=min(ranking,key=lambda row:(-row["clean_type_segment"],row["trial_id"]))
    a4=dict(configs[selected["trial_id"]])
    combined=components["selections"]["A3"]["robust"]
    a5=a4|{"variant":"A5","fusion_rule":"reliability","threshold_rule":"bounded",
           **{key:combined["config"][key] for key in ("beta","eta","delta")}}
    return {"A4":a4,"A5":a5},selected,clean,combined["trial_id"]

def main():
    parser=argparse.ArgumentParser();parser.add_argument("--parent-run",required=True)
    parser.add_argument("--component-freeze",type=Path,required=True)
    parser.add_argument("--output",type=Path,default=ROOT/"configs/frozen/causal.json")
    args=parser.parse_args()
    record,metrics,_,path=read_run(args.parent_run)
    components=json.loads(args.component_freeze.read_text(encoding="utf-8"))
    offline,_,_,offline_path=read_run(components["parent_run"])
    if sha256(offline_path/"run.json")!=components["parent_run_sha256"]:
        raise ValueError("Component freeze parent identity changed")
    if offline["kind"]!="component_validation_sweep" or offline["config"]["purpose"]!="development_selection":
        raise ValueError("Expected completed development component selection")
    combined=components["selections"]["A3"]["robust"]
    if not any(row["trial_id"]==combined["trial_id"] and row["config"]==combined["config"]
               and row["group"]=="A3" for row in offline["config"]["trials"]):
        raise ValueError("Transferred scalars differ from measured A3 setting")
    settings,selected,clean,component_id=choose(record,metrics,components)
    for name in (*SEMANTIC_SOURCES,"research/streaming.py"):
        if sha256(ROOT/name)!=record["source_snapshot"]["files"][name]:
            raise ValueError("Causal prediction semantics changed: "+name)
    for name,digest in record["output_sha256"].items():
        if sha256(path/name)!=digest:raise ValueError("Causal parent output changed")
    if sha256(path/"source.zip")!=record["source_snapshot"]["archive_sha256"]:
        raise ValueError("Causal source archive changed")
    index=json.loads((path/"predictions.json").read_text(encoding="utf-8"))["trial_artifacts"]
    validate_cell_index({"trial_artifacts":index,"cell_metrics":metrics["cell_metrics"],"completed_cells":28},
                        record["config"]["trials"],record["config"]["cells"])
    _,errors=verify_child_artifacts(path,{"trial_artifacts":index})
    if errors:raise ValueError(errors)
    document={"parent_run":args.parent_run,"parent_run_sha256":sha256(path/"run.json"),
        "component_freeze_sha256":sha256(args.component_freeze),"component_parent_run":components["parent_run"],
        "component_parent_run_sha256":components["parent_run_sha256"],
        "configs":settings,"selected_development_scores":selected,"clean_only_sensitivity":clean,
        "a5_component_trial":component_id,"population":record["dataset_population"],
        "checkpoints":record["checkpoints"],"source_semantic_hashes":record["source_snapshot"]["files"],
        "no_confirmation_or_test_used":True,
        "policy":"A5 inherits A4 alpha/stage1 and offline A3 beta/eta/delta; no extra causal component search",
        "supported_method":None}
    if args.output.exists():
        if json.loads(args.output.read_text(encoding="utf-8"))!=document:
            raise ValueError("Refusing silent replacement of causal freeze")
    else:write_json(args.output,document)
    for name,config in settings.items():
        output=args.output.parent/(name.lower()+"_frozen.yaml")
        if output.exists() and yaml.safe_load(output.read_text(encoding="utf-8"))!=config:
            raise ValueError("Refusing frozen YAML replacement")
        if not output.exists():output.write_text(yaml.safe_dump(config,sort_keys=True),encoding="utf-8")
    print(json.dumps({"freeze":str(args.output),"sha256":sha256(args.output),
                      "a4_trial":selected["trial_id"],"a5_component_trial":component_id}),flush=True)

if __name__=="__main__":main()
