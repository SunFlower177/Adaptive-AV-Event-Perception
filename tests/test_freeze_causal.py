import copy
import pytest
import yaml
from research.artifacts import ROOT
from research.freeze_causal import choose
from research.causal_sweep import causal_trials
from research.sweep import condition_cells,aggregate_selection

def example():
    trials=causal_trials(yaml.safe_load((ROOT/"configs/a4.yaml").read_text()))
    cells=condition_cells("robust")
    rows=[{"trial_id":trial["trial_id"],"cell_id":cell["cell_id"],"family":cell["family"],
           "condition":cell["corruption"]["name"],"realization_seed":cell["corruption"]["realization_seed"],
           "metrics":{"avg_type":20+i},"n_clips":2}
          for i,trial in enumerate(trials) for cell in cells]
    record={"status":"completed","kind":"causal_validation_sweep","config":{"purpose":"development_selection",
        "dataset":"LLP","split":"development","condition_scope":"robust","cells":cells,"trials":trials},
        "dataset_population":[{"clip_id":"one"},{"clip_id":"two"}],"checkpoints":{"encoder":"fixed"}}
    components={"no_confirmation_or_test_used":True,"population":record["dataset_population"],
        "checkpoints":record["checkpoints"],"selections":{"A3":{"robust":{"trial_id":"A3-frozen",
        "config":{"beta":2,"eta":.1,"delta":.05}}}}}
    return record,{"cell_metrics":rows,"ranking":aggregate_selection(rows,cells)},components

def test_causal_transfer_uses_measured_a4_and_joint_offline_setting():
    record,metrics,components=example()
    configs,selected,_,source=choose(record,metrics,components)
    assert selected["trial_id"]=="A4-a0.65-t0.85"
    assert configs["A5"]["alpha"]==configs["A4"]["alpha"]==.65
    assert configs["A5"]["threshold_stage1"]==.85
    assert configs["A5"]["candidate_window"]==configs["A4"]["candidate_window"]==8
    assert (configs["A5"]["beta"],configs["A5"]["eta"],configs["A5"]["delta"])==(2,.1,.05)
    assert source=="A3-frozen"

def test_causal_freeze_rejects_heldout_partial_or_changed_evidence():
    record,metrics,components=example()
    for key,value in (("purpose","smoke"),("split","test"),("condition_scope","clean")):
        changed=copy.deepcopy(record);changed["config"][key]=value
        with pytest.raises(ValueError):choose(changed,metrics,components)
    changed=copy.deepcopy(metrics);changed["ranking"][0]["family_mean_type_segment"]+=1
    with pytest.raises(ValueError):choose(record,changed,components)
    components["population"]=[]
    with pytest.raises(ValueError):choose(record,metrics,components)
