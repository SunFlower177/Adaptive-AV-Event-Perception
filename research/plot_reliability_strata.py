"""Plot saved score-stratum diagnostics; no model execution."""
import argparse,json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from research.artifacts import ROOT,sha256,write_json

def main():
    parser=argparse.ArgumentParser();parser.add_argument("--report",type=Path,required=True);args=parser.parse_args()
    report=json.loads(args.report.read_text(encoding="utf-8"))
    run=ROOT/"results/raw"/report["parent_run"]/"run.json"
    if sha256(run)!=report["parent_run_sha256"]:raise ValueError("Parent identity changed")
    record=json.loads(run.read_text(encoding="utf-8"))
    chosen=[("clean-seed13","Clean"),("noise_0db-seed13","Noise: 0 dB"),("blur_severe-seed13","Severe blur")]
    strata=[("all","All class bins"),("joint_positive","Joint positive"),("joint_negative","Joint negative")]
    fig,axes=plt.subplots(1,3,figsize=(11,3.8),sharey=True)
    for ax,(cell,title) in zip(axes,chosen):
        tick_labels=[]
        for i,((name,label),color) in enumerate(zip(strata,("#53687e","#b45334","#277f75"))):
            row=next(r for r in report["summaries"] if (r["cell"],r["stratum"])==(cell,name))
            mean=row["mean_difference"]*1000
            ax.vlines(i,row["ci95_low"]*1000,row["ci95_high"]*1000,color=color,linewidth=1.5)
            ax.plot(i,mean,"o",color=color)
            tick_labels.append(label.replace(" ","\n")+"\n(n="+str(row["eligible_clips"])+")")
        ax.axhline(0,color="grey",lw=1)
        ax.set_xticks(range(3),tick_labels);ax.set_xlim(-.4,2.4)
        ax.set_title(title);ax.grid(axis="y",alpha=.2)
    axes[0].set_ylabel("Dynamic - static squared score error (x 0.001)")
    fig.suptitle(report["trial_id"]+" "+record["config"]["split"]+": dynamic versus static score error")
    fig.text(.5,.005,"Equal eligible-clip means; pointwise 95% paired bootstrap intervals. Not final detection accuracy.",
             ha="center",fontsize=9)
    fig.tight_layout(rect=(0,.05,1,.96))
    prefix=args.report.stem;outputs={}
    for extension in ("png","pdf"):
        path=ROOT/"results/figures"/(prefix+"."+extension);path.parent.mkdir(parents=True,exist_ok=True)
        fig.savefig(path,dpi=180,bbox_inches="tight");outputs[path.relative_to(ROOT).as_posix()]=sha256(path)
    plt.close(fig)
    write_json(ROOT/"results/processed/reliability"/(prefix+"-plot.json"),
        {"report":args.report.resolve().relative_to(ROOT).as_posix(),"report_sha256":sha256(args.report),
         "generator_sha256":sha256(ROOT/"research/plot_reliability_strata.py"),
         "selected_conditions":[r[0] for r in chosen],"outputs":outputs,"selection":"Same three representative diagnostics as preceding reliability analysis"})
    print(json.dumps(outputs),flush=True)
if __name__=="__main__":main()
