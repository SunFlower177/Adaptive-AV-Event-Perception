"""Real raw-corruption counterfactuals with candidate selection held fixed for attribution."""
from __future__ import annotations
import argparse,datetime as dt,json
from pathlib import Path
import numpy as np
from research.artifacts import ROOT,RunRecord
from research.assets import checkpoint_lock
from research.populations import population_for,labels_for
from research.features import FrozenFeatures
from research.corruptions import CorruptedFeatures,specification
from research.error_propagation import RULES,simulate,effect_metrics
from research.evaluate import llp_ground_truth
from research.temporal import decisiveness,bernoulli_disagreement,cosine,reliability
from research.runtime import configure

def channels(features,mask,alpha=.45):
    a,v=features["audio_scores"],features["visual_scores"]
    scores=alpha*a+(1-alpha)*v
    gates=[];kv=[];kav=[]
    for t in range(len(a)):
        ka=cosine(None if t==0 else features["audio_features"][t-1],features["audio_features"][t])
        visual=cosine(None if t==0 else features["visual_features"][t-1],features["visual_features"][t])
        ra,rv=reliability(a[t]),reliability(v[t])
        kv.append(visual);kav.append((ra*max(0,ka)+rv*max(0,visual))/(ra+rv+1e-6))
        gates.append(np.minimum(decisiveness(a[t]),decisiveness(v[t]))*
                     (1-bernoulli_disagreement(a[t],v[t])))
    return scores[:,mask],np.asarray(gates)[:,mask],np.asarray(kv),np.asarray(kav)

def share_encoder(reference,target):
    if reference.labels!=target.labels or reference.lock!=target.lock:
        raise ValueError("Cannot share encoders across different checkpoints or vocabularies")
    target._model=reference.model
    target.text_a,target.text_v=reference.text_a,reference.text_v

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--population",type=Path,required=True)
    parser.add_argument("--purpose",choices=["smoke","mechanism"],default="smoke")
    parser.add_argument("--realization-seed",type=int,default=13)
    args=parser.parse_args()
    available,_=population_for("LLP","development")
    by_id={row["clip_id"]:row for row in available}
    ids=json.loads(args.population.read_text(encoding="utf-8"))
    if len(ids)!=len(set(ids)) or not ids or not set(ids)<=set(by_id):
        raise ValueError("Expected distinct verified development IDs")
    population=[by_id[key] for key in ids]
    labels=labels_for("LLP");lock=checkpoint_lock();configure()
    config={"purpose":args.purpose,"dataset":"LLP","split":"development",
            "alpha":.45,"candidate_threshold":.5,"burst_interval":[2,4],
            "conditions":["noise_0db","blur_severe"],"realization_seed":args.realization_seed,
            "candidate_policy":"hold clean full-video candidate set fixed; diagnostic oracle, not deployable",
            "rules":RULES,"real_recovery_horizon":"five clean-score bins after the two-second audio context clears",
            "history_intervention":"first eligible opportunity in bins 1..3, chosen using clean original decisions and ground truth",
            "frozen_population_file":str(args.population)}
    run_id="propagation-real-"+args.purpose+"-"+dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%S%f")
    with RunRecord(run_id,config,population=population,checkpoints=lock,seed=42,kind="mechanism_real_"+args.purpose) as run:
        encoder=FrozenFeatures(labels,lock,2)
        corrupted={}
        for condition in config["conditions"]:
            spec=specification(condition,args.realization_seed)|{"active_bins":[2,4]}
            extractor=CorruptedFeatures(labels,lock,2,spec)
            share_encoder(encoder,extractor)
            corrupted[condition]=extractor
        rows=[];predictions={};diagnostics=[]
        for row in population:
            clean,clean_record=encoder.segments(row)
            mask=(.45*clean["global_audio_scores"]+.55*clean["global_visual_scores"])>.5
            if not mask.any():
                diagnostics.append({"clip_id":row["clip_id"],"skipped":"no clean candidates"});continue
            truth=llp_ground_truth(row["clip_id"],labels)[2].T[:,mask].astype(bool)
            clean_p,clean_g,clean_kv,clean_kav=channels(clean,mask)
            original=simulate(clean_p,"original",similarity=clean_kv,gates=clean_g)
            baselines={rule:simulate(clean_p,rule,similarity=clean_kav if rule=="bounded" else clean_kv,
                                    gates=clean_g,clean_states=original[2]) for rule in RULES}
            interventions=[]
            for condition,positive in [("false_positive_history",True),("false_negative_history",False)]:
                opportunity=None
                for t in range(1,4):
                    eligible=np.flatnonzero((~truth[t]&~original[0][t]) if positive else (truth[t]&original[0][t]))
                    if len(eligible):
                        opportunity={"time":t,"category":int(eligible[0]),"value":positive};break
                if opportunity is None:
                    diagnostics.append({"clip_id":row["clip_id"],"condition":condition,"skipped":"no eligible early intervention"})
                else:interventions.append((condition,clean_p,clean_g,clean_kv,clean_kav,opportunity,opportunity["time"]+1,None))
            for condition,extractor in corrupted.items():
                damaged,record=extractor.segments(row)
                p,g,kv,kav=channels(damaged,mask)
                # This is a true raw-input burst, not a splice of features from incompatible audio windows.
                np.testing.assert_array_equal(p[5:],clean_p[5:],err_msg="Scores not restored after raw corruption/context ends")
                interventions.append((condition,p,g,kv,kav,None,5,record))
            for condition,p,g,kv,kav,injection,after,feature_record in interventions:
                for rule in RULES:
                    result=simulate(p,rule,injection=injection,clean_states=original[2],
                                    similarity=kav if rule=="bounded" else kv,gates=g)
                    baseline=baselines[rule]
                    effect=effect_metrics(baseline[0],result[0],baseline[1],result[1],truth,after)
                    rows.append({"clip_id":row["clip_id"],"source_id":row["source_id"],"rule":rule,
                                 "condition":condition,"after_bin":after,"injection":injection,**effect})
                    key=row["clip_id"]+"/"+rule+"/"+condition
                    predictions[key]={"clean":baseline[0].astype(int).tolist(),
                                      "intervened":result[0].astype(int).tolist(),"truth":truth.astype(int).tolist()}
                    diagnostics.append({"clip_id":row["clip_id"],"rule":rule,"condition":condition,
                        "selected_labels":[name for name,keep in zip(labels,mask) if keep],
                        "clean_threshold":baseline[1].tolist(),"intervened_threshold":result[1].tolist(),
                        "clean_scores":clean_p.tolist(),"intervened_scores":p.tolist(),
                        "clean_feature_record":clean_record,"corrupt_feature_record":feature_record})
            print(json.dumps({"clip_id":row["clip_id"],"interventions":len(interventions),"status":"completed"}),flush=True)
        if not rows:raise RuntimeError("No usable real mechanism observations")
        run.finish(metrics={"per_clip_condition":rows,"n_clips":len(population),
                            "scope":"AV threshold-state diagnostic with fixed clean candidates; not deployment accuracy",
                            "purpose":args.purpose,"censoring":"recovery beyond available clean suffix is right-censored"},
                   predictions=predictions,diagnostics={"records":diagnostics})
        print(json.dumps({"run_id":run_id,"status":"completed","clips":len(population),"effect_rows":len(rows)}),flush=True)

if __name__=="__main__":main()
