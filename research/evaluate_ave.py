"""Canonical AVE joint-event evaluation, alongside the historical first-event metric."""
from __future__ import annotations
import json
import numpy as np
from scipy.optimize import linear_sum_assignment
from research.artifacts import ROOT
from research.evaluate import events_to_array
from research.temporal import contiguous_events

def event_counts(predicted,truth,iou_threshold=.5):
    """Maximum-cardinality, one-to-one class-conditional event matching."""
    if predicted.shape!=truth.shape:raise ValueError("Prediction/target shape mismatch")
    counts=np.zeros(3,dtype=int)
    for c in range(predicted.shape[0]):
        pred=contiguous_events(predicted[c,:,None],["event"])
        target=contiguous_events(truth[c,:,None],["event"])
        if not pred or not target:
            counts+=np.array([0,len(pred),len(target)]);continue
        iou=np.zeros((len(pred),len(target)))
        for i,p in enumerate(pred):
            for j,g in enumerate(target):
                intersection=max(0,min(p["end"],g["end"])-max(p["start"],g["start"]))
                union=max(p["end"],g["end"])-min(p["start"],g["start"])
                iou[i,j]=intersection/union
        valid=iou>=iou_threshold
        cardinality_weight=min(iou.shape)+1
        left,right=linear_sum_assignment(-(cardinality_weight*valid+iou))
        tp=int(valid[left,right].sum())
        counts+=np.array([tp,len(pred)-tp,len(target)-tp])
    return counts

def f1_counts(counts):
    tp,fp,fn=counts
    denominator=2*tp+fp+fn
    return float(2*tp/denominator) if denominator else 1.0

def decode_segments(events,scores,labels,length=10):
    candidates=events_to_array(events,labels,length).astype(bool)
    scores=np.asarray(scores,dtype=float)
    if scores.shape!=(length,len(labels)) or not np.isfinite(scores).all():
        raise ValueError("Expected finite T-by-C scores for canonical decoding")
    output=np.full(length,len(labels),dtype=int)
    for t in range(length):
        eligible=np.flatnonzero(candidates[:,t])
        if len(eligible):output[t]=eligible[np.argmax(scores[t,eligible])]
    return output

def evaluate_ave(predictions,population,labels,score_tables):
    if not population:raise ValueError("Empty AVE population")
    if any(len(rows)!=len(population) for rows in predictions.values()):raise ValueError("Duplicate/missing prediction rows")
    canonical=json.loads((ROOT/"configs/ave_canonical_test.json").read_text(encoding="utf-8"))
    targets={r["source_id"]:np.asarray(r["segment_class_indices"]) for r in canonical["targets"]}
    released=json.loads((ROOT/"data/AVE/test_AVE.json").read_text(encoding="utf-8"))
    C=len(labels)
    if C!=canonical["background_index"]:raise ValueError("Canonical vocabulary mismatch")
    index={label.casefold():i for i,label in enumerate(labels)}
    by_head={head:{key:value for item in rows for key,value in item.items()} for head,rows in predictions.items()}
    expected={r["source_id"] for r in population}
    if any(set(rows)!=expected for rows in by_head.values()) or set(score_tables)!=expected:
        raise ValueError("Exact population and score coverage required")
    per_clip=[];counts={head:{"segment":np.zeros(3,dtype=int),"event":np.zeros(3,dtype=int)}
                       for head in by_head}
    for row in population:
        source=row["source_id"];truth=targets[source]
        gt=np.equal(np.arange(C)[:,None],truth[None,:])
        values={};decoded={}
        for head,events in by_head.items():
            output=decode_segments(events[source],score_tables[source][head],labels)
            dense=np.equal(np.arange(C)[:,None],output[None,:])
            segment=np.array([(dense&gt).sum(),(dense&~gt).sum(),(~dense&gt).sum()])
            event=event_counts(dense,gt)
            counts[head]["segment"]+=segment;counts[head]["event"]+=event
            values[head+"_canonical_accuracy"]=float(np.mean(output==truth)*100)
            values[head+"_segment_f1_macro_clip"]=100*f1_counts(segment)
            values[head+"_event_f1_macro_clip"]=100*f1_counts(event)
            decoded[head]=output.tolist()
        historical_gt=np.full(10,C,dtype=int)
        annotation=released[source][0]
        historical_gt[annotation["start"]:annotation["end"]]=index[annotation["class"].casefold()]
        historical_pred=np.full(10,C,dtype=int)
        if by_head["combined"][source]:
            event=by_head["combined"][source][0]
            historical_pred[event["start"]:event["end"]]=index[event["event_label"].casefold()]
        values["combined_historical_first_event_accuracy"]=float(np.mean(historical_gt==historical_pred)*100)
        per_clip.append({"clip_id":row["clip_id"],"source_id":source,"metrics":values,"decoded":decoded})
    aggregate={key:float(np.mean([r["metrics"][key] for r in per_clip])) for key in per_clip[0]["metrics"]}
    for head,head_counts in counts.items():
        for level,value in head_counts.items():aggregate[head+"_"+level+"_f1_micro_dataset"]=100*f1_counts(value)
    return {"aggregate":aggregate,"per_clip":per_clip,"n_clips":len(population),
            "counts":{h:{k:v.tolist() for k,v in values.items()} for h,values in counts.items()},
            "target_semantics":"AVE annotates joint AV events; audio/video heads are scored against joint targets, not complete unimodal annotations",
            "canonical_decoding":"highest-scoring positive event per bin, canonical class-index tie break; none=background",
            "event_matching":"class-conditional one-to-one maximum-cardinality temporal IoU>=0.5",
            "historical_decoding":"AV2A first prediction interval and first local target annotation"}
