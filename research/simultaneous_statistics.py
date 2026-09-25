"""Simultaneous paired mean intervals for a predeclared finite contrast family."""
from __future__ import annotations
import numpy as np

def simultaneous_mean_intervals(differences,*,samples=2000,seed=42,coverage=.95):
    """Centered bootstrap maximum absolute statistic using fixed empirical SEs.

    Resampling is paired over independent videos. This is an approximate
    simultaneous interval, not an exact finite-sample guarantee or a p-value.
    """
    values=np.asarray(differences,dtype=float)
    if values.ndim!=2 or values.shape[0]<2 or values.shape[1]<1 or not np.isfinite(values).all():
        raise ValueError("Expected at least two independent finite video vectors")
    if samples<1 or not 0<coverage<1:raise ValueError("Invalid bootstrap settings")
    means=values.mean(axis=0);se=values.std(axis=0,ddof=1)/np.sqrt(len(values))
    active=se>1e-12
    rng=np.random.default_rng(seed);maxima=np.zeros(samples)
    if active.any():
        for i in range(samples):
            estimate=values[rng.integers(0,len(values),len(values))].mean(axis=0)
            maxima[i]=np.max(np.abs((estimate[active]-means[active])/se[active]))
    critical=float(np.quantile(maxima,coverage))
    return {"method":"centered video bootstrap max absolute statistic; fixed empirical standard errors",
        "coverage":coverage,"bootstrap_samples":samples,"seed":seed,"n_pairs":len(values),
        "n_contrasts":values.shape[1],"critical_value":critical,
        "contrasts":[{"mean_difference":float(mean),"standard_error":float(scale),
                      "simultaneous_low":float(mean-critical*scale),"simultaneous_high":float(mean+critical*scale),
                      "degenerate_empirical_variance":bool(not nonzero)}
                     for mean,scale,nonzero in zip(means,se,active)],
        "limitation":"Approximate empirical-bootstrap coverage; constant columns cannot establish population certainty"}
