"""Frozen held-out threshold-state replication with durable per-clip records."""
from __future__ import annotations
import argparse,copy,datetime as dt,json,shutil
from pathlib import Path
import numpy as np
from research.artifacts import ROOT,RunRecord,sha256,write_json
from research.compare_runs import read_run
from research.check_integrity import verify_child_artifacts
from research.sweep_resume import SEMANTIC_SOURCES
from research.ablation_matrix import load_arrays
from research.encoder_factory import prepare_encoder
from research.error_propagation_real import channels
from research.error_propagation import effect_metrics
from research.mechanism_static_control import accuracy_values
from research.audit_mechanism_recovery import restored_suffix
from research.engine import make_threshold
from research.evaluate import llp_ground_truth
from research.corruptions import specification
from research.populations import labels_for,population_for
from research.runtime import configure

RULES=("original","safeguarded_bbse","bounded","oracle_clean_history","static")
SOURCES=(*SEMANTIC_SOURCES,"research/frozen_mechanism.py","research/error_propagation_real.py",
    "research/error_propagation.py","research/mechanism_static_control.py",
    "research/audit_mechanism_recovery.py","research/encoder_factory.py","research/ablation_matrix.py")

def simulate(scores,rule,base,*,similarity,gates,injection=None,clean_states=None):
    if rule not in RULES:raise ValueError("Unsupported mechanism rule")
    mapped="original" if rule=="oracle_clean_history" else rule
    state=make_threshold(base|{"threshold_rule":mapped},scores.shape[1],"combined")
    predictions=[];thresholds=[];snapshots=[]
    for t,p in enumerate(scores):
        if rule=="oracle_clean_history" and t and clean_states is not None:
            clean=clean_states[t-1]
            state.counts=clean.counts.copy();state.confusion_sum=clean.confusion_sum.copy();state.n=clean.n
        y,tau=state.step(p,temporal_similarity=similarity[t],gate=gates[t])
        if injection and t==injection["time"] and rule!="oracle_clean_history":
            forced=y.copy();forced[injection["category"]]=injection["value"]
            if rule=="original":
                difference=forced.astype(float)-y.astype(float)
                state.counts+=difference;state.confusion_sum+=np.outer(p,difference)
            elif rule=="safeguarded_bbse":
                old,_,weight=state.history[-1];state.history[-1]=(old,forced,weight)
        predictions.append(y.copy());thresholds.append(tau.copy());snapshots.append(copy.deepcopy(state))
    return np.asarray(predictions),np.asarray(thresholds),snapshots

def opportunity(truth,original,positive):
    for t in range(1,4):
        eligible=np.flatnonzero((~truth[t]&~original[t]) if positive else (truth[t]&original[t]))
        if len(eligible):return {"time":t,"category":int(eligible[0]),"value":positive}
    return None

def validate_protocol(protocol):
    if tuple(protocol["rules"])!=RULES or protocol["heads"]!=["combined"]:
        raise ValueError("Protocol rule/head mismatch")
    if protocol["raw_bursts"]!=[{"name":c,"seed":13,"active_bins":[2,4]} for c in ("noise_0db","blur_severe")]:
        raise ValueError("Unexpected burst protocol")
    if protocol["history_interventions"]!=["false_positive_history","false_negative_history"]:
        raise ValueError("Unexpected history interventions")

def clip_analysis(row,clean,damaged,labels,base):
    mask=(base["alpha"]*clean["global_audio_scores"]+(1-base["alpha"])*clean["global_visual_scores"])>base["filter_threshold"]
    data={"clip_id":row["clip_id"],"source_id":row["source_id"],"selected_labels":[s for s,k in zip(labels,mask) if k],
        "effects":[],"trajectories":{},"exclusions":[]}
    if not mask.any():
        data["exclusions"].append({"condition":"all","reason":"No clean candidates"});return data
    truth=llp_ground_truth(row["clip_id"],labels)[2].T[:,mask].astype(bool)
    clean_channels=channels(clean,mask,base["alpha"])
    p,g,kv,kav=clean_channels
    original=simulate(p,"original",base,similarity=kv,gates=g)
    baselines={rule:simulate(p,rule,base,similarity=kav if rule=="bounded" else kv,gates=g,
                            clean_states=original[2]) for rule in RULES}
    interventions=[]
    for name,positive in (("false_positive_history",True),("false_negative_history",False)):
        injection=opportunity(truth,original[0],positive)
        if injection is None:data["exclusions"].append({"condition":name,"reason":"No eligible early intervention"})
        else:interventions.append((name,clean_channels,injection,injection["time"]+1))
    for name,arrays in damaged.items():
        after,current,exogenous=restored_suffix(clean,arrays,4)
        data.setdefault("restoration",{})[name]={"after_bin":after,"current_equal":current.tolist(),
                                               "including_previous_equal":exogenous.tolist()}
        if after is None:data["exclusions"].append({"condition":name,"reason":"Fewer than three completely restored suffix bins"})
        interventions.append((name,channels(arrays,mask,base["alpha"]),None,after))
    for name,(p,g,kv,kav),injection,after in interventions:
        for rule in RULES:
            result=simulate(p,rule,base,similarity=kav if rule=="bounded" else kv,gates=g,
                            injection=injection,clean_states=original[2])
            baseline=baselines[rule]
            data["trajectories"][name+"/"+rule]={"clean":baseline[0].astype(int).tolist(),
                "intervened":result[0].astype(int).tolist(),"truth":truth.astype(int).tolist(),
                "clean_threshold":baseline[1].tolist(),"intervened_threshold":result[1].tolist(),
                "clean_scores":clean_channels[0].tolist(),"intervened_scores":p.tolist()}
            if after is not None:
                data["effects"].append({"clip_id":row["clip_id"],"source_id":row["source_id"],"condition":name,
                    "rule":rule,"after_bin":after,"injection":injection,
                    **effect_metrics(baseline[0],result[0],baseline[1],result[1],truth,after),
                    **accuracy_values(baseline[0],result[0],truth,after)})
    return data

def prepare_resume(run_id,config,population,lock,workspace=ROOT):
    import psutil
    if Path(run_id).name!=run_id:raise ValueError("Expected stopped run ID")
    path=workspace/"results/raw"/run_id
    record=json.loads((path/"run.json").read_text(encoding="utf-8"))
    if record["kind"]!="frozen_mechanism_confirmation" or record["status"] not in {"failed","interrupted","paused_by_user"}:
        raise ValueError("Resume requires a stopped incomplete mechanism run")
    try:
        process=psutil.Process(record["process_id"])
        if process.is_running() and str(workspace).casefold() in " ".join(process.cmdline()).casefold():
            raise ValueError("Cannot resume a live producer")
    except (psutil.NoSuchProcess,psutil.AccessDenied):pass
    saved=dict(record["config"]);saved.pop("resume",None)
    if saved!=config or record["dataset_population"]!=population or record["checkpoints"]!=lock:
        raise ValueError("Frozen mechanism config/population/checkpoint changed")
    if sha256(path/"source.zip")!=record["source_snapshot"]["archive_sha256"]:raise ValueError("Source archive changed")
    for name in SOURCES:
        if sha256(workspace/name)!=record["source_snapshot"]["files"][name]:raise ValueError("Mechanism semantics changed")
    for name,digest in record.get("output_sha256",{}).items():
        if sha256(path/name)!=digest:raise ValueError("Stopped output changed")
    entries=json.loads((path/"progress.json").read_text(encoding="utf-8"))["stream_artifacts"]
    _,errors=verify_child_artifacts(path,{"stream_artifacts":entries})
    if errors:raise ValueError(errors)
    ids=[r["clip_id"] for r in entries];expected=[r["clip_id"] for r in population]
    if len(ids)!=len(set(ids)) or ids!=expected[:len(ids)]:raise ValueError("Completed clips must be the unique population prefix")
    for item in entries:
        child=json.loads((path/item["path"]).read_text(encoding="utf-8"))
        if child["clip_id"]!=item["clip_id"]:raise ValueError("Completed clip identity changed")
        for feature in child["feature_records"]:
            cache=(workspace/feature["features"]["cache_path"].replace("\\","/")).resolve()
            if not cache.is_relative_to((workspace/".cache/features").resolve()) or sha256(cache)!=feature["cache_sha256"]:
                raise ValueError("Completed mechanism cache changed")
    return path,entries,sha256(path/"run.json")

def main():
    parser=argparse.ArgumentParser();parser.add_argument("--parent-run",required=True)
    parser.add_argument("--protocol",type=Path,default=ROOT/"configs/mechanism_confirmation_protocol.json")
    parser.add_argument("--resume-from");parser.add_argument("--check-only",action="store_true")
    args=parser.parse_args();parent,_,diagnostics,path=read_run(args.parent_run);pc=parent["config"]
    if parent["kind"]!="frozen_evaluation_matrix" or (pc["dataset"],pc["split"],pc["backbone"],pc["purpose"])!=(
        "LLP","confirmation","clip_clap","evaluation"):raise ValueError("Requires frozen complete LLP confirmation matrix")
    for name in SEMANTIC_SOURCES:
        if sha256(ROOT/name)!=parent["source_snapshot"]["files"][name]:raise ValueError("Parent semantics changed")
    for name,digest in parent["output_sha256"].items():
        if sha256(path/name)!=digest:raise ValueError("Parent output changed")
    protocol_relative=args.protocol.resolve().relative_to(ROOT.resolve()).as_posix()
    if parent["source_snapshot"]["files"].get(protocol_relative)!=sha256(args.protocol):
        raise ValueError("Mechanism protocol must predate confirmation")
    protocol=json.loads(args.protocol.read_text(encoding="utf-8"));validate_protocol(protocol)
    population=parent["dataset_population"];ids=json.loads((ROOT/protocol["population"]).read_text(encoding="utf-8"))
    if [r["clip_id"] for r in population]!=ids:raise ValueError("Protocol population mismatch")
    available,_=population_for("LLP","confirmation");by_id={r["clip_id"]:r for r in available}
    if any(by_id.get(r["clip_id"])!=r for r in population):raise ValueError("Source media changed")
    trials={t["trial_id"]:t["config"] for t in pc["trials"]};base=trials["A2"]
    if base["variant"]!="A2" or base["fusion_rule"]!="fixed" or base["threshold_rule"]!="bounded" or base.get("score_scope")!="full_vocabulary":
        raise ValueError("Expected frozen full-vocabulary A2")
    records={r["clip_id"]:r for r in diagnostics["feature_records"] if r["cell_id"]=="clean-seed13"}
    if set(records)!=set(ids) or len(records)!=sum(r["cell_id"]=="clean-seed13" for r in diagnostics["feature_records"]):
        raise ValueError("Clean parent cache coverage mismatch")
    labels=labels_for("LLP");lock,_=prepare_encoder(base,labels,specification("clean",13))
    if lock!=parent["checkpoints"]:raise ValueError("Encoder identity changed")
    for row in population:load_arrays(records[row["clip_id"]],row,specification("clean",13))
    config={"dataset":"LLP","split":"confirmation","purpose":"frozen_mechanism","parent_run":args.parent_run,
        "parent_run_sha256":sha256(path/"run.json"),"component_freeze_sha256":pc["component_freeze_sha256"],
        "protocol":protocol_relative,"protocol_sha256":sha256(args.protocol),"base":base,"rules":RULES,
        "scope":"Joint threshold diagnostic with fixed clean oracle candidates, no candidate or verifier deployment inference"}
    # JSON lists make stopped/current config comparison unambiguous.
    config=json.loads(json.dumps(config))
    resume=prepare_resume(args.resume_from,config,population,lock) if args.resume_from else None
    if args.check_only:
        print(json.dumps({"valid":True,"clips":len(population),"rules":len(RULES),"bursts":2,
                          "reused_clips":len(resume[1]) if resume else 0,"encoder_inference":False}),flush=True);return
    if resume:config["resume"]={"parent_run":args.resume_from,"parent_run_sha256":resume[2],"copied_clips":len(resume[1])}
    configure();run_id="mechanism-confirmation-"+dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%S%f")
    with RunRecord(run_id,config,population=population,checkpoints=lock,seed=42,kind="frozen_mechanism_confirmation") as run:
        entries=[];reference=None
        if resume:
            for item in resume[1]:
                target=run.path/item["path"];target.parent.mkdir(parents=True,exist_ok=True)
                shutil.copy2(resume[0]/item["path"],target);entries.append(item)
        write_json(run.path/"progress.json",{"stream_artifacts":entries})
        for row in population[len(entries):]:
            clean_record=records[row["clip_id"]]
            clean=load_arrays(clean_record,row,specification("clean",13));damaged={};feature_records=[clean_record]
            for burst in protocol["raw_bursts"]:
                spec=specification(burst["name"],burst["seed"])|{"active_bins":burst["active_bins"]}
                current,extractor=prepare_encoder(base,labels,spec)
                if current!=lock:raise ValueError("Burst encoder changed")
                if reference is not None and reference._model is not None:
                    extractor._model=reference._model;extractor.text_a,extractor.text_v=reference.text_a,reference.text_v
                arrays,meta=extractor.segments(row);damaged[burst["name"]]=arrays
                cache=ROOT/meta["cache_path"].replace("\\","/")
                feature_records.append({"condition":burst["name"],"features":meta,"cache_sha256":sha256(cache)})
                if extractor._model is not None:reference=extractor
            data=clip_analysis(row,clean,damaged,labels,base);data["feature_records"]=feature_records
            target=run.path/"clips"/(row["clip_id"]+".json");write_json(target,data)
            entries.append({"clip_id":row["clip_id"],"path":target.relative_to(run.path).as_posix(),"sha256":sha256(target)})
            write_json(run.path/"progress.json",{"stream_artifacts":entries})
            print(json.dumps({"finished_clips":len(entries),"total":len(population),"clip_id":row["clip_id"]}),flush=True)
        values=[json.loads((run.path/r["path"]).read_text(encoding="utf-8")) for r in entries]
        run.finish(metrics={"per_clip_condition":[r for v in values for r in v["effects"]],"n_clips":len(population)},
            predictions={"stream_artifacts":entries,"artifact_unit":"Ten-bin clip mechanism trajectories"},
            diagnostics={"exclusions":[{"clip_id":v["clip_id"],**r} for v in values for r in v["exclusions"]],
                "restoration":[{"clip_id":v["clip_id"],"conditions":v.get("restoration",{})} for v in values],
                "clean_segment_encoder_inference":False,"scope":config["scope"]})
        print(json.dumps({"run_id":run_id,"status":"completed"}),flush=True)

if __name__=="__main__":main()
