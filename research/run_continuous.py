"""Replay raw concatenated observations with continuous state and matched oracle-reset controls."""
from __future__ import annotations
import argparse,datetime as dt,json,time
from pathlib import Path
import numpy as np
import yaml
import psutil
from research.artifacts import ROOT,RunRecord,sha256,write_json
from research.assets import checkpoint_lock
from research.populations import population_for,labels_for
from research.features import FrozenFeatures,MediaSource
from research.corruptions import Corruption,CorruptedSource,specification
from research.causal_features import CausalFeatureStream
from research.streaming import CausalAV2A
from research.evaluate import llp_ground_truth,llp_clip_metrics
from research.evaluate_ave import event_counts,f1_counts
from research.runtime import configure
from research.annotation_eligibility import validate_population
from research.stream_records import pack_prefix
from research.transition_metrics import transition_records,transition_summary

def condition_for(profile,clip_index):
    if profile=="clean":return "clean"
    if profile!="staged_noise_blur":raise ValueError("Unknown continuous corruption profile")
    return "noise_0db" if 3<=clip_index<6 else "blur_severe" if 6<=clip_index<9 else "clean"

def stream_metrics(predicted,truth):
    from eval_metrics import segment_level
    a,v,event,av=segment_level(*predicted,*truth)
    metrics={"audio_class_macro_segment_f1":100*a,"visual_class_macro_segment_f1":100*v,
             "av_class_macro_segment_f1":100*av,"type_class_macro_segment_f1":100*(a+v+av)/3,
             "av_pooled_modalities_class_macro_segment_f1":100*event}
    for head,p,y in zip(("audio","visual","av"),predicted,truth):
        counts=event_counts(p.astype(bool),y.astype(bool))
        metrics[head+"_strict_event_f1"]=100*f1_counts(counts)
        positive=int(y.sum());tp=int((p*y).sum())
        metrics[head+"_positive_bins"]=int(p.sum())
        metrics[head+"_recall"]=tp/positive if positive else None
    return metrics

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--streams",type=Path,required=True)
    parser.add_argument("--a4-config",type=Path,default=ROOT/"configs/a4.yaml")
    parser.add_argument("--a5-config",type=Path,default=ROOT/"configs/a5.yaml")
    parser.add_argument("--causal-freeze",type=Path,help="Required for evaluation; defaults allowed only for integration smoke")
    parser.add_argument("--profile",choices=["clean","staged_noise_blur"],default="clean")
    parser.add_argument("--order",choices=["forward","reverse"],default="forward")
    parser.add_argument("--realization-seed",type=int,default=13)
    parser.add_argument("--limit-streams",type=int)
    parser.add_argument("--resume-from",help="Copy complete streams from a stopped identical run")
    parser.add_argument("--check-only",action="store_true")
    parser.add_argument("--purpose",choices=["smoke","evaluation"],default="smoke")
    args=parser.parse_args()
    spec=json.loads(args.streams.read_text(encoding="utf-8"))
    if spec["clips_per_stream"]!=10:raise ValueError("Current staged protocol requires 100-second streams")
    groups=spec["streams"]
    if args.limit_streams:
        if args.limit_streams<1:raise ValueError("Invalid limit")
        groups=groups[:args.limit_streams]
    settings={key:yaml.safe_load(path.read_text(encoding="utf-8")) for key,path in
              (("A4",args.a4_config),("A5",args.a5_config))}
    frozen=None
    if args.causal_freeze:
        frozen=json.loads(args.causal_freeze.read_text(encoding="utf-8"))
        if settings!=frozen["configs"]:raise ValueError("Continuous settings differ from frozen causal choices")
        from research.sweep_resume import SEMANTIC_SOURCES
        for name in (*SEMANTIC_SOURCES,"research/streaming.py"):
            if sha256(ROOT/name)!=frozen["source_semantic_hashes"][name]:
                raise ValueError("Frozen streaming semantics changed: "+name)
    elif args.purpose=="evaluation":
        raise ValueError("Evaluation requires the development causal freeze")
    labels=labels_for("LLP")
    for name,config in settings.items():
        if config["variant"]!=name or config["dataset"]!="LLP":raise ValueError("Wrong causal config")
        CausalAV2A(labels,config)
    if settings["A4"]["audio_window_seconds"]!=settings["A5"]["audio_window_seconds"]:
        raise ValueError("Causal comparisons must share raw feature windows")
    available,_=population_for("LLP",spec["split"]);by_id={r["clip_id"]:r for r in available}
    flat_ids=[key for group in groups for key in group["clip_ids"]]
    if len(flat_ids)!=len(set(flat_ids)):raise ValueError("Stream groups cannot reuse clips")
    used=set(flat_ids)
    population=[by_id[key] for key in sorted(used)]
    if len({row["source_id"] for row in population})!=len(population):
        raise ValueError("Repeated source videos need a different stream grouping and cluster protocol")
    annotation_check=validate_population(population,labels)
    config={"dataset":"LLP","split":spec["split"],"purpose":args.purpose,"stream_spec":spec,
            "annotation_preflight":annotation_check,
            "stream_spec_sha256":sha256(args.streams),"model_configs":settings,"profile":args.profile,
            "order":args.order,"realization_seed":args.realization_seed,"limit_streams":args.limit_streams,
            "causal_freeze_sha256":sha256(args.causal_freeze) if args.causal_freeze else None,
            "oracle_control":"reset threshold/candidate state at known splice boundaries; continuous audio features preserved",
            "vocabulary_note":"online activation in a supplied category catalogue, not discovery of new category names",
            "latency_protocol":"serial live feature extraction shared by models; no cached clip features; source-open cost reported separately",
            "prefix_record_policy":"Per-observation arrays preserve dtype for later CPU-only controls; no isolated-clip cache substitution"}
    configure();lock=checkpoint_lock()
    if frozen and lock!=frozen["checkpoints"]:raise ValueError("Frozen encoder identity changed")
    resume=None
    if args.resume_from:
        from research.continuous_resume import prepare_continuous_resume
        resume=prepare_continuous_resume(args.resume_from,config,population,lock,groups,ROOT)
    if args.check_only:
        print(json.dumps({"valid":True,"streams":len(groups),"clips":len(population),
            "copied_streams":len(resume["completed_streams"]) if resume else 0,"encoder_inference":False}),flush=True)
        return
    if resume:config["resume"]={k:resume[k] for k in ("parent_run","parent_run_sha256")}
    run_id="continuous-"+args.purpose+"-"+dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%S%f")
    with RunRecord(run_id,config,population=population,checkpoints=lock,seed=42,kind="continuous_stream_"+args.purpose) as run:
        import torch
        encoder=FrozenFeatures(labels,lock,settings["A4"]["audio_window_seconds"])
        torch.cuda.synchronize()
        started=time.perf_counter();_=encoder.model
        torch.cuda.synchronize()
        model_load=time.perf_counter()-started
        torch.cuda.reset_peak_memory_stats()
        process=psutil.Process()
        results=[];clip_results=[];artifacts=[];runtime=[];open_times=[];wall_times=[]
        transitions=[];transition_summaries=[]
        load_attempts=[{"run_id":run_id,"seconds":model_load}];previous_gpu_allocated=previous_gpu_reserved=0
        if resume:
            from research.continuous_resume import copy_streams
            copy_streams(resume,run.path);saved=resume["progress"]
            results=list(saved["per_stream"]);clip_results=list(saved["per_clip"]);artifacts=list(saved["stream_artifacts"])
            runtime=list(saved["timings"]);open_times=list(saved["source_open_timings"]);wall_times=list(saved["replay_wall_timings"])
            transitions=list(saved["transition_events"]);transition_summaries=list(saved["transition_summaries"])
            load_attempts=list(saved["model_load_attempts"])+load_attempts
            previous_gpu_allocated=saved["peak_gpu_allocated_bytes"];previous_gpu_reserved=saved["peak_gpu_reserved_bytes"]
            write_json(run.path/"progress.json",saved)
        for group in groups:
            if resume and group["stream_id"] in resume["completed_streams"]:continue
            ids=group["clip_ids"] if args.order=="forward" else list(reversed(group["clip_ids"]))
            features=CausalFeatureStream(encoder,spec["sample_rate"])
            models={name:CausalAV2A(labels,setting) for name,setting in settings.items()}
            models|={name+"_oracle_reset":CausalAV2A(labels,setting) for name,setting in settings.items()}
            output_path=run.path/"streams"/(group["stream_id"]+".jsonl")
            output_path.parent.mkdir(parents=True,exist_ok=True)
            gt=[];max_rss=0;max_state={name:0 for name in models}
            with output_path.open("w",encoding="utf-8",buffering=1) as output:
                for i,clip_id in enumerate(ids):
                    row=by_id[clip_id];condition=condition_for(args.profile,i)
                    opening=time.perf_counter()
                    source=MediaSource(ROOT/row["video"],ROOT/row["audio"]) if condition=="clean" else \
                        CorruptedSource(row,Corruption(row,specification(condition,args.realization_seed)))
                    open_times.append({"stream_id":group["stream_id"],"clip_id":clip_id,
                                       "seconds":time.perf_counter()-opening,"condition":condition})
                    if source.sample_rate!=spec["sample_rate"] or len(source.audio)<10*source.sample_rate:
                        source.close();raise ValueError("Source fails complete common-rate stream contract")
                    for name,setting in settings.items():
                        models[name+"_oracle_reset"]=CausalAV2A(labels,setting)
                    gt.append(llp_ground_truth(clip_id,labels))
                    try:
                        for t in range(10):
                            tick=time.perf_counter()
                            source.audio.seek(t*source.sample_rate)
                            chunk=source.audio.read(source.sample_rate,dtype="float32",always_2d=True).mean(axis=1)
                            frame,frame_time=source.image_at(t+.5)
                            clock=i*10+t+1
                            values=features.push(audio_chunk=chunk,frame=frame,observed_audio_end=clock,
                                observed_visual_time=i*10+frame_time,emission_time=clock)
                            shared_seconds=time.perf_counter()-tick
                            record={"emission_time":clock,"source_clip":clip_id,"source_bin":t,
                                    "prefix_inputs":pack_prefix(values),"models":{}}
                            for name,model in models.items():
                                step=time.perf_counter()
                                result=model.step(**{key:values[key] for key in ("audio_scores","visual_scores",
                                    "audio_features","visual_features","observed_audio_end","observed_visual_time",
                                    "emission_time","available")})
                                method_seconds=time.perf_counter()-step
                                state_bytes=features.state_bytes()+model.state_bytes()
                                max_state[name]=max(max_state[name],state_bytes)
                                record["models"][name]={"prediction":{h:y.astype(int).tolist() for h,y in result["prediction"].items()},
                                    "threshold":{h:x.tolist() for h,x in result["threshold"].items()},
                                    "candidate_mask":{h:x.astype(int).tolist() for h,x in result["candidate_mask"].items()},
                                    "gate":{h:x.tolist() for h,x in result["gate"].items()},
                                    "alpha":result["alpha"],"state_array_bytes":state_bytes,
                                    "history_state":{head:({"positive_counts":state.counts.tolist()}
                                        if hasattr(state,"counts") else {"bounded_evidence":state.state.tolist()})
                                        for head,state in model.states.items()}}
                                runtime.append({"stream_id":group["stream_id"],"emission_time":clock,"model":name,
                                    "encoder_decode_seconds":shared_seconds,"method_seconds":method_seconds,
                                    "serial_component_seconds":shared_seconds+method_seconds})
                            output.write(json.dumps(record,sort_keys=True,allow_nan=False)+"\n")
                            wall_times.append({"stream_id":group["stream_id"],"emission_time":clock,
                                               "four_model_replay_wall_seconds":time.perf_counter()-tick})
                            max_rss=max(max_rss,process.memory_info().rss)
                    finally:source.close()
            # Read recorded outputs only after live inference finishes; no growing model output buffer.
            observations=[json.loads(line) for line in output_path.read_text(encoding="utf-8").splitlines()]
            truth=tuple(np.concatenate([part[h] for part in gt],axis=1) for h in range(3))
            for name in models:
                predicted=tuple(np.array([row["models"][name]["prediction"][h] for row in observations],dtype=np.int8).T
                                for h in ("audio","video","combined"))
                results.append({"stream_id":group["stream_id"],"model":name,"metrics":stream_metrics(predicted,truth),
                                "max_algorithm_array_bytes":max_state[name],"max_sampled_process_rss":max_rss})
                for head,predicted_head,true_head in zip(("audio","video","combined"),predicted,truth):
                    candidates=np.asarray([row["models"][name]["candidate_mask"][head] for row in observations])
                    event_rows=transition_records(predicted_head.T,true_head.T,candidates)
                    prefix={"stream_id":group["stream_id"],"model":name,"head":head}
                    transitions.extend(prefix|row for row in event_rows)
                    transition_summaries.append(prefix|transition_summary(predicted_head.T,true_head.T,event_rows))
                for i,clip_id in enumerate(ids):
                    clip_results.append({"stream_id":group["stream_id"],"clip_id":clip_id,"model":name,
                        "metrics":llp_clip_metrics(tuple(p[:,10*i:10*i+10] for p in predicted),gt[i])})
            artifacts.append({"stream_id":group["stream_id"],"path":output_path.relative_to(run.path).as_posix(),
                              "sha256":sha256(output_path)})
            write_json(run.path/"progress.json",{"completed_streams":len(artifacts),
                "stream_artifacts":artifacts,"per_stream":results,"per_clip":clip_results,
                "transition_summaries":transition_summaries,"transition_events":transitions,
                "timings":runtime,"replay_wall_timings":wall_times,"source_open_timings":open_times,
                "model_load_seconds":sum(r["seconds"] for r in load_attempts),"model_load_attempts":load_attempts,
                "peak_gpu_allocated_bytes":max(previous_gpu_allocated,torch.cuda.max_memory_allocated()),
                "peak_gpu_reserved_bytes":max(previous_gpu_reserved,torch.cuda.max_memory_reserved())})
            print(json.dumps({"stream_id":group["stream_id"],"status":"completed","emissions":len(observations)}),flush=True)
            del observations,truth,predicted,gt
        run.finish(metrics={"per_stream":results,"per_clip":clip_results,
            "transition_summaries":transition_summaries,"transition_events":transitions,
            "metric_note":"Original metrics on ten-bin clip slices of continuous outputs; strict event matching on complete synthetic streams",
            "n_streams":len(groups)},predictions={"stream_artifacts":artifacts},
            diagnostics={"timings":runtime,"replay_wall_timings":wall_times,"source_open_timings":open_times,"model_load_seconds":sum(r["seconds"] for r in load_attempts),
                "model_load_attempts":load_attempts,
                "resume_note":"Completed stream records/timings copied verbatim; model initialization summed across attempts",
                "peak_gpu_allocated_bytes":max(previous_gpu_allocated,torch.cuda.max_memory_allocated()),
                "peak_gpu_reserved_bytes":max(previous_gpu_reserved,torch.cuda.max_memory_reserved()),
                "encoder_spec":encoder.spec,"memory_note":"Array payload bound excludes Python/encoder/decoder overhead; RSS and GPU peaks are separate",
                 "latency_note":"One-second observation accumulation plus measured processing; transport/camera buffering excluded; corruption generation included in source-open timing",
                "wall_time_note":"Replay wall timing includes all four model steps, dtype-preserving input/output logging and serialization; per-model components exclude the other models and logging",
                "not_natural_long_video_benchmark":True})
        print(json.dumps({"run_id":run_id,"status":"completed","streams":len(groups)}),flush=True)

if __name__=="__main__":main()
