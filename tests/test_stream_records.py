import json
import numpy as np
import pytest
from research.stream_records import pack_prefix,unpack_prefix

def test_recorded_prefix_preserves_dtype_and_values_for_exact_replay():
    values={"audio_scores":np.array([.1,.9],np.float32),"visual_scores":np.array([.2,.8],np.float32),
            "audio_features":np.array([.123,.987],np.float32),"visual_features":np.array([.456,.789],np.float64),
            "observed_audio_end":1.,"observed_visual_time":.5,"emission_time":1.,"available":(True,False)}
    encoded=json.loads(json.dumps(pack_prefix(values)))
    restored=unpack_prefix(encoded)
    for key,value in values.items():
        if isinstance(value,np.ndarray):
            assert restored[key].dtype==value.dtype
            np.testing.assert_array_equal(restored[key],value)
        else:assert restored[key]==value
    encoded["arrays"]["audio_scores"]["dtype"]="O"
    with pytest.raises(ValueError):unpack_prefix(encoded)
    encoded=json.loads(json.dumps(pack_prefix(values)));encoded["times"]["observed_visual_time"]=2
    with pytest.raises(ValueError):unpack_prefix(encoded)


def test_roundtrip_prefix_gives_identical_causal_outputs():
    from research.streaming import CausalAV2A
    config={"variant":"A5","fusion_rule":"reliability","threshold_rule":"bounded","candidate_filter":"rolling",
        "verification":"none","candidate_window":8,"alpha":.45,"beta":1.,"eta":.2,"delta":.1,
        "threshold_stage1":.75,"filter_threshold":.5,"gamma":1.}
    direct=CausalAV2A(["a","b"],config);replay=CausalAV2A(["a","b"],config)
    rng=np.random.default_rng(17)
    for t in range(10):
        values={key:rng.random(2 if "scores" in key else 5,dtype=np.float32) for key in
                ("audio_scores","visual_scores","audio_features","visual_features")}
        values|={"observed_audio_end":float(t+1),"observed_visual_time":t+.5,
                 "emission_time":float(t+1),"available":(t!=3,True)}
        first=direct.step(**values)
        second=replay.step(**unpack_prefix(json.loads(json.dumps(pack_prefix(values)))))
        assert first["alpha"]==second["alpha"]
        for field in ("prediction","threshold","candidate_mask","gate"):
            for head in first[field]:np.testing.assert_array_equal(first[field][head],second[field][head])
