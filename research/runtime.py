"""Set local cache paths before importing encoder libraries."""
import os
from research.artifacts import ROOT

def configure(*, offline: bool = True):
    paths = {"HF_HOME": ROOT / ".cache/huggingface",
             "TORCH_HOME": ROOT / ".cache/torch",
             "XDG_CACHE_HOME": ROOT / ".cache",
             "MPLCONFIGDIR": ROOT / ".cache/matplotlib"}
    for name, path in paths.items():
        path.mkdir(parents=True, exist_ok=True)
        os.environ[name] = str(path)
    os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"
    os.environ["WANDB_MODE"] = "disabled"
    os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"
    os.environ["CUBLAS_WORKSPACE_CONFIG"] = ":4096:8"
    os.environ["HF_HUB_OFFLINE"] = "1" if offline else "0"
    os.environ["TRANSFORMERS_OFFLINE"] = "1" if offline else "0"
