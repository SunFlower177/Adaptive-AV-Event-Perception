"""Explicit GPU integration check of future-suffix invariance on raw observations."""
from __future__ import annotations
import datetime as dt
import json
import time
import numpy as np
import yaml
from research.artifacts import ROOT,RunRecord
from research.assets import checkpoint_lock
from research.audit import llp_labels
from research.features import FrozenFeatures,MediaSource
from research.causal_features import CausalRawPipeline
from research.run_baseline import available_population
from research.runtime import configure

def compare_prefix(first,second,cut):
    comparisons=0
    maximum=0.0
    for left,right in zip(first[:cut],second[:cut]):
        for group in ("prediction","threshold","candidate_mask","gate"):
            for head in left[group]:
                a=np.asarray(left[group][head],dtype=float)
                b=np.asarray(right[group][head],dtype=float)
                difference=float(np.max(np.abs(a-b)))
                maximum=max(maximum,difference)
                np.testing.assert_array_equal(a,b,err_msg=f"Future leakage in {group}/{head}")
                comparisons+=1
        assert left["alpha"]==right["alpha"]
    return {"array_comparisons":comparisons,"maximum_prefix_difference":maximum}

def main():
    configure()
    rows,_=available_population("development")
    if not rows:raise RuntimeError("A verified LLP development clip is required")
    row=rows[0]
    labels=llp_labels();lock=checkpoint_lock()
    extractor=FrozenFeatures(labels,lock,2.0)
    config={"variants":["A4","A5"],"prefix_cutpoints":[2,4,8],"total_seconds":10,
            "protocol":"decoded raw observation push API; native waveform suffix and all RGB frames after cutoff changed",
            "purpose":"integration_test","assertion":"bitwise invariant finalized prefix predictions, thresholds, gates and candidates"}
    run_id="causality-raw-"+dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%S%f")
    with RunRecord(run_id,config,population=[row],checkpoints=lock,seed=42,kind="engineering_causality") as run:
        source=MediaSource(ROOT/row["video"],ROOT/row["audio"])
        observations=[]
        try:
            for t in range(1,config["total_seconds"]+1):
                source.audio.seek((t-1)*source.sample_rate)
                audio=source.audio.read(source.sample_rate,dtype="float32",always_2d=True).mean(axis=1)
                frame,pts=source.image_at(t-.5)
                observations.append(dict(audio_chunk=audio,frame=frame,emission_time=t,
                    observed_audio_end=t-1+len(audio)/source.sample_rate,observed_visual_time=pts))
            sample_rate=source.sample_rate
        finally:source.close()
        # Load once before measuring; no repeated checkpoint I/O between runs.
        extractor.model
        offline,_=extractor.segments(row)
        causal,_=extractor.segments(row,causal=True)
        equivalence={}
        for key in ("audio_scores","visual_scores","audio_features","visual_features"):
            np.testing.assert_array_equal(offline[key],causal[key],
                err_msg="Offline and causal segment inputs/encoding differ")
            equivalence[key]=float(np.max(np.abs(offline[key]-causal[key])))
        checks=[];saved={}
        for variant in config["variants"]:
            arm=yaml.safe_load((ROOT/f"configs/{variant.lower()}.yaml").read_text())
            def replay(cut=None):
                pipeline=CausalRawPipeline(extractor,sample_rate,labels,arm)
                records=[]
                rng=np.random.default_rng(123)
                for index,observation in enumerate(observations):
                    current={key:value.copy() if isinstance(value,np.ndarray) else value
                             for key,value in observation.items()}
                    if cut is not None and index>=cut:
                        current["audio_chunk"]=rng.normal(0,.2,len(current["audio_chunk"])).astype(np.float32)
                        current["frame"]=255-current["frame"]
                        current["available"]=(index%2==0,index%3!=0)
                    records.append(pipeline.push(**current))
                return records
            baseline=replay()
            for cut in config["prefix_cutpoints"]:
                perturbed=replay(cut)
                check=compare_prefix(baseline,perturbed,cut)
                suffix_delta=max(float(np.max(np.abs(
                    np.asarray(baseline[t]["gate"]["combined"])-np.asarray(perturbed[t]["gate"]["combined"]))))
                    for t in range(cut,len(baseline)))
                if suffix_delta==0:raise AssertionError("Perturbation did not affect encoder-derived gate; vacuous test")
                checks.append({"variant":variant,"cut":cut,**check,"maximum_suffix_gate_change":suffix_delta,
                               "warm_state_bytes":baseline[-1]["state_bytes"]})
            saved[variant]={head:[record["prediction"][head].astype(int).tolist() for record in baseline]
                            for head in baseline[0]["prediction"]}
        run.finish(metrics={"passed":True,"checks":checks,"offline_causal_feature_difference":equivalence},predictions=saved,
                   diagnostics={"scope":"real frozen encoders, decoded raw audio/image push path",
                                "limitations":["This checks algorithmic causality, not the transport delay of a live camera or codec"],
                                "encoder_spec":extractor.spec})
        print(json.dumps({"run_id":run_id,"passed":True,"checks":checks}),flush=True)

if __name__=="__main__":main()
