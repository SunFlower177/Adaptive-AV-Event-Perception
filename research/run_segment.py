"""Matched-input experiments using frozen, cacheable encoders."""
from __future__ import annotations
import argparse
import datetime as dt
import json
from pathlib import Path
import random
import time
import numpy as np
import yaml
from research.artifacts import ROOT, RunRecord
from research.assets import checkpoint_lock
from research.audit import llp_labels
from research.populations import population_for,labels_for
from research.evaluate_ave import evaluate_ave
from research.temporal import fusion
from research.features import FrozenFeatures
from research.engine import predict_offline, validate_config
from research.streaming import predict_causal, CausalAV2A
from research.evaluate import evaluate_llp
from research.runtime import configure
from research.corruptions import CONDITIONS,specification,CorruptedFeatures,transform_truth

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--config",type=Path,required=True)
    parser.add_argument("--run-id")
    parser.add_argument("--condition",choices=list(CONDITIONS),default="clean")
    parser.add_argument("--realization-seed",type=int,default=13)
    parser.add_argument("--burst",type=int,nargs=2,metavar=("START","END"),
                        help="Corrupt only bins in this half-open interval; shifts excluded")
    parser.add_argument("--limit",type=int)
    parser.add_argument("--population",type=Path,help="Frozen JSON list of clip IDs, within the configured split")
    parser.add_argument("--purpose",choices=["smoke","pilot","evaluation"],default="smoke")
    args=parser.parse_args()
    config=yaml.safe_load(args.config.read_text(encoding="utf-8"))
    labels=labels_for(config["dataset"])
    causal=config["variant"] in {"A4","A5"}
    if causal:
        CausalAV2A(labels,config)
    else:
        validate_config(config)
    if config["dataset"]=="AVE" and "shift" in args.condition:
        raise ValueError("AVE joint-only annotations cannot reconstruct modality-shifted labels; use LLP")
    population,missing=population_for(config["dataset"],config["split"])
    expected_population_size=len(population)+len(missing)
    available_ids={r["clip_id"] for r in population}
    if args.population:
        selected=json.loads(args.population.read_text(encoding="utf-8"))
        if len(selected)!=len(set(selected)):
            raise ValueError("Duplicate frozen population IDs")
        available={r["clip_id"]:r for r in population}
        absent=set(selected)-set(available)
        if absent:
            raise ValueError(f"Frozen population has unavailable or out-of-split clips: {sorted(absent)}")
        population=[available[key] for key in selected]
    if args.limit is not None:
        if args.limit<=0 or len(population)<args.limit:
            raise ValueError("Insufficient valid clips for requested limit")
        population=population[:args.limit]
    if not population:
        raise ValueError("Empty population")
    config|={"expected_population_size":expected_population_size,"selected_population_size":len(population),
              "excluded_available_ids":sorted(available_ids-{r["clip_id"] for r in population}),
              "coverage_fraction":len(population)/expected_population_size,"purpose":args.purpose,"limit":args.limit,"expected_missing_ids":missing,"frozen_population_file":str(args.population) if args.population else None}
    lock=checkpoint_lock()
    configure()
    random.seed(config["seed"])
    np.random.seed(config["seed"])
    corruption=specification(args.condition,args.realization_seed)
    if args.burst is not None:
        if args.condition=="clean" or "shift" in args.condition or not 0<=args.burst[0]<args.burst[1]<=10:
            raise ValueError("Unsupported burst interval/condition")
        corruption["active_bins"]=args.burst
    config["corruption"]=corruption
    method_keys={"variant","dataset","alpha","filter_threshold","threshold_stage1","threshold_stage2",
                 "gamma","fusion_rule","threshold_rule","candidate_filter","verification",
                 "beta","eta","delta","candidate_window","score_scope"}
    method_config={key:value for key,value in config.items() if key in method_keys}
    extractor=(FrozenFeatures(labels,lock,config["audio_window_seconds"]) if args.condition=="clean" else
               CorruptedFeatures(labels,lock,config["audio_window_seconds"],corruption))
    run_id=args.run_id or config["variant"].lower()+"-"+args.purpose+"-"+dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%S%f")
    with RunRecord(run_id,config,population=population,checkpoints=lock,seed=config["seed"],
                   kind="matched_"+args.purpose) as run:
        predictions={head:[] for head in ("audio","video","combined")}
        diagnostics=[]
        ave_scores={}
        for row in population:
            started=time.perf_counter()
            features,cache=extractor.segments(row,causal=causal)
            if causal:
                events,details=predict_causal(features,labels,method_config)
            else:
                events,details=predict_offline(features,labels,method_config,
                    refine=lambda start,end:extractor.interval(row,start,end))
            for head in predictions:
                predictions[head].append({row["source_id"]:events[head]})
            if config["dataset"]=="AVE":
                combined=[]
                for t,(a,v) in enumerate(zip(features["audio_scores"],features["visual_scores"])):
                    available=(bool(features.get("audio_available",np.ones(t+1))[t]),
                               bool(features.get("visual_available",np.ones(t+1))[t]))
                    combined.append(fusion(a,v,mode=config["fusion_rule"],alpha0=config["alpha"],
                                           beta=config["beta"],available=available)[0])
                ave_scores[row["source_id"]]={"audio":features["audio_scores"],
                    "video":features["visual_scores"],"combined":np.asarray(combined)}
            details|={"clip_id":row["clip_id"],"feature_record":cache,
                      "runtime_seconds":time.perf_counter()-started}
            diagnostics.append(details)
            print(json.dumps({"clip_id":row["clip_id"],"runtime_seconds":details["runtime_seconds"],
                              "feature_cache_hit":cache["cache_hit"]}),flush=True)
        metrics=(evaluate_llp(predictions,population,labels,truth_transform=lambda truth:transform_truth(truth,corruption))
                 if config["dataset"]=="LLP" else evaluate_ave(predictions,population,labels,ave_scores))
        run.finish(metrics=metrics,predictions=predictions,diagnostics={
            "clips":diagnostics,"feature_spec":extractor.spec,
            "not_full_benchmark":args.purpose!="evaluation" or len(population)!=expected_population_size,
            "latency_note":"Includes cache lookup; do not treat cached runs as live encoder latency"})
        print(json.dumps({"run_id":run_id,"status":"completed","clips":len(population),
                          "purpose":args.purpose,"metrics":metrics["aggregate"]}),flush=True)

if __name__=="__main__":
    main()
