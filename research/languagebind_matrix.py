"""Explicit compatibility launcher for shared LanguageBind encoder instances.

The frozen matrix shares model/text tensors between conditions. LanguageBind's
audio preprocessor was initialized only when loading a model, so a recipient
with an already shared model lacks that attribute. Supply the exact unmodified
stateless AudioTransform as a class fallback. Freshly loaded instances keep
their ordinary instance preprocessor. Predictive sources, configs, cache keys
and strict completed-cell resume checks remain unchanged.
"""
from __future__ import annotations
import json
import sys


def enable_shared_audio_transform():
    from research.compat import enable_legacy_torchvision
    enable_legacy_torchvision()
    from data_transforms import AudioTransform
    from research.languagebind_features import LanguageBindFeatures
    if "audio_transform" in LanguageBindFeatures.__dict__:
        raise RuntimeError("LanguageBind class preprocessor already set; do not stack shims")
    transform = AudioTransform(model="language_bind")
    LanguageBindFeatures.audio_transform = transform
    return transform


def main():
    arguments = sys.argv[1:]
    if "--backbone" not in arguments or arguments[arguments.index("--backbone")+1:][:1] != ["language_bind"]:
        raise ValueError("This compatibility launcher requires explicit --backbone language_bind")
    enable_shared_audio_transform()
    print(json.dumps({"compatibility": "shared LanguageBind audio preprocessor",
                      "preprocessing": "unchanged data_transforms.AudioTransform",
                      "frozen_predictive_sources_changed": False,
                      "strict_resume_checks_changed": False}), flush=True)
    from research.evaluate_matrix import main as evaluate
    evaluate()


if __name__ == "__main__":
    main()
