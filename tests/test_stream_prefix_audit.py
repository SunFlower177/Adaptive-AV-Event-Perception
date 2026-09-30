from copy import deepcopy
import pytest
from research.audit_stream_causality import audit_pair, MODELS


def fixture():
    clean = [{"emission_time": t+1, "source_clip": "clip", "source_bin": t,
              "prefix_inputs": {"scores": [0.2]},
              "models": {m: {"prediction": {"audio": [0]}, "state": [0.2]} for m in MODELS}}
             for t in range(4)]
    staged = deepcopy(clean)
    staged[2]["prefix_inputs"]["scores"] = [0.9]
    staged[2]["models"]["A4"]["prediction"]["audio"] = [1]
    return clean, staged


def test_stream_prefix_audit_accepts_changed_future_and_rejects_prediction_or_state_leaks():
    clean, staged = fixture()
    result = audit_pair(clean, staged, 2)
    assert result["changed_suffix_observations"] == 1
    assert result["suffix_prediction_changed_emissions"]["A4"] == 1
    for field, value in (("state", [0.3]), ("prediction", {"audio": [1]})):
        changed = deepcopy(staged)
        changed[0]["models"]["A5"][field] = value
        with pytest.raises(ValueError, match="invariance failed"):
            audit_pair(clean, changed, 2)


def test_stream_prefix_audit_rejects_vacuous_or_mismatched_observations():
    clean, staged = fixture()
    with pytest.raises(ValueError, match="Vacuous"):
        audit_pair(clean, clean, 2)
    staged[0]["prefix_inputs"]["scores"] = [0.4]
    with pytest.raises(ValueError, match="observations differ"):
        audit_pair(clean, staged, 2)
    clean, staged = fixture()
    staged[3]["source_clip"] = "different"
    with pytest.raises(ValueError, match="ordering"):
        audit_pair(clean, staged, 2)
