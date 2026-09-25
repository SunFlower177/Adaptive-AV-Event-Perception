import numpy as np
from research.component_trials import component_trials
from research.component_search import predict_trials
from research.engine import predict_offline
from test_engine import config,fixture

def test_batched_component_predictions_equal_separate_direct_inference():
    features=fixture()
    features["global_audio_scores"]=np.array([.9,.8,.7,.65,.4])
    features["global_visual_scores"]=np.array([.8,.85,.65,.4,.7])
    base=config()|{"score_scope":"full_vocabulary","candidate_filter":"full_video","verification":"offline"}
    trials=component_trials(base);labels=list("abcde")
    def refine(start,end):
        return {"audio_scores":features["audio_scores"][start:end].mean(axis=0),
                "visual_scores":features["visual_scores"][start:end].mean(axis=0)},{}
    actual=predict_trials(features,labels,trials,refine)
    for trial in trials:
        expected,_=predict_offline(features,labels,trial["config"],refine=refine)
        assert actual[trial["trial_id"]]==expected
