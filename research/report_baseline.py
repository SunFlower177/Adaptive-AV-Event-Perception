"""Generate the exact-population engineering baseline table and paired contrasts."""
import csv,json
from research.artifacts import ROOT,write_json
from research.compare_runs import read_run,compare

RUNS=[
 ("A0-release","a0-release-pilot-20260924T134241005265"),
 ("A0-fixed","a0-fixed-reexport-20260924T134526306346"),
 ("A0-segment full vocabulary","a0-segment-pilot-20260924T134529728638"),
 ("Candidate-relative, corrected pooling","engineering_candidate_normalization-pilot-20260924T135513471318")]
def main():
    rows=[]
    for label,run_id in RUNS:
        record,metrics,diagnostics,path=read_run(run_id)
        rows.append({"protocol":label,"run_id":run_id,"dataset":record["config"]["dataset"],
                     "purpose":record["config"].get("purpose","derived pilot"),
                     "n_clips":len(record["dataset_population"]),**metrics["aggregate"]})
    contrasts=[compare(RUNS[1][1],run_id,engineering=True) for _,run_id in RUNS[2:]]
    output={"scope":"100 frozen development clips; engineering protocols, not matched innovation contrasts",
            "rows":rows,"paired_comparisons":contrasts}
    write_json(ROOT/"results/processed/baseline_pilot_comparison.json",output)
    with (ROOT/"results/tables/baseline_pilot_comparison.csv").open("w",newline="",encoding="utf-8") as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
    fig,ax=plt.subplots(figsize=(10,4.5))
    x=np.arange(len(rows))
    for i,(key,label) in enumerate([("F_seg_a","Audio"),("F_seg_v","Visual"),("F_seg_av","Audio-visual")]):
        ax.bar(x+(i-1)*.23,[row[key] for row in rows],width=.22,label=label)
    ax.set_xticks(x,["Released export","Correct audio export","Segment / full vocab","Segment / candidate"])
    ax.set_ylabel("Original segment F1 (%)");ax.set_ylim(0,100)
    ax.set_title("Baseline engineering pilot: same 100 development clips")
    ax.legend(frameon=False)
    fig.tight_layout();fig.savefig(ROOT/"results/figures/baseline_pilot_comparison.png",dpi=170)
    fig.savefig(ROOT/"results/figures/baseline_pilot_comparison.pdf");plt.close(fig)
    print(json.dumps({"rows":rows,"contrasts":len(contrasts)}),flush=True)

if __name__=="__main__":main()
