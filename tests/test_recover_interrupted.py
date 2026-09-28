import os
import pytest
from research.recover_interrupted import require_missing_pid

def test_orphan_recovery_refuses_a_live_pid_or_missing_identity():
    with pytest.raises(ValueError,match="still exists"):require_missing_pid({"process_id":os.getpid()})
    with pytest.raises(ValueError,match="Missing"):require_missing_pid({})
