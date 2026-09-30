"""Check condition-switch sharing with real frozen GPU encoders, not task labels."""
from __future__ import annotations
import datetime as dt
import json
import numpy as np
from research.artifacts import RunRecord
from research.languagebind_assets import checkpoint_lock
from research.languagebind_features import LanguageBindFeatures, CorruptedLanguageBindFeatures
from research.languagebind_matrix import enable_shared_audio_transform
from research.corruptions import specification
from research.runtime import configure


def main():
    configure()
    import torch
    torch.manual_seed(42)
    lock = checkpoint_lock()
    labels = ["Speech", "Dog", "Violin_fiddle"]
    config = {"purpose": "shared_encoder_compatibility", "backbone": "language_bind", "device": "cuda",
              "input": "seeded synthetic audio and RGB frames; not accuracy data",
              "labels": labels, "condition_receiver": "blur_severe seed13",
              "comparison": "fresh instance preprocessor versus exact class fallback after model/text sharing",
              "invariant": "all returned arrays must be bitwise equal"}
    run_id = "languagebind-sharing-smoke-" + dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%S%f")
    with RunRecord(run_id, config, population=[], checkpoints=lock, seed=42, kind="backbone_sharing_smoke") as run:
        owner = LanguageBindFeatures(labels, lock, device="cuda")
        _ = owner.model
        receiver = CorruptedLanguageBindFeatures(labels, lock, 2., specification("blur_severe", 13))
        original_spec_hash = receiver.spec_hash
        receiver._model = owner._model
        receiver.text_a, receiver.text_v = owner.text_a, owner.text_v
        if hasattr(receiver, "audio_transform"):
            raise ValueError("Smoke must first reproduce the missing recipient preprocessor")
        fallback = enable_shared_audio_transform()
        if receiver.audio_transform is not fallback or receiver.spec_hash != original_spec_hash:
            raise ValueError("Compatibility fallback changed cache identity or was not installed")
        rng = np.random.default_rng(42)
        predictions, branches = {}, {}
        for mode, count in (("image", 1), ("video", 8)):
            waveform = rng.normal(0, .01, 96000).astype(np.float32)
            frames = rng.integers(0, 256, (count, 224, 224, 3), dtype=np.uint8)
            expected = owner.encode(waveform, frames)
            actual = receiver.encode(waveform, frames)
            if expected.keys() != actual.keys():
                raise ValueError("Output branches differ")
            for key in expected:
                if not np.array_equal(expected[key], actual[key]) or not np.isfinite(actual[key]).all():
                    raise ValueError("Shared receiver output differs: " + mode + "/" + key)
            predictions[mode] = {"fresh": {k:v.tolist() for k,v in expected.items()},
                                 "shared": {k:v.tolist() for k,v in actual.items()}}
            branches[mode] = {k:list(v.shape) for k,v in actual.items()}
        run.finish(metrics={"finite_outputs": True, "bitwise_equal_outputs": True, "not_quality_evaluation": True,
                            "fresh_instance_processor_preserved": owner.audio_transform is not fallback,
                            "recipient_feature_spec_unchanged": True},
                   predictions=predictions,
                   diagnostics={"branches": branches, "checkpoint_loading": owner.model.loading_info,
                                "recipient_spec_hash": original_spec_hash, "recipient_feature_spec": receiver.spec})
        print(json.dumps({"run_id": run_id, "status": "completed", "bitwise_equal_outputs": True}), flush=True)


if __name__ == "__main__":
    main()
