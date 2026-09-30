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


def test_atomic_json_retries_windows_replace_denial_without_losing_old_file(tmp_path, monkeypatch):
    import research.artifacts as module
    target = tmp_path / "progress.json"
    target.write_text('{"old": true}', encoding="utf-8")
    original_replace = module.os.replace
    calls, sleeps = [], []
    def intermittent(source, destination):
        calls.append((source, destination))
        if len(calls) < 3:
            assert json.loads(target.read_text()) == {"old": True}
            error = PermissionError("temporary Windows access denial")
            error.winerror = 5
            raise error
        original_replace(source, destination)
    monkeypatch.setattr(module.os, "replace", intermittent)
    monkeypatch.setattr(module.time, "sleep", sleeps.append)
    module.write_json(target, {"new": True})
    assert json.loads(target.read_text()) == {"new": True}
    assert len(calls) == 3 and sleeps == [0.01, 0.05]
    assert not target.with_name("progress.json.tmp").exists()


@pytest.mark.parametrize("winerror,attempts", [(5, 6), (32, 6), (33, 6), (None, 1)])
def test_atomic_json_preserves_snapshots_when_replace_cannot_succeed(tmp_path, monkeypatch, winerror, attempts):
    import research.artifacts as module
    target = tmp_path / "progress.json"
    target.write_text('{"old": true}', encoding="utf-8")
    calls, sleeps = [], []
    def denied(source, destination):
        calls.append((source, destination))
        error = PermissionError("persistent denial")
        if winerror is not None:
            error.winerror = winerror
        raise error
    monkeypatch.setattr(module.os, "replace", denied)
    monkeypatch.setattr(module.time, "sleep", sleeps.append)
    with pytest.raises(PermissionError):
        module.write_json(target, {"new": True})
    assert len(calls) == attempts and len(sleeps) == attempts - 1
    assert sum(sleeps) <= 1
    assert json.loads(target.read_text()) == {"old": True}
    assert json.loads(target.with_name("progress.json.tmp").read_text()) == {"new": True}
