"""Plot the saved, input-restored mechanism audit; no inference or parameter selection."""
import argparse,json
from pathlib import Path
import numpy as np
from research.artifacts import ROOT,sha256,write_json
from research.statistics import paired_bootstrap

def main():
    parser=argparse.ArgumentParser();parser.add_argument("--audit",type=Path,required=True);args=parser.parse_args()
    report=json.loads(args.audit.read_text(encoding="utf-8"))
    for key in ("parent_run","static_run"):
        if sha256(ROOT/"results/raw"/report[key]/"run.json")!=report[key+"_sha256"]:
            raise ValueError("Audit source run identity changed")
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    rules=("original","safeguarded_bbse","oracle_clean_history","bounded","static")
    titles=("Original","Safeguarded","Oracle clean history","Bounded","Static")
    colors=("#555555","#888888","#8c6bb1","#2171b5","#d95f0e")
    fig,axes=plt.subplots(2,2,figsize=(9,5.5),sharey=True)
    summaries=[]
    for i,condition in enumerate(("noise_0db","blur_severe")):
        for j,metric in enumerate(("future_decision_changes","suffix_f1_change")):
            ax=axes[i,j];ax.axvline(0,color="#bbbbbb",lw=.7)
            for y,(rule,color) in enumerate(zip(rules,colors)):
                rows=sorted((r for r in report["per_clip_condition"] if r["condition"]==condition and r["rule"]==rule),
                            key=lambda r:r["clip_id"])
                values=np.asarray([r[metric] for r in rows])
                ci=paired_bootstrap(values,np.zeros_like(values))
                summaries.append({"condition":condition,"rule":rule,"metric":metric,**ci})
                mean=ci["mean_difference"]
                ax.plot([ci["ci95_low"],ci["ci95_high"]],[y,y],color=color,lw=1.5)
                ax.scatter([mean],[y],color=color,s=22,zorder=3)
            ax.set_yticks(range(len(rules)),titles);ax.set_ylim(4.6,-.6)
            ax.grid(axis="x",alpha=.18)
            ax.spines[["top","right"]].set_visible(False)
            ax.set_title(("Noise 0 dB: bins 6-9" if i==0 else "Severe blur: bins 5-9"),fontsize=10)
            ax.set_xlabel("Changed future class-bins per clip" if j==0 else "Suffix conditional F1 change (pp)",fontsize=9)
    fig.suptitle("Persistent state after complete input restoration",fontsize=13)
    fig.text(.5,.02,"100 development clips; default settings and fixed clean candidates.\nPointwise 95% video-bootstrap intervals. Stability alone does not establish useful adaptation.",
             ha="center",fontsize=8)
    fig.tight_layout(rect=(0,.09,1,.95))
    stem=args.audit.stem;directory=ROOT/"results/figures";directory.mkdir(parents=True,exist_ok=True)
    for ext in ("png","pdf"):fig.savefig(directory/(stem+"."+ext),dpi=180,bbox_inches="tight")
    plt.close(fig)
    write_json(ROOT/"results/processed/mechanism"/(stem+"-figure.json"),{
        "source_audit":args.audit.as_posix(),"source_audit_sha256":sha256(args.audit),
        "generator_sha256":sha256(ROOT/"research/plot_mechanism_recovery.py"),"intervals":summaries})
    print(json.dumps({"figure":str(directory/(stem+".png"))}),flush=True)

if __name__=="__main__":main()
