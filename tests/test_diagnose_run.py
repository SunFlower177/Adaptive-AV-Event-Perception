import numpy as np
from research.diagnose_run import diagnose_dense

def test_diagnostics_distinguish_target_bin_coverage_from_strict_events():
    truth=np.zeros((2,10),dtype=np.int8);predicted=truth.copy()
    truth[0,:2]=1;truth[0,3:5]=1;truth[1,8:]=1
    predicted[0,:5]=1
    segment,event,durations=diagnose_dense(predicted,truth)
    assert segment.sum(axis=0).tolist()==[4,1,2]
    # Both target IoUs are 0.4, below 0.5; no event match.
    assert event.sum(axis=0).tolist()==[0,1,3]
    assert [r["true_bin_recall"] for r in durations]==[1.,1.,0.]
    assert all(r["bucket"]=="2-4" for r in durations)
