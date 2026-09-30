import hashlib,json,zipfile
import pytest
from research.archive_workspace import MANIFEST_MEMBER
from research.restore_archive import restore

def archive(path,body=b"one"+bytes([13,10])+b"two"+bytes([13,10]),name="research/example.py",digest=None):
    manifest={"files":[{"path":name,"bytes":len(body),"sha256":digest or hashlib.sha256(body).hexdigest(),"category":"source"}],
              "file_count":1,"total_bytes":len(body),"git_commit":"example"}
    with zipfile.ZipFile(path,"w") as z:
        z.writestr(MANIFEST_MEMBER,json.dumps(manifest));z.writestr(name,body)
    return body

def test_restore_readback_preserves_bytes_and_refuses_existing_target(tmp_path):
    source=tmp_path/"snapshot.zip";body=archive(source);target=tmp_path/"restore"
    result=restore(source,target,tmp_path)
    assert result["files_restored_and_readback_verified"]==1
    assert (target/"research/example.py").read_bytes()==body
    assert (target/MANIFEST_MEMBER).is_file()
    with pytest.raises(ValueError,match="overwrite"):restore(source,target,tmp_path)

def test_restore_rejects_escaping_member_before_creating_target(tmp_path):
    source=tmp_path/"snapshot.zip";archive(source,name="../outside")
    with pytest.raises(ValueError,match="Unsafe"):restore(source,tmp_path/"restore",tmp_path)
    assert not (tmp_path/"restore.partial").exists()
    assert not (tmp_path/"outside").exists()

def test_restore_preserves_failed_partial_without_publishing(tmp_path):
    source=tmp_path/"snapshot.zip";archive(source,digest="0"*64)
    target=tmp_path/"restore"
    with pytest.raises(ValueError,match="identity differs"):restore(source,target,tmp_path)
    assert not target.exists() and (tmp_path/"restore.partial/research/example.py").is_file()
    with pytest.raises(ValueError,match="overwrite"):restore(source,target,tmp_path)

def test_restore_rejects_target_outside_workspace(tmp_path):
    source=tmp_path/"snapshot.zip";archive(source)
    with pytest.raises(ValueError,match="inside"):restore(source,tmp_path.parent/"outside",tmp_path)
