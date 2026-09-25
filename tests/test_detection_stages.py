import numpy as np
import pytest
from research.audit_detection_stages import decompose

def test_missing_target_attribution_is_exhaustive_and_mutually_exclusive():
    y=np.ones((2,4),dtype=bool)
    first=np.array([[0,1,1,0],[0,0,0,0]],dtype=bool)
    final=np.array([[0,1,0,0],[0,0,0,0]],dtype=bool)
    counts,oracle=decompose(y,first,final,[1,0],[0,1,1,1])
    assert counts["known_unavailable_target_bins"]==2
    assert counts["candidate_excluded_target_bins"]==3
    assert counts["stage1_threshold_missed_bins"]==1
    assert counts["verification_removed_target_bins"]==1
    assert counts["final_true_positive_bins"]==1 and counts["final_false_negative_bins"]==7
    assert oracle.sum()==3
    invalid=final.copy();invalid[1,1]=True
    with pytest.raises(ValueError):decompose(y,first,invalid,[1,0],[0,1,1,1])
