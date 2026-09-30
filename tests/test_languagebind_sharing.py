import copy
from types import SimpleNamespace
import numpy as np
import pytest


@pytest.mark.parametrize("frame_count", [1, 8])
def test_shared_languagebind_reuses_identical_preprocessing_without_model_reload(frame_count, monkeypatch):
    import torch
    from research.compat import enable_legacy_torchvision
    enable_legacy_torchvision()
    from data_transforms import AudioTransform
    from research.languagebind_features import LanguageBindFeatures
    from research.languagebind_matrix import enable_shared_audio_transform
    torch.set_num_threads(2)

    class FakeModel:
        # Use the real input transforms; only the frozen neural network is stubbed.
        def __call__(self, inputs):
            result = {}
            for name, payload in inputs.items():
                flat = payload["pixel_values"].flatten(start_dim=1)
                result[name] = torch.stack((flat.mean(1), flat.std(1),
                                           flat.amin(1), flat.amax(1)), dim=1)
            return result

    def instance():
        value = LanguageBindFeatures.__new__(LanguageBindFeatures)
        value.device = "cpu"
        value._model = model
        value.text_a = value.text_v = torch.tensor([[1., 0., 0., 0.],
                                                   [0., 1., 0., 0.],
                                                   [0., 0., 1., 0.]])
        return value

    model = FakeModel()
    reference = instance()
    reference.audio_transform = AudioTransform(model="language_bind")
    shared = instance()
    # This is exactly the old matrix's model/text-only transfer.
    assert shared._model is reference._model
    assert "audio_transform" not in vars(shared)
    rng = np.random.default_rng(42)
    waveform = rng.normal(0, .01, 96000).astype(np.float32)
    frames = rng.integers(0, 256, (frame_count, 224, 224, 3), dtype=np.uint8)
    original_waveform = waveform.copy()
    with pytest.raises(AttributeError, match="audio_transform"):
        shared.encode(waveform, frames)

    # Register cleanup before installing the explicit process-local fallback.
    monkeypatch.setattr(LanguageBindFeatures, "audio_transform", None, raising=False)
    monkeypatch.delattr(LanguageBindFeatures, "audio_transform")
    transform = enable_shared_audio_transform()
    before = copy.deepcopy(vars(transform))
    expected, actual = reference.encode(waveform, frames), shared.encode(waveform, frames)
    assert shared._model is reference._model
    assert reference.audio_transform is not transform
    assert shared.audio_transform is transform
    assert vars(transform) == before  # No retained normalization statistics.
    assert expected.keys() == actual.keys()
    for name in expected:
        np.testing.assert_array_equal(actual[name], expected[name])
        assert np.isfinite(actual[name]).all()
    np.testing.assert_array_equal(waveform, original_waveform)


def test_compatibility_launcher_rejects_other_backbones_before_install(monkeypatch):
    import research.languagebind_matrix as launcher
    monkeypatch.setattr(launcher.sys, "argv", ["languagebind_matrix", "--backbone", "clip_clap"])
    monkeypatch.setattr(launcher, "enable_shared_audio_transform",
                        lambda: pytest.fail("Must reject before modifying model class"))
    with pytest.raises(ValueError, match="explicit --backbone language_bind"):
        launcher.main()
