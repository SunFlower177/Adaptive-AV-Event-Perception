"""Isolate event matching while preserving the original per-clip class-macro aggregation."""
import argparse,csv,json
import numpy as np
from research.artifacts import ROOT,sha256,write_json
from research.compare_runs import read_run
from research.evaluate import events_to_array,llp_ground_truth
from research.evaluate_ave import event_counts,f1_counts
from research.corruptions import specification,transform_truth
from research.populations import labels_for

def strict_macro_events(predicted,truth):
    if any(x.shape!=(25,10) for x in (*predicted,*truth)):raise ValueError("Original LLP comparison requires 25 by 10")
    counts=[np.stack([event_counts(p[c:c+1].astype(bool),y[c:c+1].astype(bool)) for c in range(25)])
            for p,y in zip(predicted,truth)]
    def macro(values):
        active=values.sum(axis=1)>0
        return float(np.mean([f1_counts(row) for row in values[active]])) if active.any() else 1.
    a,v,av=map(macro,counts);pooled=macro(counts[0]+counts[1])
    return {"F_event_a":100*a,"F_event_v":100*v,"F_event_av":100*av,
            "avg_type_event":(100*a+100*v+100*av)/3,"avg_event_level":100*pooled}

def main():
    parser=argparse.ArgumentParser();parser.add_argument("--run-id",required=True)
    args=parser.parse_args()
    record,metrics,_,path=read_run(args.run_id)
    if record["config"]["dataset"]!="LLP":raise ValueError("LLP matching audit only")
    for name,digest in record.get("output_sha256",{}).items():
        if sha256(path/name)!=digest:raise ValueError("Source output changed")
    predictions=json.loads((path/"predictions.json").read_text(encoding="utf-8"))
    heads=("audio","video","combined")
    if set(predictions)!=set(heads):raise ValueError("Use a single prediction run, not a search container")
    by_head={h:{key:value for item in predictions[h] for key,value in item.items()} for h in heads}
    source_metrics={row["clip_id"]:row["metrics"] for row in metrics["per_clip"]}
    labels=labels_for("LLP")
    spec=record["config"].get("corruption",specification("clean",13))
    rows=[]
    for row in record["dataset_population"]:
        predicted=tuple(events_to_array(by_head[h][row["source_id"]],labels) for h in heads)
        truth=transform_truth(llp_ground_truth(row["clip_id"],labels),spec)
        strict=strict_macro_events(predicted,truth)
        rows.extend({"clip_id":row["clip_id"],"metric":name,"original":source_metrics[row["clip_id"]][name],
                     "strict_same_aggregation":value,"difference":value-source_metrics[row["clip_id"]][name]}
                    for name,value in strict.items())
    names=sorted({r["metric"] for r in rows})
    summary=[{"metric":name,"n_clips":sum(r["metric"]==name for r in rows),
        "mean_difference":float(np.mean([r["difference"] for r in rows if r["metric"]==name])),
        "max_absolute_difference":max(abs(r["difference"]) for r in rows if r["metric"]==name),
        "different_clips_above_1e_minus10_pp":sum(r["metric"]==name and abs(r["difference"])>1e-10 for r in rows)}
        for name in names]
    result={"parent_run":args.run_id,"parent_run_sha256":sha256(path/"run.json"),
        "predictions_sha256":sha256(path/"predictions.json"),
        "annotation_sha256":{h:sha256(ROOT/f"data/AVVP/AVVP_eval_{h}.csv") for h in ("audio","visual")},
        "generator_sha256":sha256(ROOT/"research/report_event_matching.py"),"summary":summary,
        "interpretation":"Only matching changed; original active-class macro and per-video aggregation retained",
        "limit":"This audit does not establish identical matching on all possible event representations or populations"}
    write_json(ROOT/"results/processed/failures"/(args.run_id+"-matching-only.json"),result)
    target=ROOT/"results/tables"/(args.run_id+"-matching-only.csv")
    with target.open("w",encoding="utf-8",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    print(json.dumps(result),flush=True)

if __name__=="__main__":main()
