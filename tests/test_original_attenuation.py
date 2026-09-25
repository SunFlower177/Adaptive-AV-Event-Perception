import numpy as np
from research.temporal import OriginalThreshold

def test_ridge_operator_bound_and_count_attenuation_with_signed_weights():
    rng=np.random.default_rng(391)
    for classes in (2,7,25):
        state=OriginalThreshold(classes,tau0=.75,gamma=1)
        for _ in range(50):
            p=rng.random(classes);k=rng.uniform(-1,1)
            previous=state.tau.copy();counts=state.counts.copy()
            _,threshold=state.step(p,temporal_similarity=k)
            bound=.75*np.exp(-counts)*.5*np.sqrt(classes)
            assert np.all(np.abs(threshold-previous)<=bound+1e-14)
    state=OriginalThreshold(25,tau0=.75,gamma=1)
    state.n=100;state.counts[:]=20
    # Correlated, non-diagonal history: bound does not require identity confusion.
    state.confusion_sum=np.outer(np.linspace(.1,.9,25),np.ones(25))*100
    previous=state.tau.copy()
    state.step(np.full(25,.8),temporal_similarity=1)
    assert np.max(np.abs(state.tau-previous))<4e-9
