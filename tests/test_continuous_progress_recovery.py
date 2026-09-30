from copy import deepcopy
import pytest
from research.recover_continuous_progress import check_extension


def test_pending_checkpoint_preserves_prior_entries_and_requires_one_new_stream():
    old = {"completed_streams": 1, "stream_artifacts": [{"stream_id": "one"}],
           "timings": [{"seconds": 0.1}], "model_load_seconds": 2.0,
           "peak_gpu_allocated_bytes": 100}
    new = deepcopy(old)
    new["completed_streams"] = 2
    new["stream_artifacts"].append({"stream_id": "two"})
    new["timings"].append({"seconds": 0.2})
    new["peak_gpu_allocated_bytes"] = 120
    check_extension(old, new)
    for field, value in (
        ("completed_streams", 1), ("completed_streams", 3),
        ("timings", [{"seconds": 0.11}, {"seconds": 0.2}]),
        ("stream_artifacts", [{"stream_id": "two"}]),
        ("model_load_seconds", 3.0), ("peak_gpu_allocated_bytes", 99),
    ):
        changed = deepcopy(new)
        changed[field] = value
        with pytest.raises(ValueError):
            check_extension(old, changed)
    changed = deepcopy(new)
    changed["unexpected"] = True
    with pytest.raises(ValueError):
        check_extension(old, changed)
