"""Frozen A4/A5 clip comparisons from exact existing prefix-local feature caches."""
from __future__ import annotations
import argparse,datetime as dt,json,shutil
from pathlib import Path
from research.artifacts import ROOT,RunRecord,sha256,write_json
from research.compare_runs import read_run
from research.causal_sweep import load_prefix
from research.streaming import predict_causal
from research.evaluate import evaluate_llp
from research.corruptions import transform_truth
from research.populations import labels_for
from research.sweep_resume import SEMANTIC_SOURCES,copy_completed
from research.cell_resume import prepare_cell_resume
from research.runtime import configure

SOURCES=(*SEMANTIC_SOURCES,"research/streaming.py","research/causal_sweep.py","research/causal_matrix.py","research/cell_resume.py")

def validate_parent(parent,frozen):
    config=parent["config"]
    if parent["status"]!="completed" or config["dataset"]!="LLP" or config["purpose"]=="smoke":
        raise ValueError("Requires complete non-smoke LLP encoder run")
    expected_kind="validation_sweep" if config["split"]=="development" else "frozen_evaluation_matrix"
    if parent["kind"]!=expected_kind:raise ValueError("Unexpected feature parent kind")
    if parent["checkpoints"]!=frozen["checkpoints"]:raise ValueError("Encoder identity changed")
    if config.get("backbone","clip_clap")!="clip_clap":raise ValueError("Primary causal study uses CLIP/CLAP")
    overlap={r["source_id"] for r in parent["dataset_population"]}&{r["source_id"] for r in frozen["population"]}
    if config["split"]=="development":
        if parent["dataset_population"]!=frozen["population"]:raise ValueError("Development population mismatch")
    elif config["split"] not in {"confirmation","test"} or overlap:
        raise ValueError("Held-out causal population must be source-disjoint from development")
    return config["split"]

def main():
    parser=argparse.ArgumentParser();parser.add_argument("--parent-run",required=True)
    parser.add_argument("--causal-freeze",type=Path,required=True)
    parser.add_argument("--resume-from");parser.add_argument("--check-only",action="store_true")
    args=parser.parse_args()
    frozen=json.loads(args.causal_freeze.read_text(encoding="utf-8"))
    parent,_,diagnostics,parent_path=read_run(args.parent_run)
    split=validate_parent(parent,frozen)
    selected,selected_metrics,_,selected_path=read_run(frozen["parent_run"])
    if sha256(selected_path/"run.json")!=frozen["parent_run_sha256"]:
        raise ValueError("Frozen causal parent changed")
    offline,_,_,offline_path=read_run(frozen["component_parent_run"])
    if sha256(offline_path/"run.json")!=frozen["component_parent_run_sha256"]:
        raise ValueError("Offline causal-transfer parent changed")
    joint=[row for row in offline["config"]["trials"] if row["trial_id"]==frozen["a5_component_trial"] and row["group"]=="A3"]
    if len(joint)!=1:raise ValueError("Missing measured joint component setting")
    from research.freeze_causal import choose
    reconstructed={"population":offline["dataset_population"],"checkpoints":offline["checkpoints"],
        "no_confirmation_or_test_used":offline["config"]["purpose"]=="development_selection",
        "selections":{"A3":{"robust":{"trial_id":joint[0]["trial_id"],"config":joint[0]["config"]}}}}
    expected,selected_scores,_,_=choose(selected,selected_metrics,reconstructed)
    if frozen["configs"]!=expected or frozen["selected_development_scores"]!=selected_scores:
        raise ValueError("Frozen causal settings differ from measured development selection")
    for name in (*SEMANTIC_SOURCES,"research/streaming.py"):
        if sha256(ROOT/name)!=frozen["source_semantic_hashes"][name]:
            raise ValueError("Frozen causal semantics changed: "+name)
    for name,digest in parent["output_sha256"].items():
        if sha256(parent_path/name)!=digest:raise ValueError("Encoder parent output changed")
    population=parent["dataset_population"];cells=parent["config"]["cells"];labels=labels_for("LLP")
    trials=[{"trial_id":name,"group":name,"config":setting|{"split":split}} for name,setting in frozen["configs"].items()]
    if set(frozen["configs"])!={"A4","A5"}:raise ValueError("Expected both causal arms")
    lookup={(r["cell_id"],r["clip_id"]):r for r in diagnostics["feature_records"]}
    expected={(c["cell_id"],r["clip_id"]) for c in cells for r in population}
    if set(lookup)!=expected or len(lookup)!=len(diagnostics["feature_records"]):
        raise ValueError("Incomplete or duplicate encoder cache index")
    inherited={}
    if split=="development":
        if selected["config"]["cells"]!=cells:raise ValueError("Inherited A4 cells differ")
        index=json.loads((selected_path/"predictions.json").read_text(encoding="utf-8"))["trial_artifacts"]
        trial_id=frozen["selected_development_scores"]["trial_id"]
        inherited={r["cell_id"]:r for r in index if r["trial_id"]==trial_id}
        if set(inherited)!={c["cell_id"] for c in cells}:raise ValueError("Missing selected A4 development results")
    config={"dataset":"LLP","split":split,"purpose":"development_diagnostic" if split=="development" else "evaluation",
        "backbone":"clip_clap","parent_run":args.parent_run,"parent_run_sha256":sha256(parent_path/"run.json"),
        "causal_freeze_sha256":sha256(args.causal_freeze),"trials":trials,"cells":cells,
        "condition_scope":parent["config"]["condition_scope"],
        "inherited_a4_parent":frozen["parent_run"] if inherited else None,
        "input_policy":"Only prefix-local arrays and shared physical availability; excludes global/refinement arrays",
        "selection":"None; frozen development scalars, no extra A5 grid"}
    resume=prepare_cell_resume(args.resume_from,config,population,parent["checkpoints"],
        expected_kind="frozen_causal_matrix",semantic_sources=SOURCES,workspace=ROOT) if args.resume_from else None
    if args.check_only:
        print(json.dumps({"valid":True,"clips":len(population),"cells":len(cells),"encoder_inference":False,
                          "copied_a4_cells":len(inherited),"resumed_cells":len(resume["completed_cells"]) if resume else 0}),flush=True)
        return
    if resume:config["resume"]={k:resume[k] for k in ("parent_run","parent_run_sha256")}
    configure()
    run_id="matrix-causal-"+split+"-"+dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%S%f")
    with RunRecord(run_id,config,population=population,checkpoints=parent["checkpoints"],seed=42,kind="frozen_causal_matrix") as run:
        rows=[];index=[];records=[]
        if resume:
            copy_completed(resume,run.path)
            rows=list(resume["progress"]["cell_metrics"]);index=list(resume["progress"]["trial_artifacts"])
            records=list(resume["feature_records"])
            write_json(run.path/"progress.json",resume["progress"]);write_json(run.path/"feature_records.json",records)
        for cell in cells:
            if resume and cell["cell_id"] in resume["completed_cells"]:continue
            new=[t for t in trials if not (inherited and t["trial_id"]=="A4")]
            predictions={t["trial_id"]:{h:[] for h in ("audio","video","combined")} for t in new}
            for row in population:
                item=lookup[(cell["cell_id"],row["clip_id"])];meta=item["features"]
                cache=(ROOT/meta["cache_path"].replace("\\","/")).resolve()
                if not cache.is_relative_to((ROOT/".cache/features").resolve()):raise ValueError("Nonlocal cache")
                digest=sha256(cache)
                if item.get("cache_sha256") and digest!=item["cache_sha256"]:
                    raise ValueError("Recorded parent cache identity changed")
                features=load_prefix(cache,meta,row,cell["corruption"])
                if meta["spec"]["labels"]!=labels or any(
                    meta["spec"]["audio_window_seconds"]!=t["config"]["audio_window_seconds"] for t in trials):
                    raise ValueError("Feature vocabulary/window mismatch")
                for trial in new:
                    events,_=predict_causal(features,labels,trial["config"])
                    for h,values in events.items():predictions[trial["trial_id"]][h].append({row["source_id"]:values})
                records.append({"cell_id":cell["cell_id"],"clip_id":row["clip_id"],"features":meta,
                    "cache_sha256":digest,"parent_cache_hash_available":bool(item.get("cache_sha256")),
                    "integrity_note":"Hash checked against parent when recorded; otherwise first durable content identity at this replay"})
            for trial in trials:
                name=trial["trial_id"];directory=run.path/"trials"/cell["cell_id"]/name
                if inherited and name=="A4":
                    entry=inherited[cell["cell_id"]];directory.mkdir(parents=True,exist_ok=True)
                    for kind in ("metrics","predictions"):
                        source=selected_path/entry[kind+"_path"]
                        if sha256(source)!=entry[kind+"_sha256"]:raise ValueError("Inherited A4 output changed")
                        shutil.copy2(source,directory/(kind+".json"))
                    metrics=json.loads((directory/"metrics.json").read_text(encoding="utf-8"))
                else:
                    metrics=evaluate_llp(predictions[name],population,labels,
                        truth_transform=lambda truth:transform_truth(truth,cell["corruption"]))
                    write_json(directory/"metrics.json",metrics);write_json(directory/"predictions.json",predictions[name])
                rows.append({"trial_id":name,"group":name,"cell_id":cell["cell_id"],"family":cell["family"],
                    "condition":cell["corruption"]["name"],"realization_seed":cell["corruption"]["realization_seed"],
                    "metrics":metrics["aggregate"],"n_clips":len(population)})
                index.append({"trial_id":name,"cell_id":cell["cell_id"],"status":"completed",
                    **{kind+suffix:value for kind in ("metrics","predictions") for suffix,value in (
                        ("_path",(directory/(kind+".json")).relative_to(run.path).as_posix()),
                        ("_sha256",sha256(directory/(kind+".json"))))}})
            write_json(run.path/"feature_records.json",records)
            write_json(run.path/"progress.json",{"completed_cells":len(index)//2,"trial_artifacts":index,"cell_metrics":rows})
            print(json.dumps({"cell":cell["cell_id"],"clips":len(population),"completed":True}),flush=True)
        run.finish(metrics={"cell_metrics":rows,"n_clips":len(population)},predictions={"trial_artifacts":index},
            diagnostics={"feature_records":records,"encoder_inference":False,"not_a_latency_benchmark":True,
                         "input_policy":config["input_policy"],"no_heldout_selection":True})
        print(json.dumps({"run_id":run_id,"status":"completed"}),flush=True)

if __name__=="__main__":main()
