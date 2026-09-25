"""Descriptive availability bias from declared IDs and frozen receipts, without predictions."""
import csv,json,collections
from research.artifacts import ROOT,sha256,write_json
from research.audit import dataset_manifest,llp_labels

def failure_group(reason):
    text=reason.casefold()
    for name,needles in (
        ("private",("private video",)),
        ("removed_or_unavailable",("removed","video unavailable","video is unavailable","not available","account has been terminated")),
        ("age_or_login_restricted",("sign in","age-restricted","confirm your age","members-only")),
        ("no_downloaded_output",("expected one ranged media file, got []",)),
        ("bounded_download_policy",("size cap","duration cap","exceeds","too long","size limit","longer than")),
        ("network_or_extractor",("timed out","timeout","http error","unable to download","requested format is not available")),
        ("media_validation",("duration","midpoint","coverage","decode","sample","ffmpeg","probe")),
    ):
        if any(needle in text for needle in needles):return name
    return "other_recorded_failure"

def main():
    manifest,_=dataset_manifest();split=json.loads((ROOT/"configs/llp_development_split.json").read_text(encoding="utf-8"))
    lookup={r["clip_id"]:r for r in manifest["rows"] if r["dataset"]=="LLP"}
    planned={name:split[name] for name in ("development","confirmation")}
    planned["test"]=[r["clip_id"] for r in manifest["rows"] if r["dataset"]=="LLP" and r["split"]=="test"]
    labels=llp_labels();rows=[];summaries=[];provenance={};missing_receipts={}
    for name,ids in planned.items():
        frozen=ROOT/"configs"/("llp_"+name+"_available.json")
        available=set(json.loads(frozen.read_text(encoding="utf-8")))
        if not available<=set(ids):raise ValueError("Available population outside declared IDs")
        provenance[frozen.relative_to(ROOT).as_posix()]=sha256(frozen)
        by_label={}
        for label in labels:
            members={key for key in ids if label in lookup[key]["weak_labels"]}
            n=len(members);have=len(members&available)
            row={"split":name,"label":label,"planned_with_label":n,"available_with_label":have,
                 "missing_with_label":n-have,"availability_fraction":have/n if n else None,
                 "planned_label_prevalence":n/len(ids),"available_label_prevalence":have/len(available),
                 "prevalence_change_pp":100*(have/len(available)-n/len(ids))}
            rows.append(row);by_label[label]=row
        failures=collections.Counter()
        for key in set(ids)-available:
            path=ROOT/"datasets/LLP/receipts"/(key+".json")
            receipt=json.loads(path.read_text(encoding="utf-8"));missing_receipts[key]=sha256(path)
            if receipt["status"]=="completed":raise ValueError("Frozen missing ID has completed receipt")
            failures[failure_group(receipt.get("error","unspecified"))]+=1
        summaries.append({"split":name,"planned":len(ids),"available":len(available),"missing":len(ids)-len(available),
            "class_availability_min":min(r["availability_fraction"] for r in by_label.values()),
            "class_availability_max":max(r["availability_fraction"] for r in by_label.values()),
            "max_absolute_label_prevalence_change_pp":max(abs(r["prevalence_change_pp"]) for r in by_label.values()),
            "failure_categories":dict(failures),
            "planned_label_multiplicity":dict(collections.Counter(len(lookup[k]["weak_labels"]) for k in ids)),
            "available_label_multiplicity":dict(collections.Counter(len(lookup[k]["weak_labels"]) for k in available))})
    result={"summaries":summaries,"per_class":rows,"population_sha256":provenance,
        "annotation_sha256":manifest["annotation_sha256"],"missing_receipt_sha256":missing_receipts,"generator_sha256":sha256(ROOT/"research/report_availability.py"),
        "no_predictions_used":True,
        "interpretation":"Descriptive finite-population availability, not random missingness or representativeness evidence",
        "failure_taxonomy":"First matching recorded error category; missing-output errors do not identify a root cause, and one failure can have multiple causes",
        "category_overlap":"Multi-label clips contribute to multiple category rows; rows are not independent samples"}
    target=ROOT/"results/processed/populations/availability_bias.json";write_json(target,result)
    out=ROOT/"results/tables/llp-availability-by-class.csv";out.parent.mkdir(parents=True,exist_ok=True)
    with out.open("w",encoding="utf-8",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig,ax=plt.subplots(figsize=(8,9))
    for name in planned:
        values={r["label"]:r["availability_fraction"] for r in rows if r["split"]==name}
        ax.plot([values[label] for label in labels],range(len(labels)),"o",label=name,alpha=.8)
    ax.set_yticks(range(len(labels)),labels);ax.invert_yaxis();ax.set_xlim(0,1.03)
    ax.set_xlabel("Usable fraction among declared clips carrying each weak label")
    ax.set_title("LLP availability by class: no replacement of failed clips")
    ax.grid(axis="x",alpha=.25);ax.legend(loc="lower left",fontsize=9);fig.tight_layout()
    directory=ROOT/"results/figures";directory.mkdir(parents=True,exist_ok=True)
    for extension in ("png","pdf"):fig.savefig(directory/("llp-availability-by-class."+extension),dpi=180,bbox_inches="tight")
    plt.close(fig);print(json.dumps({"report":str(target),"summaries":summaries}),flush=True)

if __name__=="__main__":main()
