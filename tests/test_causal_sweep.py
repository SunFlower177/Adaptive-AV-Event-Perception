import json
import numpy as np
import pytest
from research.causal_sweep import causal_trials,load_prefix,PREFIX_KEYS
from research.corruptions import specification
from test_streaming import config

def test_causal_control_grid_has_no_verification_or_future_candidates():
    trials=causal_trials(config("A4"))
    assert len(trials)==9
    assert len({(t["config"]["alpha"],t["config"]["threshold_stage1"]) for t in trials})==9
    assert all(t["config"]["verification"]=="none" and t["config"]["candidate_filter"]=="rolling" for t in trials)
    with pytest.raises(ValueError):causal_trials(config("A5"))

def test_cache_reader_excludes_entire_video_arrays_and_restores_known_availability(tmp_path):
    arrays={k:np.ones((10,3),dtype=np.float32) for k in PREFIX_KEYS[:4]}
    arrays|={k:np.arange(1,11,dtype=float) for k in PREFIX_KEYS[4:]}
    metadata={"clip_id":"clip","spec":{"labels":["a","b","c"]},"spec_hash":"identity"}
    arrays|={"global_audio_scores":np.ones(3)*99,"metadata":np.array(json.dumps(metadata))}
    path=tmp_path/"features.npz";np.savez(path,**arrays)
    row={"clip_id":"clip","duration_seconds":10}
    result=load_prefix(path,metadata,row,specification("audio_unavailable",13))
    assert set(result)==set(PREFIX_KEYS)|{"audio_available","visual_available"}
    assert not result["audio_available"].any() and result["visual_available"].all()
    arrays["observed_audio_end"][-1]=11;np.savez(path,**arrays)
    with pytest.raises(ValueError,match="Future"):load_prefix(path,metadata,row,specification("clean",13))
