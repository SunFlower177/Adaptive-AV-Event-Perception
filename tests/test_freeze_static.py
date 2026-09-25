import copy
import pytest
from research.freeze_static_baseline import selections
from research.sweep import condition_cells,static_trials,aggregate_selection
from test_engine import config

def example():
    cells=condition_cells("robust")
    trials=static_trials(config())
    rows=[{"cell_id":cell["cell_id"],"trial_id":trial["trial_id"],"family":cell["family"],
        "condition":cell["corruption"]["name"],"metrics":{"avg_type":20+i}}
        for cell in cells for i,trial in enumerate(trials)]
    record={"status":"completed","kind":"validation_sweep","config":{
        "purpose":"development_selection","split":"development","dataset":"LLP","condition_scope":"robust",
        "cells":cells,"trials":trials}}
    metrics={"cell_metrics":rows,"ranking":aggregate_selection(rows,cells)}
    return record,metrics

def test_static_freeze_rejects_test_smoke_partial_and_inconsistent_rankings():
    record,metrics=example()
    selected=selections(record,metrics)
    assert set(selected)=={"full_vocabulary","candidate_subset"}
    for field,value in (("purpose","smoke"),("split","test"),("condition_scope","clean")):
        altered=copy.deepcopy(record);altered["config"][field]=value
        with pytest.raises(ValueError):selections(altered,metrics)
    altered=copy.deepcopy(metrics);altered["cell_metrics"].pop()
    with pytest.raises(ValueError):selections(record,altered)
    altered=copy.deepcopy(metrics);altered["ranking"].reverse()
    with pytest.raises(ValueError,match="ranking"):selections(record,altered)
