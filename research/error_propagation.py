"""Counterfactual threshold-state interventions; synthetic mechanism study, not a benchmark."""
from __future__ import annotations
import argparse,copy,datetime as dt,json
import numpy as np
from research.artifacts import ROOT,RunRecord,write_json
from research.temporal import OriginalThreshold,SafeguardedBBSE,BoundedThreshold,decisiveness
from research.statistics import paired_bootstrap

RULES=("original","safeguarded_bbse","bounded","oracle_clean_history")

def make_state(rule,classes):
    if rule in {"original","oracle_clean_history"}:return OriginalThreshold(classes)
    if rule=="safeguarded_bbse":return SafeguardedBBSE(classes)
    if rule=="bounded":return BoundedThreshold(classes)
    raise ValueError(rule)

def simulate(scores,rule,*,injection=None,clean_states=None,similarity=.95,gates=None):
    state=make_state(rule,scores.shape[1])
    predictions=[];thresholds=[];snapshots=[]
    for t,p in enumerate(scores):
        if rule=="oracle_clean_history" and t and clean_states is not None:
            # Counterfactual clean sufficient statistics only. The adaptive threshold
            # remains this run's own state, so direct score-induced displacement survives.
            history=clean_states[t-1]
            state.counts=history.counts.copy()
            state.confusion_sum=history.confusion_sum.copy()
            state.n=history.n
        current_similarity=similarity if np.isscalar(similarity) else similarity[t]
        y,tau=state.step(p,temporal_similarity=current_similarity,gate=decisiveness(p) if gates is None else gates[t])
        if injection and t==injection["time"] and rule!="oracle_clean_history":
            c,value=injection["category"],injection["value"]
            forced=y.copy();forced[c]=value
            if rule=="original":
                difference=forced.astype(float)-y.astype(float)
                state.counts+=difference
                state.confusion_sum+=np.outer(p,difference)
            elif rule=="safeguarded_bbse":
                old,_,weight=state.history[-1]
                state.history[-1]=(old,forced,weight)
            # Bounded state has no binary history; this intervention has no target there.
        predictions.append(y.copy());thresholds.append(tau.copy());snapshots.append(copy.deepcopy(state))
    return np.asarray(predictions),np.asarray(thresholds),snapshots

def effect_metrics(clean_y,changed_y,clean_tau,changed_tau,truth,after):
    cy,py,gt=clean_y[after:],changed_y[after:],truth[after:].astype(bool)
    displacement=np.max(np.abs(clean_tau[after:]-changed_tau[after:]),axis=1)
    changed=np.any(cy!=py,axis=1)
    bad=np.flatnonzero((displacement>1e-3)|changed)
    recovery=0 if not len(bad) else int(bad[-1]+1)
    censored=recovery==len(displacement)
    return {"future_decision_changes":int(np.sum(cy!=py)),
            "threshold_displacement_auc":float(displacement.sum()),
            "max_threshold_displacement":float(displacement.max(initial=0)),
            "future_fp_delta":int(np.sum(py&~gt)-np.sum(cy&~gt)),
            "future_fn_delta":int(np.sum(~py&gt)-np.sum(~cy&gt)),
            "recovery_segments":None if censored else recovery,"recovery_censored":censored}

def synthetic(seed,length=64,classes=6):
    rng=np.random.default_rng(seed)
    blocks=rng.random((length//8+1,classes))<.35
    truth=np.repeat(blocks,8,axis=0)[:length]
    truth[:4,0]=False;truth[:4,1]=True
    scores=np.clip(np.where(truth,.82,.56)+rng.normal(0,.06,(length,classes)),.01,.99)
    scores[:4,0]=.1;scores[:4,1]=.95
    return scores,truth

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--sequences",type=int,default=32)
    args=parser.parse_args()
    if args.sequences<2:raise ValueError("At least two diagnostic sequences required")
    config={"kind":"synthetic_mechanism","sequences":args.sequences,"length":64,"classes":6,
            "injection_time":3,"score_burst_length":2,"similarity":.95,"recovery_tolerance":.001,
            "rules":RULES,"conditions":["false_positive_history","false_negative_history","score_burst"],
            "note":"No empirical robustness or accuracy conclusion follows from this diagnostic alone"}
    run_id="propagation-synthetic-"+dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%S%f")
    population=[{"synthetic_seed":seed} for seed in range(args.sequences)]
    with RunRecord(run_id,config,population=population,checkpoints={},seed=42,kind="mechanism_synthetic") as run:
        rows=[];predictions={};examples=[]
        for seed in range(args.sequences):
            scores,truth=synthetic(seed)
            original=simulate(scores,"original")
            assert not original[0][3,0] and original[0][3,1]
            for rule in RULES:
                baseline=simulate(scores,rule,clean_states=original[2])
                for condition in config["conditions"]:
                    perturbed=scores.copy();injection=None
                    if condition=="score_burst":
                        perturbed[3:5,0]=.99;perturbed[3:5,1]=.01;after=5
                    else:
                        positive=condition=="false_positive_history"
                        injection={"time":3,"category":0 if positive else 1,"value":positive}
                        after=4
                    result=simulate(perturbed,rule,injection=injection,clean_states=original[2])
                    effect=effect_metrics(baseline[0],result[0],baseline[1],result[1],truth,after)
                    rows.append({"seed":seed,"rule":rule,"condition":condition,**effect})
                    key=f"{seed}/{rule}/{condition}"
                    predictions[key]={"clean":baseline[0].astype(int).tolist(),
                                      "perturbed":result[0].astype(int).tolist()}
                    if seed==0:
                        examples.append({"rule":rule,"condition":condition,"truth":truth.astype(int).tolist(),
                                         "clean_threshold":baseline[1].tolist(),"perturbed_threshold":result[1].tolist(),
                                         "clean_scores":scores.tolist(),"perturbed_scores":perturbed.tolist()})
        comparisons=[]
        for condition in config["conditions"]:
            reference=[r for r in rows if r["rule"]=="original" and r["condition"]==condition]
            for rule in RULES[1:]:
                current=[r for r in rows if r["rule"]==rule and r["condition"]==condition]
                for metric in ("future_decision_changes","threshold_displacement_auc","future_fp_delta","future_fn_delta"):
                    comparisons.append({"condition":condition,"rule":rule,"reference":"original","metric":metric,
                        **paired_bootstrap([r[metric] for r in current],[r[metric] for r in reference])})
        metrics={"per_sequence":rows,"paired_comparisons":comparisons,
                 "resampling_unit":"synthetic score-sequence seed, not benchmark video",
                 "claim_limit":"structural feedback sensitivity and score-burst sensitivity only"}
        run.finish(metrics=metrics,predictions=predictions,diagnostics={"example_seed":0,"trajectories":examples})
        output={"run_id":run_id,"status":"completed","sequences":args.sequences,"conditions":3,"rules":4}
        write_json(ROOT/"results/processed/propagation-synthetic-latest.json",output)
        print(json.dumps(output),flush=True)

if __name__=="__main__":main()
