"""Reconcile ablation metrics and count changes from saved events, without inference."""
import argparse
import datetime as dt
import json
import numpy as np
from research.artifacts import ROOT,sha256,write_json
from research.evaluate import evaluate_llp,events_to_array,llp_ground_truth
from research.corruptions import transform_truth
from research.populations import labels_for

def read(path):return json.loads(path.read_text(encoding="utf-8-sig"))

def main():
    ap=argparse.ArgumentParser();ap.add_argument("--run-id",required=True);args=ap.parse_args()
    base=ROOT/"results/raw"/args.run_id;r=read(base/"run.json")
    directory=ROOT/"results/processed/ablations";rp=directory/(args.run_id+".json");report=read(rp)
    gate=read(directory/(args.run_id+"-integrity.json"))
    assert gate["status"]=="passed" and gate["run_sha256"]==sha256(base/"run.json")==report["parent_run_sha256"]
    population=r["dataset_population"];labels=labels_for("LLP")
    cells={c["cell_id"]:c for c in r["config"]["cells"]}
    index=read(base/"predictions.json")["trial_artifacts"]
    errors={(v["factor"],v["cell_id"],v["clip_id"],v["head"]):v for v in report["per_clip_error_counts"]}
    assert len(errors)==len(report["per_clip_error_counts"])==40680
    anchors={}
    for e in index:
        if e["trial_id"]=="anchor":
            pred=read(base/e["predictions_path"])
            anchors[e["cell_id"]]={h:{k:events_to_array(v,labels).astype(bool) for d in rows for k,v in d.items()} for h,rows in pred.items()}
    checked=0;changes=[];artifact_paths=[rp,directory/(args.run_id+"-integrity.json"),directory/(args.run_id+"-figures.json")]
    for e in index:
        paths=[base/e[k+"_path"] for k in ("metrics","predictions")]
        assert all(sha256(path)==e[k+"_sha256"] for path,k in zip(paths,("metrics","predictions")))
        stored=read(paths[0]);pred=read(paths[1]);spec=cells[e["cell_id"]]["corruption"]
        actual=evaluate_llp(pred,population,labels,truth_transform=lambda y:transform_truth(y,spec))
        assert actual==stored,(e["cell_id"],e["trial_id"])
        checked+=len(actual["per_clip"])*len(actual["aggregate"])
        by_head={h:{k:events_to_array(v,labels).astype(bool) for d in rows for k,v in d.items()} for h,rows in pred.items()}
        totals={h:{"changed_clips":0,"changed_bins":0,"tp_gained":0,"tp_lost":0,"fp_added":0,"fp_removed":0} for h in by_head}
        for row in population:
            truth=transform_truth(llp_ground_truth(row["clip_id"],labels),spec)
            for h,y in zip(("audio","video","combined"),truth):
                y=y.astype(bool);a=anchors[e["cell_id"]][h][row["source_id"]];p=by_head[h][row["source_id"]]
                count=errors[e["trial_id"],e["cell_id"],row["clip_id"],h]
                positives=int(y.sum());tp=int((y&p).sum());fp=int((~y&p).sum())
                expected={"target_bins":positives,"true_positive_bins":tp,"false_positive_bins":fp,
                          "false_negative_bins":positives-tp,"positive_bin_recall":tp/positives if positives else None}
                assert all(count[k]==v for k,v in expected.items())
                for k,v in {"changed_clips":int(np.any(p!=a)),"changed_bins":int((p!=a).sum()),
                            "tp_gained":int((y&p&~a).sum()),"tp_lost":int((y&~p&a).sum()),
                            "fp_added":int((~y&p&~a).sum()),"fp_removed":int((~y&~p&a).sum())}.items():totals[h][k]+=v
        changes.extend({"factor":e["trial_id"],"cell_id":e["cell_id"],"head":h,**v} for h,v in totals.items())
        if e["trial_id"] in {"without_agreement","visual_similarity"}:
            assert all(totals[h]["changed_bins"]==0 for h in ("audio","video"))
        if e["trial_id"] in {"anchor","without_outer_threshold_clip"}:assert all(v["changed_bins"]==0 for v in totals.values())
        artifact_paths+=paths
    fi=read(directory/(args.run_id+"-figures.json"))
    assert fi["source_report_sha256"]==sha256(rp)
    for item in fi["outputs"]:
        path=ROOT/item["path"];assert sha256(path)==item["sha256"];artifact_paths.append(path)
    for suffix in ("scores","paired","errors"):artifact_paths.append(ROOT/"results/tables"/(args.run_id+"-"+suffix+".csv"))
    type_rows=[v for v in report["comparisons"] if v["metric"]=="avg_type" and v["family"]=="family_mean"]
    lines=["# Frozen A2 factor comparisons","","339 unique confirmation sources; clean, noise at 0 dB (three seeds), severe blur.",
           "Reduced equal-three-family original Type@segment endpoint. Removal/control minus A2, percentage points.",
           "Pointwise paired-video percentile intervals: 2,000 resamples, seed 42. No tuning or multiplicity-adjusted claim.","",
           "| Removed factor / control | Difference | 95% interval |","| --- | ---: | --- |"]
    for v in type_rows:lines.append(f"| {v['candidate']} | {v['mean_difference']:+.6f} | [{v['ci95_low']:+.6f}, {v['ci95_high']:+.6f}] |")
    lines+=["","The outer clip is inactive by construction and copied exactly. All seven intervals contain zero;",
            "this does not establish equivalence. This diagnostic mean is not the eight-family main robustness endpoint.",
            "",f"Source: results/processed/ablations/{args.run_id}.json"]
    table=ROOT/"results/tables"/(args.run_id+"-summary.md");table.write_text("\n".join(lines)+"\n",encoding="utf-8")
    artifact_paths.append(table)
    review={"status":"passed","recorded_utc":dt.datetime.now(dt.timezone.utc).isoformat(),
        "run_id":args.run_id,"run_sha256":sha256(base/"run.json"),"report_sha256":sha256(rp),
        "per_clip_original_metric_values_reconstructed":checked,"aggregate_metrics_equal":True,
        "error_count_rows_reconstructed":len(errors),"changes":changes,"type_family_contrasts":type_rows,
        "artifacts":{p.relative_to(ROOT).as_posix():sha256(p) for p in artifact_paths},
        "review_source_sha256":sha256(__file__),"new_inference":False,"new_bootstrap":False,
        "statistical_scope":report["interpretation"],"family_note":report["family_note"],
        "render_status":"PNG review must be recorded separately by the reviewing agent",
        "audit_reader_failure":"First artifact gate omitted pathlib.Path import and stopped before data checks; original source/log retained. Corrected gate passed; no outputs changed."}
    target=ROOT/"results/processed/a2-ablation-review-20260930.json";write_json(target,review)
    print(json.dumps({"review":str(target),"per_clip_metric_values":checked,"error_rows":len(errors),
                      "small_joint_effects":[v for v in changes if v["factor"] in {"without_agreement","visual_similarity"} and v["head"]=="combined"]}),flush=True)

if __name__=="__main__":main()
