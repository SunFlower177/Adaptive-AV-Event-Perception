"""Observation-by-observation causal AV2A with bounded temporal storage."""
from __future__ import annotations
from collections import deque
import numpy as np
from research.engine import make_threshold
from research.temporal import fusion, decisiveness, bernoulli_disagreement, cosine

class CausalAV2A:
    """No sequence or future-context API. Every output is finalized by step()."""
    def __init__(self,labels,config):
        expected={"A4":("fixed","original"),"A5":("reliability","bounded")}
        if config["variant"] not in expected:
            raise ValueError("Expected an A4 or A5 streaming configuration")
        if (config["fusion_rule"],config["threshold_rule"])!=expected[config["variant"]]:
            raise ValueError("Streaming arm/components mismatch")
        if config["candidate_filter"]!="rolling" or config["verification"]!="none":
            raise ValueError("Streaming forbids whole-video filtering and retrospective verification")
        self.labels,self.config=list(labels),dict(config)
        self.window=int(config.get("candidate_window",8))
        if self.window<1:
            raise ValueError("Candidate window must be positive")
        self.history=deque(maxlen=self.window)
        self.previous_audio=None
        self.previous_visual=None
        self.steps=0
        self.last_observed_end=0.0
        self.states={head:make_threshold(config,len(labels),head) for head in ("audio","video","combined")}

    def step(self,*,audio_scores,visual_scores,audio_features,visual_features,
             observed_audio_end,observed_visual_time,emission_time,available=(True,True)):
        if emission_time<=self.last_observed_end:
            raise ValueError("Emission time must increase")
        if max(observed_audio_end,observed_visual_time)>emission_time+1e-9:
            raise ValueError("Future observation supplied to streaming model")
        a,v=np.asarray(audio_scores,dtype=float),np.asarray(visual_scores,dtype=float)
        av,alpha,(ra,rv)=fusion(a,v,mode=self.config["fusion_rule"],alpha0=self.config["alpha"],
                              beta=self.config["beta"],available=available)
        if a.shape!=(len(self.labels),) or v.shape!=a.shape:
            raise ValueError("Vocabulary mismatch")
        # Fixed-alpha candidate discovery is shared between A4 and A5.
        candidate_av=fusion(a,v,mode="fixed",alpha0=self.config["alpha"],available=available)[0]
        self.history.append((a.copy() if available[0] else np.zeros_like(a),
                             v.copy() if available[1] else np.zeros_like(v),candidate_av.copy()))
        ga=np.mean([old[0] for old in self.history],axis=0)
        gv=np.mean([old[1] for old in self.history],axis=0)
        global_scores={"audio":ga,"video":gv,"combined":np.mean([old[2] for old in self.history],axis=0)}
        eligible={head:score>self.config["filter_threshold"] for head,score in global_scores.items()}
        ka=cosine(self.previous_audio,audio_features)
        kv=cosine(self.previous_visual,visual_features)
        kav=(ra*max(0,ka)+rv*max(0,kv))/(ra+rv+1e-6)
        ua,uv=decisiveness(a),decisiveness(v)
        gates={"audio":ua*available[0],"video":uv*available[1],
               "combined":np.minimum(ua,uv)*(1-bernoulli_disagreement(a,v))*all(available)}
        scores={"audio":a,"video":v,"combined":av}
        present={"audio":available[0],"video":available[1],"combined":any(available)}
        predictions,thresholds={},{}
        for head,state in self.states.items():
            k={"audio":ka,"video":kv,"combined":kav}[head] if self.config["threshold_rule"]=="bounded" else (1.0 if head=="audio" else kv)
            p=scores[head] if present[head] else np.zeros_like(a)
            y,tau=state.step(p,temporal_similarity=k,gate=gates[head],admissible=eligible[head])
            predictions[head]=(y & eligible[head] & present[head]).copy()
            thresholds[head]=tau.copy()
        self.previous_audio=np.asarray(audio_features).copy()
        self.previous_visual=np.asarray(visual_features).copy()
        self.steps+=1
        self.last_observed_end=float(emission_time)
        # Returned arrays never alias mutable algorithm state.
        return {"prediction":predictions,"threshold":thresholds,"alpha":alpha,
                "candidate_mask":{h:x.copy() for h,x in eligible.items()},
                "gate":{h:x.copy() for h,x in gates.items()},
                "emission_time":float(emission_time),"observed_through":float(max(observed_audio_end,observed_visual_time))}

    def state_bytes(self):
        arrays=[x for pair in self.history for x in pair]
        arrays += [x for x in (self.previous_audio,self.previous_visual) if x is not None]
        for state in self.states.values():
            arrays += [v for v in vars(state).values() if isinstance(v,np.ndarray)]
        return sum(array.nbytes for array in arrays)

def predict_causal(features,labels,config):
    # Replay helper for clip metrics; production state receives only one observation.
    model=CausalAV2A(labels,config)
    records=[]
    for t in range(len(features["audio_scores"])):
        records.append(model.step(
            audio_scores=features["audio_scores"][t],visual_scores=features["visual_scores"][t],
            audio_features=features["audio_features"][t],visual_features=features["visual_features"][t],
            observed_audio_end=features["observed_audio_end"][t],
            observed_visual_time=features["observed_visual_time"][t],
            emission_time=features["emission_times"][t],
            available=(bool(features.get("audio_available",np.ones(t+1))[t]),
                       bool(features.get("visual_available",np.ones(t+1))[t]))))
    from research.temporal import contiguous_events
    decisions={h:np.asarray([r["prediction"][h] for r in records]) for h in model.states}
    events={h:contiguous_events(y,labels) for h,y in decisions.items()}
    diagnostics={"alpha":[r["alpha"] for r in records],"emission_times":[r["emission_time"] for r in records],
                 "observed_through":[r["observed_through"] for r in records],
                 "thresholds":{h:np.asarray([r["threshold"][h] for r in records]).tolist() for h in model.states},
                 "candidate_masks":{h:np.asarray([r["candidate_mask"][h] for r in records]).tolist() for h in model.states},
                 "decisions":{h:x.astype(int).tolist() for h,x in decisions.items()},
                 "final_algorithm_state_bytes":model.state_bytes(),
                 "protocol":"causal clip replay; state resets at explicit clip start; event grouping summarizes immutable segment emissions"}
    return events,diagnostics
