"""Matched offline AV2A engine. Causal streaming has a separate stateful interface."""
from __future__ import annotations
import numpy as np
from research.temporal import (OriginalThreshold, StaticThreshold, BoundedThreshold,
    SafeguardedBBSE, fusion, reliability, decisiveness, bernoulli_disagreement,
    cosine, contiguous_events)

ARMS = {
    "A0-segment": ("fixed","original"), "A1": ("reliability","original"),
    "A2": ("fixed","bounded"), "A3": ("reliability","bounded"),
    "control_static_fusion":("fixed","original"),"control_static_threshold":("fixed","static"),
    "control_audio_only":("audio","original"),"control_visual_only":("visual","original"),
    "control_hard_selection":("hard","original"),"control_safeguarded_bbse":("fixed","safeguarded_bbse"),
    "engineering_candidate_normalization":("fixed","original"),
}

def validate_config(config):
    if config["variant"] not in ARMS:
        raise ValueError("Unknown offline arm")
    if config["variant"] in ARMS:
        expected=ARMS[config["variant"]]
        if (config["fusion_rule"],config["threshold_rule"]) != expected:
            raise ValueError("Named arm does not match its declared components")
    if config.get("score_scope","full_vocabulary") not in {"full_vocabulary","candidate_subset"}:
        raise ValueError("Unknown normalization scope")
    if config.get("score_scope")=="candidate_subset" and config["variant"]!="engineering_candidate_normalization":
        raise ValueError("Candidate normalization is an engineering diagnostic, not a frozen main arm")
    if config["candidate_filter"] not in {"full_video","none"}:
        raise ValueError("Offline engine requires an offline candidate policy")
    if config["verification"] not in {"offline","none"}:
        raise ValueError("Invalid offline verification policy")

def make_threshold(config,classes,head):
    rule=config["threshold_rule"]
    kwargs={"classes":classes,"tau0":config["threshold_stage1"]}
    if rule=="original":
        return OriginalThreshold(**kwargs,gamma=config["gamma"],
            use_cosine=head!="audio" and not (head=="combined" and config["fusion_rule"]=="audio"))
    if rule=="static":
        return StaticThreshold(**kwargs)
    if rule=="bounded":
        return BoundedThreshold(**kwargs,eta=config["eta"],delta=config["delta"])
    if rule=="safeguarded_bbse":
        return SafeguardedBBSE(**kwargs,gamma=config["gamma"])
    raise ValueError("Unknown threshold rule")

def candidate_renormalize(scores,eligible):
    """Algebraic candidate-relative normalization from sigmoid-normalized scores.
    Full-vocabulary logit differs from raw similarity by an affine transform.
    Input quantization can prevent bitwise equivalence to re-encoding.
    """
    p=np.asarray(scores,dtype=float)
    result=np.zeros_like(p)
    selected=np.clip(p[eligible],1e-7,1-1e-7)
    if len(selected)<2:
        result[eligible]=.5
        return result
    z=np.log(selected)-np.log1p(-selected)
    scale=z.std(ddof=1)
    result[eligible]=1/(1+np.exp(-(z-z.mean())/scale)) if scale>1e-6 else .5
    return result

def verify_events(events,head,labels,eligible,config,refine):
    if head=="combined" and config["fusion_rule"] in {"audio","visual"}:
        head="audio" if config["fusion_rule"]=="audio" else "video"
    # Preserve the release's single-candidate shortcut and all-rejected fallback.
    if len(events)<=1:
        return events,[]
    verified,attempts=[],[]
    best=None
    for event in events:
        score,meta=refine(event["start"],event["end"])
        if config.get("score_scope","full_vocabulary")=="candidate_subset":
            if "visual_frame_scores" not in score:
                raise ValueError("Candidate-relative verification requires per-frame scores before pooling")
            score={"audio_scores":candidate_renormalize(score["audio_scores"],eligible),
                   "visual_scores":np.mean([candidate_renormalize(frame,eligible)
                                           for frame in score["visual_frame_scores"]],axis=0)}
        if head=="audio":
            p=score["audio_scores"]
        elif head=="video":
            p=score["visual_scores"]
        else:
            p=config["alpha"]*score["audio_scores"]+(1-config["alpha"])*score["visual_scores"]
        c=next(i for i,label in enumerate(labels) if label.casefold()==event["event_label"].casefold())
        if config["dataset"]=="AVE":
            active=np.flatnonzero(eligible)
            accepted=bool(len(active) and c==active[np.argmax(p[active])])
        else:
            accepted=bool(p[c]>config["threshold_stage2"])
        attempts.append({"event":event,"score":float(p[c]),"accepted":accepted,"feature_record":meta})
        if accepted:
            verified.append(event)
        if best is None or p[c]>best[0]:
            best=(float(p[c]),event)
    if not verified and best is not None:
        verified=[best[1]]
    return verified,attempts

def predict_offline(features,labels,config,*,refine=None):
    validate_config(config)
    a=np.asarray(features["audio_scores"],dtype=np.float64)
    v=np.asarray(features["visual_scores"],dtype=np.float64)
    if a.shape!=v.shape or a.ndim!=2 or a.shape[1]!=len(labels):
        raise ValueError("Mismatched segment score shapes")
    T,C=a.shape
    available_a=features.get("audio_available",np.ones(T,dtype=bool))
    available_v=features.get("visual_available",np.ones(T,dtype=bool))
    if config["candidate_filter"]=="full_video":
        ga,gv=features["global_audio_scores"],features["global_visual_scores"]
        global_av=fusion(ga,gv,mode=config["fusion_rule"] if config["fusion_rule"] in {"audio","visual"} else "fixed",
                         alpha0=config["alpha"],available=(bool(available_a.any()),bool(available_v.any())))[0]
        global_scores={"audio":ga if available_a.any() else np.zeros(C),
                       "video":gv if available_v.any() else np.zeros(C),"combined":global_av}
        eligible={head:np.asarray(p)>config["filter_threshold"] for head,p in global_scores.items()}
    else:
        eligible={head:np.ones(C,dtype=bool) for head in ("audio","video","combined")}
    available_a=features.get("audio_available",np.ones(T,dtype=bool))
    available_v=features.get("visual_available",np.ones(T,dtype=bool))
    decisions={head:np.zeros((T,C),dtype=bool) for head in eligible}
    thresholds={head:np.full((T,C),config["threshold_stage1"]) for head in eligible}
    gates={head:np.zeros((T,C)) for head in eligible}
    states={head:make_threshold(config,int(mask.sum()),head) for head,mask in eligible.items() if mask.any()}
    combined,alphas,rs,temporal=[],[],[],[]
    for t in range(T):
        av,alpha,(ra,rv)=fusion(a[t],v[t],mode=config["fusion_rule"],alpha0=config["alpha"],
                              beta=config["beta"],available=(bool(available_a[t]),bool(available_v[t])))
        combined.append(av)
        alphas.append(alpha)
        rs.append([ra,rv])
        ka=cosine(None if t==0 else features["audio_features"][t-1],features["audio_features"][t])
        kv=cosine(None if t==0 else features["visual_features"][t-1],features["visual_features"][t])
        kav=(ra*max(0,ka)+rv*max(0,kv))/(ra+rv+1e-6)
        temporal.append([ka,kv,kav])
        ua,uv=decisiveness(a[t]),decisiveness(v[t])
        gate={"audio":ua*available_a[t],"video":uv*available_v[t],
              "combined":np.minimum(ua,uv)*(1-bernoulli_disagreement(a[t],v[t]))*
                         (available_a[t] and available_v[t])}
        scores={"audio":a[t],"video":v[t],"combined":av}
        available={"audio":available_a[t],"video":available_v[t],
                   "combined":available_a[t] if config["fusion_rule"]=="audio" else
                              available_v[t] if config["fusion_rule"]=="visual" else available_a[t] or available_v[t]}
        for head,mask in eligible.items():
            if not mask.any():
                continue
            if config.get("score_scope","full_vocabulary")=="candidate_subset":
                ha=candidate_renormalize(a[t],mask)[mask]
                hv=candidate_renormalize(v[t],mask)[mask]
                if head=="audio":head_scores=ha
                elif head=="video":head_scores=hv
                else:head_scores=fusion(ha,hv,mode=config["fusion_rule"],alpha0=config["alpha"],
                    beta=config["beta"],available=(bool(available_a[t]),bool(available_v[t])))[0]
                p=head_scores if available[head] else np.zeros(int(mask.sum()))
            else:
                p=scores[head][mask] if available[head] else np.zeros(int(mask.sum()))
            k={"audio":ka,"video":kv,"combined":kav}[head] if config["threshold_rule"]=="bounded" else (1.0 if head=="audio" else kv)
            if head=="combined" and config["fusion_rule"]=="audio":
                k=ka if config["threshold_rule"]=="bounded" else 1.0
                gate[head]=gate["audio"]
            elif head=="combined" and config["fusion_rule"]=="visual":
                k=kv;gate[head]=gate["video"]
            prediction,tau=states[head].step(p,temporal_similarity=k,gate=gate[head][mask])
            decisions[head][t,mask]=prediction if available[head] else False
            thresholds[head][t,mask]=tau
            gates[head][t,mask]=gate[head][mask]
    events={head:contiguous_events(binary,labels) for head,binary in decisions.items()}
    verification={}
    if config["verification"]=="offline":
        if refine is None:
            raise ValueError("Offline verification requires an interval encoder")
        for head in events:
            events[head],verification[head]=verify_events(events[head],head,labels,eligible[head],config,refine)
    diagnostics={"alpha":alphas,"reliability":rs,"temporal_similarity":temporal,
                 "scores":{"audio":a.tolist(),"video":v.tolist(),"combined":np.asarray(combined).tolist()},
                 "thresholds":{h:x.tolist() for h,x in thresholds.items()},
                 "gates":{h:x.tolist() for h,x in gates.items()},
                 "candidate_mask":{h:x.tolist() for h,x in eligible.items()},
                 "pre_refinement_decisions":{h:x.astype(int).tolist() for h,x in decisions.items()},
                 "verification":verification}
    return events,diagnostics
