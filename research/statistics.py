"""Paired resampling over independent videos (or explicitly named diagnostic units)."""
import numpy as np

def paired_bootstrap(first,second,*,samples=2000,seed=42):
    first,second=np.asarray(first,dtype=float),np.asarray(second,dtype=float)
    if first.shape!=second.shape or first.ndim!=1 or not len(first):
        raise ValueError("Expected equally sized nonempty paired observations")
    if not np.isfinite(first).all() or not np.isfinite(second).all():
        raise ValueError("Bootstrap inputs must be finite")
    if samples<1:raise ValueError("Positive bootstrap count required")
    difference=first-second
    rng=np.random.default_rng(seed)
    estimates=np.empty(samples)
    for i in range(samples):
        estimates[i]=difference[rng.integers(0,len(first),len(first))].mean()
    low,high=np.quantile(estimates,[.025,.975])
    return {"mean_difference":float(difference.mean()),"ci95_low":float(low),
            "ci95_high":float(high),"n_pairs":len(first),"bootstrap_samples":samples,"seed":seed}
