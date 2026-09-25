import numpy as np
import yaml
from research.artifacts import ROOT
from research.streaming import CausalAV2A
from research.stream_records import pack_prefix
from research.stream_ablations import variants,replay_step

def test_stream_ablations_hold_observations_fixed_and_preserve_saved_anchors():
    settings={name:yaml.safe_load((ROOT/"configs"/(name.lower()+".yaml")).read_text()) for name in ("A4","A5")}
    controls=variants(settings);models={name:CausalAV2A(["a","b"],config) for name,config in controls.items()}
    original={name:CausalAV2A(["a","b"],config) for name,config in settings.items()}
    for t in range(16):
        scores=np.array([.9 if t<8 else .1,.2],dtype=np.float32)
        values={"audio_scores":scores,"visual_scores":scores,"audio_features":np.ones(3,dtype=np.float32),
                "visual_features":np.ones(3,dtype=np.float32),"observed_audio_end":t+1,"observed_visual_time":t+.5,
                "emission_time":t+1,"available":(True,True)}
        anchors={name:{"original_result":model.step(**values)} for name,model in original.items()}
        source={"emission_time":t+1,"source_clip":"clip","source_bin":t,"prefix_inputs":pack_prefix(values),"models":anchors}
        row=replay_step(models,source)
        assert row["prefix_inputs"] is source["prefix_inputs"]
        assert row["models"]["A4"] is anchors["A4"] and row["models"]["A5"] is anchors["A5"]
        assert abs(row["models"]["A5-fixed-fusion"]["alpha"]-settings["A5"]["alpha"])<1e-15
        for values in row["models"]["A5-static-threshold"]["threshold"].values():
            np.testing.assert_array_equal(values,np.full(2,settings["A5"]["threshold_stage1"]))
        if t==10:
            assert not row["models"]["A5-W4"]["candidate_mask"]["combined"][0]
            assert row["models"]["A5-W16"]["candidate_mask"]["combined"][0]
