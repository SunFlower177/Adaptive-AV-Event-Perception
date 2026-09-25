import numpy as np
import yaml
from research.artifacts import ROOT
from research.engine import predict_offline
from research.threshold_ablations import predict_ablations,outer_clip_redundant

def example():
    rng=np.random.default_rng(42)
    features={"audio_scores":rng.uniform(.1,.95,(10,4)),"visual_scores":rng.uniform(.1,.95,(10,4)),
        "audio_features":rng.normal(size=(10,8)),"visual_features":rng.normal(size=(10,8)),
        "global_audio_scores":np.array([.8,.8,.7,.2]),"global_visual_scores":np.array([.9,.7,.3,.7]),
        "audio_available":np.array([1,1,0,1,1,1,1,1,1,1],dtype=bool),
        "visual_available":np.ones(10,dtype=bool)}
    config=yaml.safe_load((ROOT/"configs/a2.yaml").read_text())|{"verification":"none"}
    return features,config,["a","b","c","d"]

def test_identity_ablations_preserve_full_outputs_and_matched_static_rule():
    features,config,labels=example()
    expected,base=predict_offline(features,labels,config)
    output,details=predict_ablations(features,labels,config,
        ["identity","without_outer_threshold_clip","matched_static_threshold"])
    assert outer_clip_redundant(config)
    assert output["identity"]==output["without_outer_threshold_clip"]==expected
    assert details["identity"]["thresholds"]==base["thresholds"]
    static,_=predict_offline(features,labels,config|{"variant":"control_static_threshold","threshold_rule":"static"})
    assert output["matched_static_threshold"]==static

def test_joint_only_factors_preserve_unimodal_outputs_and_known_absence():
    features,config,labels=example()
    _,base=predict_offline(features,labels,config)
    _,details=predict_ablations(features,labels,config,["without_agreement","visual_similarity","without_uncertainty"])
    for factor in ("without_agreement","visual_similarity"):
        for head in ("audio","video"):
            assert details[factor]["pre_refinement_decisions"][head]==base["pre_refinement_decisions"][head]
            assert details[factor]["thresholds"][head]==base["thresholds"][head]
    assert not any(details["without_uncertainty"]["pre_refinement_decisions"]["audio"][2])
    assert not outer_clip_redundant(config|{"threshold_stage1":.85,"delta":.2})
