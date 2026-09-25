import copy
import pytest
from research.report_components import select_groups
from research.component_trials import component_trials
from research.component_search import parent_controls
from research.sweep import condition_cells,static_trials,aggregate_selection
from test_engine import config

def fixture():
    static=static_trials(config())
    by_id={r["trial_id"]:r for r in static}
    base=by_id["full_vocabulary-a0.45-t0.65-r0.85"]["config"]
    candidate=by_id["candidate_subset-a0.45-t0.65-r0.85"]["config"]
    frozen={"parent_run":"baseline","population":[{"clip_id":"v"}],"primary_config":base,
        "selections":{"full_vocabulary":{"robust":{"trial_id":"full_vocabulary-a0.45-t0.65-r0.85","config":base}},
                     "candidate_subset":{"robust":{"trial_id":"candidate_subset-a0.45-t0.65-r0.85","config":candidate}}}}
    cells=condition_cells("robust")
    trials=parent_controls(frozen,{"config":{"trials":static}})+component_trials(base)
    rows=[{"cell_id":c["cell_id"],"trial_id":t["trial_id"],"group":t["group"],"family":c["family"],
           "condition":c["corruption"]["name"],"metrics":{"avg_type":20+i/100},"n_clips":1}
          for c in cells for i,t in enumerate(trials)]
    record={"status":"completed","kind":"component_validation_sweep","dataset_population":frozen["population"],
        "config":{"purpose":"development_selection","split":"development","dataset":"LLP","condition_scope":"robust",
                  "cells":cells,"trials":trials,"parent_run":"baseline"}}
    return record,{"cell_metrics":rows,"ranking":aggregate_selection(rows,cells)},frozen

def test_component_selection_rejects_unapproved_grid_and_incomplete_or_heldout_results():
    record,metrics,frozen=fixture()
    choices,reference=select_groups(record,metrics,frozen)
    assert reference=="A2"
    assert choices["A3"]["robust"]["config"]["beta"]==2
    for field,value in (("purpose","smoke"),("split","confirmation"),("condition_scope","clean")):
        bad=copy.deepcopy(record);bad["config"][field]=value
        with pytest.raises(ValueError):select_groups(bad,metrics,frozen)
    bad=copy.deepcopy(record);bad["config"]["trials"][3]["config"]["beta"]=10
    with pytest.raises(ValueError,match="predeclared"):select_groups(bad,metrics,frozen)
    bad=copy.deepcopy(record);bad["config"]["trials"][0]["config"]["alpha"]=.7
    with pytest.raises(ValueError,match="Inherited"):select_groups(bad,metrics,frozen)
    bad=copy.deepcopy(metrics);bad["cell_metrics"].pop()
    with pytest.raises(ValueError):select_groups(record,bad,frozen)
    bad=copy.deepcopy(metrics);bad["ranking"].reverse()
    with pytest.raises(ValueError,match="ranking"):select_groups(record,bad,frozen)
