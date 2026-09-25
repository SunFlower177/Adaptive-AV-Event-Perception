import numpy as np
import pytest
from research.stream_statistics import latency_summary,cluster_comparison,sustained_recovery,paired_recovery
from research.stream_records import pack_prefix

def test_processing_backlog_includes_accumulation_and_does_not_reset_each_bin():
    result=latency_summary([2,2,.5])
    assert result["simulated_accumulation_plus_processing_max_seconds"]==4
    assert result["simulated_final_backlog_seconds"]==2.5
    assert result["real_time_factor"]==1.5
    with pytest.raises(ValueError):latency_summary([.1,.2],[1,3])

def test_cluster_replicates_are_averaged_before_video_resampling():
    rows=[{"stream_id":group,"replicate":order,"model":model,"metrics":{"score":value}}
          for group in ["first","second"] for order in ["forward","reverse"]
          for model,value in [("A4",2),("A5",3 if group=="first" else 5)]]
    result=cluster_comparison(rows,"A4","A5","score",["forward","reverse"])
    assert result["n_pairs"]==2 and result["mean_difference"]==2
    with pytest.raises(ValueError):cluster_comparison(rows[:-1],"A4","A5","score",["forward","reverse"])
    with pytest.raises(ValueError):cluster_comparison(rows+rows[:1],"A4","A5","score",["forward","reverse"])

def test_recovery_requires_sustained_observed_suffix_and_preserves_censoring():
    assert sustained_recovery([1,0,0,0])["delay_bins"]==1
    assert sustained_recovery([1,0,0])["right_censored"]
    assert sustained_recovery([0,0,0,1])["right_censored"]

def row(t,score=1,pred=0):
    values={k:np.array([score,0],dtype=np.float32) for k in ("audio_scores","visual_scores","audio_features","visual_features")}
    values|={"observed_audio_end":t+1,"observed_visual_time":t+.5,"emission_time":t+1,"available":(True,True)}
    return {"emission_time":t+1,"source_clip":"same","source_bin":t,"prefix_inputs":pack_prefix(values),
            "models":{"A4":{"prediction":{h:[pred,0] for h in ("audio","video","combined")},
                            "threshold":{h:[.75,.75] for h in ("audio","video","combined")}}}}

def test_counterfactual_recovery_waits_until_encoder_inputs_are_restored():
    clean=[row(i) for i in range(5)]
    shifted=[row(0,2),row(1,2,1),row(2,1,1),row(3),row(4)]
    result=paired_recovery(clean,shifted,start_bin=0,minimum_suffix=2)
    assert result["restored_start_bin"]==3
    assert result["previous_embedding_carryover_bins"]==1
    assert result["records"][0]["decision_recovery"]["delay_bins"]==0
    assert not paired_recovery(clean,[row(i,2) for i in range(5)],start_bin=0)["eligible"]


def test_restored_input_suffix_too_short_is_ineligible_not_a_recovery_observation():
    clean=[row(i) for i in range(5)]
    shifted=[row(0,2),row(1,2),row(2),row(3),row(4)]
    result=paired_recovery(clean,shifted,start_bin=0)
    assert not result["eligible"] and result["horizon_bins"]==2 and result["records"]==[]
