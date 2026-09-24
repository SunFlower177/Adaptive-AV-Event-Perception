import numpy as np
from research.evaluate_ave import event_counts,decode_segments,f1_counts

def test_one_prediction_cannot_match_two_events():
    predicted=np.array([[1,1,1,1,1]],dtype=bool)
    truth=np.array([[1,1,0,1,1]],dtype=bool)
    # At 0.4 each target overlaps enough, but a single prediction may match only one.
    np.testing.assert_array_equal(event_counts(predicted,truth,.4),[1,0,1])

def test_perfect_events_and_empty_convention():
    y=np.array([[0,1,1,0,1],[1,1,1,1,0]],dtype=bool)
    counts=event_counts(y,y)
    np.testing.assert_array_equal(counts,[3,0,0])
    assert f1_counts(counts)==1 and f1_counts([0,0,0])==1

def test_canonical_decoder_uses_all_intervals_and_stable_scores():
    events=[{"event_label":"a","start":0,"end":2},{"event_label":"b","start":1,"end":3}]
    scores=np.array([[.9,.1],[.2,.8],[.1,.7],[.9,.9]])
    result=decode_segments(events,scores,["a","b"],4)
    np.testing.assert_array_equal(result,[0,1,1,2])
