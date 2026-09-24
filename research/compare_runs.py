"""Paired video-level comparisons with explicit population and protocol checks."""
import argparse,csv,json
from pathlib import Path
from research.artifacts import ROOT,write_json,sha256
from research.statistics import paired_bootstrap

def read_run(run_id):
    if Path(run_id).name!=run_id:raise ValueError("Expected a run ID")
    path=ROOT/"results/raw"/run_id
    record=json.loads((path/"run.json").read_text())
    if record["status"]!="completed":raise ValueError("Cannot compare an incomplete or failed run")
    metrics=json.loads((path/"metrics.json").read_text())
    diagnostics=json.loads((path/"diagnostics.json").read_text())
    return record,metrics,diagnostics,path

def compare(reference,candidate,engineering=False):
    first,m0,d0,p0=read_run(reference);second,m1,d1,p1=read_run(candidate)
    c0,c1=first["config"],second["config"]
    if c0["dataset"]!=c1["dataset"]:raise ValueError("Dataset mismatch")
    condition=lambda c:c.get("corruption",{"name":"clean"}).get("name","clean")
    if condition(c0)!=condition(c1):raise ValueError("Corruption condition mismatch")
    if condition(c0)!="clean" and c0.get("corruption")!=c1.get("corruption"):
        raise ValueError("Corruption realizations/label protocols must match")
    population=lambda r:{x["clip_id"]:(x["video_sha256"],x["audio_sha256"]) for x in r["dataset_population"]}
    if population(first)!=population(second):raise ValueError("Exact source population/media mismatch")
    if not engineering:
        if not d0.get("feature_spec") or d0.get("feature_spec")!=d1.get("feature_spec"):
            raise ValueError("Feature protocol mismatch; engineering comparisons require explicit flag")
        if c0["candidate_filter"]!=c1["candidate_filter"] or c0["verification"]!=c1["verification"]:
            raise ValueError("Candidate/verification mismatch; explicitly mark this as engineering")
    rows0={r["clip_id"]:r for r in m0["per_clip"]}
    rows1={r["clip_id"]:r for r in m1["per_clip"]}
    if set(rows0)!=set(rows1):raise ValueError("Per-clip metric population mismatch")
    ids=sorted(rows0)
    if len({rows0[key]["source_id"] for key in ids})!=len(ids):
        raise ValueError("Repeated source videos need source-cluster bootstrap")
    names=set(rows0[ids[0]]["metrics"])
    if names!=set(rows1[ids[0]]["metrics"]):raise ValueError("Metric definition mismatch")
    comparisons=[{"metric":name,**paired_bootstrap(
        [rows1[key]["metrics"][name] for key in ids],
        [rows0[key]["metrics"][name] for key in ids])} for name in sorted(names)]
    return {"reference":reference,"candidate":candidate,"direction":"candidate minus reference",
            "engineering_comparison":engineering,"dataset":c0["dataset"],"condition":condition(c0),
            "reference_purpose":c0.get("purpose"),"candidate_purpose":c1.get("purpose"),
            "interpretation":"Exploratory; development/smoke runs are not confirmatory test evidence",
            "run_hashes":{"reference":sha256(p0/"run.json"),"candidate":sha256(p1/"run.json")},
            "comparisons":comparisons}

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--reference",required=True);parser.add_argument("--candidate",required=True)
    parser.add_argument("--engineering",action="store_true")
    args=parser.parse_args()
    result=compare(args.reference,args.candidate,args.engineering)
    name=args.candidate+"-versus-"+args.reference
    write_json(ROOT/"results/processed/comparisons"/(name+".json"),result)
    path=ROOT/"results/tables"/(name+".csv")
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("w",encoding="utf-8",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=list(result["comparisons"][0]))
        writer.writeheader();writer.writerows(result["comparisons"])
    print(json.dumps(result),flush=True)

if __name__=="__main__":main()
