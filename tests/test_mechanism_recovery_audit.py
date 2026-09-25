import numpy as np
from research.audit_mechanism_recovery import restored_suffix,KEYS

def test_current_restoration_does_not_erase_previous_embedding_carryover():
    clean={k:np.ones((10,3),dtype=np.float32) for k in KEYS};damaged={k:v.copy() for k,v in clean.items()}
    for k in KEYS:damaged[k][2:5]=0
    start,current,all_inputs=restored_suffix(clean,damaged,5)
    assert start==6 and current[5] and not all_inputs[5] and all_inputs[6:].all()
    damaged["audio_features"][9]=0
    assert restored_suffix(clean,damaged,5)[0] is None
