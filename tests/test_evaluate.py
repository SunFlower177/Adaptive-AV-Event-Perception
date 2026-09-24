import numpy as np
import pytest
from research.audit import llp_labels
from research.evaluate import export_predictions, events_to_array, llp_clip_metrics

def test_export_fix_changes_audio_only():
    av, v, a = [{"id":[]}], [{"id":[{"event_label":"Car"}]}], [{"id":[{"event_label":"Speech"}]}]
    release = export_predictions(av,v,a,variant="A0-release")
    fixed = export_predictions(av,v,a,variant="A0-fixed")
    assert fixed["audio"] == a
    assert release["audio"] == v
    assert fixed["combined"] == release["combined"]
    assert fixed["video"] == release["video"]

def test_perfect_distinct_modality_predictions():
    audio, visual = np.zeros((25,10),dtype=np.int8), np.zeros((25,10),dtype=np.int8)
    audio[0,0:4] = 1
    visual[0,2:6] = 1
    truth = (audio,visual,audio*visual)
    scores = llp_clip_metrics(truth,truth)
    assert all(value == 100 for value in scores.values())
    wrong = llp_clip_metrics((visual,visual,audio*visual),truth)
    assert wrong["F_seg_a"] == 50
    assert wrong["F_seg_v"] == 100

def test_interval_validation_and_single_segment():
    labels = llp_labels()
    encoded = events_to_array([{"event_label":"speech","start":2,"end":3}], labels)
    assert encoded[0,2] == 1
    assert encoded.sum() == 1
    with pytest.raises(ValueError, match="Invalid"):
        events_to_array([{"event_label":"speech","start":-1,"end":2}], labels)
