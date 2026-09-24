import numpy as np
import pytest
from research.statistics import paired_bootstrap

def test_paired_constant_effect_and_shared_order():
    x=np.array([1,10,-3,8.])
    result=paired_bootstrap(x+2,x)
    assert result["mean_difference"]==result["ci95_low"]==result["ci95_high"]==2

def test_pairing_and_finiteness_required():
    with pytest.raises(ValueError):paired_bootstrap([1],[1,2])
    with pytest.raises(ValueError):paired_bootstrap([float("nan")],[1])
