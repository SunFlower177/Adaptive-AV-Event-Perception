import numpy as np
import pytest
from research.compare_saved_predictions import changed_counts

def test_changed_counts_partition_gains_losses_and_errors():
    y=np.array([[1,1,0,0,1,0]])
    ref=np.array([[0,1,0,1,1,0]])
    candidate=np.array([[1,0,1,0,1,0]])
    result=changed_counts(ref,candidate,y)
    assert result=={"class_bins":6,"target_bins":3,"changed_bins":4,"gained_tp":1,"lost_tp":1,"added_fp":1,"removed_fp":1}
    same=changed_counts(ref,ref,y)
    assert same["changed_bins"]==0
    with pytest.raises(ValueError):changed_counts(ref,candidate[:,:4],y)
