import json
import pytest
from research.artifacts import RunRecord,sha256,write_json
from research.check_integrity import verify_child_artifacts

def test_failed_scoring_preserves_hashed_encoded_boundary(tmp_path,monkeypatch):
    monkeypatch.setattr("research.artifacts.ROOT",tmp_path)
    monkeypatch.setattr("research.artifacts.environment_summary",lambda:{})
    with pytest.raises(ValueError,match="scoring failed"):
        with RunRecord("failed",{},population=[],checkpoints={},seed=42,kind="fixture",root=tmp_path/"results") as run:
            target=run.path/"encoded_cells/clean/predictions.json"
            write_json(target,{"unchanged_predictions":[1,0]})
            write_json(run.path/"encoded_cells.json",{"stream_artifacts":[
                {"path":target.relative_to(run.path).as_posix(),"sha256":sha256(target)}]})
            raise ValueError("scoring failed")
    record=json.loads((run.path/"run.json").read_text())
    assert record["status"]=="failed"
    assert record["output_sha256"]["encoded_cells.json"]==sha256(run.path/"encoded_cells.json")
    index=json.loads((run.path/"encoded_cells.json").read_text())
    assert verify_child_artifacts(run.path,index)==(1,[])
    target.write_text("changed")
    assert verify_child_artifacts(run.path,index)[1]
