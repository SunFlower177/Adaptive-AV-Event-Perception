import pytest
from research.encoder_factory import prepare_encoder
from research.corruptions import specification

def test_factory_honors_backbone_and_corruption_without_loading_models(monkeypatch):
    import research.encoder_factory as factory
    import research.languagebind_assets as assets
    monkeypatch.setattr(factory,"clip_clap_lock",lambda:{"test":"clip"})
    monkeypatch.setattr(assets,"checkpoint_lock",lambda:{"models":{}})
    config={"backbone":"language_bind","audio_window_seconds":2}
    lock,encoder=prepare_encoder(config,["Speech","Dog"],specification("blur_severe",13))
    assert type(encoder).__name__=="CorruptedLanguageBindFeatures"
    assert encoder._model is None
    assert encoder.corruption_spec["blur_sigma"]==4
    assert encoder.spec["backbone"].startswith("LanguageBind")
    assert encoder.spec["device"]=="cuda"
    lock,encoder=prepare_encoder({"backbone":"clip_clap","audio_window_seconds":2},
                                 ["Speech","Dog"],specification("clean",13))
    assert type(encoder).__name__=="FrozenFeatures"
    with pytest.raises(ValueError,match="Unknown"):
        prepare_encoder({"backbone":"unknown"},[],specification("clean",13))
