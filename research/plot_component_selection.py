"""Plot the complete development selection report, with its selection caveat."""
from __future__ import annotations
import argparse,json
from pathlib import Path
import numpy as np
from research.artifacts import ROOT,sha256
from research.compare_runs import read_run

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--run-id",required=True)
    args=parser.parse_args()
    record,_,_,path=read_run(args.run_id)
    report_path=ROOT/"results/processed/selection"/(args.run_id+"-groups.json")
    report=json.loads(report_path.read_text(encoding="utf-8"))
    if record["kind"]!="component_validation_sweep" or report["parent_run_sha256"]!=sha256(path/"run.json"):
        raise ValueError("Expected a complete matching development report")
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    groups=list(report["selections"])
    labels={"A0-segment":"A0 tuned","A0-default":"A0 default",
        "engineering_candidate_normalization":"Candidate normalization",
        "control_static_threshold":"Static threshold",
        "control_audio_only":"Audio only","control_visual_only":"Visual only",
        "control_hard_selection":"Hard selection","control_safeguarded_bbse":"Safeguarded feedback"}
    values=[report["selections"][g]["robust"]["development_scores"] for g in groups]
    y=np.arange(len(groups))
    fig,ax=plt.subplots(figsize=(9,6))
    ax.barh(y-.18,[r["family_mean_type_segment"] for r in values],height=.34,label="Eight-family mean",color="#35679A")
    ax.barh(y+.18,[r["clean_type_segment"] for r in values],height=.34,label="Clean at selected setting",color="#A5BECD")
    ax.set_yticks(y,[labels.get(g,g) for g in groups])
    ax.invert_yaxis()
    ax.set_xlabel("Original Type@segment F1 (%)")
    ax.set_xlim(0,100);ax.grid(axis="x",alpha=.2);ax.set_axisbelow(True)
    ax.legend(loc="lower right")
    ax.set_title("LLP development: complete declared selection (166 clips)")
    fig.text(.5,.015,"Settings selected on these same videos; this is not held-out evidence.",ha="center",fontsize=9)
    fig.tight_layout(rect=(0,.04,1,1))
    out=ROOT/"results/figures"/(args.run_id+"-selection")
    outputs=[]
    for ext in ("png","pdf"):
        target=out.with_suffix("."+ext)
        fig.savefig(target,dpi=180,bbox_inches="tight")
        outputs.append({"path":str(target.relative_to(ROOT)),"sha256":sha256(target)})
    plt.close(fig)
    print(json.dumps({"report_sha256":sha256(report_path),"outputs":outputs}),flush=True)
if __name__=="__main__":main()
