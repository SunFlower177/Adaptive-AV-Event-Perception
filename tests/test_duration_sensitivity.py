from fractions import Fraction
from research.freeze_duration_sensitivity import minimum_duration

def test_duration_sensitivity_uses_pcm_and_video_stream_not_longer_container():
    receipt={"audio_samples":98500,"native_audio_sample_rate":10000,
             "probe":{"format":{"duration":"100"},"streams":[{"codec_type":"video","duration_ts":1000,"time_base":"1/100"}]}}
    assert minimum_duration(receipt)==Fraction(197,20)
    receipt["probe"]["streams"][0]["duration_ts"]=980
    assert minimum_duration(receipt)==Fraction(49,5)
