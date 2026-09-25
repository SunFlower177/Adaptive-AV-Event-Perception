import json
import pytest
from research.followup_queue import validate_stage,completed_new_runs
from research.artifacts import sha256

def test_queue_requires_known_module_and_new_complete_hashed_outputs(tmp_path):
    with pytest.raises(ValueError):validate_stage({"module":"unapproved.module","args":[],"expectation":"command_success"})
    assert validate_stage({"module":"research.causal_sweep","args":["--help"],"expectation":"command_success"})[-1]=="--help"
    with pytest.raises(RuntimeError,match="No completed"):completed_new_runs([],[],"research.causal_sweep")
    run=tmp_path/"run";run.mkdir()
    outputs={}
    for name in ("metrics.json","predictions.json","diagnostics.json"):
        target=run/name;target.write_text("{}",encoding="utf-8");outputs[name]=sha256(target)
    path=run/"run.json"
    path.write_text(json.dumps({"status":"completed","run_id":"example","command":["research/causal_sweep.py"],"output_sha256":outputs}),encoding="utf-8")
    unrelated=tmp_path/"unrelated.json"
    unrelated.write_text(json.dumps({"status":"running","run_id":"other",
                                     "command":["research/component_search.py"]}),encoding="utf-8")
    assert completed_new_runs([],[path,unrelated],"research.causal_sweep")[0]["run_id"]=="example"
    (run/"metrics.json").write_text("modified",encoding="utf-8")
    with pytest.raises(RuntimeError,match="identity"):completed_new_runs([],[path],"research.causal_sweep")
