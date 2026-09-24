"""Explicit checkpoint/encoder selection; no implicit model downloads."""
from research.assets import checkpoint_lock as clip_clap_lock
from research.features import FrozenFeatures
from research.corruptions import CorruptedFeatures

def prepare_encoder(config,labels,corruption):
    backbone=config.get("backbone","clip_clap")
    if backbone=="clip_clap":
        lock=clip_clap_lock()
        cls=FrozenFeatures if corruption["name"]=="clean" else CorruptedFeatures
    elif backbone=="language_bind":
        from research.languagebind_assets import checkpoint_lock
        from research.languagebind_features import LanguageBindFeatures,CorruptedLanguageBindFeatures
        lock=checkpoint_lock()
        cls=LanguageBindFeatures if corruption["name"]=="clean" else CorruptedLanguageBindFeatures
    else:raise ValueError("Unknown frozen backbone")
    args=[labels,lock,config["audio_window_seconds"]]
    if corruption["name"]!="clean":args.append(corruption)
    return lock,cls(*args)
