from research.source_overlap_audit import source_overlap

def test_overlap_uses_source_identity_across_different_temporal_crops():
    result=source_overlap({"development":[{"clip_id":"a_0_10","source_id":"a"}],
        "test":[{"clip_id":"a_20_30","source_id":"a"},{"clip_id":"a_30_40","source_id":"a"},{"clip_id":"b_0_10","source_id":"b"}]})
    assert result["pairs"][0]["shared_sources"]==["a"]
    assert result["groups"]["test"]=={"clips":3,"sources":2,"repeated_sources":{"a":2}}
