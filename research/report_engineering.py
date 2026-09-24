"""Generate engineering tables and figures from terminal run artifacts only."""
from __future__ import annotations
import csv,json
import numpy as np
from research.artifacts import ROOT,write_json
from research.runtime import configure

def main():
    configure()
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    manifest=[json.loads(line) for line in (ROOT/"results/manifest.jsonl").read_text().splitlines()]
    rows=[];completed=[]
    for entry in manifest:
        path=ROOT/"results"/entry["path"]
        record=json.loads((path/"run.json").read_text())
        row={k:entry[k] for k in ("run_id","kind","status","runtime_seconds")}
        config=record["config"]
        row.update(variant=config.get("variant",""),clips=len(record["dataset_population"]),
                   dataset=config.get("dataset",""),split=config.get("split",""),purpose=config.get("purpose",""),
                   condition=config.get("corruption",{}).get("name","clean"),
                   realization_seed=config.get("corruption",{}).get("realization_seed",""),
                   coverage=config.get("coverage_fraction",""))
        if entry["status"]=="completed":
            metrics=json.loads((path/"metrics.json").read_text())
            row.update(metrics.get("aggregate",{}))
            completed.append((record,path,metrics))
        rows.append(row)
    tables=ROOT/"results/tables";figures=ROOT/"results/figures"
    tables.mkdir(parents=True,exist_ok=True);figures.mkdir(parents=True,exist_ok=True)
    fields=list(dict.fromkeys(key for row in rows for key in row))
    with (tables/"engineering_runs.csv").open("w",encoding="utf-8",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader();writer.writerows(rows)
    summary={"scope":"engineering evidence; smoke and synthetic results are not benchmark conclusions",
             "completed_runs":len(completed),"failed_runs":sum(r["status"]=="failed" for r in rows)}
    pilot=next(((r,p,m) for r,p,m in reversed(completed) if r["kind"]=="runtime_pilot"),None)
    if pilot:
        record,path,metrics=pilot
        summary["runtime_pilot"]={"run_id":record["run_id"],**metrics}
        seconds=metrics["fresh_clip_mean_seconds"]
        summary["feature_only_projection"]={
            "LLP_1849_clips_seconds":seconds*1849,
            "LLP_1849_times_37_feature_conditions_hours":seconds*1849*37/3600,
            "assumption":f"{record['config'].get('dataset','unknown')} clip throughput projected over 37 hypothetical feature conditions; actual deterministic/stochastic matrix differs",
            "excluded":"offline candidate interval refinement, downloads, corrupted input preparation, table generation",
            "not_full_matrix_budget":True}
        diagnostics=json.loads((path/"diagnostics.json").read_text())
        samples=[x["seconds"] for x in diagnostics["clips"] if not x["cache"]["cache_hit"]]
        fig,ax=plt.subplots(figsize=(7,4))
        ax.hist(samples,bins=20,color="#315e9f",edgecolor="white")
        ax.set(xlabel="Seconds per 10-second clip (fresh extraction)",ylabel="Clip count",
               title=f"{record['config'].get('dataset','unknown')} hardware pilot: {metrics['unique_clips']} distinct clips")
        fig.tight_layout()
        fig.savefig(figures/"runtime_pilot.png",dpi=170);fig.savefig(figures/"runtime_pilot.pdf")
        plt.close(fig)
    propagation=next(((r,p,m) for r,p,m in reversed(completed) if r["kind"]=="mechanism_synthetic"),None)
    if propagation:
        record,path,metrics=propagation
        rows=metrics["paired_comparisons"]
        with (tables/"synthetic_propagation_comparisons.csv").open("w",encoding="utf-8",newline="") as stream:
            writer=csv.DictWriter(stream,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
        diagnostics=json.loads((path/"diagnostics.json").read_text())
        conditions=record["config"]["conditions"]
        fig,axes=plt.subplots(1,3,figsize=(13,4),sharey=True)
        for ax,condition in zip(axes,conditions):
            for row in diagnostics["trajectories"]:
                if row["condition"]!=condition:continue
                difference=np.max(np.abs(np.array(row["perturbed_threshold"])-row["clean_threshold"]),axis=1)
                ax.plot(np.arange(1,len(difference)+1),difference,label=row["rule"].replace("_"," "),linewidth=1.7)
            ax.axvspan(4,5 if condition=="score_burst" else 4.15,color="gray",alpha=.15)
            ax.set_title(condition.replace("_"," "))
            ax.set_xlabel("Emission index")
        axes[0].set_ylabel("Maximum threshold displacement")
        handles,labels=axes[0].get_legend_handles_labels()
        fig.legend(handles,labels,loc="upper center",ncol=4,frameon=False)
        fig.suptitle("Synthetic counterfactual, seed 0; not an accuracy benchmark",y=.91,fontsize=10)
        fig.tight_layout(rect=(0,0,1,.85))
        fig.savefig(figures/"synthetic_propagation.png",dpi=170);fig.savefig(figures/"synthetic_propagation.pdf")
        plt.close(fig)
        summary["synthetic_propagation"]={"run_id":record["run_id"],
             "comparisons_csv":"results/tables/synthetic_propagation_comparisons.csv",
             "limitation":"binary-history immunity is structural; interpret alongside separately recorded real raw-burst diagnostics and pending task-level robustness"}
    write_json(ROOT/"results/processed/engineering_summary.json",summary)
    print(json.dumps(summary),flush=True)

if __name__=="__main__":main()
