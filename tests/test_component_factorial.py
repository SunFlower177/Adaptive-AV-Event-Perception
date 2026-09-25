import yaml
import pytest
from research.artifacts import ROOT
from research.component_trials import component_trials
from research.report_components import factorial_rows

def test_factorial_uses_matching_settings_not_independent_development_winners():
    base=yaml.safe_load((ROOT/"configs/a0_segment.yaml").read_text())
    base["score_scope"]="full_vocabulary"
    trials=[{"trial_id":"A0","group":"A0-segment","config":base}]+component_trials(base)
    scores=[]
    for row in trials:
        c=row["config"];group=row["group"]
        value=10
        if group in {"A1","A3"}:value+=c["beta"]
        if group in {"A2","A3"}:value+=c["eta"]+c["delta"]
        if group=="A3":value+=c["beta"]*c["eta"]
        scores.append({"trial_id":row["trial_id"],"family_mean_type_segment":value,"clean_type_segment":value})
    rows=factorial_rows({"trials":trials},{"ranking":scores})
    assert len(rows)==54
    for row in rows:
        assert row["f1_interaction"]==pytest.approx(row["beta"]*row["eta"])
        assert row["a1_score"]==pytest.approx(10+row["beta"])
        assert row["a2_score"]==pytest.approx(10+row["eta"]+row["delta"])
