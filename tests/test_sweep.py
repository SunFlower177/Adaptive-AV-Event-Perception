import pytest
from research.sweep import aggregate_selection,condition_cells,static_trials
from test_engine import config

def test_static_controls_receive_equal_predeclared_grid():
    trials=static_trials(config())
    assert len(trials)==54
    for scope in ("full_vocabulary","candidate_subset"):
        selected=[t for t in trials if t["config"]["score_scope"]==scope]
        assert len(selected)==27
        assert len({(t["config"]["alpha"],t["config"]["threshold_stage1"],t["config"]["threshold_stage2"])
                    for t in selected})==27
    assert len(condition_cells("robust"))==28
    assert len(condition_cells("clean"))==1

def test_selection_weights_severities_before_families_and_refuses_partial_runs():
    rows=[]
    for cell,family,condition,value in [
        ("clean","clean","clean",10),("noise-low-a","noise","low",20),
        ("noise-low-b","noise","low",40),("noise-high","noise","high",90)]:
        rows.append({"trial_id":"t","cell_id":cell,"family":family,"condition":condition,
                     "metrics":{"avg_type":value}})
    expected=[{"cell_id":row["cell_id"]} for row in rows]
    result=aggregate_selection(rows,expected)[0]
    assert result["family_mean_type_segment"]==35
    with pytest.raises(ValueError,match="Incomplete"):aggregate_selection(rows[:-1],expected)
    with pytest.raises(ValueError,match="Repeated"):aggregate_selection(rows+[rows[0]],expected)
