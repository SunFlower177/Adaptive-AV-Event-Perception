import numpy as np
import pytest
from research.audit_annotation_availability import describe


def test_annotations_count_events_within_clips_and_intersect_modalities():
    y = np.zeros((2, 3, 2, 10), dtype=np.int8)
    y[0, 0, 0, 8:] = 1
    y[0, 0, 1, 5] = 1
    y[1, 0, 0, :2] = 1
    y[0, 1, 0, 9:] = 1
    y[1, 1, 0, 1:4] = 1
    y[:, 2] = y[:, 0] * y[:, 1]
    summary, classes = describe(y, ["first", "second"])
    audio, visual, joint = summary
    assert audio["n_events"] == 3 and audio["positive_class_bins_per_clip"] == 2.5
    assert audio["mean_event_duration_bins"] == 5 / 3
    assert audio["event_duration_counts"]["2"] == 2 and audio["positive_classes_per_clip"] == 1.5
    assert visual["n_events"] == 2 and visual["mean_event_duration_bins"] == 2
    assert joint["n_events"] == 2 and joint["mean_event_duration_bins"] == 1
    assert len(classes) == 6
    assert next(r for r in classes if r["head"] == "audio" and r["label"] == "second")["positive_clip_fraction"] == .5


def test_empty_events_are_not_empty_populations_or_missing_labels():
    y = np.zeros((2, 3, 1, 10), dtype=np.int8)
    summary, _ = describe(y, ["one"])
    assert all(r["n_events"] == 0 and r["mean_event_duration_bins"] is None for r in summary)
    with pytest.raises(ValueError, match="nonempty"):
        describe(y[:0], ["one"])
    y[0, 2, 0, 0] = 1
    with pytest.raises(ValueError, match="joint intersection"):
        describe(y, ["one"])
