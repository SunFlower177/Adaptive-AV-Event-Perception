import json,zipfile
from pathlib import Path
import pytest
from research.artifacts import sha256
from research.archive_workspace import safe_path,terminal_guard,build_archive,verify_archive,collect_paths

def fixture(root):
    path=root/"results/raw/done";path.mkdir(parents=True)
    (path/"run.json").write_text(json.dumps({"run_id":"done","status":"completed"}))
    (root/"results/manifest.jsonl").write_text(json.dumps({"run_id":"done","status":"completed",
        "path":"raw/done","run_sha256":sha256(path/"run.json")})+"\n")
    source=root/"research/a.py";source.parent.mkdir();source.write_bytes(b'first\r\nsecond\r\n')
    rows=[{"path":"research/a.py","bytes":source.stat().st_size,"sha256":sha256(source),"category":"source"}]
    return {"files":rows,"file_count":1,"total_bytes":source.stat().st_size}

def test_archive_preserves_crlf_and_verifies_all_bytes(tmp_path):
    manifest=fixture(tmp_path);target=tmp_path/"results/archives/test.zip"
    result=build_archive(tmp_path,manifest,target)
    assert result["verified_files"]==1
    assert verify_archive(target)["archive_sha256"]==result["archive_sha256"]
    with zipfile.ZipFile(target) as archive:
        assert archive.read("research/a.py")==b"first\r\nsecond\r\n"
    with pytest.raises(ValueError,match="overwrite"):build_archive(tmp_path,manifest,target)

def test_archive_rejects_changed_source_and_preserves_failed_partial(tmp_path):
    manifest=fixture(tmp_path);(tmp_path/"research/a.py").write_bytes(b"changed")
    target=tmp_path/"results/archives/bad.zip"
    with pytest.raises(ValueError,match="changed since"):build_archive(tmp_path,manifest,target)
    assert not target.exists()
    assert target.with_name(target.name+".partial").is_file()

def test_archive_refuses_live_run_and_unsafe_or_duplicate_members(tmp_path):
    manifest=fixture(tmp_path)
    for name in ("../outside","D:/outside","/outside","a/../../outside"):
        with pytest.raises(ValueError):safe_path(tmp_path,name)
    bad=dict(manifest,files=manifest["files"]*2,file_count=2,total_bytes=manifest["total_bytes"]*2)
    with pytest.raises(ValueError,match="Duplicate"):build_archive(tmp_path,bad,tmp_path/"results/archives/no.zip")
    live=tmp_path/"results/raw/live";live.mkdir()
    (live/"run.json").write_text(json.dumps({"run_id":"live","status":"running"}))
    with pytest.raises(ValueError,match="safe checkpoint"):terminal_guard(tmp_path)

def test_archive_collects_only_explicit_model_files_and_preserves_local_refs(tmp_path):
    fixture(tmp_path)
    directory=tmp_path/"configs";directory.mkdir()
    model=tmp_path/".cache/huggingface/hub/models--example/snapshots/abc/model.bin"
    model.parent.mkdir(parents=True);model.write_bytes(b"weights")
    ref=tmp_path/".cache/huggingface/hub/models--example/refs/main"
    ref.parent.mkdir();ref.write_text("abc")
    (tmp_path/".cache/huggingface/token").write_text("excluded cache state")
    lock={"huggingface":{"example":{"revision":"abc","files":[{"path":model.relative_to(tmp_path).as_posix(),"sha256":sha256(model)}]}}}
    (directory/"checkpoints.lock.json").write_text(json.dumps(lock))
    archive=tmp_path/"results/archives/old.zip";archive.parent.mkdir();archive.write_bytes(b"old")
    paths=collect_paths(tmp_path,True)
    assert model.relative_to(tmp_path).as_posix() in paths
    assert ref.relative_to(tmp_path).as_posix() in paths
    assert ".cache/huggingface/token" not in paths
    assert "results/archives/old.zip" not in paths


def test_archive_preserves_line_ending_policy_and_explicit_literature_evidence(tmp_path):
    fixture(tmp_path)
    attributes = tmp_path / ".gitattributes"
    attributes.write_bytes(b"*.py text eol=lf\n")
    literature = tmp_path / ".cache/literature/refresh/paper.html"
    literature.parent.mkdir(parents=True)
    literature.write_text("<html>pinned primary-source evidence</html>")
    token = tmp_path / ".cache/unrelated/private-token"
    token.parent.mkdir(parents=True)
    token.write_text("not an explicit archival asset")
    history = tmp_path / "results/processed/final-history.bundle"
    history.parent.mkdir(parents=True)
    history.write_bytes(b"history artifact")
    core = collect_paths(tmp_path, False)
    complete = collect_paths(tmp_path, True)
    assert core[".gitattributes"] == "source"
    assert ".cache/literature/refresh/paper.html" not in core
    assert complete[".cache/literature/refresh/paper.html"] == "literature_source_asset"
    assert complete["results/processed/final-history.bundle"] == "result"
    assert ".cache/unrelated/private-token" not in complete
