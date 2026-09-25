import numpy as np
from research.mechanism_static_control import derive_static

def test_static_control_separates_perfect_recovery_from_wrong_predictions():
    clean=np.array([[.9,.6],[.9,.6],[.9,.6]])
    damaged=clean.copy();damaged[0]=[.1,.99]
    truth=np.array([[False,True]]*3)
    trajectory={"clean_scores":clean,"intervened_scores":damaged,"clean_threshold":np.full((3,2),.75)}
    cy,dy,anchor,metrics=derive_static(trajectory,truth,1)
    assert metrics["future_decision_changes"]==metrics["threshold_displacement_auc"]==0
    assert metrics["clean_conditional_f1"]==metrics["suffix_damaged_f1"]==0
    assert metrics["clean_conditional_recall"]==0
    assert not metrics["recovery_censored"] and metrics["recovery_segments"]==0
