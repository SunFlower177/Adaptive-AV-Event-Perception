import numpy as np
from research.build_streams import build
from research.run_continuous import condition_for,stream_metrics
from research.causal_features import CausalRawPipeline
from test_streaming import config

def test_stream_selection_is_duration_and_rate_based_and_has_no_repeated_clips():
    rows=[{"clip_id":f"clip{i}","source_id":f"source{i}"} for i in range(24)]
    receipts={r["clip_id"]:{"audio_samples":441000,"native_audio_sample_rate":44100} for r in rows}
    receipts["clip23"]["audio_samples"]=430000
    result=build(rows,receipts,"development")
    selected=[clip for group in result["streams"] for clip in group["clip_ids"]]
    assert len(selected)==20 and len(set(selected))==20
    assert "clip23" not in selected
    assert result==build(list(reversed(rows)),receipts,"development")
    assert [condition_for("staged_noise_blur",i) for i in range(10)]==[
        "clean"]*3+["noise_0db"]*3+["blur_severe"]*3+["clean"]

def test_event_metric_scores_errors_after_tenth_second():
    truth=[np.zeros((25,100),dtype=np.int8) for _ in range(3)]
    for y in truth:y[2,95:]=1
    predicted=[np.zeros_like(y) for y in truth]
    result=stream_metrics(predicted,truth)
    assert result["av_strict_event_f1"]==0
    assert result["type_class_macro_segment_f1"]==0
    assert stream_metrics(truth,truth)["av_strict_event_f1"]==100

class Encoder:
    audio_window_seconds=2
    def __init__(self):self.last=None
    def encode(self,wave,frames):
        self.last=wave.copy()
        mean=float(wave.mean())
        return {"audio_scores":np.array([[.8,.3,.1,.2,.4]]),
                "visual_scores":np.array([[.7,.3,.1,.2,.4]]),
                "audio_features":np.array([[mean,1.]]),
                "visual_features":np.array([[1.,1.]])}

def test_continuous_raw_context_spans_source_splice():
    encoder=Encoder()
    pipeline=CausalRawPipeline(encoder,48000,list("abcde"),config("A4"))
    for emission in range(1,12):
        chunk=np.zeros(48000,dtype=np.float32) if emission<=10 else np.ones(48000,dtype=np.float32)
        pipeline.push(audio_chunk=chunk,frame=np.zeros((2,2,3),dtype=np.uint8),
                      observed_audio_end=emission,observed_visual_time=emission-.5,
                      emission_time=emission)
    assert pipeline.model.steps==11
    assert len(encoder.last)==96000
    assert np.all(encoder.last[:48000]==0) and np.all(encoder.last[48000:]==1)
    assert encoder.last.mean()==.5
