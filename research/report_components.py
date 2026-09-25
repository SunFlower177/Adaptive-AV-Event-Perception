"""Review declared development groups; freeze scalars only by an explicit flag."""
from __future__ import annotations
import argparse,csv,json
from pathlib import Path
from research.artifacts import ROOT,sha256,write_json
from research.compare_runs import read_run
from research.component_trials import component_trials
from research.sweep import aggregate_selection,condition_cells
from research.sweep_resume import validate_cell_index
from research.check_integrity import verify_child_artifacts
from research.robust_statistics import trial_vectors,paired_family_comparison

GROUP_COUNTS={"A0-segment":1,"A0-default":1,"engineering_candidate_normalization":1,
    "A1":3,"A2":9,"A3":27,"control_static_threshold":27,"control_audio_only":1,
    "control_visual_only":1,"control_hard_selection":1,"control_safeguarded_bbse":1}

def select_groups(record,metrics,frozen):
    config=record["config"]
    if record["status"]!="completed" or record["kind"]!="component_validation_sweep":
        raise ValueError("Requires a completed component development sweep")
    if config["purpose"]!="development_selection" or config["split"]!="development" or config["dataset"]!="LLP":
        raise ValueError("Never select from smoke, confirmation or test")
    if config["condition_scope"]!="robust" or config["cells"]!=condition_cells("robust"):
        raise ValueError("Requires the entire declared robustness grid")
    if config["parent_run"]!=frozen["parent_run"] or record["dataset_population"]!=frozen["population"]:
        raise ValueError("Baseline and component populations/parent must match")
    trials={r["trial_id"]:r for r in config["trials"]}
    if len(trials)!=len(config["trials"]):raise ValueError("Duplicate trial IDs")
    counts={group:sum(t["group"]==group for t in trials.values()) for group in GROUP_COUNTS}
    if counts!=GROUP_COUNTS or len(trials)!=sum(GROUP_COUNTS.values()):
        raise ValueError("Declared component/control budget mismatch")
    for expected in component_trials(frozen["primary_config"]):
        if trials.get(expected["trial_id"])!=expected:
            raise ValueError("A component setting differs from the predeclared grid")
    inherited=[
        ("A0-selected","A0-segment",frozen["selections"]["full_vocabulary"]["robust"]),
        ("A0-candidate","engineering_candidate_normalization",frozen["selections"]["candidate_subset"]["robust"])]
    for name,group,selected in inherited:
        if trials[name]!={"trial_id":name,"group":group,"config":selected["config"],
                          "inherited_parent_trial":selected["trial_id"]}:
            raise ValueError("Inherited selected baseline changed")
    default=frozen["primary_config"]|{"alpha":.45,"threshold_stage1":.75,"threshold_stage2":.75}
    if trials["A0-default"]!={"trial_id":"A0-default","group":"A0-default","config":default,
                             "inherited_parent_trial":"full_vocabulary-a0.45-t0.75-r0.75"}:
        raise ValueError("Default baseline changed")
    if {r["trial_id"] for r in metrics["cell_metrics"]}!=set(trials):
        raise ValueError("Missing or unexpected trial metrics")
    for row in metrics["cell_metrics"]:
        if row["group"]!=trials[row["trial_id"]]["group"] or row["n_clips"]!=len(record["dataset_population"]):
            raise ValueError("Group/population mismatch in metric records")
    ranking=aggregate_selection(metrics["cell_metrics"],config["cells"])
    if ranking!=metrics["ranking"]:raise ValueError("Recorded ranking disagrees with cell metrics")
    selected={}
    for group in GROUP_COUNTS:
        rows=[r for r in ranking if trials[r["trial_id"]]["group"]==group]
        chosen={"robust":rows[0],"clean":sorted(rows,key=lambda r:(-r["clean_type_segment"],r["trial_id"]))[0]}
        selected[group]={criterion:{"trial_id":row["trial_id"],"config":trials[row["trial_id"]]["config"],
                                   "development_scores":row} for criterion,row in chosen.items()}
    best_individual=min(("A1","A2"),key=lambda group:(
        -selected[group]["robust"]["development_scores"]["family_mean_type_segment"],
        selected[group]["robust"]["trial_id"]))
    return selected,best_individual

def factorial_rows(config,metrics):
    """Descriptive matched-scalar interaction on development F1, not causal synergy."""
    trials=config["trials"];scores={r["trial_id"]:r for r in metrics["ranking"]}
    base=[r for r in trials if r["group"]=="A0-segment"]
    if len(base)!=1:raise ValueError("Expected one selected A0 reference")
    output=[]
    for joint in [r for r in trials if r["group"]=="A3"]:
        setting=joint["config"]
        a1=[r for r in trials if r["group"]=="A1" and r["config"]["beta"]==setting["beta"]]
        a2=[r for r in trials if r["group"]=="A2" and all(r["config"][k]==setting[k] for k in ("eta","delta"))]
        if len(a1)!=1 or len(a2)!=1:raise ValueError("Missing matched component factors")
        for key in ("alpha","threshold_stage1","threshold_stage2","gamma","candidate_filter","verification","audio_window_seconds"):
            if any(r["config"][key]!=setting[key] for r in (*a1,*a2,*base)):
                raise ValueError("Unmatched base scalar/policy in component factorial")
        for metric in ("family_mean_type_segment","clean_type_segment"):
            score=lambda row:scores[row["trial_id"]][metric]
            s0,s1,s2,s3=map(score,(base[0],a1[0],a2[0],joint))
            output.append({"a3_trial":joint["trial_id"],"a1_matched_trial":a1[0]["trial_id"],
                "a2_matched_trial":a2[0]["trial_id"],"metric":metric,
                "beta":setting["beta"],"eta":setting["eta"],"delta":setting["delta"],
                "a0_score":s0,"a1_score":s1,"a2_score":s2,"a3_score":s3,
                "a3_minus_matched_a1":s3-s1,"a3_minus_matched_a2":s3-s2,
                "f1_interaction":s3-s2-s1+s0})
    return output

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--run-id",required=True)
    parser.add_argument("--baseline-freeze",type=Path,required=True)
    parser.add_argument("--freeze-output",type=Path,help="Optional immutable parameter freeze after reviewing the report")
    args=parser.parse_args()
    frozen=json.loads(args.baseline_freeze.read_text(encoding="utf-8"))
    record,metrics,_,path=read_run(args.run_id)
    if sha256(args.baseline_freeze)!=record["config"]["baseline_freeze_sha256"]:
        raise ValueError("Baseline freeze identity changed")
    selections,best_individual=select_groups(record,metrics,frozen)
    for name,digest in record["output_sha256"].items():
        if sha256(path/name)!=digest:raise ValueError("Parent output identity changed")
    index=json.loads((path/"predictions.json").read_text(encoding="utf-8"))["trial_artifacts"]
    validate_cell_index({"trial_artifacts":index,"cell_metrics":metrics["cell_metrics"],"completed_cells":28},
                        record["config"]["trials"],record["config"]["cells"])
    _,errors=verify_child_artifacts(path,{"trial_artifacts":index})
    if errors:raise ValueError(errors)
    vectors={group:trial_vectors(path,index,rows["robust"]["trial_id"],record["config"]["cells"])
             for group,rows in selections.items()}
    contrasts=[("A0-segment","A1"),("A0-segment","A2"),("control_static_threshold","A2"),
               ("control_safeguarded_bbse","A2"),("A1","A3"),("A2","A3"),
               ("A0-segment","A3"),("engineering_candidate_normalization","A3")]
    comparisons=[{"reference":reference,"candidate":candidate,**row}
        for reference,candidate in contrasts
        for row in paired_family_comparison(vectors[reference],vectors[candidate])]
    factorial=factorial_rows(record["config"],metrics)
    report={"parent_run":args.run_id,"parent_run_sha256":sha256(path/"run.json"),
        "baseline_freeze_sha256":sha256(args.baseline_freeze),"selections":selections,
        "a3_confirmatory_reference":best_individual,"comparisons":comparisons,
        "interpretation":"Selected-on-development exploratory estimates; no selection uncertainty or simultaneous coverage",
        "hypotheses":"Unresolved until held-out task/recovery comparisons; boundedness and rankings do not establish efficacy",
        "n_clips":len(record["dataset_population"]),"matched_factorial":factorial,
        "factorial_note":"Matched base scalars; descriptive F1 interaction, not evidence of causal synergy or held-out benefit"}
    write_json(ROOT/"results/processed/selection"/(args.run_id+"-groups.json"),report)
    for suffix,rows in (("contrasts",comparisons),("factorial",factorial),("ranking",[
        {"group":group,"criterion":criterion,"trial_id":choice["trial_id"],
         "family_mean_type_segment":choice["development_scores"]["family_mean_type_segment"],
         "clean_type_segment":choice["development_scores"]["clean_type_segment"]}
        for group,choices in selections.items() for criterion,choice in choices.items()])):
        target=ROOT/"results/tables"/(args.run_id+"-"+suffix+".csv")
        target.parent.mkdir(parents=True,exist_ok=True)
        with target.open("w",encoding="utf-8",newline="") as stream:
            writer=csv.DictWriter(stream,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    if args.freeze_output:
        document={"parent_run":args.run_id,"parent_run_sha256":report["parent_run_sha256"],
            "baseline_freeze_sha256":sha256(args.baseline_freeze),"selections":selections,
            "a3_confirmatory_reference":best_individual,"population":record["dataset_population"],
            "checkpoints":record["checkpoints"],"source_semantic_hashes":record["source_snapshot"]["files"],
            "no_confirmation_or_test_used":True,"supported_method":None,
            "note":"Scalar freeze for held-out comparisons; not a declaration of scientific support"}
        if args.freeze_output.exists():
            if json.loads(args.freeze_output.read_text(encoding="utf-8"))!=document:
                raise ValueError("Refusing silent replacement of a component freeze")
        else:write_json(args.freeze_output,document)
    print(json.dumps(report),flush=True)

if __name__=="__main__":main()
