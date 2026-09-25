"""Report completed scalar search tradeoffs without treating selection as confirmation."""
import argparse,json,csv
from research.artifacts import ROOT,sha256,write_json
from research.compare_runs import read_run
from research.robust_statistics import trial_vectors,paired_family_comparison

def main():
    parser=argparse.ArgumentParser();parser.add_argument("--run-id",required=True)
    args=parser.parse_args()
    record,metrics,_,path=read_run(args.run_id)
    if record["kind"]!="validation_sweep":raise ValueError("Expected a completed baseline sweep")
    if record["config"]["purpose"]!="development_selection":raise ValueError("Smoke runs cannot select parameters")
    index=json.loads((path/"predictions.json").read_text(encoding="utf-8"))["trial_artifacts"]
    trials={r["trial_id"]:r["config"] for r in record["config"]["trials"]}
    rows=[]
    for scope in ("full_vocabulary","candidate_subset"):
        eligible=[r for r in metrics["ranking"] if trials[r["trial_id"]].get("score_scope")==scope]
        robust=eligible[0];clean=sorted(eligible,key=lambda r:(-r["clean_type_segment"],r["trial_id"]))[0]
        for criterion,choice in (("family_balanced",robust),("clean_only",clean)):
            rows.append({"scope":scope,"criterion":criterion,**choice,"config":trials[choice["trial_id"]]})
    selected={r["scope"]:r for r in rows if r["criterion"]=="family_balanced"}
    vectors={scope:trial_vectors(path,index,row["trial_id"],record["config"]["cells"]) for scope,row in selected.items()}
    comparisons=paired_family_comparison(vectors["full_vocabulary"],vectors["candidate_subset"])
    report={"parent_run":args.run_id,"parent_run_sha256":sha256(path/"run.json"),"selections":rows,
        "candidate_minus_full":comparisons,"final_parameters_frozen":False,
        "interpretation":"Exploratory development selection; intervals resample videos after seed/severity/family averaging and exclude selection uncertainty",
        "n_clips":len(record["dataset_population"])}
    target=ROOT/"results/processed/selection"/(args.run_id+"-paired-family.json")
    write_json(target,report)
    output=ROOT/"results/tables"/(args.run_id+"-paired-family.csv")
    with output.open("w",encoding="utf-8",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=list(comparisons[0]));writer.writeheader();writer.writerows(comparisons)
    print(json.dumps(report),flush=True)

if __name__=="__main__":main()
