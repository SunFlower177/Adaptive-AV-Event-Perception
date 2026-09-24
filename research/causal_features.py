"""Push-only raw observation adapter: no file, sequence, or future-context API."""
from __future__ import annotations
import time
import numpy as np

class CausalFeatureStream:
    def __init__(self, encoder, sample_rate):
        self.encoder = encoder
        self.sample_rate = int(sample_rate)
        if self.sample_rate <= 0 or encoder.audio_window_seconds <= 0:
            raise ValueError("Invalid native audio rate/window")
        self.capacity = int(round(encoder.audio_window_seconds * self.sample_rate))
        self.audio = np.empty(0, dtype=np.float32)
        self.last_emission = 0.0
        self.last_audio_end = 0.0

    def push(self, *, audio_chunk, frame, observed_audio_end, observed_visual_time,
             emission_time, available=(True, True)):
        started = time.perf_counter()
        chunk = np.asarray(audio_chunk, dtype=np.float32)
        frame = np.asarray(frame)
        if chunk.ndim != 1 or not len(chunk) or not np.isfinite(chunk).all():
            raise ValueError("Expected nonempty finite mono native-rate audio")
        if frame.ndim != 3 or frame.shape[-1] != 3:
            raise ValueError("Expected an RGB observation")
        if not np.isclose(emission_time - self.last_emission, 1.0, atol=1e-8):
            raise ValueError("This protocol requires consecutive one-second emissions")
        if self.last_audio_end < self.last_emission - 1 / self.sample_rate:
            raise ValueError("Cannot continue after an incomplete final audio chunk")
        if not np.isclose(observed_audio_end, self.last_emission + len(chunk) / self.sample_rate,
                          atol=1 / self.sample_rate):
            raise ValueError("Audio samples disagree with their observation timestamps")
        if max(observed_audio_end, observed_visual_time) > emission_time + 1e-8:
            raise ValueError("Future raw observation")
        if observed_visual_time < 0 or observed_visual_time > emission_time - 0.5 + 1e-8:
            raise ValueError("Visual protocol samples at or before the bin midpoint")
        retained_samples=int(round((observed_audio_end-max(0,emission_time-self.encoder.audio_window_seconds))
                                   *self.sample_rate))
        if not 0<retained_samples<=self.capacity:
            raise ValueError("Observed samples do not cover the declared trailing window")
        self.audio = np.concatenate((self.audio, chunk))[-retained_samples:].copy()
        waveform = self.audio
        if self.sample_rate != 48000:
            import librosa
            # Resample only the observed trailing window; never an entire future waveform.
            waveform = librosa.resample(waveform, orig_sr=self.sample_rate, target_sr=48000)
        output = {key: value[0].copy() for key, value in
                  self.encoder.encode(waveform, frame[None]).items()}
        output.update(observed_audio_end=float(observed_audio_end),
                      observed_visual_time=float(observed_visual_time),
                      emission_time=float(emission_time), available=tuple(available),
                      feature_runtime_seconds=time.perf_counter() - started,
                      native_audio_buffer_bytes=self.audio.nbytes)
        self.last_emission = float(emission_time)
        self.last_audio_end = float(observed_audio_end)
        return output

    def state_bytes(self):
        return self.audio.nbytes

class CausalRawPipeline:
    """End-to-end online API. Outputs are committed at the current emission."""
    def __init__(self, encoder, sample_rate, labels, config):
        from research.streaming import CausalAV2A
        self.features = CausalFeatureStream(encoder, sample_rate)
        self.model = CausalAV2A(labels, config)

    def push(self, **observation):
        features = self.features.push(**observation)
        output = self.model.step(**{key: features[key] for key in (
            "audio_scores", "visual_scores", "audio_features", "visual_features",
            "observed_audio_end", "observed_visual_time", "emission_time", "available")})
        output["feature_runtime_seconds"] = features["feature_runtime_seconds"]
        output["state_bytes"] = self.state_bytes()
        return output

    def state_bytes(self):
        return self.features.state_bytes() + self.model.state_bytes()
