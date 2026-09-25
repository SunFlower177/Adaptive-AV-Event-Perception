import json
import pytest
from research.artifacts import RunRecord

def run(tmp_path, name):
    return RunRecord(name, {"variant": "test"}, population=[], checkpoints={},
                     seed=42, kind="unit_test", root=tmp_path)

def test_failed_experiment_retains_failure(tmp_path):
    with pytest.raises(ValueError, match="test failure"):
        with run(tmp_path, "failed"):
            raise ValueError("test failure")
    record = json.loads((tmp_path / "raw/failed/run.json").read_text())
    assert record["status"] == "failed"
    assert "test failure" in record["error"]
    assert not (tmp_path / "raw/failed/metrics.json").exists()
    assert json.loads((tmp_path / "manifest.jsonl").read_text())["status"] == "failed"

def test_missing_outputs_cannot_pass(tmp_path):
    with pytest.raises(RuntimeError, match="required outputs"):
        with run(tmp_path, "missing"):
            pass

def test_completed_run_is_not_overwritten(tmp_path):
    with run(tmp_path, "done") as artifact:
        artifact.finish(metrics={"ok": True}, predictions=[], diagnostics={})
    assert json.loads((tmp_path / "raw/done/run.json").read_text())["status"] == "completed"
    with pytest.raises(FileExistsError):
        with run(tmp_path, "done"):
            pass


def test_nested_frozen_configs_are_preserved_in_source_snapshot(tmp_path,monkeypatch):
    import zipfile
    import research.artifacts as module
    workspace=tmp_path/"workspace"
    nested=workspace/"configs/frozen/components.json"
    nested.parent.mkdir(parents=True)
    nested.write_text('{"frozen": true}',encoding="utf-8")
    monkeypatch.setattr(module,"ROOT",workspace)
    monkeypatch.setattr(module,"environment_summary",lambda:{"test":True})
    output=tmp_path/"outputs"
    with RunRecord("snapshot",{},population=[],checkpoints={},seed=42,kind="unit_test",root=output) as artifact:
        artifact.finish(metrics={},predictions={},diagnostics={})
    record=json.loads((output/"raw/snapshot/run.json").read_text())
    assert "configs/frozen/components.json" in record["source_snapshot"]["files"]
    with zipfile.ZipFile(output/"raw/snapshot/source.zip") as archive:
        assert archive.read("configs/frozen/components.json")==nested.read_bytes()
