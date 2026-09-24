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
from research.run_baseline import available_population
from research.features import FrozenFeatures
from research.engine import predict_offline, validate_config
from research.streaming import predict_causal, CausalAV2A
from research.evaluate import evaluate_llp
from research.runtime import configure

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--config",type=Path,required=True)
    parser.add_argument("--run-id")
    parser.add_argument("--limit",type=int)
    parser.add_argument("--population",type=Path,help="Frozen JSON list of clip IDs, within the configured split")
    parser.add_argument("--purpose",choices=["smoke","pilot","evaluation"],default="smoke")
    args=parser.parse_args()
    config=yaml.safe_load(args.config.read_text(encoding="utf-8"))
    causal=config["variant"] in {"A4","A5"}
    if causal:
        CausalAV2A(llp_labels(),config)
    else:
        validate_config(config)
    if config["dataset"]!="LLP":
        raise ValueError("AVE runner integration follows matched LLP validation")
    population,missing=available_population(config["split"])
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
    config|={"purpose":args.purpose,"limit":args.limit,"expected_missing_ids":missing,"frozen_population_file":str(args.population) if args.population else None}
    lock=checkpoint_lock()
    configure()
    random.seed(config["seed"])
    np.random.seed(config["seed"])
    labels=llp_labels()
    extractor=FrozenFeatures(labels,lock,config["audio_window_seconds"])
    run_id=args.run_id or config["variant"].lower()+"-"+args.purpose+"-"+dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%S%f")
    with RunRecord(run_id,config,population=population,checkpoints=lock,seed=config["seed"],
                   kind="matched_"+args.purpose) as run:
        predictions={head:[] for head in ("audio","video","combined")}
        diagnostics=[]
        for row in population:
            started=time.perf_counter()
            features,cache=extractor.segments(row,causal=causal)
            if causal:
                events,details=predict_causal(features,labels,config)
            else:
                events,details=predict_offline(features,labels,config,
                    refine=lambda start,end:extractor.interval(row,start,end))
            for head in predictions:
                predictions[head].append({row["source_id"]:events[head]})
            details|={"clip_id":row["clip_id"],"feature_record":cache,
                      "runtime_seconds":time.perf_counter()-started}
            diagnostics.append(details)
            print(json.dumps({"clip_id":row["clip_id"],"runtime_seconds":details["runtime_seconds"],
                              "feature_cache_hit":cache["cache_hit"]}),flush=True)
        metrics=evaluate_llp(predictions,population,labels)
        run.finish(metrics=metrics,predictions=predictions,diagnostics={
            "clips":diagnostics,"feature_spec":extractor.spec,
            "not_full_benchmark":args.purpose!="evaluation" or bool(args.limit),
            "latency_note":"Includes cache lookup; do not treat cached runs as live encoder latency"})
        print(json.dumps({"run_id":run_id,"status":"completed","clips":len(population),
                          "purpose":args.purpose,"metrics":metrics["aggregate"]}),flush=True)

if __name__=="__main__":
    main()
