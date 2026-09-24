"""Summarize fixed-candidate real counterfactuals without conflating stability and accuracy."""
from __future__ import annotations
import argparse,csv,json
from collections import defaultdict
import numpy as np
from research.artifacts import ROOT,write_json,sha256
from research.compare_runs import read_run
from research.statistics import paired_bootstrap

def summary(run_id):
    record,metrics,diagnostics,path=read_run(run_id)
    if not record["kind"].startswith("mechanism_real"):raise ValueError("Expected a real counterfactual run")
    predictions=json.loads((path/"predictions.json").read_text())
    grouped=defaultdict(dict);per_clip=[]
    for row in metrics["per_clip_condition"]:
        key=row["clip_id"]+"/"+row["rule"]+"/"+row["condition"]
        prediction=predictions[key]
        clean=np.array(prediction["clean"],dtype=bool);truth=np.array(prediction["truth"],dtype=bool)
        tp=int((clean&truth).sum());fp=int((clean&~truth).sum());fn=int((~clean&truth).sum())
        clean_stats={"clean_positive_bins":int(clean.sum()),"positive_target_bins":int(truth.sum()),
            "clean_conditional_f1":2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else 1.,
            "clean_conditional_recall":tp/(tp+fn) if tp+fn else None}
        expanded=row|clean_stats
        grouped[(row["condition"],row["rule"])][row["clip_id"]]=expanded
        per_clip.append(expanded)
    rows=[];comparisons=[]
    keys=["future_decision_changes","future_fp_delta","future_fn_delta","max_threshold_displacement",
          "threshold_displacement_auc","recovery_censored","clean_positive_bins","positive_target_bins",
          "clean_conditional_f1","clean_conditional_recall"]
    for (condition,rule),clips in sorted(grouped.items()):
        result={"condition":condition,"rule":rule,"n_clips":len(clips)}
        for key in keys:
            values=[row[key] for row in clips.values() if row[key] is not None]
            result[key]=float(np.mean(values)) if values else None
        rows.append(result)
        if rule=="original":continue
        base=grouped[(condition,"original")]
        ids=sorted(clips.keys()&base.keys())
        for key in ("future_decision_changes","future_fp_delta","future_fn_delta",
                    "max_threshold_displacement","threshold_displacement_auc","clean_conditional_f1"):
            comparisons.append({"condition":condition,"candidate":rule,"reference":"original",
                "metric":key,**paired_bootstrap([clips[x][key] for x in ids],[base[x][key] for x in ids])})
    result={"run_id":run_id,"run_sha256":sha256(path/"run.json"),"source_config":record["config"],
       "interpretation":"Exploratory development diagnostics with clean oracle candidates; not a deployment comparison",
       "limits":["Single realization unless repeated in distinct runs",
                 "Recovery is censored at the available suffix; censored clips are not assigned finite recovery",
                 "History-entry immunity is structural for bounded state",
                 "Conditional clean F1/recall excludes categories absent from clean candidate masks",
                 "A smaller propagation effect can reflect conservative detection; full task robustness remains required"],
       "summary":rows,"paired_comparisons":comparisons}
    output=ROOT/"results/processed/mechanism"/(run_id+"-summary.json")
    write_json(output,result)
    for name,values in (("summary",rows),("paired",comparisons),("per_clip",per_clip)):
        table=ROOT/"results/tables"/(run_id+"-"+name+".csv")
        table.parent.mkdir(parents=True,exist_ok=True)
        with table.open("w",newline="",encoding="utf-8") as stream:
            writer=csv.DictWriter(stream,fieldnames=list(values[0]));writer.writeheader();writer.writerows(values)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig,axes=plt.subplots(1,3,figsize=(13,4))
    conditions=["noise_0db","blur_severe"]
    rules=["original","safeguarded_bbse","bounded","oracle_clean_history"]
    for index,rule in enumerate(rules):
        selected=[next(row for row in rows if row["rule"]==rule and row["condition"]==c) for c in conditions]
        x=np.arange(2)+(index-1.5)*.2
        for ax,key in zip(axes,["future_decision_changes","threshold_displacement_auc","clean_conditional_recall"]):
            ax.bar(x,[row[key] for row in selected],width=.19,label=rule.replace("_"," "))
    for ax,title in zip(axes,["Future decision changes","Threshold displacement area","Clean recall (candidate-conditional)"]):
        ax.set_xticks([0,1],["0 dB noise","Severe blur"]);ax.set_title(title,fontsize=10)
    axes[-1].set_ylim(0,1)
    handles,labels=axes[0].get_legend_handles_labels()
    fig.legend(handles,labels,loc="upper center",ncol=4,frameon=False)
    fig.suptitle("Development mechanism diagnostic: raw burst, fixed clean candidates",y=.90,fontsize=10)
    fig.tight_layout(rect=(0,0,1,.84))
    directory=ROOT/"results/figures";directory.mkdir(parents=True,exist_ok=True)
    fig.savefig(directory/(run_id+".png"),dpi=170);fig.savefig(directory/(run_id+".pdf"))
    plt.close(fig)
    return result

def main():
    parser=argparse.ArgumentParser();parser.add_argument("--run-id",required=True)
    args=parser.parse_args();result=summary(args.run_id)
    print(json.dumps({"run_id":args.run_id,"summary":result["summary"]}),flush=True)

if __name__=="__main__":main()
