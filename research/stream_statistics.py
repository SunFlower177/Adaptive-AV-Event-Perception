"""Stream-cluster estimands, processing backlog, and finite-horizon recovery."""
from __future__ import annotations
import numpy as np
from research.statistics import paired_bootstrap
from research.stream_records import unpack_prefix

def latency_summary(seconds,emissions=None):
    values=np.asarray(seconds,dtype=float)
    times=np.arange(1,len(values)+1,dtype=float) if emissions is None else np.asarray(emissions,dtype=float)
    if values.ndim!=1 or times.shape!=values.shape or not len(values) or not np.isfinite(values).all() or np.any(values<0):
        raise ValueError("Expected finite nonnegative per-emission processing times")
    if not np.isfinite(times).all() or (len(times)>1 and not np.allclose(np.diff(times),1)):
        raise ValueError("Expected one-second observation cadence")
    finish=-np.inf;latencies=[]
    for available,cost in zip(times,values):
        finish=max(finish,available)+cost
        latencies.append(finish-(available-1))
    return {"n_emissions":len(values),"processing_mean_seconds":float(values.mean()),
        "processing_median_seconds":float(np.median(values)),"processing_p95_seconds":float(np.quantile(values,.95)),
        "processing_p99_seconds":float(np.quantile(values,.99)),"fraction_processing_over_one_second":float((values>1).mean()),
        "real_time_factor":float(values.sum()/len(values)),
        "simulated_accumulation_plus_processing_p95_seconds":float(np.quantile(latencies,.95)),
        "simulated_accumulation_plus_processing_max_seconds":float(max(latencies)),
        "simulated_final_backlog_seconds":float(finish-times[-1]),
        "note":"Preloaded model, observed component costs on one-second cadence; simulated serial backlog, not measured camera/transport latency"}

def cluster_comparison(rows,reference,candidate,metric,expected_replicates):
    """Each stream contributes once after averaging paired order/seed replicates."""
    indexed={}
    for row in rows:
        if row["model"] not in {reference,candidate}:continue
        key=(row["stream_id"],row["replicate"],row["model"])
        if key in indexed:raise ValueError("Duplicate stream/model/replicate")
        value=float(row["metrics"][metric])
        if not np.isfinite(value):raise ValueError("Nonfinite stream metric")
        indexed[key]=value
    groups=sorted({key[0] for key in indexed})
    if not groups:raise ValueError("No stream groups")
    first=[];second=[]
    for group in groups:
        for model in (reference,candidate):
            if {key[1] for key in indexed if key[0]==group and key[2]==model}!=set(expected_replicates):
                raise ValueError("Incomplete stream replicates; do not weight partial groups")
        first.append(np.mean([indexed[(group,r,candidate)] for r in expected_replicates]))
        second.append(np.mean([indexed[(group,r,reference)] for r in expected_replicates]))
    return {"reference":reference,"candidate":candidate,"metric":metric,
        "reference_mean":float(np.mean(second)),"candidate_mean":float(np.mean(first)),
        "cluster_unit":"complete stream group, with order/seed averaging before paired resampling",
        **paired_bootstrap(first,second)}

def sustained_recovery(errors,*,minimum_suffix=3):
    values=np.asarray(errors)
    if values.ndim!=1 or not len(values) or minimum_suffix<1:raise ValueError("Invalid recovery series")
    for i in range(max(0,len(values)-minimum_suffix+1)):
        if np.all(values[i:]==0):return {"delay_bins":i,"right_censored":False,"horizon_bins":len(values)}
    return {"delay_bins":None,"right_censored":True,"horizon_bins":len(values)}

def paired_recovery(clean,staged,*,start_bin=90,threshold_tolerance=1e-3,minimum_suffix=3):
    """Counterfactual clean suffix; require exact current-input restoration first."""
    if len(clean)!=len(staged) or not 0<=start_bin<len(clean):raise ValueError("Unmatched recovery horizon")
    for a,b in zip(clean,staged):
        if (a["emission_time"],a["source_clip"],a["source_bin"])!=(b["emission_time"],b["source_clip"],b["source_bin"]):
            raise ValueError("Unmatched stream order or emission")
    restored=[]
    for a,b in zip(clean[start_bin:],staged[start_bin:]):
        va,vb=unpack_prefix(a["prefix_inputs"]),unpack_prefix(b["prefix_inputs"])
        restored.append(all(np.array_equal(va[k],vb[k]) for k in va))
    # Match current observations and the previous embeddings that determine k_t.
    # Candidate/threshold history is deliberately NOT reset or matched.
    observation_start=next((i for i in range(len(restored)) if all(restored[i:])),None)
    if observation_start is None:return {"eligible":False,"reason":"No exactly restored observation suffix","records":[]}
    start=None
    for i in range(observation_start,len(restored)):
        previous=start_bin+i-1
        if previous<0:
            start=i;break
        va=unpack_prefix(clean[previous]["prefix_inputs"]);vb=unpack_prefix(staged[previous]["prefix_inputs"])
        if all(np.array_equal(va[key],vb[key]) for key in ("audio_features","visual_features")):
            start=i;break
    if start is None:return {"eligible":False,"reason":"No restored current/previous embedding suffix","records":[]}
    if len(clean)-start_bin-start<minimum_suffix:
        return {"eligible":False,"reason":"Restored input suffix shorter than required observation horizon","records":[],
                "restored_start_bin":start_bin+start,"horizon_bins":len(clean)-start_bin-start}
    rows=[]
    for model in clean[0]["models"]:
        for head in ("audio","video","combined"):
            decisions=[];displacement=[];max_displacement=[]
            for a,b in zip(clean[start_bin+start:],staged[start_bin+start:]):
                left,right=a["models"][model],b["models"][model]
                decisions.append(int(np.count_nonzero(np.asarray(left["prediction"][head])!=right["prediction"][head])))
                difference=np.abs(np.asarray(left["threshold"][head])-right["threshold"][head])
                displacement.append(float(np.mean(difference)));max_displacement.append(float(np.max(difference)))
            rows.append({"model":model,"head":head,"decision_changed_class_bins":sum(decisions),
                "threshold_mean_absolute_displacement":float(np.mean(displacement)),
                "decision_changes_by_bin":decisions,"threshold_mean_displacement_by_bin":displacement,
                "threshold_max_displacement_by_bin":max_displacement,
                "decision_recovery":sustained_recovery(decisions,minimum_suffix=minimum_suffix),
                "threshold_recovery":sustained_recovery(np.asarray(max_displacement)>threshold_tolerance,
                                                       minimum_suffix=minimum_suffix)})
    return {"eligible":True,"restored_start_bin":start_bin+start,"current_observation_carryover_bins":observation_start,"previous_embedding_carryover_bins":start-observation_start,
        "horizon_bins":len(clean)-start_bin-start,"threshold_tolerance":threshold_tolerance,
        "minimum_observed_suffix":minimum_suffix,"records":rows,
        "note":f"Relative to clean counterfactual, not correctness; remaining finite suffix must stay recovered, with at least {minimum_suffix} observed bins"}
