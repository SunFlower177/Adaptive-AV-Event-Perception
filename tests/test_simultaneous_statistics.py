import numpy as np
import pytest
from research.simultaneous_statistics import simultaneous_mean_intervals

def test_simultaneous_pairing_preserves_identical_contrasts_and_constant_shifts():
    difference=np.array([-3,-2,1,4,6,2,-1,3.])
    result=simultaneous_mean_intervals(np.column_stack([difference,difference,3*np.ones(8)]))
    a,b,c=result["contrasts"]
    assert a==b
    assert a["simultaneous_low"]<=a["mean_difference"]<=a["simultaneous_high"]
    assert c["simultaneous_low"]==c["simultaneous_high"]==3
    assert c["degenerate_empirical_variance"]
    assert result==simultaneous_mean_intervals(np.column_stack([difference,difference,3*np.ones(8)]))
    with pytest.raises(ValueError):simultaneous_mean_intervals([[1,2]])
    with pytest.raises(ValueError):simultaneous_mean_intervals([[1,np.nan],[2,3]])
