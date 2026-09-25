"""CPU-only fixed-setting stream controls from recorded cross-splice observations."""
from __future__ import annotations
import argparse,datetime as dt,json
from pathlib import Path
import numpy as np
from research.artifacts import ROOT,RunRecord,sha256,write_json
from research.compare_runs import read_run
from research.check_integrity import verify_child_artifacts
from research.streaming import CausalAV2A
from research.stream_records import unpack_prefix
from research.sweep_resume import SEMANTIC_SOURCES
from research.run_continuous import stream_metrics
from research.evaluate import llp_ground_truth,llp_clip_metrics
from research.populations import labels_for
from research.transition_metrics import transition_records,transition_summary
from research.runtime import configure

def variants(settings):
    if any(c.get("candidate_window",8)!=8 for c in settings.values()):
        raise ValueError("Declared controls assume the primary eight-bin candidate window")
    output={}
    for arm in ("A4","A5"):
        for window in (4,16):output[arm+"-W"+str(window)]=settings[arm]|{"candidate_window":window}
    output["A5-fixed-fusion"]=settings["A5"]|{"beta":0.}
    output["A5-static-threshold"]=settings["A5"]|{"delta":0.}
    return output

def replay_step(models,source):
    values=unpack_prefix(source["prefix_inputs"])
    output={name:source["models"][name] for name in ("A4","A5")}
    for name,model in models.items():
        result=model.step(**values)
        output[name]={"prediction":{h:y.astype(int).tolist() for h,y in result["prediction"].items()},
            "threshold":{h:x.tolist() for h,x in result["threshold"].items()},
            "candidate_mask":{h:x.astype(int).tolist() for h,x in result["candidate_mask"].items()},
            "gate":{h:x.tolist() for h,x in result["gate"].items()},"alpha":result["alpha"],
            "method_state_array_bytes":model.state_bytes()}
    return {k:source[k] for k in ("emission_time","source_clip","source_bin","prefix_inputs")}|{"models":output}

def main():
    parser=argparse.ArgumentParser();parser.add_argument("--parent-run",required=True)
    parser.add_argument("--protocol",type=Path,default=ROOT/"configs/ablation_protocol.json")
    parser.add_argument("--check-only",action="store_true");args=parser.parse_args()
    parent,parent_metrics,_,path=read_run(args.parent_run);pc=parent["config"]
    if parent["kind"]!="continuous_stream_evaluation" or pc["split"]!="confirmation" or pc["limit_streams"] is not None:
        raise ValueError("Requires a completed full frozen confirmation stream run")
    for name in (*SEMANTIC_SOURCES,"research/streaming.py","research/stream_records.py"):
        if sha256(ROOT/name)!=parent["source_snapshot"]["files"][name]:raise ValueError("Recorded stream semantics changed: "+name)
    for name,digest in parent["output_sha256"].items():
        if sha256(path/name)!=digest:raise ValueError("Completed parent output changed")
    relative=args.protocol.resolve().relative_to(ROOT.resolve()).as_posix()
    if parent["source_snapshot"]["files"].get(relative)!=sha256(args.protocol):raise ValueError("Protocol must predate the parent evaluation")
    protocol=json.loads(args.protocol.read_text(encoding="utf-8"))
    if {r["id"] for r in protocol["streaming_factors"]}!={"candidate_window_4","candidate_window_16","a5_fixed_fusion","a5_static_threshold"}:
        raise ValueError("Unsupported stream factor set")
    stream_spec=ROOT/protocol["streaming_population"]
    if sha256(stream_spec)!=pc["stream_spec_sha256"]:raise ValueError("Stream population differs from frozen ablation protocol")
    inputs=json.loads((path/"predictions.json").read_text(encoding="utf-8"))
    _,errors=verify_child_artifacts(path,inputs)
    if errors:raise ValueError(errors)
    groups=pc["stream_spec"]["streams"];group_ids={g["stream_id"] for g in groups}
    entries={r["stream_id"]:r for r in inputs["stream_artifacts"]}
    if set(entries)!=group_ids or len(entries)!=len(inputs["stream_artifacts"]):raise ValueError("Incomplete recorded stream coverage")
    settings=pc["model_configs"];new_settings=variants(settings);labels=labels_for("LLP")
    anchor_metrics={(r["stream_id"],r["model"]):r["metrics"] for r in parent_metrics["per_stream"]}
    for setting in new_settings.values():CausalAV2A(labels,setting)
    if args.check_only:
        print(json.dumps({"valid":True,"streams":len(groups),"copied_anchors":2,"new_controls":len(new_settings),
                          "encoder_inference":False}),flush=True);return
    configure()
    config={"dataset":"LLP","split":"confirmation","purpose":"stream_mechanism_ablation","parent_run":args.parent_run,
        "parent_run_sha256":sha256(path/"run.json"),"protocol_sha256":sha256(args.protocol),
        "new_configs":new_settings,"anchor_configs":settings,"profile":pc["profile"],"order":pc["order"],
        "realization_seed":pc["realization_seed"],"selection":"No tuning; same observations and frozen scalar anchors",
        "fixed_gate_note":"beta=0 gives the fixed alpha mathematically; floating sigmoid/logit roundoff is retained",
        "timing_note":"CPU cache replay is not measured deployment latency"}
    run_id="stream-ablations-"+dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%S%f")
    with RunRecord(run_id,config,population=parent["dataset_population"],checkpoints=parent["checkpoints"],
                   seed=42,kind="continuous_ablation_replay") as run:
        results=[];clip_results=[];artifacts=[];transitions=[];summaries=[]
        for group in groups:
            entry=entries[group["stream_id"]]
            observations=[json.loads(line) for line in (path/entry["path"]).read_text(encoding="utf-8").splitlines()]
            ids=group["clip_ids"] if pc["order"]=="forward" else list(reversed(group["clip_ids"]))
            if len(observations)!=100 or any(r["emission_time"]!=t+1 or r["source_clip"]!=ids[t//10]
                    or r["source_bin"]!=t%10 for t,r in enumerate(observations)):
                raise ValueError("Incomplete or misordered recorded stream")
            models={name:CausalAV2A(labels,setting) for name,setting in new_settings.items()}
            output_path=run.path/"streams"/(group["stream_id"]+".jsonl");output_path.parent.mkdir(parents=True,exist_ok=True)
            with output_path.open("w",encoding="utf-8") as output:
                for source in observations:output.write(json.dumps(replay_step(models,source),sort_keys=True,allow_nan=False)+"\n")
            saved=[json.loads(line) for line in output_path.read_text(encoding="utf-8").splitlines()]
            gt=[llp_ground_truth(key,labels) for key in ids]
            truth=tuple(np.concatenate([part[h] for part in gt],axis=1) for h in range(3))
            for name in ("A4","A5",*new_settings):
                predicted=tuple(np.asarray([r["models"][name]["prediction"][h] for r in saved],dtype=np.int8).T
                                for h in ("audio","video","combined"))
                measured=stream_metrics(predicted,truth)
                if name in settings and measured!=anchor_metrics[(group["stream_id"],name)]:
                    raise ValueError("Recomputed saved-anchor metrics differ from the original parent")
                results.append({"stream_id":group["stream_id"],"model":name,"metrics":measured})
                for i,clip_id in enumerate(ids):
                    clip_results.append({"stream_id":group["stream_id"],"model":name,"clip_id":clip_id,
                        "metrics":llp_clip_metrics(tuple(p[:,10*i:10*i+10] for p in predicted),gt[i])})
                for head,p,y in zip(("audio","video","combined"),predicted,truth):
                    candidates=np.asarray([r["models"][name]["candidate_mask"][head] for r in saved])
                    events=transition_records(p.T,y.T,candidates);prefix={"stream_id":group["stream_id"],"model":name,"head":head}
                    transitions.extend(prefix|r for r in events);summaries.append(prefix|transition_summary(p.T,y.T,events))
            artifacts.append({"stream_id":group["stream_id"],"path":output_path.relative_to(run.path).as_posix(),"sha256":sha256(output_path)})
            write_json(run.path/"progress.json",{"completed_streams":len(artifacts),"stream_artifacts":artifacts,
                "per_stream":results,"per_clip":clip_results,"transition_events":transitions,"transition_summaries":summaries})
            print(json.dumps({"stream":group["stream_id"],"completed":len(artifacts)}),flush=True)
        run.finish(metrics={"per_stream":results,"per_clip":clip_results,"transition_events":transitions,
                            "transition_summaries":summaries,"n_streams":len(groups)},
            predictions={"stream_artifacts":artifacts},
            diagnostics={"encoder_inference":False,"anchors_reused_from_parent":True,
                "input_scope":"Recorded true cross-splice vectors and timestamps; original dtypes restored",
                "memory_note":"New method_state_array_bytes excludes encoder feature buffers; not comparable to full parent array count"})
        print(json.dumps({"run_id":run_id,"status":"completed"}),flush=True)

if __name__=="__main__":main()
