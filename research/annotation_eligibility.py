"""Freeze annotation-eligible subsets without editing labels or inspecting model metrics."""
from __future__ import annotations
import argparse,csv,json
from pathlib import Path
from research.artifacts import ROOT,sha256,write_json
from research.evaluate import llp_ground_truth
from research.populations import labels_for

def interval_issues(rows,labels):
    issues=[]
    for number,row in enumerate(rows,2):
        reasons=[]
        try:
            start,end=int(row["onset"]),int(row["offset"])
            if not 0<=start<end<=10:
                reasons.append("zero_length" if start==end else "reversed" if start>end else "outside_ten_bins")
        except (ValueError,TypeError):reasons.append("non_integer")
        if row["event_labels"] not in labels:reasons.append("unknown_category")
        if reasons:issues.append({"line":number,**row,"reasons":reasons})
    return issues

def validate_population(population,labels):
    for row in population:
        try:llp_ground_truth(row["clip_id"],labels)
        except (ValueError,KeyError) as exc:
            raise ValueError("Annotation preflight failed for "+row["clip_id"]+": "+str(exc)) from exc
    return {"clips":len(population),"policy":"Existing strict 0 <= onset < offset <= 10; labels unchanged",
        "annotation_sha256":{m:sha256(ROOT/("data/AVVP/AVVP_eval_"+m+".csv")) for m in ("audio","visual")}}

def select_ids(ids,issues):
    invalid={r["filename"] for r in issues}
    return [key for key in ids if key not in invalid],[key for key in ids if key in invalid]

def eligible_streams(spec,valid_ids):
    valid=set(valid_ids);kept=[];excluded=[]
    for group in spec["streams"]:
        bad=sorted(set(group["clip_ids"])-valid)
        if bad:excluded.append({"stream_id":group["stream_id"],"invalid_clip_ids":bad,"all_group_clip_ids":group["clip_ids"]})
        else:kept.append(group)
    if not kept:raise ValueError("No complete annotation-eligible stream groups")
    return kept,excluded

def freeze(path,value):
    if path.exists():
        if json.loads(path.read_text(encoding="utf-8"))!=value:raise ValueError("Refusing population/protocol overwrite: "+str(path))
    else:write_json(path,value)

def main():
    parser=argparse.ArgumentParser();parser.add_argument("--freeze",required=True,action="store_true")
    parser.parse_args();labels=labels_for("LLP");issues=[];hashes={}
    for modality in ("audio","visual"):
        path=ROOT/("data/AVVP/AVVP_eval_"+modality+".csv");hashes[modality]=sha256(path)
        with path.open(encoding="utf-8",newline="") as stream:rows=list(csv.DictReader(stream,delimiter="\t"))
        issues.extend({"modality":modality,**row} for row in interval_issues(rows,labels))
    populations={}
    for split in ("development","confirmation","test"):
        old=ROOT/"configs"/("llp_"+split+"_available.json")
        ids=json.loads(old.read_text(encoding="utf-8"));valid,excluded=select_ids(ids,issues)
        result=validate_population([{"clip_id":key} for key in valid],labels)
        path=ROOT/"configs"/("llp_"+split+"_annotation_valid.json");freeze(path,valid)
        duration=ROOT/"configs"/("llp_"+split+"_duration985.json")
        duration_ids=json.loads(duration.read_text(encoding="utf-8"))
        qualified=[key for key in duration_ids if key in set(valid)]
        freeze(ROOT/"configs"/("llp_"+split+"_annotation_valid_duration985.json"),qualified)
        original_streams=ROOT/"configs"/("streams_llp_"+split+".json")
        spec=json.loads(original_streams.read_text(encoding="utf-8"))
        kept,dropped=eligible_streams(spec,valid)
        stream_ids={key for group in kept for key in group["clip_ids"]}
        new_spec=spec|{"streams":kept,"population_sha256":sha256(path),
            "original_stream_spec_sha256":sha256(original_streams),"annotation_excluded_groups":dropped,
            "omitted_ids":sorted(set(ids)-stream_ids),
            "annotation_policy":"Keep original complete groups only when every clip passes the existing strict annotation parser; no regrouping"}
        freeze(ROOT/"configs"/("streams_llp_"+split+"_annotation_valid.json"),new_spec)
        populations[split]={"available":len(ids),"annotation_eligible":len(valid),"excluded_ids":excluded,
            "duration985_and_annotation_eligible":len(qualified),"stream_groups":len(kept),
            "stream_clips":len(stream_ids),"excluded_stream_groups":dropped,
            "original_population_sha256":sha256(old),"eligible_population_sha256":sha256(path),"preflight":result}
    protocols={}
    for name,keys in (("mechanism_confirmation",{"population":"configs/llp_confirmation_annotation_valid.json"}),
                      ("ablation",{"offline_population":"configs/llp_confirmation_annotation_valid.json",
                                   "streaming_population":"configs/streams_llp_confirmation_annotation_valid.json"})):
        original=ROOT/"configs"/(name+"_protocol.json")
        document=json.loads(original.read_text(encoding="utf-8"))
        document|=keys|{"annotation_eligibility_amendment":{"original_protocol_sha256":sha256(original),
            "timing":"After a pre-metric scoring failure and before any completed held-out metric",
            "reason":"Uniform enforcement of the already implemented annotation validator; no scalar/factor/intervention changes"}}
        target=ROOT/"configs"/(name+"_annotation_valid_protocol.json");freeze(target,document)
        protocols[target.relative_to(ROOT).as_posix()]=sha256(target)
    report={"annotation_sha256":hashes,"issues":issues,"populations":populations,"protocols":protocols,
        "policy":"Exclude an entire clip if either modality contains any invalid annotation row; no relabeling or replacement",
        "original_evaluator_note":"NumPy reversed/empty slices silently label no bins; no intended nonempty duration is inferred",
        "failure_parent":"matrix-llp-confirmation-20260925T065616897176","no_completed_heldout_metrics_inspected":True}
    freeze(ROOT/"results/processed/populations/annotation_eligibility-20260925.json",report)
    print(json.dumps(populations),flush=True)
if __name__=="__main__":main()
