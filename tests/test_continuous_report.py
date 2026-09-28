import copy
import pytest
from research.report_continuous import validate_collection

def records():
    return [{"kind":"continuous_stream_evaluation","dataset_population":[{"clip_id":"clip"+str(i),"source_id":"source"+str(i)} for i in range(10)],"checkpoints":{"model":"fixed"},
        "config":{"stream_spec_sha256":"same","stream_spec":{"streams":[{"stream_id":"one","clip_ids":["clip"+str(i) for i in range(10)]}]},"model_configs":{"A4":{},"A5":{}},"split":"confirmation",
        "purpose":"evaluation","limit_streams":None,"profile":profile,"order":order,"realization_seed":seed}}
        for profile in ["clean","staged_noise_blur"] for order in ["forward","reverse"]
        for seed in ([13] if profile=="clean" else [13,37,73])]

def test_full_continuous_protocol_rejects_missing_replicates_and_changed_models():
    rows=records()
    assert validate_collection(rows)
    with pytest.raises(ValueError):validate_collection(rows[:-1])
    assert not validate_collection(rows[:-1],allow_partial=True)
    with pytest.raises(ValueError):validate_collection(rows+rows[:1],allow_partial=True)
    changed=copy.deepcopy(rows);changed[-1]["config"]["model_configs"]["A5"]["eta"]=.5
    with pytest.raises(ValueError):validate_collection(changed,allow_partial=True)

def test_report_from_saved_stream_records_uses_group_pairing_and_recovery(tmp_path,monkeypatch):
    import json
    import numpy as np
    import research.report_continuous as module
    from research.artifacts import write_json,sha256
    from research.stream_records import pack_prefix
    specs=records();lookup={}
    models=("A4","A5","A4_oracle_reset","A5_oracle_reset")
    for i,record in enumerate(specs):
        run_id="example-"+str(i);record["run_id"]=run_id
        path=tmp_path/run_id;path.mkdir()
        observations=[]
        for t in range(100):
            values={key:np.array([.8,.2],dtype=np.float32) for key in
                    ("audio_scores","visual_scores","audio_features","visual_features")}
            values|={"observed_audio_end":t+1,"observed_visual_time":t+.5,"emission_time":t+1,"available":(True,True)}
            observations.append({"emission_time":t+1,"source_clip":"clip"+str(t//10 if record["config"]["order"]=="forward" else 9-t//10),"source_bin":t%10,
                "prefix_inputs":pack_prefix(values),"models":{model:{
                    "prediction":{head:[1,0] for head in ("audio","video","combined")},
                    "threshold":{head:[.75,.75] for head in ("audio","video","combined")}} for model in models}})
        stream=path/"stream.jsonl"
        stream.write_text("\n".join(json.dumps(row) for row in observations),encoding="utf-8")
        metrics={"per_stream":[{"stream_id":"one","model":model,"metrics":{"type_class_macro_segment_f1":50+j},
            "max_algorithm_array_bytes":100,"max_sampled_process_rss":1000} for j,model in enumerate(models)],
            "per_clip":[{"stream_id":"one","model":model,"clip_id":"clip"+str(clip),"metrics":{"avg_type":50+j}}
                         for j,model in enumerate(models) for clip in range(10)],"n_streams":1,"transition_events":[],
            "transition_summaries":[{"stream_id":"one","model":model,"head":head,"n_events":0}
                                    for model in models for head in ("audio","video","combined")]}
        diagnostics={"timings":[{"stream_id":"one","model":model,"emission_time":t+1,"serial_component_seconds":.1}
                                for model in models for t in range(100)],
            "replay_wall_timings":[{"stream_id":"one","emission_time":t+1,"four_model_replay_wall_seconds":.11} for t in range(100)],
            "model_load_seconds":1,"source_open_timings":[{"stream_id":"one","clip_id":"clip"+str(c),"seconds":.1} for c in range(10)],
            "peak_gpu_allocated_bytes":100,"peak_gpu_reserved_bytes":200}
        write_json(path/"metrics.json",metrics);write_json(path/"diagnostics.json",diagnostics)
        write_json(path/"predictions.json",{"stream_artifacts":[{"stream_id":"one","path":"stream.jsonl","sha256":sha256(stream)}]})
        record["output_sha256"]={name:sha256(path/name) for name in ("metrics.json","diagnostics.json","predictions.json")}
        write_json(path/"run.json",record);lookup[run_id]=(record,metrics,diagnostics,path)
    monkeypatch.setattr(module,"ROOT",tmp_path)
    monkeypatch.setattr(module,"read_run",lambda key:lookup[key])
    monkeypatch.setattr("sys.argv",["report_continuous","--runs",*lookup])
    module.main()
    report=json.loads(next((tmp_path/"results/processed/streaming").glob("*.json")).read_text())
    selected=[r for r in report["quality_comparisons"] if r["scope"]=="mean_original_clip" and
              r["profile"]=="staged_noise_blur" and r["reference"]=="A4" and r["candidate"]=="A5"][0]
    assert selected["n_pairs"]==1 and selected["mean_difference"]==1
    assert report["complete_declared_protocol"] and len(report["recovery"])==6
    assert all(row["eligible"] and row["restored_start_bin"]==90 for row in report["recovery"])

    # Eight complete-profile records do not prove complete population coverage.
    record,metrics,diagnostics,path=lookup["example-0"]
    predictions=json.loads((path/"predictions.json").read_text())
    groups=module.validate_payload(record,metrics,diagnostics,predictions)
    missing_group=copy.deepcopy(record)
    added=["extra"+str(i) for i in range(10)]
    missing_group["config"]["stream_spec"]["streams"].append({"stream_id":"two","clip_ids":added})
    missing_group["dataset_population"].extend({"clip_id":key,"source_id":"source-"+key} for key in added)
    with pytest.raises(ValueError,match="missing a declared stream"):
        module.validate_payload(missing_group,metrics|{"n_streams":2},diagnostics,predictions)
    with pytest.raises(ValueError,match="Incomplete component timing"):
        module.validate_payload(record,metrics,diagnostics|{"timings":diagnostics["timings"][:-1]},predictions)
    with pytest.raises(ValueError,match="Incomplete transition"):
        module.validate_payload(record,metrics|{"transition_summaries":metrics["transition_summaries"][:-1]},diagnostics,predictions)
    observations=[json.loads(line) for line in (path/"stream.jsonl").read_text().splitlines()]
    module.validate_observations(observations,groups["one"])
    with pytest.raises(ValueError,match="Incomplete immutable"):
        module.validate_observations(observations[:-1],groups["one"])
    reordered=copy.deepcopy(observations);reordered[0],reordered[1]=reordered[1],reordered[0]
    with pytest.raises(ValueError,match="Misordered"):
        module.validate_observations(reordered,groups["one"])
    missing_model=copy.deepcopy(observations);del missing_model[0]["models"]["A5"]
    with pytest.raises(ValueError,match="Missing or unexpected"):
        module.validate_observations(missing_model,groups["one"])
