"""Compare saved final decisions; no encoder or detector rerun."""
from __future__ import annotations
import argparse,csv,json
import numpy as np
from research.artifacts import ROOT,sha256,write_json
from research.compare_runs import read_run
from research.corruptions import transform_truth
from research.evaluate import events_to_array,llp_ground_truth
from research.populations import labels_for

HEADS=("audio","video","combined")
METRICS=dict(zip(HEADS,("F_seg_a","F_seg_v","F_seg_av")))

def changed_counts(reference,candidate,truth):
    a,b,y=(np.asarray(x,dtype=bool) for x in (reference,candidate,truth))
    if a.shape!=b.shape or a.shape!=y.shape or a.ndim!=2:raise ValueError("Unmatched decision arrays")
    counts={"class_bins":a.size,"target_bins":int(y.sum()),"changed_bins":int((a!=b).sum()),
        "gained_tp":int((~a&b&y).sum()),"lost_tp":int((a&~b&y).sum()),
        "added_fp":int((~a&b&~y).sum()),"removed_fp":int((a&~b&~y).sum())}
    assert counts["changed_bins"]==sum(counts[k] for k in ("gained_tp","lost_tp","added_fp","removed_fp"))
    return counts

def load_pair(path,entries,expected):
    output={}
    for name,entry in entries.items():
        loaded={}
        for kind in ("metrics","predictions"):
            target=(path/entry[kind+"_path"]).resolve()
            if not target.is_relative_to(path.resolve()) or sha256(target)!=entry[kind+"_sha256"]:
                raise ValueError("Saved artifact changed")
            loaded[kind]=json.loads(target.read_text(encoding="utf-8"))
        metrics={r["clip_id"]:r for r in loaded["metrics"]["per_clip"]}
        if len(metrics)!=len(loaded["metrics"]["per_clip"]) or {k:r["source_id"] for k,r in metrics.items()}!=expected:
            raise ValueError("Unmatched metric population")
        predictions={}
        for h in HEADS:
            rows=loaded["predictions"][h];values={k:v for row in rows for k,v in row.items()}
            if len(rows)!=len(expected) or set(values)!=set(expected.values()):raise ValueError("Unmatched prediction population")
            predictions[h]=values
        output[name]=(predictions,metrics)
    return output

def plot_case(output,record,labels,truth,reference,candidate,row):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import ListedColormap,BoundaryNorm
    # 0 TN, 1 TP, 2 FP, 3 FN, shared scale for both methods.
    colors=ListedColormap(["#f3f3f3","#368b72","#9865a8","#d79935"])
    norm=BoundaryNorm([-.5,.5,1.5,2.5,3.5],colors.N)
    fig,axes=plt.subplots(1,2,figsize=(11,7.5),sharey=True)
    for ax,p,title in zip(axes,(reference,candidate),(record["reference"],record["candidate"])):
        codes=np.zeros_like(truth,dtype=int);codes[p&truth]=1;codes[p&~truth]=2;codes[~p&truth]=3
        im=ax.imshow(codes,aspect="auto",cmap=colors,norm=norm,interpolation="nearest")
        ax.set_title(title,fontsize=10);ax.set_xlabel("Source one-second bin")
        ax.set_xticks(range(10));ax.set_yticks(range(len(labels)),labels,fontsize=8)
    cax=fig.add_axes([.915,.2,.017,.58])
    fig.colorbar(im,cax=cax,ticks=range(4)).ax.set_yticklabels(["TN","TP","FP","FN"])
    fig.suptitle(record["split"]+" / "+record["cell_id"]+" / "+row["clip_id"]+
        "\nJoint-head original segment F1 difference: "+f'{row["candidate_minus_reference_f1"]:+.3f} pp',fontsize=11)
    fig.subplots_adjust(left=.27,right=.89,top=.9,bottom=.08,wspace=.09)
    outputs=[]
    for ext in ("png","pdf"):
        target=output.with_suffix("."+ext);fig.savefig(target,dpi=170,bbox_inches="tight")
        outputs.append(target.relative_to(ROOT).as_posix())
    plt.close(fig)
    return outputs

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--run-id",required=True);parser.add_argument("--reference",required=True)
    parser.add_argument("--candidate",required=True)
    parser.add_argument("--plot-cell",default="clean-seed13")
    parser.add_argument("--plot-per-direction",type=int,default=1)
    args=parser.parse_args()
    if args.reference==args.candidate or not 0<=args.plot_per_direction<=3:raise ValueError("Distinct trials and 0..3 plots required")
    run,_,_,path=read_run(args.run_id)
    if run["config"]["dataset"]!="LLP" or run["kind"] not in {"component_validation_sweep","frozen_evaluation_matrix","frozen_causal_matrix"}:
        raise ValueError("Requires a completed LLP matrix")
    for name,digest in run["output_sha256"].items():
        if sha256(path/name)!=digest:raise ValueError("Parent output changed")
    index=json.loads((path/"predictions.json").read_text(encoding="utf-8"))["trial_artifacts"]
    trials={r["trial_id"]:r for r in run["config"]["trials"]}
    if not {args.reference,args.candidate}<=trials.keys():raise ValueError("Unknown trial")
    population=run["dataset_population"];expected={r["clip_id"]:r["source_id"] for r in population}
    if len(set(expected.values()))!=len(population):raise ValueError("Repeated source IDs need clustered handling")
    labels=labels_for("LLP");per_clip=[];summaries=[];plot_inputs={};child_hashes={}
    for cell in run["config"]["cells"]:
        entries={}
        for name in (args.reference,args.candidate):
            matches=[r for r in index if r["trial_id"]==name and r["cell_id"]==cell["cell_id"]]
            if len(matches)!=1:raise ValueError("Incomplete or duplicate comparison cell")
            entries[name]=matches[0]
            for kind in ("predictions","metrics"):child_hashes[matches[0][kind+"_path"]]=matches[0][kind+"_sha256"]
        pairs=load_pair(path,entries,expected);rows=[]
        for item in population:
            truth=transform_truth(llp_ground_truth(item["clip_id"],labels),cell["corruption"])
            for head,y in zip(HEADS,truth):
                ref=events_to_array(pairs[args.reference][0][head][item["source_id"]],labels).astype(bool)
                cand=events_to_array(pairs[args.candidate][0][head][item["source_id"]],labels).astype(bool)
                delta=pairs[args.candidate][1][item["clip_id"]]["metrics"][METRICS[head]]-pairs[args.reference][1][item["clip_id"]]["metrics"][METRICS[head]]
                rows.append({"cell_id":cell["cell_id"],"clip_id":item["clip_id"],"head":head,
                    **changed_counts(ref,cand,y),"candidate_minus_reference_f1":delta})
                if cell["cell_id"]==args.plot_cell and head=="combined":
                    plot_inputs[item["clip_id"]]=(y.astype(bool),ref,cand)
        per_clip.extend(rows)
        for head in HEADS:
            selected=[r for r in rows if r["head"]==head]
            keys=("class_bins","target_bins","changed_bins","gained_tp","lost_tp","added_fp","removed_fp")
            summaries.append({"cell_id":cell["cell_id"],"head":head,"n_clips":len(selected),
                "changed_clips":sum(r["changed_bins"]>0 for r in selected),
                **{k:sum(r[k] for r in selected) for k in keys},
                "mean_candidate_minus_reference_f1":float(np.mean([r["candidate_minus_reference_f1"] for r in selected]))})
    name=args.run_id+"-compare-"+args.candidate+"-vs-"+args.reference
    chosen=[];figure_files=[]
    if args.plot_per_direction:
        candidates=[r for r in per_clip if r["cell_id"]==args.plot_cell and r["head"]=="combined" and r["target_bins"]>0]
        if not candidates:raise ValueError("No eligible plot condition")
        directory=ROOT/"results/figures/failures"/name;directory.mkdir(parents=True,exist_ok=True)
        for direction,sign in (("decline",1),("improvement",-1)):
            ordered=sorted([r for r in candidates if sign*r["candidate_minus_reference_f1"]<0],
                key=lambda r:(sign*r["candidate_minus_reference_f1"],r["clip_id"]))[:args.plot_per_direction]
            for row in ordered:
                context={"split":run["config"]["split"],"cell_id":args.plot_cell,"reference":args.reference,"candidate":args.candidate}
                figure_files+=plot_case(directory/(args.plot_cell+"-"+direction+"-"+row["clip_id"]),context,labels,
                                        *plot_inputs[row["clip_id"]],row)
                chosen.append({"direction":direction,**row})
    report={"parent_run":args.run_id,"parent_run_sha256":sha256(path/"run.json"),
        "reference":args.reference,"candidate":args.candidate,"split":run["config"]["split"],
        "n_clips":len(population),"summary":summaries,"per_clip":per_clip,"selected_cases":chosen,
        "figure_files":figure_files,"child_sha256":child_hashes,
        "interpretation":"Descriptive paired final-decision changes; cells/seeds are repeated observations, not independent videos",
        "selection":"Largest positive and negative saved joint-head F1 differences at specified cell, nonempty joint targets, clip-ID tie breaks",
        "metric_note":"Counts pool all supplied classes; the original F1 uses its separate active-class/per-video aggregation",
        "encoder_or_detector_inference":False}
    write_json(ROOT/"results/processed/failures"/(name+".json"),report)
    for suffix,rows in (("summary",summaries),("per-clip",per_clip)):
        with (ROOT/"results/tables"/(name+"-"+suffix+".csv")).open("w",encoding="utf-8",newline="") as stream:
            writer=csv.DictWriter(stream,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    print(json.dumps({"report":name,"selected_cases":chosen,"clean":[r for r in summaries if r["cell_id"]=="clean-seed13"]}),flush=True)
if __name__=="__main__":main()
