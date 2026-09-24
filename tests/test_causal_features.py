import numpy as np
import pytest
from research.causal_features import CausalFeatureStream

class FakeEncoder:
    audio_window_seconds=2
    def encode(self, waveform, frames):
        a=np.array([[waveform.mean(),waveform.std()]])
        v=np.array([[frames.mean()/255,frames.std()/255]])
        return dict(audio_features=a,visual_features=v,audio_scores=a,visual_scores=v)

def observation(t,chunk=None,frame=None):
    return dict(audio_chunk=np.ones(32000,dtype=np.float32)*t if chunk is None else chunk,
                frame=np.ones((12,16,3),dtype=np.uint8)*t if frame is None else frame,
                observed_audio_end=t,observed_visual_time=t-.5,emission_time=t)

def test_raw_prefix_invariance_and_bounded_buffer():
    runs=[]
    for suffix in (1,100):
        stream=CausalFeatureStream(FakeEncoder(),32000)
        records=[]
        for t in range(1,9):
            x=observation(t)
            if t>4:
                x["audio_chunk"]*=suffix
                x["frame"][:]=suffix
            records.append(stream.push(**x))
            assert stream.state_bytes()<=2*32000*4
        runs.append(records)
    for first,second in zip(runs[0][:4],runs[1][:4]):
        for key in ("audio_scores","visual_scores","audio_features","visual_features"):
            np.testing.assert_array_equal(first[key],second[key])

def test_native_window_matches_crop_before_resampling():
    import librosa
    rng=np.random.default_rng(3)
    chunks=[rng.normal(size=32000).astype(np.float32) for _ in range(3)]
    stream=CausalFeatureStream(FakeEncoder(),32000)
    for t,chunk in enumerate(chunks,1):
        result=stream.push(**observation(t,chunk))
        expected=librosa.resample(np.concatenate(chunks[max(0,t-2):t]),
                                 orig_sr=32000,target_sr=48000)
        np.testing.assert_allclose(result["audio_features"],
                                   [expected.mean(),expected.std()],rtol=1e-6)

def test_future_and_mistimestamped_raw_input_rejected():
    stream=CausalFeatureStream(FakeEncoder(),32000)
    x=observation(1);x["observed_audio_end"]=2
    with pytest.raises(ValueError):stream.push(**x)
    x=observation(1);x["observed_visual_time"]=.75
    with pytest.raises(ValueError):stream.push(**x)


def test_partial_final_chunk_respects_nominal_window_start():
    stream=CausalFeatureStream(FakeEncoder(),32000)
    for t in range(1,4):stream.push(**observation(t))
    x=observation(4,chunk=np.full(24000,4,dtype=np.float32))
    x["observed_audio_end"]=3.75
    stream.push(**x)
    assert len(stream.audio)==56000
    np.testing.assert_array_equal(stream.audio,np.r_[np.full(32000,3),np.full(24000,4)])
