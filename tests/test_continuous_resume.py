from copy import deepcopy
import pytest
from research.continuous_resume import validate_progress

def fixture():
    models=("A4","A5","A4_oracle_reset","A5_oracle_reset");groups=[{"stream_id":"g1","clip_ids":[str(x) for x in range(10)]}]
    p={"completed_streams":1,"stream_artifacts":[{"stream_id":"g1"}],
       "per_stream":[{"stream_id":"g1","model":m} for m in models],
       "per_clip":[{"stream_id":"g1","model":m,"clip_id":c} for m in models for c in groups[0]["clip_ids"]],
       "timings":[{"stream_id":"g1","model":m,"emission_time":t} for m in models for t in range(1,101)],
       "replay_wall_timings":[{"stream_id":"g1","emission_time":t} for t in range(1,101)],
       "source_open_timings":[{"stream_id":"g1","clip_id":c} for c in groups[0]["clip_ids"]],
       "transition_summaries":[{"stream_id":"g1","model":m,"head":h} for m in models for h in ("audio","video","combined")],
       "transition_events":[]}
    return groups,p

def test_continuous_resume_rejects_partial_duplicate_and_mismatched_progress():
    groups,progress=fixture()
    assert validate_progress(progress,groups,"forward")=={"g1"}
    for field in ("per_stream","per_clip","timings","replay_wall_timings","source_open_timings","transition_summaries"):
        for mutate in ("remove","duplicate"):
            bad=deepcopy(progress)
            if mutate=="remove":bad[field].pop()
            else:bad[field].append(bad[field][0])
            with pytest.raises(ValueError):validate_progress(bad,groups,"forward")
    bad=deepcopy(progress);bad["stream_artifacts"].append({"stream_id":"g2"})
    with pytest.raises(ValueError):validate_progress(bad,groups,"forward")

def test_continuous_resume_copies_bytes_and_rejects_tampered_stream(tmp_path):
    import json
    from research.artifacts import sha256
    from research.continuous_resume import SOURCES,prepare_continuous_resume,copy_streams
    groups,progress=fixture();path=tmp_path/"results/raw/stopped";path.mkdir(parents=True)
    source_hashes={}
    for name in SOURCES:
        target=tmp_path/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_text(name)
        source_hashes[name]=sha256(target)
    output=path/"streams/g1.jsonl";output.parent.mkdir()
    output.write_text("\n".join(json.dumps({"emission_time":t+1,"source_clip":str(t//10),"source_bin":t%10})
                                for t in range(100))+"\n",encoding="utf-8")
    progress["stream_artifacts"][0]|={"path":"streams/g1.jsonl","sha256":sha256(output)}
    (path/"source.zip").write_bytes(b"archived fixture")
    config={"purpose":"evaluation","order":"forward"}
    record={"kind":"continuous_stream_evaluation","status":"failed","process_id":2147483647,
        "config":config,"dataset_population":[],"checkpoints":{},
        "source_snapshot":{"archive_sha256":sha256(path/"source.zip"),"files":source_hashes},"output_sha256":{}}
    (path/"run.json").write_text(json.dumps(record),encoding="utf-8")
    (path/"progress.json").write_text(json.dumps(progress),encoding="utf-8")
    resume=prepare_continuous_resume("stopped",config,[],{},groups,tmp_path)
    destination=tmp_path/"new";destination.mkdir();copy_streams(resume,destination)
    assert (destination/"streams/g1.jsonl").read_bytes()==output.read_bytes()
    with pytest.raises(ValueError,match="Unsafe resume destination"):copy_streams(resume,destination)
    output.write_text("changed",encoding="utf-8")
    with pytest.raises(ValueError,match="identity mismatch"):
        prepare_continuous_resume("stopped",config,[],{},groups,tmp_path)
