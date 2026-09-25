import json
from copy import deepcopy
import numpy as np
import pytest
import yaml
from research.artifacts import ROOT,sha256
from research.frozen_mechanism import simulate,clip_analysis,opportunity,prepare_resume,SOURCES,RULES
from research.engine import predict_offline

def base():
    config=yaml.safe_load((ROOT/"configs/A2.yaml").read_text(encoding="utf-8"))
    return config|{"threshold_stage1":.65,"eta":.5,"delta":.2,"verification":"none"}

def features():
    rng=np.random.default_rng(18)
    return {"audio_scores":rng.uniform(.1,.99,(10,3)),"visual_scores":rng.uniform(.1,.99,(10,3)),
        "audio_features":rng.uniform(.1,1,(10,4)),"visual_features":rng.uniform(.1,1,(10,5)),
        "global_audio_scores":np.ones(3)*.9,"global_visual_scores":np.ones(3)*.9}

def test_frozen_mechanism_matches_main_joint_stage_and_restores_previous_input(monkeypatch):
    f=features();noise=deepcopy(f);noise["audio_scores"][2:5]=.99;noise["audio_features"][2:5]*=2
    truth=np.zeros((3,10),dtype=int);truth[:,1:8]=1
    monkeypatch.setattr("research.frozen_mechanism.llp_ground_truth",lambda *_:(truth,truth,truth))
    labels=["a","b","c"];config=base()
    data=clip_analysis({"clip_id":"clip","source_id":"source"},f,{"noise_0db":noise},labels,config)
    assert data["restoration"]["noise_0db"]["after_bin"]==6
    for rule,variant in (("original","A0-segment"),("bounded","A2"),("static","control_static_threshold"),
                         ("safeguarded_bbse","control_safeguarded_bbse")):
        _,diagnostics=predict_offline(f,labels,config|{"variant":variant,"threshold_rule":rule})
        saved=data["trajectories"]["noise_0db/"+rule]
        np.testing.assert_array_equal(saved["clean"],diagnostics["pre_refinement_decisions"]["combined"])
        np.testing.assert_array_equal(saved["clean_threshold"],diagnostics["thresholds"]["combined"])
    bounded=next(r for r in data["effects"] if r["condition"]=="noise_0db" and r["rule"]=="bounded")
    assert bounded["after_bin"]==6

def test_history_intervention_changes_only_targeted_history_and_static_is_competing_control():
    scores=np.tile([.9,.3],(10,1));gate=np.ones_like(scores);similarity=np.ones(10)
    config=base();injection={"time":2,"category":0,"value":False}
    for rule in ("bounded","static","oracle_clean_history"):
        clean=simulate(scores,rule,config,similarity=similarity,gates=gate)
        changed=simulate(scores,rule,config,similarity=similarity,gates=gate,injection=injection)
        np.testing.assert_array_equal(clean[0],changed[0]);np.testing.assert_array_equal(clean[1],changed[1])
    original=simulate(scores,"original",config,similarity=similarity,gates=gate)
    changed=simulate(scores,"original",config,similarity=similarity,gates=gate,injection=injection)
    np.testing.assert_array_equal(original[0][:3],changed[0][:3])
    assert changed[2][2].counts[0]==original[2][2].counts[0]-1
    assert not np.array_equal(original[1][3:],changed[1][3:])
    truth=np.zeros((10,2),dtype=bool);pred=np.zeros_like(truth)
    assert opportunity(truth,pred,True)=={"time":1,"category":0,"value":True}
    assert opportunity(truth,pred,False) is None

def test_mechanism_resume_checks_completed_clip_and_cache(tmp_path):
    path=tmp_path/"results/raw/stopped";path.mkdir(parents=True)
    hashes={}
    for name in SOURCES:
        target=tmp_path/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_text(name)
        hashes[name]=sha256(target)
    cache=tmp_path/".cache/features/c.npz";cache.parent.mkdir(parents=True);cache.write_bytes(b"exact-cache")
    target=path/"clips/c.json";target.parent.mkdir()
    target.write_text(json.dumps({"clip_id":"c","feature_records":[{"features":{"cache_path":".cache/features/c.npz"},
                      "cache_sha256":sha256(cache)}]}))
    entry={"clip_id":"c","path":"clips/c.json","sha256":sha256(target)}
    (path/"progress.json").write_text(json.dumps({"stream_artifacts":[entry]}))
    (path/"source.zip").write_bytes(b"source")
    config={"parent":"fixed"};population=[{"clip_id":"c"},{"clip_id":"d"}]
    record={"kind":"frozen_mechanism_confirmation","status":"failed","process_id":2147483647,
        "config":config,"dataset_population":population,"checkpoints":{},
        "source_snapshot":{"files":hashes,"archive_sha256":sha256(path/"source.zip")}}
    (path/"run.json").write_text(json.dumps(record))
    parent,entries,_=prepare_resume("stopped",config,population,{},tmp_path)
    assert entries==[entry] and parent==path
    with pytest.raises(ValueError,match="config/population"):
        prepare_resume("stopped",{"parent":"changed"},population,{},tmp_path)
    cache.write_bytes(b"tampered")
    with pytest.raises(ValueError,match="cache changed"):
        prepare_resume("stopped",config,population,{},tmp_path)

def test_report_requires_paired_populations_and_retains_static_contrast():
    from research.report_frozen_mechanism import summarize,METRICS
    rows=[{"clip_id":str(i),"condition":"noise","rule":rule,**{m:float(i) for m in METRICS}}
          for i in range(2) for rule in RULES]
    summary,contrasts=summarize(rows)
    assert len(summary)==5
    assert any(r["reference"]=="bounded" and r["candidate"]=="static" for r in contrasts)
    with pytest.raises(ValueError,match="Unmatched"):summarize(rows[:-1])
