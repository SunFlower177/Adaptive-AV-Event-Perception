import pytest
from research.core_continuation import validate_queue,interval_assessment

def test_continuation_waits_for_all_stages_and_exact_prerequisite():
    spec={"prerequisite_spec_sha256":"hash","confirmation_run":"confirmation"}
    record={"spec_sha256":"hash","spec":{"wait_for_run":"confirmation","stages":[{}]},
            "status":"waiting","stages":[]}
    assert not validate_queue(record,spec)
    record["status"]="completed"
    with pytest.raises(ValueError,match="Incomplete"):validate_queue(record,spec)
    record["stages"]=[{"status":"completed"}]
    assert validate_queue(record,spec)
    with pytest.raises(ValueError,match="specification"):validate_queue(record,spec|{"prerequisite_spec_sha256":"changed"})

def test_interval_sign_never_becomes_automatic_method_support():
    assert interval_assessment({"simultaneous_low":-.2,"simultaneous_high":.5})=="unresolved sign"
    assert interval_assessment({"simultaneous_low":-.5,"simultaneous_high":-.2})=="resolved decrease"
    assert interval_assessment({"simultaneous_low":.2,"simultaneous_high":.5})=="resolved increase"
    assert "no population certainty" in interval_assessment({"degenerate_empirical_variance":True})
