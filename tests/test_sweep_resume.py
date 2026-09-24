import json
from pathlib import Path
import pytest
from research.artifacts import sha256
from research.sweep_resume import validate_cell_index,copy_completed

def example():
    trials=[{"trial_id":"a"},{"trial_id":"b"}]
    cells=[{"cell_id":"clean"},{"cell_id":"noise"}]
    entries=[{"cell_id":"clean","trial_id":trial["trial_id"]} for trial in trials]
    return {"completed_cells":1,"trial_artifacts":entries,"cell_metrics":[dict(x) for x in entries]},trials,cells

def test_resume_rejects_partial_duplicate_or_unmatched_completed_cells():
    progress,trials,cells=example()
    assert validate_cell_index(progress,trials,cells)=={"clean"}
    progress["trial_artifacts"].pop()
    with pytest.raises(ValueError,match="mismatched"):validate_cell_index(progress,trials,cells)
    progress["cell_metrics"].pop()
    with pytest.raises(ValueError,match="missing trials"):validate_cell_index(progress,trials,cells)
    progress,trials,cells=example()
    progress["cell_metrics"].append(dict(progress["cell_metrics"][0]))
    with pytest.raises(ValueError,match="Duplicate"):validate_cell_index(progress,trials,cells)

def test_resume_copies_exact_artifacts_without_replacing_parent_or_existing_output(tmp_path):
    parent=tmp_path/"parent";child=tmp_path/"child";parent.mkdir();child.mkdir()
    for name in ("metrics.json","predictions.json"):(parent/name).write_text("{}",encoding="utf-8")
    entry={kind+"_path":kind+".json" for kind in ("metrics","predictions")}
    entry|={kind+"_sha256":sha256(parent/(kind+".json")) for kind in ("metrics","predictions")}
    resume={"parent_path":parent,"progress":{"trial_artifacts":[entry]}}
    copy_completed(resume,child)
    assert (parent/"metrics.json").read_bytes()==(child/"metrics.json").read_bytes()
    with pytest.raises(ValueError,match="existing"):copy_completed(resume,child)
