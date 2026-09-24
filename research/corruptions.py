"""Reproducible sensor corruptions; never expose severity to the perception method."""
from __future__ import annotations
import hashlib,json
from pathlib import Path
import numpy as np
from research.artifacts import ROOT,sha256,write_json

CONDITIONS={
 "clean":{}, "noise_10db":{"noise_db":10}, "noise_0db":{"noise_db":0},
 "audio_dropout_30":{"audio_dropout":.3}, "audio_dropout_50":{"audio_dropout":.5},
 "audio_unavailable":{"audio_unavailable":True}, "audio_silence":{"audio_silence":True},
 "blur_moderate":{"blur_sigma":2.0}, "blur_severe":{"blur_sigma":4.0},
 "occlusion_30":{"occlusion":.3}, "occlusion_50":{"occlusion":.5},
 "visual_dropout_30":{"visual_dropout":.3},
 "audio_shift_minus1":{"audio_shift":-1}, "audio_shift_plus1":{"audio_shift":1},
}

def specification(name,seed):
    if name not in CONDITIONS:raise ValueError("Unknown corruption condition")
    return {"name":name,"realization_seed":int(seed),**CONDITIONS[name],
            "label_protocol":"shift_audio_labels" if "audio_shift" in CONDITIONS[name] else "clean_source_recovery"}

def seed_for(clip_id,seed,stream):
    return int.from_bytes(hashlib.sha256(f"{clip_id}:{seed}:{stream}".encode()).digest()[:8],"little")

def dropout_mask(length,fraction,seed):
    if not 0<=fraction<=1:raise ValueError("Dropout fraction outside [0,1]")
    mask=np.zeros(length,dtype=bool)
    mask[np.random.default_rng(seed).permutation(length)[:int(round(length*fraction))]]=True
    return mask

def shift_array(array,offset,axis=-1):
    array=np.asarray(array)
    result=np.zeros_like(array)
    n=array.shape[axis]
    if abs(offset)>=n:return result
    src=[slice(None)]*array.ndim;dst=src.copy()
    if offset>=0:
        src[axis]=slice(0,n-offset);dst[axis]=slice(offset,n)
    else:
        src[axis]=slice(-offset,n);dst[axis]=slice(0,n+offset)
    result[tuple(dst)]=array[tuple(src)]
    return result

def mix_noise(signal,noise,snr_db,sample_rate):
    signal=np.asarray(signal,dtype=np.float64)
    noise=np.asarray(noise,dtype=np.float64)
    if signal.shape!=noise.shape:raise ValueError("Noise length mismatch")
    output=signal.copy();diagnostics=[]
    for start in range(0,len(signal),sample_rate):
        end=min(start+sample_rate,len(signal))
        x,n=signal[start:end],noise[start:end]
        rms_x=float(np.sqrt(np.mean(x*x)));rms_n=float(np.sqrt(np.mean(n*n)))
        if rms_n<1e-12:raise ValueError("Noise source is silent")
        desired=rms_x*10**(-snr_db/20) if rms_x>1e-8 else 1e-3
        additive=n*(desired/rms_n)
        output[start:end]+=additive
        diagnostics.append({"bin":start//sample_rate,"requested_snr_db":snr_db,
            "achieved_snr_db":float(20*np.log10(rms_x/np.sqrt(np.mean(additive*additive)))) if rms_x>1e-8 else None,
            "silent_source_absolute_noise_rms":None if rms_x>1e-8 else 1e-3})
    return output.astype(np.float32),diagnostics

class Corruption:
    def __init__(self,row,spec):
        self.row,self.spec=row,dict(spec)
        self.length=int(row["duration_seconds"])
        active=spec.get("active_bins",[0,self.length])
        if len(active)!=2 or not 0<=active[0]<active[1]<=self.length or any(int(x)!=x for x in active):
            raise ValueError("Invalid corruption burst interval")
        if "active_bins" in spec and "audio_shift" in spec:
            raise ValueError("Burst shifts require a separate label protocol")
        self.active_bins=np.zeros(self.length,dtype=bool)
        self.active_bins[int(active[0]):int(active[1])]=True
        self.audio_drop=dropout_mask(self.length,spec.get("audio_dropout",0),
                                    seed_for(row["clip_id"],spec["realization_seed"],"audio_dropout"))
        self.visual_drop=dropout_mask(self.length,spec.get("visual_dropout",0),
                                     seed_for(row["clip_id"],spec["realization_seed"],"visual_dropout"))
        self.audio_drop &= self.active_bins
        self.visual_drop &= self.active_bins
        self.audio_available=~self.audio_drop
        if spec.get("audio_unavailable"):self.audio_available[self.active_bins]=False
        if "audio_shift" in spec:
            self.audio_available=shift_array(np.ones(self.length,dtype=bool),spec["audio_shift"])
        self.visual_available=~self.visual_drop
        self.noise_lock=None
        if "noise_db" in spec:
            self.noise_lock=json.loads((ROOT/"configs/noise-assets.lock.json").read_text(encoding="utf-8"))

    def audio_path(self):
        if not any(key in self.spec for key in ("noise_db","audio_dropout","audio_unavailable","audio_silence","audio_shift")):
            return ROOT/self.row["audio"]
        import soundfile as sf
        identity={"source":self.row["audio_sha256"],"spec":self.spec,
                  "code":sha256(Path(__file__)),"noise":self.noise_lock}
        key=hashlib.sha256(json.dumps(identity,sort_keys=True).encode()).hexdigest()
        path=ROOT/".cache/corruptions"/(key+".wav")
        receipt=path.with_suffix(".json")
        if path.exists() and receipt.exists():
            record=json.loads(receipt.read_text())
            if sha256(path)!=record["audio_sha256"]:raise ValueError("Corrupted waveform cache changed")
            return path
        waveform,sr=sf.read(ROOT/self.row["audio"],dtype="float32",always_2d=True)
        waveform=waveform.mean(axis=1)
        original_waveform=waveform.copy()
        details={}
        if "noise_db" in self.spec:
            import librosa
            rng=np.random.default_rng(seed_for(self.row["clip_id"],self.spec["realization_seed"],"noise"))
            assets=self.noise_lock["assets"];asset=assets[int(rng.integers(len(assets)))]
            source=ROOT/asset["path"]
            if sha256(source)!=asset["sha256"]:raise ValueError("Noise source identity mismatch")
            noise,native=sf.read(source,dtype="float32")
            if native!=sr:noise=librosa.resample(noise,orig_sr=native,target_sr=sr)
            if len(noise)<len(waveform):raise ValueError("Noise recording shorter than clip")
            offset=int(rng.integers(len(noise)-len(waveform)+1))
            waveform,mix=mix_noise(waveform,noise[offset:offset+len(waveform)],self.spec["noise_db"],sr)
            details={"noise_asset":asset,"noise_offset_samples":offset,"mixing":mix,
                     "gain_policy":"per observed one-second bin; float waveform; no clipping/peak renormalization"}
        if "audio_dropout" in self.spec:
            for t,drop in enumerate(self.audio_drop):
                if drop:waveform[t*sr:(t+1)*sr]=0
        if self.spec.get("audio_unavailable") or self.spec.get("audio_silence"):waveform[:]=0
        if "audio_shift" in self.spec:waveform=shift_array(waveform,self.spec["audio_shift"]*sr)
        for t,active in enumerate(self.active_bins):
            if not active:waveform[t*sr:(t+1)*sr]=original_waveform[t*sr:(t+1)*sr]
        path.parent.mkdir(parents=True,exist_ok=True)
        temporary=path.with_suffix(".tmp.wav")
        sf.write(temporary,waveform,sr,subtype="FLOAT")
        temporary.replace(path)
        write_json(receipt,{"identity":identity,"audio_sha256":sha256(path),"sample_rate":sr,
                            "samples":len(waveform),"peak_absolute":float(np.max(np.abs(waveform))),
                            "details":details,"audio_available":self.audio_available.tolist()})
        return path

    def frames(self,frames,times):
        if not any(key in self.spec for key in ("blur_sigma","occlusion","visual_dropout")):
            return frames
        import torch,cv2
        from research.compat import enable_legacy_torchvision
        enable_legacy_torchvision()
        from data_transforms import clip_image_transforms
        tensor=torch.from_numpy(np.asarray(frames).copy()).permute(0,3,1,2)
        for transform in clip_image_transforms.transforms[:2]:tensor=transform(tensor)
        prepared=tensor.permute(0,2,3,1).numpy().copy()
        original_prepared=prepared.copy()
        if prepared.shape[1:3]!=(224,224):raise ValueError("Corruption operates at the canonical 224-pixel crop")
        if "blur_sigma" in self.spec:
            sigma=self.spec["blur_sigma"]
            prepared=np.stack([cv2.GaussianBlur(frame,(0,0),sigmaX=sigma,sigmaY=sigma,
                                               borderType=cv2.BORDER_REFLECT_101) for frame in prepared])
        if "occlusion" in self.spec:
            side=int(round(224*np.sqrt(self.spec["occlusion"])))
            rng=np.random.default_rng(seed_for(self.row["clip_id"],self.spec["realization_seed"],"occlusion"))
            location=rng.random(2)
            top,left=(location*(224-side+1)).astype(int)
            prepared[:,top:top+side,left:left+side]=0
        if "visual_dropout" in self.spec:
            for i,timestamp in enumerate(times):
                t=min(max(int(timestamp),0),self.length-1)
                if self.visual_drop[t]:prepared[i]=0
        for i,timestamp in enumerate(times):
            t=min(max(int(timestamp),0),self.length-1)
            if not self.active_bins[t]:prepared[i]=original_prepared[i]
        return prepared

def transform_truth(truth,spec):
    a,v,_=truth
    if "audio_shift" in spec:a=shift_array(a,spec["audio_shift"],axis=1)
    return a.copy(),v.copy(),a*v

from research.features import MediaSource,FrozenFeatures

class CorruptedSource(MediaSource):
    def __init__(self,row,corruption):
        super().__init__(ROOT/row["video"],corruption.audio_path())
        self.corruption=corruption
    def image_at(self,timestamp):
        frame,actual=super().image_at(timestamp)
        return self.corruption.frames(frame[None],[actual])[0],actual
    def interval_frames(self,start,end,count=8):
        frames,times=super().interval_frames(start,end,count)
        return self.corruption.frames(frames,times),times

class CorruptedFeatures(FrozenFeatures):
    def __init__(self,labels,checkpoint_lock,audio_window_seconds,spec):
        super().__init__(labels,checkpoint_lock,audio_window_seconds)
        self.corruption_spec=dict(spec)
        self.spec["corruption"]=dict(spec)
        self.spec["code"]["research/corruptions.py"]=sha256(Path(__file__))
        if "noise_db" in spec:self.spec["noise_asset_lock"]=sha256(ROOT/"configs/noise-assets.lock.json")
        self.spec_hash=hashlib.sha256(json.dumps(self.spec,sort_keys=True).encode()).hexdigest()
    def open_source(self,row):
        return CorruptedSource(row,Corruption(row,self.corruption_spec))
    def segments(self,row,*,causal=False):
        arrays,metadata=super().segments(row,causal=causal)
        corruption=Corruption(row,self.corruption_spec)
        arrays["audio_available"]=corruption.audio_available.copy()
        arrays["visual_available"]=corruption.visual_available.copy()
        return arrays,metadata|{"corruption":self.corruption_spec,
                               "availability_note":"Only known sensor dropout/absence or filled shift boundaries are flagged"}
