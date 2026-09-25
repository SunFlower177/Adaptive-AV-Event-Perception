import pytest
from research.annotation_eligibility import interval_issues,select_ids,eligible_streams,validate_population

def test_annotation_eligibility_excludes_uniformly_without_rewriting():
    rows=[{"filename":name,"onset":str(a),"offset":str(b),"event_labels":"Speech"}
          for name,a,b in [("valid",0,10),("zero",9,9),("reversed",9,0),("outside",0,11)]]
    before=[dict(row) for row in rows]
    issues=interval_issues(rows,["Speech"])
    assert [r["reasons"][0] for r in issues]==["zero_length","reversed","outside_ten_bins"]
    assert select_ids(["valid","zero","reversed"],issues)==(["valid"],["zero","reversed"])
    assert rows==before

def test_annotation_eligible_streams_keep_existing_groups_without_regrouping():
    spec={"streams":[{"stream_id":"a","clip_ids":["a1","a2"]},{"stream_id":"b","clip_ids":["b1","b2"]}]}
    kept,dropped=eligible_streams(spec,["a1","a2","b1"])
    assert kept==spec["streams"][:1]
    assert dropped[0]["invalid_clip_ids"]==["b2"]
    assert dropped[0]["all_group_clip_ids"]==["b1","b2"]

def test_annotation_preflight_identifies_failed_clip(monkeypatch):
    def invalid(*args):raise ValueError("Invalid annotation interval")
    monkeypatch.setattr("research.annotation_eligibility.llp_ground_truth",invalid)
    with pytest.raises(ValueError,match="the-clip"):
        validate_population([{"clip_id":"the-clip"}],["Speech"])
