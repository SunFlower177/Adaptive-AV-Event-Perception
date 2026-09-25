import numpy as np
from eval_metrics import event_wise_metric,extract_event
from research.audit_event_matching import audit,match_matrix

def test_all_ten_bin_patterns_force_degree_at_most_one():
    result=audit()
    assert result["binary_sequences"]==1024
    assert result["binary_prediction_target_pairs_covered"]==1048576
    assert result["maximum_matching_degree"]==1
    assert result["degree_violations"]==0

def test_claim_excludes_adjacent_unmerged_events_and_lower_thresholds():
    predicted=np.array([[1,1,1,1,0,0,0,0,0,0]])
    adjacent=np.array([[1,1,0,0,0,0,0,0,0,0],[0,0,1,1,0,0,0,0,0,0]])
    assert match_matrix(predicted,adjacent).sum()==2
    # This arbitrary event-list input really does differ from one-to-one counts.
    assert event_wise_metric(predicted,adjacent)==(1,0,0)
    separated=extract_event(np.array([1,1,0,1,1,0,0,0,0,0]),10)
    spanning=np.array([[1,1,1,1,1,0,0,0,0,0]])
    assert match_matrix(spanning,separated,.4).sum()==2
    assert match_matrix(spanning,separated,.5).sum()==0
