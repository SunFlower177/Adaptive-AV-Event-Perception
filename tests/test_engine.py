import numpy as np
from research.engine import predict_offline
from research.features import MediaSource

def config(variant="A0-segment",fusion_rule="fixed",threshold_rule="original"):
    return {"variant":variant,"fusion_rule":fusion_rule,"threshold_rule":threshold_rule,
        "candidate_filter":"none","verification":"none","threshold_stage1":0.75,"threshold_stage2":0.75,
        "filter_threshold":0.5,"alpha":0.45,"beta":1.0,"gamma":1,"eta":0.2,"delta":0.1,"dataset":"LLP"}

def fixture():
    rng=np.random.default_rng(19)
    return {"audio_scores":rng.uniform(.1,.9,(10,5)),"visual_scores":rng.uniform(.1,.9,(10,5)),
            "audio_features":rng.normal(size=(10,8)),"visual_features":rng.normal(size=(10,8))}

def test_a1_does_not_change_unimodal_heads():
    features=fixture()
    baseline,d0=predict_offline(features,list("abcde"),config())
    changed,d1=predict_offline(features,list("abcde"),config("A1","reliability","original"))
    assert baseline["audio"]==changed["audio"]
    assert baseline["video"]==changed["video"]
    assert not np.allclose(d1["alpha"],d0["alpha"])

def test_a2_and_a3_are_independently_selectable():
    features=fixture()
    for variant,rule in [("A2","fixed"),("A3","reliability")]:
        _,details=predict_offline(features,list("abcde"),config(variant,rule,"bounded"))
        for values in details["thresholds"].values():
            assert np.max(np.abs(np.asarray(values)-0.75)) <= 0.1+1e-12

def test_audio_resampling_has_no_future_suffix_dependence(tmp_path):
    import soundfile as sf
    sr=32000
    rng=np.random.default_rng(93)
    wave=rng.normal(0,0.01,12*sr).astype(np.float32)
    altered=wave.copy()
    altered[10*sr:]=1
    outputs=[]
    for i,signal in enumerate([wave,altered]):
        path=tmp_path/f"audio{i}.wav"
        sf.write(path,signal,sr,subtype="FLOAT")
        source=MediaSource.__new__(MediaSource)
        source.audio=sf.SoundFile(path)
        source.sample_rate=sr
        result,observed_end=source.audio_window(8,10)
        source.close()
        outputs.append(result)
        assert observed_end==10
        assert len(result)==96000
    np.testing.assert_array_equal(*outputs)

def test_frame_selection_uses_native_timestamps_without_future_values():
    source=MediaSource.__new__(MediaSource)
    source.frame_times=np.array([0.0,0.3,0.6,0.9,1.2,1.5])
    import torch
    source.video=torch.arange(6)[:,None,None,None].expand(6,2,2,3).clone()
    before,time=source.image_at(.5)
    source.video[3:]=99
    after,_=source.image_at(.5)
    np.testing.assert_array_equal(before,after)
    assert time==0.3


def test_candidate_normalization_counterfactual_preserves_affine_score_math():
    from research.engine import candidate_renormalize
    raw=np.array([1.2,-.3,.5,2.1,-.8])
    p=1/(1+np.exp(-(raw-raw.mean())/raw.std(ddof=1)))
    mask=np.array([True,False,True,True,False])
    selected=raw[mask]
    expected=1/(1+np.exp(-(selected-selected.mean())/selected.std(ddof=1)))
    np.testing.assert_allclose(candidate_renormalize(p,mask)[mask],expected,atol=1e-12)

def test_unimodal_combined_control_is_independent_of_other_scores_and_features():
    features=fixture()
    features["global_audio_scores"]=features["audio_scores"].mean(axis=0)
    features["global_visual_scores"]=features["visual_scores"].mean(axis=0)
    for modality,other in [("audio","visual"),("visual","audio")]:
        setting=config("control_"+("audio_only" if modality=="audio" else "visual_only"),modality,"original")
        setting["candidate_filter"]="full_video"
        reference,details=predict_offline(features,list("abcde"),setting)
        changed={key:np.copy(value) for key,value in features.items()}
        changed[other+"_scores"]=1-changed[other+"_scores"]
        changed["global_"+other+"_scores"]=1-changed["global_"+other+"_scores"]
        changed[other+"_features"]=-changed[other+"_features"]
        perturbed,other_details=predict_offline(changed,list("abcde"),setting)
        assert reference["combined"]==perturbed["combined"]
        np.testing.assert_array_equal(details["thresholds"]["combined"],other_details["thresholds"]["combined"])
