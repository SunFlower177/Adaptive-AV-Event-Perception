"""100 distinct-clip hardware pilot; never uses test targets for method selection."""
from __future__ import annotations
import argparse,datetime as dt,json,time
import numpy as np
import psutil
from research.artifacts import ROOT,RunRecord,write_json
from research.assets import checkpoint_lock
from research.features import FrozenFeatures
from research.populations import labels_for,population_for
from research.runtime import configure

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--dataset",choices=["LLP","AVE"],default="AVE")
    parser.add_argument("--clips",type=int,default=100)
    args=parser.parse_args()
    split="test" if args.dataset=="AVE" else "development"
    population,missing=population_for(args.dataset,split)
    if args.clips<1 or len(population)<args.clips:
        raise ValueError("The pilot requires the requested number of distinct verified clips")
    population=population[:args.clips]
    configure()
    import torch
    labels=labels_for(args.dataset);lock=checkpoint_lock()
    config={"dataset":args.dataset,"split":split,"clips":args.clips,"purpose":"hardware_runtime_only",
            "protocol":"fixed alphabetical clip order; no task accuracy computed or used for selection",
            "audio_window_seconds":2,"input":"ten segment windows plus separate offline global context",
            "expected_missing_ids":missing}
    run_id="runtime-pilot-"+args.dataset.lower()+"-"+dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%S%f")
    with RunRecord(run_id,config,population=population,checkpoints=lock,seed=42,kind="runtime_pilot") as run:
        extractor=FrozenFeatures(labels,lock,2)
        started=time.perf_counter();extractor.model;torch.cuda.synchronize()
        model_load_seconds=time.perf_counter()-started
        torch.cuda.reset_peak_memory_stats()
        records=[];scores={}
        process=psutil.Process()
        for row in population:
            tick=time.perf_counter()
            features,cache=extractor.segments(row)
            torch.cuda.synchronize()
            seconds=time.perf_counter()-tick
            records.append({"clip_id":row["clip_id"],"seconds":seconds,"cache":cache,
                            "segment_seconds":features["segment_runtime_seconds"].tolist(),
                            "sampled_process_rss_bytes":process.memory_info().rss})
            scores[row["clip_id"]]={"audio":features["audio_scores"].tolist(),
                                    "visual":features["visual_scores"].tolist()}
            print(json.dumps({"completed":len(records),"total":len(population),"seconds":seconds,
                              "cache_hit":cache["cache_hit"]}),flush=True)
        fresh=[r for r in records if not r["cache"]["cache_hit"]]
        warm=fresh[1:] if len(fresh)>1 else fresh
        times=[r["seconds"] for r in fresh]
        segment_times=[s for r in warm for s in r["segment_seconds"]]
        metrics={"unique_clips":len(records),"fresh_encoder_clips":len(fresh),
            "model_load_seconds":model_load_seconds,
            "fresh_clip_mean_seconds":float(np.mean(times)) if times else None,
            "fresh_clip_median_seconds":float(np.median(times)) if times else None,
            "warm_clip_mean_seconds":float(np.mean([r["seconds"] for r in warm])) if warm else None,
            "warm_segment_p50_seconds":float(np.percentile(segment_times,50)) if segment_times else None,
            "warm_segment_p95_seconds":float(np.percentile(segment_times,95)) if segment_times else None,
            "peak_gpu_allocated_bytes":torch.cuda.max_memory_allocated(),
            "peak_gpu_reserved_bytes":torch.cuda.max_memory_reserved(),
            "max_sampled_rss_bytes":max(r["sampled_process_rss_bytes"] for r in records),
            "latency_excludes":"live transport, camera/codec buffering; offline candidate refinement",
            "quality_metrics_computed":False}
        run.finish(metrics=metrics,predictions=scores,diagnostics={"clips":records,"feature_spec":extractor.spec})
        print(json.dumps({"run_id":run_id,**metrics}),flush=True)

if __name__=="__main__":main()
