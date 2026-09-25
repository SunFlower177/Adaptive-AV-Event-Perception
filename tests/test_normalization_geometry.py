import numpy as np
from research.audit_normalization_geometry import score_ceiling,geometric_flags
from research.engine import candidate_renormalize
from research.temporal import OriginalThreshold

def test_sample_standardization_ceiling_is_attainable_and_bounds_random_scores():
    rng=np.random.default_rng(6)
    for classes in range(2,26):
        raw=np.r_[float(classes-1),-np.ones(classes-1)]
        # Keep inverse-sigmoid inputs away from saturation; affine scaling preserves the geometry.
        p=1/(1+np.exp(-raw/classes))
        values=candidate_renormalize(p,np.ones(classes,dtype=bool))
        assert abs(values[0]-score_ceiling(classes))<1e-12
        for _ in range(20):
            p=rng.uniform(.001,.999,classes)
            assert candidate_renormalize(p,np.ones(classes,dtype=bool)).max()<=score_ceiling(classes)+1e-12
    assert geometric_flags(2,.75,.75,0)["stage1_cannot_seed"]
    assert geometric_flags(4,.65,.85,3)["forced_best_event_fallback"]
    assert not geometric_flags(4,.65,.85,1)["forced_best_event_fallback"]

def test_original_history_cannot_bootstrap_above_all_candidate_score_ceilings():
    rng=np.random.default_rng(22)
    for classes,anchor in ((1,.65),(2,.75),(4,.85)):
        state=OriginalThreshold(classes,tau0=anchor)
        for _ in range(25):
            p=candidate_renormalize(rng.uniform(.01,.99,classes),np.ones(classes,dtype=bool))
            y,tau=state.step(p,temporal_similarity=rng.uniform(-1,1))
            assert not y.any()
            np.testing.assert_array_equal(tau,np.full(classes,anchor))
