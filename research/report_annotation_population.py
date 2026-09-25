"""Report LLP scoring eligibility and strong-label coverage without model outputs."""
from __future__ import annotations
import csv,json
import numpy as np
from research.artifacts import ROOT,sha256,write_json
from research.audit import dataset_manifest
from research.populations import labels_for
from research.evaluate import llp_ground_truth

def main():
    manifest,_=dataset_manifest();labels=labels_for("LLP")
    lookup={r["clip_id"]:r for r in manifest["rows"] if r["dataset"]=="LLP"}
    rows=[];summaries=[];inputs={}
    for split in ("development","confirmation","test"):
        paths={k:ROOT/"configs"/("llp_"+split+"_"+suffix+".json") for k,suffix in (
            ("media","available"),("eligible","annotation_valid"),("duration","annotation_valid_duration985"))}
        ids={k:json.loads(path.read_text(encoding="utf-8")) for k,path in paths.items()}
        for k,value in ids.items():
            if len(set(value))!=len(value):raise ValueError("Duplicate population IDs")
            inputs[paths[k].relative_to(ROOT).as_posix()]=sha256(paths[k])
        if not set(ids["duration"])<=set(ids["eligible"])<=set(ids["media"]):
            raise ValueError("Eligibility populations are not nested")
        if len({lookup[x]["source_id"] for x in ids["eligible"]})!=len(ids["eligible"]):
            raise ValueError("Repeated source requires cluster reporting")
        targets=np.asarray([llp_ground_truth(x,labels) for x in ids["eligible"]],dtype=np.int8)
        if targets.shape!=(len(ids["eligible"]),3,len(labels),10) or not np.isin(targets,[0,1]).all():
            raise ValueError("Unexpected strong label representation")
        if not np.array_equal(targets[:,2],targets[:,0]*targets[:,1]):raise ValueError("Joint label mismatch")
        for c,label in enumerate(labels):
            row={"split":split,"label":label,
                 "media_weak_positive_clips":sum(label in lookup[x]["weak_labels"] for x in ids["media"]),
                 "eligible_weak_positive_clips":sum(label in lookup[x]["weak_labels"] for x in ids["eligible"])}
            for h,head in enumerate(("audio","visual","joint")):
                values=targets[:,h,c,:]
                row[head+"_positive_clips"]=int(values.any(axis=1).sum())
                row[head+"_positive_bins"]=int(values.sum())
                row[head+"_events"]=int((np.diff(np.pad(values,((0,0),(1,1))),axis=1)==1).sum())
            rows.append(row)
        by_class=[row for row in rows if row["split"]==split]
        summary={"split":split,"media_available_clips":len(ids["media"]),
            "annotation_eligible_clips":len(ids["eligible"]),
            "annotation_excluded_ids":sorted(set(ids["media"])-set(ids["eligible"])),
            "duration985_and_annotation_eligible_clips":len(ids["duration"]),
            "weak_classes_present":sum(r["eligible_weak_positive_clips"]>0 for r in by_class)}
        for head in ("audio","visual","joint"):
            summary[head+"_classes_present"]=sum(r[head+"_positive_clips"]>0 for r in by_class)
            summary[head+"_positive_bins"]=sum(r[head+"_positive_bins"] for r in by_class)
        summaries.append(summary)
    report={"summaries":summaries,"per_class":rows,"input_sha256":inputs,
        "annotation_sha256":manifest["annotation_sha256"],
        "strong_annotation_sha256":{head:sha256(ROOT/("data/AVVP/AVVP_eval_"+head+".csv")) for head in ("audio","visual")},
        "generator_sha256":sha256(ROOT/"research/report_annotation_population.py"),
        "no_predictions_used":True,
        "interpretation":"Descriptive coverage of eligible acquired media; no random-missingness or representativeness claim",
        "events":"Maximal positive runs within each ten-bin clip; multi-label category rows are not independent samples"}
    path=ROOT/"results/processed/populations/annotation_coverage.json";write_json(path,report)
    output=ROOT/"results/tables/llp-annotation-coverage.csv";output.parent.mkdir(parents=True,exist_ok=True)
    with output.open("w",encoding="utf-8",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    print(json.dumps({"report":str(path),"summaries":summaries}),flush=True)
if __name__=="__main__":main()
