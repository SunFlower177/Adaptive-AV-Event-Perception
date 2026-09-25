import numpy as np
from research.transition_metrics import transition_records,transition_summary

def test_onset_delay_includes_accumulation_and_misses_are_not_zero_delay():
    truth=np.array([[0],[1],[1],[1],[0],[1],[0]],dtype=bool)
    prediction=np.array([[0],[0],[1],[1],[1],[0],[0]],dtype=bool)
    rows=transition_records(prediction,truth)
    assert rows[0]["onset_delay_bins"]==1 and rows[0]["first_detection_emission_delay_seconds"]==2
    assert rows[0]["offset_right_censored"] and rows[0]["offset_delay_bins"] is None
    assert rows[1]["missed_during_event"] and rows[1]["onset_delay_bins"] is None
    summary=transition_summary(prediction,truth,rows)
    assert summary["n_missed_events"]==1 and summary["false_positive_class_bins"]==1

def test_always_positive_detector_is_preactive_and_not_credited_as_reactive():
    truth=np.array([[0],[0],[1],[1],[0],[0]],dtype=bool)
    prediction=np.ones_like(truth)
    rows=transition_records(prediction,truth,prediction)
    assert rows[0]["onset_delay_bins"]==0 and rows[0]["preactive_before_onset"]
    assert rows[0]["candidate_preactive"] and rows[0]["offset_right_censored"]
    summary=transition_summary(prediction,truth,rows)
    assert summary["n_detected_nonpreactive"]==0
    assert summary["detected_nonpreactive_mean_onset_delay_bins"] is None
    assert summary["negative_bin_false_positive_rate"]==1
