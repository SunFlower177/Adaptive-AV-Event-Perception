"""Threshold and fusion rules on fixed-vocabulary scores; no model training."""
from __future__ import annotations
from collections import deque
import numpy as np
from scipy.optimize import nnls

def validate_scores(values):
    values = np.asarray(values, dtype=np.float64)
    if values.ndim != 1 or not np.isfinite(values).all() or np.any((values < 0) | (values > 1)):
        raise ValueError("Expected a finite one-dimensional score vector in [0,1]")
    return values

def decisiveness(values):
    p = validate_scores(values)
    q = np.clip(p, 1e-12, 1-1e-12)
    return np.clip(1 + (p*np.log(q)+(1-p)*np.log1p(-q))/np.log(2), 0, 1)

def reliability(values, top_k=3):
    p = validate_scores(values)
    if not len(p):
        return 0.0
    indices = np.argsort(-p, kind="stable")[:min(top_k, len(p))]
    return float(decisiveness(p)[indices].mean())

def bernoulli_disagreement(audio, visual):
    a, v = validate_scores(audio), validate_scores(visual)
    def entropy(p):
        q = np.clip(p, 1e-12, 1-1e-12)
        return -(p*np.log(q)+(1-p)*np.log1p(-q))
    return np.clip((entropy((a+v)/2)-(entropy(a)+entropy(v))/2)/np.log(2), 0, 1)

def fusion(audio, visual, *, mode="fixed", alpha0=0.45, beta=1.0, available=(True,True)):
    a, v = validate_scores(audio), validate_scores(visual)
    if a.shape != v.shape or not 0 < alpha0 < 1 or beta < 0:
        raise ValueError("Invalid fusion inputs")
    if mode not in {"fixed","reliability","hard","audio","visual"}:
        raise ValueError(f"Unknown fusion rule: {mode}")
    ra, rv = reliability(a), reliability(v)
    # A unimodal control must never fall back to the other modality.
    if mode=="audio":
        return a.copy() if available[0] else np.zeros_like(a),1.0,(ra,rv)
    if mode=="visual":
        return v.copy() if available[1] else np.zeros_like(v),0.0,(ra,rv)
    if not any(available):
        return np.zeros_like(a), alpha0, (ra,rv)
    if not available[0]:
        alpha = 0.0
    elif not available[1]:
        alpha = 1.0
    elif mode == "fixed":
        alpha = alpha0
    elif mode == "reliability":
        logit = np.log(alpha0/(1-alpha0)) + beta*np.log((ra+1e-6)/(rv+1e-6))
        alpha = float(np.clip(1/(1+np.exp(-logit)), 0.1, 0.9))
    elif mode == "hard":
        alpha = 1.0 if ra > rv else 0.0 if rv > ra else alpha0
    elif mode == "audio":
        alpha = 1.0
    elif mode == "visual":
        alpha = 0.0
    else:
        raise ValueError(f"Unknown fusion rule: {mode}")
    return alpha*a+(1-alpha)*v, alpha, (ra,rv)

def cosine(previous, current):
    if previous is None:
        return 0.0
    previous, current = np.asarray(previous), np.asarray(current)
    denominator = np.linalg.norm(previous)*np.linalg.norm(current)
    return float(np.clip(np.dot(previous,current)/denominator,-1,1)) if denominator > 1e-12 else 0.0

class OriginalThreshold:
    """AV2A recurrence with sufficient statistics; memory independent of stream length."""
    def __init__(self, classes, tau0=0.75, gamma=1.0, use_bbse=True, use_cosine=True):
        self.tau0, self.gamma = tau0, gamma
        self.use_bbse, self.use_cosine = use_bbse, use_cosine
        self.tau = np.full(classes,tau0,dtype=np.float64)
        self.counts = np.zeros(classes)
        self.confusion_sum = np.zeros((classes,classes))
        self.n = 0

    def step(self, scores, *, temporal_similarity=1.0, history_override=None, admissible=None, **_):
        raw = validate_scores(scores)
        mask = np.ones(raw.shape,dtype=bool) if admissible is None else np.asarray(admissible,dtype=bool)
        if mask.shape != raw.shape:
            raise ValueError("Candidate mask shape mismatch")
        p = np.where(mask,raw,0.0)
        if self.n:
            offset = self.tau0*np.exp(-self.gamma*self.counts)
            if self.use_cosine:
                offset *= temporal_similarity
            if self.use_bbse:
                confusion = self.confusion_sum/self.n
                weights = np.linalg.solve(confusion.T@confusion+np.eye(len(p)),confusion.T@p)
                offset *= weights*p
            self.tau = self.tau-offset
        threshold = self.tau.copy()
        prediction = (raw > threshold) & mask
        history = prediction if history_override is None else np.asarray(history_override,dtype=bool) & mask
        if history.shape != p.shape:
            raise ValueError("History shape mismatch")
        self.counts += history
        self.confusion_sum += np.outer(p,history)
        self.n += 1
        return prediction, threshold

class StaticThreshold:
    def __init__(self, classes, tau0=0.75, **_):
        self.tau = np.full(classes,tau0,dtype=np.float64)
    def step(self, scores, **_):
        p = validate_scores(scores)
        return p > self.tau, self.tau.copy()

class BoundedThreshold:
    """Fixed-anchor evidence; adaptive binary decisions never enter the state."""
    def __init__(self, classes, tau0=0.75, eta=0.2, delta=0.1, evidence_scale=0.25):
        if not 0 <= eta <= 1 or not 0 <= delta <= 1 or evidence_scale <= 0:
            raise ValueError("Invalid bounded-state parameters")
        self.tau0, self.eta, self.delta, self.evidence_scale = tau0, eta, delta, evidence_scale
        self.state = np.zeros(classes)
    def step(self, scores, *, temporal_similarity=1.0, gate=None, **_):
        p = validate_scores(scores)
        gate = decisiveness(p) if gate is None else validate_scores(gate)
        if gate.shape != p.shape:
            raise ValueError("Gate shape mismatch")
        k = float(np.clip(temporal_similarity,0,1))
        threshold = np.clip(self.tau0-self.delta*k*self.state,0.05,0.95)
        prediction = p > threshold
        evidence = np.clip((p-self.tau0)/self.evidence_scale,-1,1)
        self.state = (1-self.eta)*k*self.state + self.eta*gate*evidence
        if np.max(np.abs(self.state),initial=0) > 1+1e-12:
            raise ArithmeticError("Bounded history invariant violated")
        return prediction, threshold

class SafeguardedBBSE:
    """Predeclared robust comparator, retaining pseudo-label feedback."""
    def __init__(self, classes, tau0=0.75, gamma=1.0, window=8, ridge=1.0,
                 max_step=0.05, leak=0.05, ratio_cap=2.0):
        if window < 1 or ridge <= 0 or max_step <= 0 or not 0 < leak <= 1 or ratio_cap <= 0:
            raise ValueError("Invalid safeguarded BBSE parameters")
        self.tau0,self.gamma,self.ridge = tau0,gamma,ridge
        self.max_step,self.leak,self.ratio_cap=max_step,leak,ratio_cap
        self.tau=np.full(classes,tau0)
        self.history=deque(maxlen=window)
        self.last_diagnostics={}
    def step(self,scores,*,temporal_similarity=1.0,history_override=None,**_):
        p=validate_scores(scores)
        self.tau += self.leak*(self.tau0-self.tau)
        total=sum(weight for _,_,weight in self.history)
        if total > 1e-6:
            confusion=sum(weight*np.outer(old,decision) for old,decision,weight in self.history)/total
            augmented=np.concatenate([confusion,np.sqrt(self.ridge)*np.eye(len(p))],axis=0)
            target=np.concatenate([p,np.zeros(len(p))])
            weights,_=nnls(augmented,target,maxiter=max(3*len(p),100))
            ratio=np.clip(weights*p,0,self.ratio_cap)
            counts=sum(decision for _,decision,_ in self.history)
            offset=self.tau0*np.exp(-self.gamma*counts)*temporal_similarity*ratio
            self.tau -= np.clip(offset,-self.max_step,self.max_step)
            self.last_diagnostics={"history_weight":total,
                "regularized_condition":float(np.linalg.cond(confusion.T@confusion+self.ridge*np.eye(len(p))))}
        else:
            self.last_diagnostics={"history_weight":total,"fallback":"anchor"}
        self.tau=np.clip(self.tau,0.05,0.95)
        prediction=p>self.tau
        history=prediction if history_override is None else np.asarray(history_override,dtype=bool)
        self.history.append((p.copy(),history.copy(),reliability(p)))
        return prediction,self.tau.copy()

def contiguous_events(binary, labels):
    binary=np.asarray(binary,dtype=bool)
    if binary.ndim != 2 or binary.shape[1] != len(labels):
        raise ValueError("Expected T by C decisions")
    events=[]
    for c,label in enumerate(labels):
        changes=np.diff(np.r_[False,binary[:,c],False].astype(np.int8))
        for start,end in zip(np.flatnonzero(changes==1),np.flatnonzero(changes==-1)):
            events.append({"event_label":label.lower(),"start":int(start),"end":int(end)})
    return events
