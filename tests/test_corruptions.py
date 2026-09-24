import numpy as np
from research.corruptions import mix_noise,dropout_mask,shift_array,transform_truth,specification

def test_noise_has_requested_snr_each_observed_bin_without_future_scaling():
    rng=np.random.default_rng(3)
    x=rng.normal(0,.1,48000*3).astype(np.float32)
    noise=rng.normal(0,.3,len(x)).astype(np.float32)
    y,details=mix_noise(x,noise,10,48000)
    assert all(abs(r["achieved_snr_db"]-10)<1e-10 for r in details)
    changed=x.copy();changed[48000:]*=100
    alternate,_=mix_noise(changed,noise,10,48000)
    np.testing.assert_array_equal(y[:48000],alternate[:48000])
    actual=20*np.log10(np.linalg.norm(x)/np.linalg.norm(y-x))
    assert abs(actual-10)<1e-5

def test_silent_source_snr_is_explicitly_undefined():
    output,details=mix_noise(np.zeros(100),np.ones(100),0,100)
    assert details[0]["achieved_snr_db"] is None
    assert np.isclose(np.sqrt(np.mean(output**2)),.001)

def test_dropout_exact_nested_severity():
    small=dropout_mask(10,.3,11);large=dropout_mask(10,.5,11)
    assert small.sum()==3 and large.sum()==5
    assert np.all(large[small])

def test_shift_no_wrap_and_labels_recomputed():
    a=np.array([[1,1,0,0],[0,0,1,0]])
    v=np.array([[0,1,1,0],[0,0,1,1]])
    for offset in (-1,1):
        shifted,visual,av=transform_truth((a,v,a*v),specification(
            "audio_shift_plus1" if offset==1 else "audio_shift_minus1",13))
        np.testing.assert_array_equal(shifted,shift_array(a,offset))
        np.testing.assert_array_equal(av,shifted*visual)
        assert not shifted[:,0 if offset==1 else -1].any()


def test_burst_visual_pixels_and_availability_do_not_leak_outside_interval():
    from research.corruptions import Corruption
    row={"clip_id":"test","duration_seconds":10}
    spec=specification("occlusion_50",13)|{"active_bins":[2,4]}
    corruption=Corruption(row,spec)
    frames=np.full((4,224,224,3),255,dtype=np.uint8)
    outputs=corruption.frames(frames,[1.5,2.5,3.5,4.5])
    np.testing.assert_array_equal(outputs[[0,3]],frames[[0,3]])
    assert (outputs[1]==0).any() and (outputs[2]==0).any()
    absent=Corruption(row,specification("audio_unavailable",13)|{"active_bins":[2,4]})
    np.testing.assert_array_equal(absent.audio_available,[1,1,0,0,1,1,1,1,1,1])
