import json,types
import numpy as np
import pytest
from research.artifacts import write_json,sha256
from research.temporal import fusion
import research.reliability_audit as module

def test_reliability_report_uses_recorded_trial_scalars_and_preserves_default_report(tmp_path,monkeypatch):
    labels=["event_a","event_b"];a=np.tile([.9,.7],(10,1));v=np.tile([.2,.4],(10,1))
    spec={"name":"clean","realization_seed":13};meta={"clip_id":"source_0_10","spec":{"labels":labels},"spec_hash":"example"}
    cache=tmp_path/"features.npz";np.savez(cache,metadata=json.dumps(meta),audio_scores=a,visual_scores=v)
    feature={"cell_id":"clean-seed13","clip_id":meta["clip_id"],"features":meta|{"cache_path":"features.npz"},
             "cache_sha256":sha256(cache)}
    path=tmp_path/"run";path.mkdir();write_json(path/"run.json",{"example":"fixture"})
    record={"kind":"frozen_evaluation_matrix","dataset_population":[{"clip_id":meta["clip_id"],"source_id":"source"}],
        "config":{"dataset":"LLP","trials":[{"trial_id":"A1","config":{"fusion_rule":"reliability","alpha":.65,"beta":2}}],
                  "cells":[{"cell_id":"clean-seed13","corruption":spec}]},"output_sha256":{}}
    monkeypatch.setattr(module,"ROOT",tmp_path);monkeypatch.setattr(module,"read_run",lambda _: (record,{},{"feature_records":[feature]},path))
    monkeypatch.setattr(module,"labels_for",lambda _:labels)
    monkeypatch.setattr(module,"llp_ground_truth",lambda *_:tuple(np.zeros((2,10),dtype=np.int8) for _ in range(3)))
    monkeypatch.setattr(module,"Corruption",lambda *_:types.SimpleNamespace(audio_available=np.ones(10,dtype=bool),visual_available=np.ones(10,dtype=bool)))
    monkeypatch.setattr("sys.argv",["reliability_audit","--sweep-run","fixture","--trial-id","A1"])
    module.main()
    target=tmp_path/"results/processed/reliability/fixture-trial-A1.json"
    report=json.loads(target.read_text())
    assert (report["fusion"]["alpha"],report["fusion"]["beta"])==(.65,2)
    expected=fusion(a[0],v[0],mode="reliability",alpha0=.65,beta=2)[1]
    assert report["summary"][0]["mean_alpha"]==pytest.approx(expected)
    assert not (tmp_path/"results/processed/reliability/fixture.json").exists()
