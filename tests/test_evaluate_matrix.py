import copy,json
from pathlib import Path
import pytest
import research.evaluate_matrix as matrix
from research.artifacts import write_json,sha256
from research.sweep_resume import copy_completed,SEMANTIC_SOURCES

def test_matrix_scope_respects_ave_joint_labels_and_frozen_settings():
    assert len(matrix.matrix_cells("robust","LLP"))==28
    cells=matrix.matrix_cells("representative","AVE")
    assert [c["corruption"]["name"] for c in cells]==["clean","noise_0db","blur_severe"]
    with pytest.raises(ValueError,match="joint labels"):matrix.matrix_cells("robust","AVE")
    frozen={"no_confirmation_or_test_used":True,"supported_method":None,
        "selections":{"A2":{"robust":{"trial_id":"A2-e0.20-d0.10","config":{
            "dataset":"LLP","split":"development","backbone":"clip_clap","eta":.2,"delta":.1}}}}}
    trial=matrix.resolved_trials(frozen,"AVE","test","language_bind")[0]
    assert trial["config"]=={"dataset":"AVE","split":"test","backbone":"language_bind","eta":.2,"delta":.1}
    assert frozen["selections"]["A2"]["robust"]["config"]["dataset"]=="LLP"
    with pytest.raises(ValueError):matrix.resolved_trials(frozen,"LLP","test","clip_clap",["missing"])
    frozen["no_confirmation_or_test_used"]=False
    with pytest.raises(ValueError):matrix.resolved_trials(frozen,"LLP","test","clip_clap")

def test_matrix_resume_copies_completed_cells_and_rejects_changed_cache_or_outputs(tmp_path,monkeypatch):
    monkeypatch.setattr(matrix,"ROOT",tmp_path)
    path=tmp_path/"results/raw/previous";path.mkdir(parents=True)
    config={"trials":[{"trial_id":"A0"}],"cells":[{"cell_id":"clean"}],"expected_missing_ids":["missing"]}
    population=[{"clip_id":"v"}];lock={"encoder":"frozen"}
    snapshot={}
    for name in (*SEMANTIC_SOURCES,"research/evaluate_matrix.py","research/component_search.py",
                 "research/evaluate_ave.py","research/encoder_factory.py"):
        target=tmp_path/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(b"source")
        snapshot[name]=sha256(target)
    record={"kind":"frozen_evaluation_matrix","status":"failed","process_id":999999999,
            "dataset_population":population,"checkpoints":lock,"config":config,
            "source_snapshot":{"files":snapshot}}
    write_json(path/"run.json",record)
    entry={"cell_id":"clean","trial_id":"A0"}
    for kind in ("metrics","predictions"):
        target=path/"trials"/"clean"/"A0"/(kind+".json")
        write_json(target,{"preserved":kind})
        entry[kind+"_path"]=target.relative_to(path).as_posix();entry[kind+"_sha256"]=sha256(target)
    progress={"completed_cells":1,"trial_artifacts":[entry],"cell_metrics":[{"cell_id":"clean","trial_id":"A0"}]}
    write_json(path/"progress.json",progress)
    cache=tmp_path/".cache/features/cache.npz";cache.parent.mkdir(parents=True);cache.write_bytes(b"preserved cache")
    write_json(path/"feature_records.json",[{"cell_id":"clean","clip_id":"v",
        "features":{"cache_path":cache.relative_to(tmp_path).as_posix()},"cache_sha256":sha256(cache)}])
    # Newly acquired, unselected media may change availability reporting, never the selected population.
    resume=matrix.resume_cells("previous",config|{"expected_missing_ids":[]},population,lock)
    assert resume["completed_cells"]=={"clean"}
    destination=tmp_path/"new";copy_completed(resume,destination)
    assert (destination/entry["metrics_path"]).read_bytes()==(path/entry["metrics_path"]).read_bytes()
    with pytest.raises(ValueError,match="Population"):matrix.resume_cells("previous",config,[{"clip_id":"other"}],lock)
    cache.write_bytes(b"changed")
    with pytest.raises(ValueError,match="feature identity"):matrix.resume_cells("previous",config,population,lock)
    cache.write_bytes(b"preserved cache")
    (path/entry["metrics_path"]).write_bytes(b"changed")
    with pytest.raises(ValueError,match="identity mismatch"):matrix.resume_cells("previous",config,population,lock)
