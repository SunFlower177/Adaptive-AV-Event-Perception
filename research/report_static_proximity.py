"""Generate static-proximity diagnostics and an evidence table from completed saved runs."""
import argparse,json
from pathlib import Path
import numpy as np
from research.artifacts import ROOT,sha256,write_json
from research.compare_runs import read_run

def report(run_id):
    record,metrics,_,path=read_run(run_id)
    if record["kind"]!="mechanism_reanalysis":raise ValueError("Expected static mechanism reanalysis")
    for name,digest in record["output_sha256"].items():
        if sha256(path/name)!=digest:raise ValueError("Reanalysis output changed")
    new=json.loads((path/"predictions.json").read_text(encoding="utf-8"))["new_static"]
    parent=ROOT/"results/raw"/record["config"]["parent_run"]
    for name,digest in record["config"]["source_outputs_sha256"].items():
        if sha256(parent/name)!=digest:raise ValueError("Source mechanism output changed")
    old=json.loads((parent/"predictions.json").read_text(encoding="utf-8"))
    diags=json.loads((parent/"diagnostics.json").read_text(encoding="utf-8"))["records"]
    deviation=[];different_clips=0;different_bins=0;bins=0;clip_ids=set()
    for item in diags:
        if item.get("rule")!="bounded" or item.get("condition")!="noise_0db" or "clean_threshold" not in item:continue
        if item["clip_id"] in clip_ids:raise ValueError("Duplicate clean video")
        clip_ids.add(item["clip_id"])
        static=new[item["clip_id"]+"/noise_0db"]
        tau=np.asarray(item["clean_threshold"]);anchor=np.asarray(static["anchor"])
        deviation.extend(np.abs(tau-anchor).ravel().tolist())
        a=np.asarray(static["clean"]);b=np.asarray(old[item["clip_id"]+"/bounded/noise_0db"]["clean"])
        count=int(np.sum(a!=b));different_clips+=bool(count);different_bins+=count;bins+=a.size
    extra={"run_id":run_id,"run_sha256":sha256(path/"run.json"),"parent_run":record["config"]["parent_run"],
        "generator_sha256":sha256(Path(__file__)),"condition_used_once_for_clean_summary":"noise_0db",
        "clean_threshold_absolute_displacement":{"median":float(np.median(deviation)),
             "p95":float(np.quantile(deviation,.95)),"max":max(deviation)},
        "bounded_vs_static_clean_differing_clips":different_clips,"bounded_vs_static_clean_differing_class_bins":different_bins,
        "total_candidate_class_bins":bins,"note":"Descriptive candidate-conditional default-scalar observations; bins are not independent samples"}
    output=ROOT/"results/processed/mechanism"
    write_json(output/(run_id+"-static-proximity.json"),extra)
    lines=["# Static control of the saved real-burst mechanism study","",
        "Generated from "+run_id+"; source run SHA256 "+extra["run_sha256"]+".",
        "Command: python -m research.report_static_proximity --run-id "+run_id,
        "This adds a new static control to saved score trajectories. Existing rule predictions and encoders were not rerun.",
        f'The population is the existing {metrics["n_clips"]}-clip development diagnostic with fixed clean oracle candidates and default scalars.',
        "These are candidate-conditional results, not full deployment metrics or evidence against every tuned A2 setting.","",
        "| Condition | Rule | Clips | Clean F1 (%) | Clean recall (%) | Post-burst F1 (%) | Future decisions changed | Threshold displacement area |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for row in metrics["summary"]:
        if row["condition"] not in ("noise_0db","blur_severe"):continue
        lines.append(f'| {row["condition"]} | {row["rule"]} | {row["n_clips"]} | {row["clean_conditional_f1"]:.4f} | {row["clean_conditional_recall"]:.4f} | {row["suffix_damaged_f1"]:.4f} | {row["future_decision_changes"]:.4f} | {row["threshold_displacement_auc"]:.6f} |')
    lines+=["","| Static minus bounded contrast | Mean difference (pp) | Paired 95% interval | Pairs |",
        "| --- | ---: | --- | ---: |"]
    for row in metrics["paired_comparisons"]:
        if row["reference"]!="bounded" or row["candidate"]!="static":continue
        clean_pair=row["condition"]=="noise_0db" and row["metric"] in ("clean_conditional_f1","clean_conditional_recall","suffix_damaged_f1")
        blur_pair=row["condition"]=="blur_severe" and row["metric"]=="suffix_damaged_f1"
        if not (clean_pair or blur_pair):continue
        lines.append(f'| {row["condition"]}: {row["metric"]} | {row["mean_difference"]:.4f} | [{row["ci95_low"]:.4f}, {row["ci95_high"]:.4f}] | {row["n_pairs"]} |')
    lines+=["","Recall excludes videos with no positive target inside the clean candidate set; its paired sample is smaller. Zero empirical variance produces a degenerate bootstrap interval and does not imply population certainty.",
        "",f'Bounded and static clean decisions differ in {different_bins} of {bins} candidate class-bins across {different_clips} clips.',
        "Clean bounded-threshold absolute displacement from the static anchor: "+
        ", ".join(f"{key}={value:.6f}" for key,value in extra["clean_threshold_absolute_displacement"].items())+".",
        "",
        "Interpretation: the default bounded detector behaves nearly statically on these recordings. Reduced drift alone does not establish a useful adaptive mechanism. Static thresholds trivially avoid history drift once scores recover, while remaining potentially inaccurate. The tuned static-threshold task comparator is essential. Preserve this result even if another configuration later improves a metric.",
        "",
        "Remaining discriminator: frozen held-out task performance and recovery against the independently tuned static control, with clean recall/false-positive tradeoffs and proposed-state ablations. No grid expansion is justified by this diagnostic."]
    (output/(run_id+".md")).write_text("\n".join(lines)+"\n",encoding="utf-8")
    print(json.dumps(extra),flush=True)
    return extra

def main():
    parser=argparse.ArgumentParser();parser.add_argument("--run-id",required=True)
    args=parser.parse_args();report(args.run_id)

if __name__=="__main__":main()
