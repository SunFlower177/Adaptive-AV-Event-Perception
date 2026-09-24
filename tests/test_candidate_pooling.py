import numpy as np
from research.engine import verify_events,candidate_renormalize

def test_candidate_refinement_normalizes_each_frame_before_pooling():
    labels=["first","second","third","fourth"]
    mask=np.array([True,True,True,False])
    frames=np.array([[.91,.42,.23,.67],[.2,.88,.43,.21]])
    audio=np.array([.8,.4,.2,.7])
    events=[{"event_label":"first","start":0,"end":2},{"event_label":"second","start":2,"end":4}]
    config={"fusion_rule":"fixed","score_scope":"candidate_subset","dataset":"LLP",
            "threshold_stage2":.7,"alpha":.45}
    _,attempts=verify_events(events,"video",labels,mask,config,
        lambda start,end:({"audio_scores":audio,"visual_scores":frames.mean(axis=0),
                          "visual_frame_scores":frames},{}))
    expected=np.mean([candidate_renormalize(x,mask) for x in frames],axis=0)
    assert np.isclose(attempts[0]["score"],expected[0])
    assert np.isclose(attempts[1]["score"],expected[1])
    assert not np.allclose(expected,candidate_renormalize(frames.mean(axis=0),mask))
