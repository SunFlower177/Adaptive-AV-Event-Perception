import numpy as np
from research.audit_reliability_strata import loss_parts

def test_opposing_strata_are_not_masked_by_background():
    truth=np.array([[1,0,0,0,0]])
    fixed=np.full((1,5),.5)
    dynamic=np.array([[.4,.4,.4,.4,.4]])
    parts=loss_parts(dynamic,fixed,truth)
    assert parts["all"]["mean_squared_error_difference"]<0
    assert parts["joint_positive"]["mean_squared_error_difference"]>0
    assert parts["joint_negative"]["mean_squared_error_difference"]<0
    empty=loss_parts(fixed,fixed,np.zeros_like(truth))
    assert empty["joint_positive"]["class_bins"]==0
    assert empty["joint_positive"]["mean_squared_error_difference"] is None
