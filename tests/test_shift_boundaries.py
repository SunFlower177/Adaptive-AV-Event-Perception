import numpy as np
from research.report_shift_boundaries import shift_regions,interior_scores
from research.corruptions import transform_truth,specification

def test_shift_boundary_targets_are_empty_and_interior_does_not_use_ten_bin_event_code():
    a=np.ones((25,10),dtype=np.int8);v=a.copy()
    for sign,name,boundary in [(1,"audio_shift_plus1",0),(-1,"audio_shift_minus1",9)]:
        regions=shift_regions(sign)
        assert regions["boundary"].sum()==1 and regions["boundary"][boundary]
        truth=transform_truth((a,v,a*v),specification(name,13))
        assert not truth[0][:,regions["boundary"]].any()
        scores=interior_scores(truth,truth,regions["interior"])
        assert set(scores.values())=={100.}
        wrong=tuple(np.zeros_like(x) for x in truth)
        assert set(interior_scores(wrong,truth,regions["interior"]).values())=={0.}
