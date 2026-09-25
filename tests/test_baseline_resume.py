import json,random
from copy import deepcopy
import numpy as np
import pytest
from research.artifacts import sha256
from research.baseline_resume import capture_rng,restore_rng,prepare_resume,copy_completed,validate_entries,SOURCES

def test_checkpointed_random_state_survives_json_and_model_initialization(monkeypatch):
    import torch
    monkeypatch.setattr(torch.cuda,"is_initialized",lambda:False)
    original=capture_rng()
    try:
        random.seed(123);np.random.seed(123);torch.manual_seed(123)
        # Leave a cached normal draw in NumPy as well as noninitial generator positions.
        random.random();np.random.normal();torch.rand(3)
        saved=json.loads(json.dumps(capture_rng()))
        expected=(random.random(),np.random.normal(size=4),torch.rand(4))
        random.seed(900);np.random.seed(900);torch.manual_seed(900)
        random.random();np.random.normal(size=6);torch.rand(6)
        restore_rng(saved)
        assert random.random()==expected[0]
        np.testing.assert_array_equal(np.random.normal(size=4),expected[1])
        assert torch.equal(torch.rand(4),expected[2])
    finally:restore_rng(original)

def fixture(tmp_path):
    path=tmp_path/"results/raw/stopped";path.mkdir(parents=True)
    hashes={}
    for name in SOURCES:
        target=tmp_path/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_text(name)
        hashes[name]=sha256(target)
    target=path/"clips/c.json";target.parent.mkdir()
    data={"clip_id":"c","source_id":"s",**{h:{"s":[]} for h in ("combined","video","audio")},
          "rng_after":{k:None for k in ("python","numpy","torch_cpu","torch_cuda")}}
    target.write_text(json.dumps(data))
    entries=[{"clip_id":"c","path":"clips/c.json","sha256":sha256(target)}]
    (path/"progress.json").write_text(json.dumps({"clip_artifacts":entries}))
    (path/"source.zip").write_bytes(b"source")
    config={"purpose":"evaluation","variant":"A0-release"};population=[{"clip_id":"c","source_id":"s"},{"clip_id":"d","source_id":"t"}]
    record={"kind":"baseline_evaluation","status":"failed","process_id":2147483647,"config":config,
        "dataset_population":population,"checkpoints":{},"source_snapshot":{"files":hashes,"archive_sha256":sha256(path/"source.zip")}}
    (path/"run.json").write_text(json.dumps(record))
    return path,config,population,entries

def test_historical_resume_copies_exact_parser_outputs_and_rejects_tampering(tmp_path):
    path,config,population,entries=fixture(tmp_path)
    resume=prepare_resume("stopped",config,population,{},tmp_path)
    destination=tmp_path/"new";destination.mkdir();copy_completed(resume,destination)
    assert (destination/"clips/c.json").read_bytes()==(path/"clips/c.json").read_bytes()
    with pytest.raises(ValueError,match="Unsafe"):copy_completed(resume,destination)
    with pytest.raises(ValueError,match="mismatch"):prepare_resume("stopped",config|{"variant":"A0-fixed"},population,{},tmp_path)
    (path/"clips/c.json").write_text("changed")
    with pytest.raises(ValueError,match="identity mismatch"):prepare_resume("stopped",config,population,{},tmp_path)

def test_historical_checkpoint_rejects_out_of_order_or_missing_modalities(tmp_path):
    path,config,population,entries=fixture(tmp_path)
    with pytest.raises(ValueError,match="prefix"):validate_entries(path,entries,list(reversed(population)))
    with pytest.raises(ValueError,match="prefix"):validate_entries(path,entries*2,population)
    target=path/entries[0]["path"];data=json.loads(target.read_text());data["audio"]={}
    target.write_text(json.dumps(data));entries[0]["sha256"]=sha256(target)
    with pytest.raises(ValueError,match="modality"):validate_entries(path,entries,population)
