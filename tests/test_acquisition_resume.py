import pytest
from research.acquire_llp_batch import pending_rows

def parent():
    return {"status":"paused_by_user","config":{"split":"test"},"planned_ids":["a","b","c","d"],
        "pending_ids":["c","d"],"results":[{"clip_id":"a","status":"completed"},{"clip_id":"b","status":"failed"}]}

def test_pending_acquisition_excludes_successes_and_recorded_failures():
    rows=[{"clip_id":c} for c in "abcd"]
    assert pending_rows(list(reversed(rows)),parent(),"test")==rows[2:]

def test_pending_acquisition_rejects_retries_duplicates_wrong_split_and_live_parent():
    rows=[{"clip_id":c} for c in "abcd"]
    for field,value in [("pending_ids",["b","c","d"]),("pending_ids",["c","c"]),("status","running")]:
        p=parent();p[field]=value
        with pytest.raises(ValueError):pending_rows(rows,p,"test")
    with pytest.raises(ValueError):pending_rows(rows,parent(),"confirmation")
