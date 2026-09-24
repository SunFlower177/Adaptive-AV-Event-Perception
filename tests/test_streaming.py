import copy
import numpy as np
import pytest
from research.streaming import CausalAV2A,predict_causal

def config(variant):
    return {"variant":variant,"fusion_rule":"fixed" if variant=="A4" else "reliability",
        "threshold_rule":"original" if variant=="A4" else "bounded","candidate_filter":"rolling",
        "verification":"none","candidate_window":8,"alpha":0.45,"beta":1,"eta":0.2,"delta":0.1,
        "gamma":1,"filter_threshold":0.5,"threshold_stage1":0.75,"threshold_stage2":0.75}

def data(length=30):
    rng=np.random.default_rng(42)
    return {"audio_scores":rng.random((length,5)),"visual_scores":rng.random((length,5)),
        "audio_features":rng.normal(size=(length,8)),"visual_features":rng.normal(size=(length,8)),
        "observed_audio_end":np.arange(1,length+1),"observed_visual_time":np.arange(length)+.5,
        "emission_times":np.arange(1,length+1)}

@pytest.mark.parametrize("variant",["A4","A5"])
def test_score_and_feature_future_suffix_invariance(variant):
    original=data()
    changed=copy.deepcopy(original)
    for key in ("audio_scores","visual_scores","audio_features","visual_features"):
        changed[key][13:]=0
    # Poison offline context as well: the streaming interface must never read it.
    original["global_audio_scores"]=np.ones(5)
    changed["global_audio_scores"]=np.zeros(5)
    _,left=predict_causal(original,list("abcde"),config(variant))
    _,right=predict_causal(changed,list("abcde"),config(variant))
    for head in ("audio","video","combined"):
        np.testing.assert_array_equal(np.asarray(left["decisions"][head])[:13],np.asarray(right["decisions"][head])[:13])
        np.testing.assert_array_equal(np.asarray(left["thresholds"][head])[:13],np.asarray(right["thresholds"][head])[:13])

@pytest.mark.parametrize("variant",["A4","A5"])
def test_state_storage_is_bounded_and_outputs_immutable(variant):
    model=CausalAV2A(list("abcde"),config(variant))
    args={"audio_scores":np.array([.9,.7,.5,.2,.1]),"visual_scores":np.array([.8,.6,.4,.2,.1]),
          "audio_features":np.ones(8),"visual_features":np.ones(8)}
    first=None
    size=None
    for t in range(1,201):
        output=model.step(**args,observed_audio_end=t,observed_visual_time=t-.5,emission_time=t)
        if t==1:
            first=output
            saved=copy.deepcopy(output)
        if t==8:
            size=model.state_bytes()
        if t>8:
            assert model.state_bytes()==size
    for head in first["prediction"]:
        np.testing.assert_array_equal(first["prediction"][head],saved["prediction"][head])
        np.testing.assert_array_equal(first["threshold"][head],saved["threshold"][head])

def test_future_observation_and_offline_options_are_rejected():
    bad=config("A4")
    bad["verification"]="offline"
    with pytest.raises(ValueError,match="forbids"):
        CausalAV2A(list("abcde"),bad)
    model=CausalAV2A(list("abcde"),config("A4"))
    with pytest.raises(ValueError,match="Future"):
        model.step(audio_scores=np.ones(5),visual_scores=np.ones(5),
                   audio_features=np.ones(8),visual_features=np.ones(8),
                   observed_audio_end=2,observed_visual_time=.5,emission_time=1)
