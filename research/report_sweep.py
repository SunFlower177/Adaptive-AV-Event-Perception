"""Generate validation sweep tables; selected-point intervals remain exploratory."""
import argparse,csv,json
import numpy as np
from research.artifacts import ROOT,write_json
from research.compare_runs import read_run
from research.statistics import paired_bootstrap

def main():
    parser=argparse.ArgumentParser();parser.add_argument("--run-id",required=True)
    args=parser.parse_args()
    record,metrics,diagnostics,path=read_run(args.run_id)
    if record["kind"]!="validation_sweep":raise ValueError("Expected a sweep run")
    trials={row["trial_id"]:row["config"] for row in record["config"]["trials"]}
    rows=[]
    for ranking in metrics["ranking"]:
        setting=trials[ranking["trial_id"]]
        rows.append({"trial_id":ranking["trial_id"],"score_scope":setting["score_scope"],
            "alpha":setting["alpha"],"threshold_stage1":setting["threshold_stage1"],
            "threshold_stage2":setting["threshold_stage2"],
            "family_mean_type_segment":ranking["family_mean_type_segment"],
            "clean_type_segment":ranking["clean_type_segment"],
            **{"family_"+key:value for key,value in ranking["family_scores"].items()}})
    table=ROOT/"results/tables"/(args.run_id+".csv")
    with table.open("w",newline="",encoding="utf-8") as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    top={scope:next(row for row in rows if row["score_scope"]==scope) for scope in
        ("full_vocabulary","candidate_subset") if any(row["score_scope"]==scope for row in rows)}
    artifact=json.loads((path/"predictions.json").read_text(encoding="utf-8"))["trial_artifacts"]
    comparisons=[]
    if len(top)==2 and record["config"]["condition_scope"]=="clean":
        vectors={}
        for scope,selected in top.items():
            entry=next(x for x in artifact if x["trial_id"]==selected["trial_id"])
            per_clip=json.loads((path/entry["metrics_path"]).read_text(encoding="utf-8"))["per_clip"]
            vectors[scope]={row["clip_id"]:row["metrics"]["avg_type"] for row in per_clip}
        ids=sorted(vectors["full_vocabulary"])
        if set(ids)!=set(vectors["candidate_subset"]):raise ValueError("Unmatched populations")
        comparisons=[{"metric":"avg_type","contrast":"best candidate-relative minus best full-vocabulary",
            "interpretation":"Exploratory selected-on-development interval; selection uncertainty is not included",
            **paired_bootstrap([vectors["candidate_subset"][x] for x in ids],
                               [vectors["full_vocabulary"][x] for x in ids])}]
    summary={"run_id":args.run_id,"n_clips":len(record["dataset_population"]),
             "purpose":record["config"]["purpose"],"top_by_scope":top,"comparisons":comparisons,
             "frozen_final_parameters":False,"no_grid_expansion_at_boundary":True}
    write_json(ROOT/"results/processed/selection"/(args.run_id+".json"),summary)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig,axes=plt.subplots(1,2,figsize=(9,4.5),sharey=True)
    for ax,scope in zip(axes,("full_vocabulary","candidate_subset")):
        selected=[row for row in rows if row["score_scope"]==scope and row["alpha"]==.45]
        if not selected:ax.set_visible(False);continue
        grid=np.array([[next(row["family_mean_type_segment"] for row in selected
            if row["threshold_stage1"]==t1 and row["threshold_stage2"]==t2)
            for t2 in (.65,.75,.85)] for t1 in (.65,.75,.85)])
        im=ax.imshow(grid,vmin=20,vmax=60,cmap="viridis",origin="lower")
        for i in range(3):
            for j in range(3):ax.text(j,i,f"{grid[i,j]:.1f}",ha="center",va="center",color="white")
        ax.set_xticks(range(3),[".65",".75",".85"]);ax.set_yticks(range(3),[".65",".75",".85"])
        ax.set_xlabel("Verification threshold");ax.set_title(scope.replace("_"," "))
    axes[0].set_ylabel("Initial segment threshold")
    fig.colorbar(im,ax=axes.ravel().tolist(),label="Development Type@segment F1 (%)",shrink=.8)
    fig.suptitle("Equal scalar grid, fixed alpha 0.45; development evidence")
    fig.savefig(ROOT/"results/figures"/(args.run_id+".png"),dpi=170)
    fig.savefig(ROOT/"results/figures"/(args.run_id+".pdf"));plt.close(fig)
    print(json.dumps(summary),flush=True)

if __name__=="__main__":main()
