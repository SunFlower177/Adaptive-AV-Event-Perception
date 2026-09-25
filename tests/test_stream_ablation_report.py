"""Analytical fixture: verify complete-protocol clustering through the reporting CLI."""
import json,sys
import numpy as np
from research.artifacts import sha256
from research.stream_records import pack_prefix

def test_stream_ablation_report_pairs_groups_and_requires_all_parent_replicates(tmp_path,monkeypatch):
    import research.report_stream_ablations as module
    from research.stream_ablations import variants
    settings={"A4":{"candidate_window":8},"A5":{"candidate_window":8}}
    controls=variants(settings);models=("A4","A5",*controls)
    groups=[{"stream_id":g,"clip_ids":[g+str(i) for i in range(10)]} for g in ("g1","g2")]
    loaded={};runs=[]
    for profile in ("clean","staged_noise_blur"):
        for order in ("forward","reverse"):
            for seed in ((13,) if profile=="clean" else (13,37,73)):
                parent_id=f"parent-{profile}-{order}-{seed}";run_id="replay-"+parent_id;runs.append(run_id)
                parent_path=tmp_path/parent_id;parent_path.mkdir()
                pc={"stream_spec_sha256":"same","model_configs":settings,"split":"confirmation","purpose":"evaluation",
                    "limit_streams":None,"profile":profile,"order":order,"realization_seed":seed,"stream_spec":{"streams":groups}}
                parent={"kind":"continuous_stream_evaluation","config":pc,"dataset_population":[],"checkpoints":{}}
                (parent_path/"run.json").write_text(json.dumps(parent),encoding="utf-8");loaded[parent_id]=(parent,{}, {},parent_path)
                path=tmp_path/run_id;path.mkdir();index=[];clips=[]
                for group in groups:
                    records=[]
                    for t in range(100):
                        values={k:np.ones(2,dtype=np.float32) for k in ("audio_scores","visual_scores","audio_features","visual_features")}
                        values|={"emission_time":t+1,"observed_audio_end":t+1,"observed_visual_time":t+.5,"available":(True,True)}
                        result={"prediction":{h:[0,0] for h in ("audio","video","combined")},
                                "threshold":{h:[.75,.75] for h in ("audio","video","combined")}}
                        records.append({"emission_time":t+1,"source_clip":group["clip_ids"][t//10],"source_bin":t%10,
                                        "prefix_inputs":pack_prefix(values),"models":{m:result for m in models}})
                    file=path/(group["stream_id"]+".jsonl")
                    file.write_text("\n".join(json.dumps(r) for r in records)+"\n",encoding="utf-8")
                    index.append({"stream_id":group["stream_id"],"path":file.name,"sha256":sha256(file)})
                    for model in models:
                        score=40+(model not in {"A4","A5"})+(group["stream_id"]=="g2")
                        for clip in group["clip_ids"]:clips.append({"stream_id":group["stream_id"],"model":model,"clip_id":clip,
                                                                  "metrics":{"avg_type":score}})
                record={"run_id":run_id,"kind":"continuous_ablation_replay","output_sha256":{},
                    "config":{"parent_run":parent_id,"parent_run_sha256":sha256(parent_path/"run.json"),
                        "new_configs":controls,"protocol_sha256":"fixed","profile":profile,"order":order,"realization_seed":seed}}
                (path/"run.json").write_text(json.dumps(record),encoding="utf-8")
                (path/"predictions.json").write_text(json.dumps({"stream_artifacts":index}),encoding="utf-8")
                loaded[run_id]=(record,{"per_clip":clips,"transition_summaries":[]},{},path)
    monkeypatch.setattr(module,"ROOT",tmp_path);monkeypatch.setattr(module,"read_run",lambda key:loaded[key])
    monkeypatch.setattr(sys,"argv",["report","--runs",*runs]);module.main()
    report=json.loads(next((tmp_path/"results/processed/ablations").glob("*.json")).read_text(encoding="utf-8"))
    assert report["complete_declared_protocol"]
    assert all(r["n_pairs"]==2 and r["mean_difference"]==1 for r in report["quality_comparisons"])
    assert len(report["recovery"])==12 and report["recovery_excluded_groups"]==[]
    import pytest
    monkeypatch.setattr(sys,"argv",["report","--runs",*runs[:-1]])
    with pytest.raises(ValueError,match="Full report requires"):module.main()
