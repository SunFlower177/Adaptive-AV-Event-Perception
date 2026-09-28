"""Tables, paired intervals and curves from a completed frozen evaluation matrix."""
from __future__ import annotations
import argparse,csv,json
from pathlib import Path
import numpy as np
from research.artifacts import ROOT,sha256,write_json
from research.compare_runs import read_run
from research.check_integrity import verify_child_artifacts
from research.sweep_resume import validate_cell_index
from research.robust_statistics import family_vectors
from research.statistics import paired_bootstrap
from research.simultaneous_statistics import simultaneous_mean_intervals

def primary_contrasts(groups,best_individual):
    if best_individual not in {"A1","A2"}:raise ValueError("A3 reference must be selected on development")
    planned=[("A0-segment","A1"),("A0-segment","A2"),("control_static_threshold","A2"),
             ("control_safeguarded_bbse","A2"),(best_individual,"A3")]
    return [(reference,candidate) for reference,candidate in planned if {reference,candidate}<=set(groups)]

def load_vectors(path,index,cells,trials,expected_sources=None,selected_ids=None,cell_values=None,primary_metric=None):
    all_rows={}
    for entry in index:
        item=json.loads((path/entry["metrics_path"]).read_text(encoding="utf-8"))
        if expected_sources is not None and {r["clip_id"]:r["source_id"] for r in item["per_clip"]}!=expected_sources:
            raise ValueError("Per-video source identities differ from the run population")
        if selected_ids is not None:
            item["per_clip"]=[row for row in item["per_clip"] if row["clip_id"] in selected_ids]
        if cell_values is not None:
            cell_values[(entry["trial_id"],entry["cell_id"])]=float(np.mean(
                [row["metrics"][primary_metric] for row in item["per_clip"]]))
        all_rows.setdefault(entry["trial_id"],[]).append({"cell_id":entry["cell_id"],"per_clip":item["per_clip"]})
    names=set(trials)
    if set(all_rows)!=names:raise ValueError("Missing or unexpected evaluation methods")
    first=next(iter(all_rows.values()))[0]["per_clip"][0]
    metric_names=sorted(first["metrics"])
    vectors={}
    identities=None
    for name,rows in all_rows.items():
        for row in rows:
            if any(set(x["metrics"])!=set(metric_names) for x in row["per_clip"]):
                raise ValueError("Per-video metric definitions differ")
        vectors[name]={}
        for metric in metric_names:
            ids,values=family_vectors(rows,cells,metric)
            if identities is None:identities=ids
            if ids!=identities:raise ValueError("Unmatched comparison videos")
            vectors[name][metric]=values
    return identities,metric_names,vectors

def main():
    parser=argparse.ArgumentParser();parser.add_argument("--run-id",required=True)
    parser.add_argument("--population-filter",type=Path,
                        help="Subset ID list already archived at the evaluated run's start; no model rerun")
    args=parser.parse_args()
    record,metrics,_,path=read_run(args.run_id);config=record["config"]
    if record["kind"]!="frozen_evaluation_matrix" or config["purpose"]!="evaluation":
        raise ValueError("Requires a completed frozen evaluation matrix")
    for name,digest in record["output_sha256"].items():
        if sha256(path/name)!=digest:raise ValueError("Output identity changed")
    index=json.loads((path/"predictions.json").read_text(encoding="utf-8"))["trial_artifacts"]
    validate_cell_index({"trial_artifacts":index,"cell_metrics":metrics["cell_metrics"],
                         "completed_cells":len(config["cells"])},config["trials"],config["cells"])
    _,errors=verify_child_artifacts(path,{"trial_artifacts":index})
    if errors:raise ValueError(errors)
    trials={t["trial_id"]:t for t in config["trials"]}
    selected_ids=None;filter_record=None;output_id=args.run_id
    if args.population_filter:
        relative=args.population_filter.resolve().relative_to(ROOT.resolve()).as_posix()
        digest=sha256(args.population_filter)
        if record["source_snapshot"]["files"].get(relative)!=digest:
            raise ValueError("Sensitivity subset must be frozen before the source evaluation starts")
        selected=json.loads(args.population_filter.read_text(encoding="utf-8"))
        if len(selected)!=len(set(selected)) or not selected or not set(selected)<={r["clip_id"] for r in record["dataset_population"]}:
            raise ValueError("Invalid sensitivity population")
        selected_ids=set(selected);filter_record={"path":relative,"sha256":digest}
        output_id+="-subset-"+digest[:12]
    primary="avg_type" if config["dataset"]=="LLP" else "combined_canonical_accuracy"
    cell_values={}
    ids,metric_names,vectors=load_vectors(path,index,config["cells"],trials,
        {r["clip_id"]:r["source_id"] for r in record["dataset_population"]},
        selected_ids,cell_values,primary)
    expected_ids=selected_ids if selected_ids is not None else {r["clip_id"] for r in record["dataset_population"]}
    if set(ids)!=expected_ids:
        raise ValueError("Metrics differ from the recorded population")
    primary="avg_type" if config["dataset"]=="LLP" else "combined_canonical_accuracy"
    planned=primary_contrasts(trials,config["a3_confirmatory_reference"])
    pairs=list(planned)
    for pair in (("A0-segment","A3"),("A1","A3"),("A2","A3"),("engineering_candidate_normalization","A3")):
        if pair not in pairs and set(pair)<=set(trials):pairs.append(pair)
    scores=[{"group":group,"family":family,"metric":metric,"mean":float(value.mean()),"n_clips":len(ids)}
            for group,by_metric in vectors.items() for metric,by_family in by_metric.items()
            for family,value in by_family.items()]
    comparisons=[]
    for reference,candidate in pairs:
        for metric in metric_names:
            families=vectors[reference][metric] if metric==primary else {
                key:value for key,value in vectors[reference][metric].items() if key in {"clean","family_mean"}}
            for family in families:
                comparisons.append({"reference":reference,"candidate":candidate,"metric":metric,"family":family,
                    "primary_contrast":(reference,candidate) in planned and metric==primary and family=="family_mean",
                    **paired_bootstrap(vectors[candidate][metric][family],vectors[reference][metric][family])})
    simultaneous=None
    if planned:
        differences=np.column_stack([vectors[candidate][primary]["family_mean"]-
                                     vectors[reference][primary]["family_mean"] for reference,candidate in planned])
        simultaneous=simultaneous_mean_intervals(differences)
        simultaneous["contrasts"]=[{"reference":reference,"candidate":candidate,**row}
            for (reference,candidate),row in zip(planned,simultaneous["contrasts"])]
    report={"parent_run":args.run_id,"parent_run_sha256":sha256(path/"run.json"),
        "component_freeze_sha256":config["component_freeze_sha256"],"dataset":config["dataset"],
        "split":config["split"],"condition_scope":config["condition_scope"],"backbone":config["backbone"],
        "n_clips":len(ids),"source_population_size":len(record["dataset_population"]),
        "population_filter":filter_record,"primary_metric":primary,"scores":scores,"paired_comparisons":comparisons,
        "simultaneous_primary_family_mean":simultaneous,"no_result_based_selection":True,
        "interpretation":"Pointwise paired intervals except the explicitly labeled simultaneous primary family; no p-values",
        "development_source_overlap":config.get("development_source_overlap",[]),
        "notes":["Realizations and conditions are averaged within video before resampling",
                 "Intervals condition on the declared noise assets, severity grid and realization seeds",
                 "Empty-event conventions follow each named metric implementation",
                 "Original per-video metrics are averaged per cell; dataset-pooled counts and metrics require separate saved-prediction diagnostics",
                 "Clean-only/representative conditions cannot establish full-matrix robustness",
                 "An AVE development-source overlap limits independence of transfer evidence"]}
    target=ROOT/"results/processed/evaluation"/(output_id+".json");write_json(target,report)
    tables={"scores":scores,"paired":comparisons}
    if simultaneous:tables["simultaneous"]=simultaneous["contrasts"]
    for suffix,rows in tables.items():
        if not rows:continue
        output=ROOT/"results/tables"/(output_id+"-"+suffix+".csv");output.parent.mkdir(parents=True,exist_ok=True)
        with output.open("w",encoding="utf-8",newline="") as stream:
            writer=csv.DictWriter(stream,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    families=list(dict.fromkeys(c["family"] for c in config["cells"]))
    fig,axes=plt.subplots((len(families)+3)//4,min(4,len(families)),
                          figsize=(4*min(4,len(families)),3.6*((len(families)+3)//4)),squeeze=False)
    selected=[g for g in ("A0-segment","engineering_candidate_normalization","A1","A2","A3") if g in trials]
    for ax,family in zip(axes.flat,families):
        conditions=list(dict.fromkeys(c["corruption"]["name"] for c in config["cells"] if c["family"]==family))
        for group in selected:
            values=[np.mean([cell_values[(group,c["cell_id"])] for c in config["cells"]
                if c["corruption"]["name"]==condition]) for condition in conditions]
            ax.plot(range(len(conditions)),values,marker="o",label=group)
        ax.set_xticks(range(len(conditions)),[c.replace("_","\n") for c in conditions],fontsize=8)
        ax.set_title(family.replace("_"," "));ax.set_ylabel("Type@segment F1 (%)" if primary=="avg_type" else "Canonical accuracy (%)");ax.set_ylim(0,100);ax.grid(alpha=.2)
    for ax in list(axes.flat)[len(families):]:ax.set_visible(False)
    handles,labels=axes.flat[0].get_legend_handles_labels()
    labels=["Candidate normalization" if name=="engineering_candidate_normalization" else name for name in labels]
    fig.legend(handles,labels,loc="upper center",bbox_to_anchor=(.5,.95),
               ncol=min(len(labels),5),fontsize=9)
    population_label=" (n="+str(len(ids))+("; frozen subset" if filter_record else "")+")"
    fig.suptitle(config["dataset"]+" "+config["split"]+population_label+": frozen development settings",y=.995)
    fig.tight_layout(rect=(0,0,1,.89))
    directory=ROOT/"results/figures";directory.mkdir(parents=True,exist_ok=True)
    for extension in ("png","pdf"):fig.savefig(directory/(output_id+"-conditions."+extension),dpi=180,bbox_inches="tight")
    plt.close(fig)
    print(json.dumps({"report":str(target),"n_clips":len(ids),"primary_contrasts":len(planned),
                      "simultaneous_primary":simultaneous}),flush=True)

if __name__=="__main__":main()
