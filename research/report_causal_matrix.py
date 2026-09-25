"""Paired video-level A5-minus-A4 reports; CPU replay is not live latency."""
import argparse,csv,json
from research.artifacts import ROOT,sha256,write_json
from research.compare_runs import read_run
from research.check_integrity import verify_child_artifacts
from research.sweep_resume import validate_cell_index
from research.report_matrix import load_vectors
from research.statistics import paired_bootstrap

def main():
    parser=argparse.ArgumentParser();parser.add_argument("--run-id",required=True);args=parser.parse_args()
    record,metrics,_,path=read_run(args.run_id);config=record["config"]
    if record["kind"]!="frozen_causal_matrix":raise ValueError("Requires a completed causal matrix")
    for name,digest in record["output_sha256"].items():
        if sha256(path/name)!=digest:raise ValueError("Source output changed")
    index=json.loads((path/"predictions.json").read_text(encoding="utf-8"))["trial_artifacts"]
    validate_cell_index({"trial_artifacts":index,"cell_metrics":metrics["cell_metrics"],
        "completed_cells":len(config["cells"])},config["trials"],config["cells"])
    _,errors=verify_child_artifacts(path,{"trial_artifacts":index})
    if errors:raise ValueError(errors)
    trials={r["trial_id"]:r for r in config["trials"]}
    ids,names,vectors=load_vectors(path,index,config["cells"],trials,
        {r["clip_id"]:r["source_id"] for r in record["dataset_population"]})
    if set(trials)!={"A4","A5"}:raise ValueError("Requires paired A4/A5")
    scores=[{"method":name,"metric":metric,"family":family,"mean":float(values.mean())}
            for name in trials for metric in names for family,values in vectors[name][metric].items()]
    comparisons=[{"reference":"A4","candidate":"A5","metric":metric,"family":family,
        "primary":metric=="avg_type" and family=="family_mean",
        **paired_bootstrap(vectors["A5"][metric][family],values)}
        for metric in names for family,values in vectors["A4"][metric].items()
        if metric=="avg_type" or family in {"clean","family_mean"}]
    report={"parent_run":args.run_id,"parent_run_sha256":sha256(path/"run.json"),
        "causal_freeze_sha256":config["causal_freeze_sha256"],"split":config["split"],
        "purpose":config["purpose"],"n_clips":len(ids),"scores":scores,"comparisons":comparisons,
        "primary_contrast":"A5 minus A4, equal-family Type@segment F1",
        "interpretation":"One primary paired contrast; remaining intervals pointwise descriptive; development runs exploratory",
        "timing_note":"Cached prefix replay cannot establish live latency"}
    output=ROOT/"results/processed/evaluation"/(args.run_id+".json");write_json(output,report)
    for suffix,rows in (("scores",scores),("paired",comparisons)):
        target=ROOT/"results/tables"/(args.run_id+"-"+suffix+".csv");target.parent.mkdir(parents=True,exist_ok=True)
        with target.open("w",encoding="utf-8",newline="") as stream:
            writer=csv.DictWriter(stream,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    print(json.dumps({"report":str(output),"primary":[r for r in comparisons if r["primary"]]}),flush=True)

if __name__=="__main__":main()
