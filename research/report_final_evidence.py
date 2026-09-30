"""Consolidate reviewed evidence without rerunning inference or statistical estimation."""
from __future__ import annotations
import argparse
import csv
import json
from pathlib import Path
from research.artifacts import ROOT,sha256,write_json
from research.report_primary_evidence import load_report

PRIMARY = (
    "results/processed/primary-evidence.json",
    "results/processed/primary-evidence-test-20260930.json",
    "results/processed/primary-evidence-ave-20260930.json",
    "results/processed/primary-evidence-languagebind-20260930.json",
)
STREAM="results/processed/streaming-evidence-20260930.json"
ABLATION="results/processed/ablations/ablations-a2-20260930T102233573699.json"

def read(path):return json.loads(path.read_text(encoding="utf-8-sig"))

def pretty(name):
    return {"control_static_threshold":"Static","control_safeguarded_bbse":"Safeguarded BBSE",
            "A5-static-threshold":"A5 static threshold","A5-fixed-fusion":"A5 fixed fusion"}.get(name,name)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--historical-report",type=Path,required=True)
    parser.add_argument("--output-name",default="final-evidence-20260930")
    args=parser.parse_args()
    if Path(args.output_name).name!=args.output_name or not args.output_name:
        raise ValueError("Output must be a simple basename")
    destination=ROOT/"results/processed"/(args.output_name+".json")
    if destination.exists():raise FileExistsError("Preserve earlier evidence; choose a new output name")
    inputs={};rows=[]
    for name in PRIMARY:
        p=ROOT/name;r=read(p);inputs[name]=sha256(p)
        rebuilt=[]
        for source in r["sources"]:
            sp=ROOT/source["path"]
            if sha256(sp)!=source["sha256"]:raise ValueError("Primary source report changed")
            identity,part=load_report(sp)
            if identity!=source:raise ValueError("Primary source identity differs")
            # Older source tables lack the later display-only selection_scope field.
            rebuilt.extend(part)
            inputs[source["path"]]=sha256(sp)
        for saved,actual in zip(r["rows"],rebuilt):
            if any(actual.get(k)!=v for k,v in saved.items()):raise ValueError("Stored primary row differs")
        if len(r["rows"])!=len(rebuilt):raise ValueError("Primary row count differs")
        rows.extend(v for v in r["rows"] if v["split"]!="development")
    if len(rows)!=18:raise ValueError("Expected twelve LLP, five AVE and one LanguageBind held-out contrasts")
    stream=read(ROOT/STREAM);inputs[STREAM]=sha256(ROOT/STREAM)
    for name,digest in stream["source_sha256"].items():
        if sha256(ROOT/name)!=digest:raise ValueError("Streaming source changed")
        inputs[name]=digest
        source=read(ROOT/name)
        if not source["complete_declared_protocol"]:raise ValueError("Incomplete stream protocol")
        for record in source["source_runs"]:
            key="run_id" if "run_id" in record else "parent_run"
            # Control source records also contain their own run identity; check every recorded run hash.
            for id_key,hash_key in (("run_id","sha256"),("parent_run","parent_run_sha256")):
                if id_key in record and hash_key in record:
                    if sha256(ROOT/"results/raw"/record[id_key]/"run.json")!=record[hash_key]:
                        raise ValueError("Stream source run changed")
    ablation=read(ROOT/ABLATION);inputs[ABLATION]=sha256(ROOT/ABLATION)
    if sha256(ROOT/"results/raw"/ablation["parent_run"]/"run.json")!=ablation["parent_run_sha256"]:
        raise ValueError("Ablation source changed")
    factors=[v for v in ablation["comparisons"] if v["family"]=="family_mean" and v["metric"]=="avg_type"]
    if len(factors)!=7:raise ValueError("Missing ablation factor")
    historical=read(args.historical_report)
    hp=args.historical_report.resolve().relative_to(ROOT).as_posix();inputs[hp]=sha256(args.historical_report)
    for run,digest in historical["run_sha256"].items():
        if sha256(ROOT/"results/raw"/run/"run.json")!=digest:raise ValueError("Historical source changed")
    if (historical["n_clips"]!=947 or not historical["exact_audio_export_derivation_verified"]
            or not historical["normalization_settings_matched"] or historical["new_encoder_inference"]):
        raise ValueError("Historical reconstruction incomplete")

    lines=["# Consolidated research evidence","",
        "Generated from complete saved reports. No new inference, confidence interval, tuning or cross-dataset pooling.",
        "Every difference is candidate minus reference in percentage points. Zero-containing intervals do not establish equivalence.",""]
    def table(title,headers,values):
        lines.extend(["## "+title,"","| "+" | ".join(headers)+" |","| "+" | ".join("---" for _ in headers)+" |"])
        lines.extend("| "+" | ".join(map(str,row))+" |" for row in values);lines.append("")
    blocks=[]
    for dataset,backbone,split,setting,title in (
        ("LLP","clip_clap","confirmation","offline","LLP confirmation: eight-family Type mean, n=339"),
        ("LLP","clip_clap","test","offline","LLP test: eight-family Type mean, n=947"),
        ("AVE","clip_clap","test","offline","AVE test: three-family joint canonical accuracy, n=402"),
        ("LLP","language_bind","confirmation","offline","LanguageBind: three-family Type mean, n=339")):
        values=[r for r in rows if (r["dataset"],r["backbone"],r["split"],r["setting"])==(dataset,backbone,split,setting)]
        blocks.append((title,values))
        table(title,["Contrast","Family difference","Family 95% interval","Clean difference","Clean pointwise 95% interval"],[
            [pretty(r["candidate"])+" - "+pretty(r["reference"]),f'{r["effect_pp"]:+.8f}',
             f'[{r["ci95_low_pp"]:+.8f}, {r["ci95_high_pp"]:+.8f}]',f'{r["clean_effect_pp"]:+.8f}',
             f'[{r["clean_ci95_low_pp"]:+.8f}, {r["clean_ci95_high_pp"]:+.8f}]'] for r in values])
        lines.extend([values[0]["interval_kind"]+".",""])
    causal=[r for r in rows if r["setting"]=="cached causal prefix"]
    table("Isolated-clip causal prefix replay",["Split","n","Contrast","Family Type difference","Pointwise 95% interval"],[
        [r["split"],r["n_clips"],"A5 - A4",f'{r["effect_pp"]:+.8f}',f'[{r["ci95_low_pp"]:+.8f}, {r["ci95_high_pp"]:+.8f}]'] for r in causal])
    stream_rows=[dict(r,role="main/reset") for r in stream["main_type_rows"]]+[dict(r,role="fixed control") for r in stream["ablation_type_rows"]]
    table("Raw continuous groups: all declared Type contrasts",["Profile","Role","Contrast","Difference","Pointwise 95% interval"],[
        [r["profile"],r["role"],r["candidate"]+" - "+r["reference"],f'{r["mean_difference"]:+.8f}',
         f'[{r["ci95_low"]:+.8f}, {r["ci95_high"]:+.8f}]'] for r in stream_rows])
    lines.extend(["Primary: staged A5 - A4 only; all other continuous rows are secondary fixed controls.",
        "Intervals resample 32 complete groups after averaging orders/seeds. Synthetic 100-second splices are not natural long video.",
        "The cached isolated-clip and raw continuous rows use different populations/state-reset regimes and cannot isolate one causal factor.",
        "Staged static-minus-A5 has a small positive upper endpoint: retain its sign instead of rounding it to a resolved deficit.",""])
    table("A2 required factors: reduced three-family diagnostic, n=339",["Removal/control - A2","Difference","Pointwise 95% interval"],[
        [r["candidate"],f'{r["mean_difference"]:+.8f}',f'[{r["ci95_low"]:+.8f}, {r["ci95_high"]:+.8f}]'] for r in factors])
    lines.extend(["Not the main eight-family endpoint. Repeated confirmation sources; no winner promotion.",
                  "Outer clipping is analytically inactive, with exactly copied outputs.",""])
    metrics=["F_seg_a","F_seg_v","F_seg_av","avg_type","avg_event","F_event_a","F_event_v","F_event_av","avg_type_event","avg_event_level"]
    table("Historical clean engineering comparison, n=947",["Protocol",*metrics],[
        [r["protocol"],*[f"{r[m]:.8f}" for m in metrics]] for r in historical["rows"]])
    table("All historical paired engineering contrasts",["Contrast","Metric","Difference","Pointwise 95% interval"],[
        [r["candidate"]+" - "+r["reference"],r["metric"],f'{r["mean_difference"]:+.8f}',
         f'[{r["ci95_low"]:+.8f}, {r["ci95_high"]:+.8f}]'] for r in historical["paired_comparisons"]])
    lines.extend(["Release-to-fixed isolates audio export; fixed-to-segment bundles input/decoder/normalization/scalars.",
        "These available-media results do not reproduce the exact published benchmark population.",
        "Offline primary families control five contrasts separately within each dataset/population; LanguageBind has one contrast.",
        "There is no simultaneous coverage claim across all datasets, settings, factors, conditions or secondary metrics.",
        "LanguageBind reuses confirmation sources; group scope followed CLIP+CLAP review and preceded LanguageBind accuracy.",
        "The accidental exposure of its two clean aggregate rows before the complete gate is disclosed in the full report.",
        "Sources and exact hashes are in the companion JSON.",""])
    table_path=ROOT/"results/tables"/(args.output_name+".md")
    table_path.write_text("\n".join(lines),encoding="utf-8")
    csv_path=ROOT/"results/tables"/(args.output_name+"-held-out.csv")
    fields=sorted({k for r in rows for k in r})
    with csv_path.open("w",encoding="utf-8",newline="") as out:
        writer=csv.DictWriter(out,fieldnames=fields);writer.writeheader();writer.writerows(rows)

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig,axes=plt.subplots(2,2,figsize=(14,9))
    for ax,(title,values) in zip(axes.flat,blocks):
        ax.axvline(0,color="#888888",linewidth=.8)
        for i,r in enumerate(values):
            ax.plot([r["ci95_low_pp"],r["ci95_high_pp"]],[i,i],color="#28618c",linewidth=1.8)
            ax.scatter([r["effect_pp"]],[i],color="#28618c",s=25)
        ax.set_yticks(range(len(values)),[pretty(r["candidate"])+" - "+pretty(r["reference"]) for r in values],fontsize=8)
        ax.set_ylim(len(values)-.5,-.5);ax.set_title(title,fontsize=10)
        ax.set_xlabel("Candidate - reference (percentage points)",fontsize=9);ax.grid(axis="x",alpha=.2)
        ax.spines[["top","right"]].set_visible(False)
    fig.suptitle("Frozen offline comparisons: unchanged primary endpoints",fontsize=14)
    fig.text(.5,.018,"Stored 95% intervals; five simultaneous contrasts within each CLIP+CLAP block, one centered LanguageBind contrast.\n"
        "Different metrics, populations and family scopes: no pooled estimate or common performance scale. No equivalence claim.\n"
        "LanguageBind repeats confirmation sources; post-CLIP group scope and early clean-row exposure are disclosed.",ha="center",fontsize=9)
    fig.tight_layout(rect=(0,.10,1,.95))
    outputs=[]
    for ext in ("png","pdf"):
        target=ROOT/"results/figures"/(args.output_name+"-offline."+ext)
        fig.savefig(target,dpi=180,bbox_inches="tight")
        outputs.append({"path":target.relative_to(ROOT).as_posix(),"sha256":sha256(target)})
    plt.close(fig)
    result={"source_sha256":inputs,"generator_sha256":sha256(__file__),"held_out_rows":rows,
            "raw_continuous_rows":stream_rows,"a2_factor_rows":factors,
            "historical_rows":historical["rows"],"historical_contrasts":historical["paired_comparisons"],
            "outputs":outputs+[{"path":p.relative_to(ROOT).as_posix(),"sha256":sha256(p)} for p in (table_path,csv_path)],
            "new_inference":False,"new_statistics":False,"support_decision":"See final_report.md; generator preserves all declared contrasts"}
    write_json(destination,result)
    print(json.dumps({"report":str(destination),"held_out_contrasts":len(rows),"outputs":result["outputs"]}),flush=True)

if __name__=="__main__":main()
