import numpy as np
from research.temporal import OriginalThreshold

def test_unseeded_history_column_cannot_move_its_original_threshold():
    state=OriginalThreshold(3,use_cosine=False)
    for _ in range(12):
        y,tau=state.step(np.array([.2,.95,.9]))
        assert not y[0] and tau[0]==.75
    assert tau[1]<.75
    state=OriginalThreshold(3,use_cosine=False)
    state.step(np.array([.2,.95,.9]),history_override=np.array([True,True,True]))
    _,tau=state.step(np.array([.2,.95,.9]))
    assert tau[0]<.75

def test_constant_audio_scores_have_constant_decisions_under_original_recurrence():
    scores=np.array([.2,.74,.75,.8,.95])
    state=OriginalThreshold(len(scores),use_cosine=False)
    for _ in range(100):
        y,_=state.step(scores)
        np.testing.assert_array_equal(y,scores>.75)
