"""Post-hoc LLP diagnostics with strict event matching and explicit failure selection."""
from __future__ import annotations
import argparse,csv,json
import numpy as np
from research.artifacts import ROOT,sha256,write_json
from research.compare_runs import read_run
from research.corruptions import specification,transform_truth
from research.evaluate import events_to_array,llp_ground_truth
from research.evaluate_ave import event_counts,f1_counts
from research.populations import labels_for
from research.temporal import contiguous_events

HEADS=("audio","video","combined")
def diagnose_dense(predicted,truth):
    if predicted.shape!=truth.shape or predicted.ndim!=2:raise ValueError("Expected matching C by T arrays")
    p,y=predicted.astype(bool),truth.astype(bool)
    segment=np.stack(((p&y).sum(axis=1),(p&~y).sum(axis=1),(~p&y).sum(axis=1)),axis=1)
    events=np.stack([event_counts(p[c:c+1],y[c:c+1]) for c in range(len(p))])
    durations=[]
    for c in range(len(y)):
        for target in contiguous_events(y[c,:,None],["event"]):
            start,end=target["start"],target["end"];length=end-start
            durations.append({"class_index":c,"start":start,"end":end,"length":length,
                "bucket":"1" if length==1 else "2-4" if length<=4 else "5-10",
                "true_bin_recall":float(p[c,start:end].mean())})
    return segment,events,durations

def main():
    parser=argparse.ArgumentParser();parser.add_argument("--run-id",required=True)
    parser.add_argument("--trial-id",help="Select one saved trial from a completed matrix/search")
    parser.add_argument("--cell-id",help="Select its exact saved corruption realization")
    parser.add_argument("--plot-cases",type=int,default=3)
    args=parser.parse_args()
    if not 0<=args.plot_cases<=10:raise ValueError("Expected at most ten diagnostic figures")
    record,_,_,path=read_run(args.run_id)
    if record["config"]["dataset"]!="LLP":raise ValueError("This diagnostic requires LLP unimodal annotations")
    predictions_path=path/"predictions.json"
    predictions=json.loads(predictions_path.read_text(encoding="utf-8"))
    output_id=args.run_id;selection=None
    if args.trial_id or args.cell_id:
        if not args.trial_id or not args.cell_id:raise ValueError("Trial and cell must be specified together")
        entries=[r for r in predictions["trial_artifacts"] if (r["trial_id"],r["cell_id"])==(args.trial_id,args.cell_id)]
        if len(entries)!=1:raise ValueError("Missing or duplicate selected trial/cell")
        entry=entries[0];predictions_path=(path/entry["predictions_path"]).resolve()
        if not predictions_path.is_relative_to(path.resolve()) or sha256(predictions_path)!=entry["predictions_sha256"]:
            raise ValueError("Selected prediction artifact identity changed")
        trials=[r for r in record["config"]["trials"] if r["trial_id"]==args.trial_id]
        cells=[r for r in record["config"]["cells"] if r["cell_id"]==args.cell_id]
        if len(trials)!=1 or len(cells)!=1:raise ValueError("Missing trial/cell configuration")
        record=dict(record)|{"config":record["config"]|trials[0]["config"]|{"corruption":cells[0]["corruption"]}}
        predictions=json.loads(predictions_path.read_text(encoding="utf-8"))
        selection={"trial_id":args.trial_id,"cell_id":args.cell_id}
        output_id+="-"+args.cell_id+"-"+args.trial_id
    if set(predictions)!=set(HEADS):raise ValueError("Select a single trial/cell for a matrix diagnostic")
    by_head={h:{k:v for item in predictions[h] for k,v in item.items()} for h in HEADS}
    population=record["dataset_population"];labels=labels_for("LLP")
    expected={r["source_id"] for r in population}
    if any(set(values)!=expected or len(predictions[h])!=len(expected) for h,values in by_head.items()) or len(expected)!=len(population):
        raise ValueError("Source/population mismatch or repeated source IDs")
    spec=record["config"].get("corruption",specification("clean",13))
    total={h:{"segment":np.zeros((len(labels),3),dtype=int),"event":np.zeros((len(labels),3),dtype=int)} for h in HEADS}
    per_clip=[];durations=[];dense={}
    for row in population:
        truth=transform_truth(llp_ground_truth(row["clip_id"],labels),spec)
        dense[row["clip_id"]]={"truth":truth,"predicted":[]}
        for h,y in zip(HEADS,truth):
            p=events_to_array(by_head[h][row["source_id"]],labels)
            dense[row["clip_id"]]["predicted"].append(p)
            segment,event,targets=diagnose_dense(p,y)
            total[h]["segment"]+=segment;total[h]["event"]+=event
            support=int(y.sum());counts=segment.sum(axis=0)
            per_clip.append({"clip_id":row["clip_id"],"source_id":row["source_id"],"head":h,
                "segment_f1_micro_within_clip":100*f1_counts(counts),
                "strict_event_f1_micro_within_clip":100*f1_counts(event.sum(axis=0)),
                "true_positive_bins":int(counts[0]),"false_positive_bins":int(counts[1]),
                "false_negative_bins":int(counts[2]),"target_positive_bins":support})
            durations.extend({"clip_id":row["clip_id"],"head":h,**target} for target in targets)
    per_class=[];aggregate={}
    for h,levels in total.items():
        aggregate[h]={}
        for level,counts in levels.items():
            aggregate[h][level+"_f1_micro_dataset"]=100*f1_counts(counts.sum(axis=0))
            active=counts.sum(axis=1)>0
            aggregate[h][level+"_f1_macro_active_class"]=float(np.mean([100*f1_counts(v) for v in counts[active]])) if active.any() else None
            for label,count in zip(labels,counts):
                tp,fp,fn=map(int,count)
                per_class.append({"head":h,"level":level,"label":label,"tp":tp,"fp":fp,"fn":fn,
                    "target_support":tp+fn,"f1":100*f1_counts(count) if tp+fp+fn else None,
                    "recall":tp/(tp+fn) if tp+fn else None})
    duration_summary=[]
    for h in HEADS:
        for bucket in ("1","2-4","5-10"):
            values=[r["true_bin_recall"] for r in durations if r["head"]==h and r["bucket"]==bucket]
            duration_summary.append({"head":h,"duration_seconds":bucket,"n_target_events":len(values),
                                     "mean_event_true_bin_recall":float(np.mean(values)) if values else None})
    # Worst joint-event F1 among clips with a joint target; deterministic clip-ID ties.
    candidates=[r for r in per_clip if r["head"]=="combined" and r["target_positive_bins"]>0]
    candidates.sort(key=lambda r:(r["strict_event_f1_micro_within_clip"],-r["false_negative_bins"],r["clip_id"]))
    selected=candidates[:args.plot_cases]
    directory=ROOT/"results/processed/failures";directory.mkdir(parents=True,exist_ok=True)
    figures=ROOT/"results/figures/failures"/output_id;figures.mkdir(parents=True,exist_ok=True)
    report={"parent_run":args.run_id,"parent_run_sha256":sha256(path/"run.json"),
        "predictions_sha256":sha256(predictions_path),"matrix_selection":selection,"dataset":"LLP","split":record["config"].get("split"),
        "purpose":record["config"].get("purpose"),"corruption":spec,"n_clips":len(population),
        "annotation_sha256":{h:sha256(ROOT/f"data/AVVP/AVVP_eval_{h}.csv") for h in ("audio","visual")},
        "definitions":{"segment":"Pooled binary counts; differs from original per-video class-macro LLP metrics",
            "event":"Class-conditional one-to-one maximum-cardinality matching at temporal IoU >= 0.5",
            "empty":"Empty micro detection/target pair scores one; inactive classes excluded from class macro",
            "duration":"Mean fraction of target-event bins detected, not event detection recall",
            "figure_selection":"Worst strict joint-event F1 among nonempty joint targets, then more FN bins, then clip ID",
            "interpretation":"Descriptive post-hoc failures; examples are selected and do not estimate population frequency"},
        "aggregate":aggregate,"per_class":per_class,"per_clip":per_clip,"duration_summary":duration_summary,
        "target_event_recall_records":durations,"selected_cases":selected}
    if selected:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        from matplotlib.colors import ListedColormap,BoundaryNorm
        from matplotlib.patches import Patch
        colors=["#fafafa","#4875a8","#d88a30","#b64258"]
        for case in selected:
            item=dense[case["clip_id"]]
            active=np.flatnonzero(np.any(np.stack(item["truth"]+tuple(item["predicted"])),axis=(0,2)))
            fig,axes=plt.subplots(1,3,figsize=(11,max(3.5,.35*len(active)+1.8)),sharey=True)
            for ax,h,p,y in zip(axes,HEADS,item["predicted"],item["truth"]):
                code=np.where(p&y,1,np.where(y,2,np.where(p,3,0)))
                ax.imshow(code[active],cmap=ListedColormap(colors),norm=BoundaryNorm([-.5,.5,1.5,2.5,3.5],4),aspect="auto")
                ax.set_xticks(range(10),[str(i) for i in range(1,11)])
                ax.set_yticks(range(len(active)),[labels[c].replace("_"," ") for c in active])
                ax.set_xlabel("One-second segment");ax.set_title(h)
            fig.suptitle(case["clip_id"]+" | selected development failure" if record["config"].get("split")=="development"
                         else case["clip_id"]+" | selected failure")
            fig.legend([Patch(facecolor=c) for c in colors[1:]],["Detected target","Missed target","False positive"],
                       loc="lower center",ncol=3,frameon=False)
            fig.tight_layout(rect=(0,.09,1,.94))
            stem=figures/case["clip_id"]
            fig.savefig(stem.with_suffix(".png"),dpi=170);fig.savefig(stem.with_suffix(".pdf"));plt.close(fig)
    for name,rows in (("per_class",per_class),("per_clip",per_clip),("duration",duration_summary)):
        target=ROOT/"results/tables"/(output_id+"-diagnostic-"+name+".csv")
        with target.open("w",newline="",encoding="utf-8") as output:
            writer=csv.DictWriter(output,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    write_json(directory/(output_id+".json"),report)
    print(json.dumps({"parent_run":args.run_id,"n_clips":len(population),"aggregate":aggregate,
                      "selected_cases":[row["clip_id"] for row in selected]}),flush=True)

if __name__=="__main__":main()
