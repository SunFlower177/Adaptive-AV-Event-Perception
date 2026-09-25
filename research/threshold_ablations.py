"""One-factor threshold diagnostics with unchanged scores, candidates and verification."""
from __future__ import annotations
import numpy as np
from research.engine import predict_offline,verify_events
from research.temporal import BoundedThreshold,decisiveness,bernoulli_disagreement,contiguous_events

FACTORS=("without_uncertainty","without_agreement","visual_similarity","without_temporal_similarity",
         "one_step_evidence","without_outer_threshold_clip","matched_static_threshold")

def outer_clip_redundant(config):
    return config["threshold_stage1"]-config["delta"]>=.05 and config["threshold_stage1"]+config["delta"]<=.95

def replay_threshold(features,labels,config,base,factor):
    if config["variant"] not in {"A2","A3"} or config.get("score_scope","full_vocabulary")!="full_vocabulary":
        raise ValueError("Threshold ablations require the matched bounded A2/A3 arm")
    if factor not in (*FACTORS,"identity"):raise ValueError("Unknown predeclared threshold factor")
    scores={head:np.asarray(value,dtype=float) for head,value in base["scores"].items()}
    time_steps,classes=scores["audio"].shape
    masks={head:np.asarray(value,dtype=bool) for head,value in base["candidate_mask"].items()}
    known_a=features.get("audio_available",np.ones(time_steps,dtype=bool))
    known_v=features.get("visual_available",np.ones(time_steps,dtype=bool))
    gates={head:np.asarray(value,dtype=float).copy() for head,value in base["gates"].items()}
    temporal=np.asarray(base["temporal_similarity"],dtype=float).copy()
    for t in range(time_steps):
        a,v=scores["audio"][t],scores["video"][t];both=known_a[t] and known_v[t]
        if factor=="without_uncertainty":
            gates["audio"][t]=float(known_a[t]);gates["video"][t]=float(known_v[t])
            gates["combined"][t]=(1-bernoulli_disagreement(a,v))*both
        elif factor=="without_agreement":
            gates["combined"][t]=np.minimum(decisiveness(a),decisiveness(v))*both
    if factor=="visual_similarity":temporal[:,2]=np.maximum(0,temporal[:,1])
    if factor=="without_temporal_similarity":temporal[:]=1
    eta=1 if factor=="one_step_evidence" else config["eta"]
    delta=0 if factor=="matched_static_threshold" else config["delta"]
    decisions={head:np.zeros((time_steps,classes),dtype=bool) for head in masks}
    thresholds={head:np.full((time_steps,classes),config["threshold_stage1"]) for head in masks}
    for h,(head,mask) in enumerate(masks.items()):
        if not mask.any():continue
        state=BoundedThreshold(int(mask.sum()),tau0=config["threshold_stage1"],eta=eta,delta=delta)
        for t in range(time_steps):
            present={"audio":known_a[t],"video":known_v[t],"combined":known_a[t] or known_v[t]}[head]
            p=scores[head][t,mask] if present else np.zeros(int(mask.sum()))
            k=temporal[t,("audio","video","combined").index(head)]
            before=state.state.copy()
            prediction,tau=state.step(p,temporal_similarity=k,gate=gates[head][t,mask])
            if factor=="without_outer_threshold_clip":
                tau=config["threshold_stage1"]-delta*np.clip(k,0,1)*before
                prediction=p>tau
            decisions[head][t,mask]=prediction if present else False
            thresholds[head][t,mask]=tau
    return {head:contiguous_events(values,labels) for head,values in decisions.items()},{
        "factor":factor,"pre_refinement_decisions":{h:x.astype(int).tolist() for h,x in decisions.items()},
        "thresholds":{h:x.tolist() for h,x in thresholds.items()},
        "candidate_mask":base["candidate_mask"],
        "outer_clip_identical_by_bound":factor=="without_outer_threshold_clip" and outer_clip_redundant(config)}

def predict_ablations(features,labels,config,factors,refine=None):
    # Recompute only inexpensive shared score/gate diagnostics, never encoders.
    # Completed baseline prediction files remain the authoritative comparison.
    _,base=predict_offline(features,labels,config|{"verification":"none"})
    outputs={};details={}
    for factor in factors:
        events,diagnostics=replay_threshold(features,labels,config,base,factor)
        if config["verification"]=="offline":
            if refine is None:raise ValueError("Unchanged verifier needs an exact interval cache/encoder")
            events={h:verify_events(values,h,labels,np.asarray(base["candidate_mask"][h],dtype=bool),config,refine)[0]
                    for h,values in events.items()}
        outputs[factor]=events;details[factor]=diagnostics
    return outputs,details
