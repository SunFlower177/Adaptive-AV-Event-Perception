import numpy as np
from research.report_event_matching import strict_macro_events
from research.evaluate import llp_clip_metrics

def test_matching_audit_preserves_original_macro_aggregation_for_simple_events():
    truth=[np.zeros((25,10),dtype=int) for _ in range(3)]
    predicted=[x.copy() for x in truth]
    truth[0][0,:8]=1;predicted[0][0,:7]=1
    truth[0][1,5:7]=1;predicted[0][1,2:4]=1
    truth[1][2,3:7]=1;predicted[1][2,3:7]=1
    strict=strict_macro_events(tuple(predicted),tuple(truth))
    original=llp_clip_metrics(tuple(predicted),tuple(truth))
    for key in strict:assert abs(strict[key]-original[key])<1e-10
