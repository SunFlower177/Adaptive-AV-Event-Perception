from collections import Counter
import pytest
from research.component_trials import component_trials
from test_engine import config

def test_components_stay_in_declared_grid_and_preserve_matched_baseline_inputs():
    base=config()|{"variant":"A0-segment","score_scope":"full_vocabulary","alpha":.45,
                   "threshold_stage1":.65,"threshold_stage2":.85}
    trials=component_trials(base)
    counts=Counter(t["group"] for t in trials)
    assert counts["A1"]==3 and counts["A2"]==9 and counts["A3"]==27
    assert counts["control_static_threshold"]==27
    assert len(trials)==70 and len({t["trial_id"] for t in trials})==70
    for trial in trials:
        c=trial["config"]
        for key in ("candidate_filter","filter_threshold","verification","score_scope"):
            assert c[key]==base[key]
        if trial["group"]!="control_static_threshold":
            assert (c["alpha"],c["threshold_stage1"],c["threshold_stage2"])==(.45,.65,.85)
    with pytest.raises(ValueError):component_trials(base|{"score_scope":"candidate_subset"})
