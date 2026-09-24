"""Frozen features from timestamped, segment-local inputs and separate offline context."""
from __future__ import annotations
import hashlib
import json
from pathlib import Path
import time
import numpy as np
from research.artifacts import ROOT, sha256
from research.runtime import configure

class MediaSource:
    """Local-file adapter. Window APIs expose only samples within requested bounds."""
    def __init__(self, video_path, audio_path):
        import decord
        import soundfile as sf
        self.video = decord.VideoReader(str(video_path), ctx=decord.cpu(0))
        self.audio = sf.SoundFile(str(audio_path))
        self.sample_rate = self.audio.samplerate
        self.frame_times = np.asarray(self.video.get_frame_timestamp(np.arange(len(self.video))))[:,0]
        if np.any(np.diff(self.frame_times)<0):
            raise ValueError("Non-monotone frame timestamps")
        self.audio_duration = len(self.audio)/self.sample_rate

    def audio_window(self, start, end):
        import librosa
        start_sample = int(max(0,start)*self.sample_rate)
        end_sample = min(int(end*self.sample_rate),len(self.audio))
        if end_sample <= start_sample:
            raise ValueError("Empty observed audio window")
        self.audio.seek(start_sample)
        waveform = self.audio.read(end_sample-start_sample,dtype="float32",always_2d=True).mean(axis=1)
        if self.sample_rate != 48000:
            waveform = librosa.resample(waveform,orig_sr=self.sample_rate,target_sr=48000)
        return np.asarray(waveform,dtype=np.float32),end_sample/self.sample_rate

    def image_at(self, timestamp):
        index = int(np.searchsorted(self.frame_times,timestamp,side="right")-1)
        if index < 0:
            raise ValueError("No frame observed by the requested time")
        frame = self.video[index]
        if hasattr(frame,"asnumpy"):
            frame=frame.asnumpy()
        else:
            frame=frame.numpy()
        return np.asarray(frame),float(self.frame_times[index])

    def interval_frames(self,start,end,count=8):
        eligible=np.flatnonzero((self.frame_times>=start)&(self.frame_times<end))
        if not len(eligible):
            raise ValueError("No visual observations in the interval")
        indices=eligible[np.linspace(0,len(eligible)-1,count,dtype=int)]
        frames=self.video.get_batch(indices.tolist())
        frames=frames.asnumpy() if hasattr(frames,"asnumpy") else frames.numpy()
        return np.asarray(frames),self.frame_times[indices].copy()

    def close(self):
        self.audio.close()

def normalized_scores(raw):
    import torch
    if raw.shape[-1]<2:
        return torch.full_like(raw,0.5)
    scale=raw.std(dim=-1,keepdim=True)
    scores=torch.sigmoid((raw-raw.mean(dim=-1,keepdim=True))/scale.clamp_min(1e-6))
    return torch.where(scale>1e-6,scores,torch.full_like(scores,0.5))

class FrozenFeatures:
    def __init__(self,labels,checkpoint_lock,audio_window_seconds=2.0):
        self.labels=list(labels)
        self.lock=checkpoint_lock
        self.audio_window_seconds=float(audio_window_seconds)
        self._model=None
        spec={"labels":self.labels,"checkpoints":checkpoint_lock,
              "audio_window_seconds":self.audio_window_seconds,"hop_seconds":1,
              "image_sampling":"latest frame at/before bin midpoint using native timestamps",
              "score_normalization":"full vocabulary z-score, sample std, sigmoid; degenerate=0.5",
              "code":{p:sha256(ROOT/p) for p in ("research/features.py","research/causal_features.py","research/encoders.py","data_transforms.py","backbones.py")}}
        self.spec=spec
        self.spec_hash=hashlib.sha256(json.dumps(spec,sort_keys=True).encode()).hexdigest()

    @property
    def model(self):
        if self._model is None:
            configure()
            import torch, clip
            from research.encoders import PinnedCLIPCLAP
            self._model=PinnedCLIPCLAP(self.lock)
            torch.manual_seed(42)
            np.random.seed(42)
            with torch.no_grad():
                self.text_v=self._model.clip_model.encode_text(clip.tokenize([f"A {label}" for label in self.labels]).cuda())
                self.text_a=self._model.clap.get_text_embedding([f"This is a sound of {label}" for label in self.labels],use_tensor=True).cuda()
        return self._model

    def encode(self,waveform,frames):
        import torch
        from research.compat import enable_legacy_torchvision
        enable_legacy_torchvision()
        from data_transforms import clip_image_transforms
        model=self.model
        image=torch.from_numpy(np.asarray(frames).copy()).permute(0,3,1,2)
        image=clip_image_transforms(image).cuda()
        audio=torch.from_numpy(np.asarray(waveform)[None].copy()).cuda()
        with torch.no_grad():
            fa=model.clap.get_audio_embedding_from_data(audio,use_tensor=True)
            fv=model.clip_model.encode_image(image)
            pa=normalized_scores(fa@self.text_a.T)
            pv=normalized_scores(fv@self.text_v.T)
        torch.cuda.synchronize()
        outputs={name:value.detach().cpu().float().numpy() for name,value in
                 {"audio_features":fa,"visual_features":fv,"audio_scores":pa,"visual_scores":pv}.items()}
        if not all(np.isfinite(value).all() for value in outputs.values()):
            raise ArithmeticError("Encoder returned non-finite features or scores")
        return outputs

    def cache_path(self,row,scope):
        identity={"spec":self.spec_hash,"video":row["video_sha256"],"audio":row["audio_sha256"],"scope":scope}
        key=hashlib.sha256(json.dumps(identity,sort_keys=True).encode()).hexdigest()
        return ROOT/".cache/features"/(key+".npz")

    def save(self,path,arrays,metadata):
        path.parent.mkdir(parents=True,exist_ok=True)
        temporary=path.with_suffix(".tmp")
        with temporary.open("wb") as stream:
            np.savez_compressed(stream,**arrays,metadata=np.array(json.dumps(metadata,sort_keys=True)))
        temporary.replace(path)

    def load(self,path):
        with np.load(path,allow_pickle=False) as saved:
            arrays={key:saved[key].copy() for key in saved.files if key!="metadata"}
            metadata=json.loads(str(saved["metadata"]))
        return arrays,metadata

    def open_source(self,row):
        return MediaSource(ROOT/row["video"],ROOT/row["audio"])

    def segments(self,row,*,causal=False):
        if causal:
            return self.causal_segments(row)
        path=self.cache_path(row,"segments_and_offline_global")
        if path.exists():
            arrays,metadata=self.load(path)
            return arrays,metadata|{"cache_hit":True,"cache_path":str(path.relative_to(ROOT))}
        configure()
        source=self.open_source(row)
        started=time.perf_counter()
        arrays={key:[] for key in ("audio_scores","visual_scores","audio_features","visual_features",
                                  "observed_audio_end","observed_visual_time","segment_runtime_seconds")}
        try:
            for end in range(1,int(row["duration_seconds"])+1):
                tick=time.perf_counter()
                waveform,audio_end=source.audio_window(max(0,end-self.audio_window_seconds),end)
                frame,frame_time=source.image_at(end-0.5)
                if audio_end>end+1e-9 or frame_time>end+1e-9:
                    raise AssertionError("Observation time exceeds emission time")
                out=self.encode(waveform,frame[None])
                for key in ("audio_scores","visual_scores","audio_features","visual_features"):
                    arrays[key].append(out[key][0])
                arrays["observed_audio_end"].append(audio_end)
                arrays["observed_visual_time"].append(frame_time)
                arrays["segment_runtime_seconds"].append(time.perf_counter()-tick)
            # Separate offline context. Streaming engines are forbidden from using these keys.
            waveform,_=source.audio_window(0,row["duration_seconds"])
            frames,_=source.interval_frames(0,row["duration_seconds"],8)
            global_out=self.encode(waveform,frames)
            arrays={key:np.asarray(value) for key,value in arrays.items()}
            arrays["global_audio_scores"]=global_out["audio_scores"][0]
            arrays["global_visual_scores"]=global_out["visual_scores"].mean(axis=0)
            arrays["global_visual_frame_scores"]=global_out["visual_scores"].copy()
            arrays["emission_times"]=np.arange(1,len(arrays["audio_scores"])+1,dtype=float)
        finally:
            source.close()
        metadata={"spec":self.spec,"spec_hash":self.spec_hash,"clip_id":row["clip_id"],
                  "runtime_seconds":time.perf_counter()-started,
                  "input_scope":"segment arrays are prefix-local; global arrays are OFFLINE ONLY"}
        self.save(path,arrays,metadata)
        return arrays,metadata|{"cache_hit":False,"cache_path":str(path.relative_to(ROOT))}

    def interval(self,row,start,end):
        path=self.cache_path(row,{"refinement":[int(start),int(end)]})
        if path.exists():
            arrays,metadata=self.load(path)
            return arrays,metadata|{"cache_hit":True}
        configure()
        source=self.open_source(row)
        started=time.perf_counter()
        try:
            waveform,audio_end=source.audio_window(start,end)
            frames,frame_times=source.interval_frames(start,end,8)
            out=self.encode(waveform,frames)
            arrays={"audio_scores":out["audio_scores"][0],"visual_scores":out["visual_scores"].mean(axis=0),
                    "visual_frame_scores":out["visual_scores"].copy()}
        finally:
            source.close()
        metadata={"runtime_seconds":time.perf_counter()-started,"start":start,"end":end,
                  "observed_audio_end":audio_end,"observed_visual_end":float(frame_times.max()),
                  "scope":"offline_refinement"}
        self.save(path,arrays,metadata)
        return arrays,metadata|{"cache_hit":False}

    def causal_segments(self,row):
        from research.causal_features import CausalFeatureStream
        path=self.cache_path(row,"causal_push_segments_v1")
        if path.exists():
            arrays,metadata=self.load(path)
            return arrays,metadata|{"cache_hit":True,"cache_path":str(path.relative_to(ROOT))}
        source=self.open_source(row)
        stream=CausalFeatureStream(self,source.sample_rate)
        arrays={key:[] for key in ("audio_scores","visual_scores","audio_features","visual_features",
                                  "observed_audio_end","observed_visual_time","segment_runtime_seconds",
                                  "emission_times","native_audio_buffer_bytes")}
        started=time.perf_counter()
        try:
            for end in range(1,int(row["duration_seconds"])+1):
                source.audio.seek((end-1)*source.sample_rate)
                chunk=source.audio.read(source.sample_rate,dtype="float32",always_2d=True).mean(axis=1)
                frame,frame_time=source.image_at(end-.5)
                output=stream.push(audio_chunk=chunk,frame=frame,emission_time=end,
                    observed_audio_end=end-1+len(chunk)/source.sample_rate,observed_visual_time=frame_time)
                for key in ("audio_scores","visual_scores","audio_features","visual_features",
                            "observed_audio_end","observed_visual_time","native_audio_buffer_bytes"):
                    arrays[key].append(output[key])
                arrays["segment_runtime_seconds"].append(output["feature_runtime_seconds"])
                arrays["emission_times"].append(end)
        finally:
            source.close()
        arrays={key:np.asarray(value) for key,value in arrays.items()}
        metadata={"spec":self.spec,"spec_hash":self.spec_hash,"clip_id":row["clip_id"],
                  "runtime_seconds":time.perf_counter()-started,
                  "input_scope":"push-only observed native audio chunks and timestamp-selected images",
                  "replay_adapter_note":"Local file reader indexes frame timestamps; online push API requires no file or future metadata",
                  "contains_global_context":False,"maximum_native_audio_buffer_bytes":int(arrays["native_audio_buffer_bytes"].max())}
        self.save(path,arrays,metadata)
        return arrays,metadata|{"cache_hit":False,"cache_path":str(path.relative_to(ROOT))}
