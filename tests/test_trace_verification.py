import pytest
from research.trace_verification import verification_mode,interval_path

def test_verification_mode_separates_singleton_bypass_and_fallback(tmp_path):
    assert verification_mode([{}],[])=="single_or_empty_event_bypass"
    assert verification_mode([{},{}],[{"accepted":False},{"accepted":False}])=="all_rejected_best_score_fallback"
    assert verification_mode([{},{}],[{"accepted":False},{"accepted":True}])=="accepted_events"
    with pytest.raises(ValueError):verification_mode([{},{}],[])
    row={"video_sha256":"v","audio_sha256":"a"}
    assert interval_path(tmp_path,row,"spec",0,2)!=interval_path(tmp_path,row,"spec",0,3)
    assert interval_path(tmp_path,row,"spec",0,2)==interval_path(tmp_path,row,"spec",0.0,2.0)
