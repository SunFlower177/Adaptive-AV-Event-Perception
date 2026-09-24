"""Pinned initialization of the original CLIP/CLAP score implementation."""
from research.artifacts import ROOT
from research.runtime import configure
configure()
from research.compat import enable_legacy_torchvision
enable_legacy_torchvision()
from backbones import CLIP_CLAP_model

class PinnedCLIPCLAP(CLIP_CLAP_model):
    def __init__(self, lock, device="cuda:0", alpha=0.45):
        import clip
        import laion_clap
        self.device, self.alpha = device, alpha
        self.clip_model, _ = clip.load(str(ROOT / lock["clip"]["path"]), device=device)
        self.clip_model.eval()
        self.clap = laion_clap.CLAP_Module(enable_fusion=False, device=device).to(device)
        checkpoint = next(f for f in lock["huggingface"]["lukewys/laion_clap"]["files"]
                          if f["file"] == "630k-audioset-best.pt")
        import numpy as np
        import torch
        # The verified historical checkpoint stores NumPy scalar metadata.
        # Keep weights_only=True; allow only the inspected scalar/dtype globals.
        allowed = [np.core.multiarray.scalar, np.dtype,
                   type(np.dtype("float64")), type(np.dtype("float32"))]
        with torch.serialization.safe_globals(allowed):
            self.clap.load_ckpt(str(ROOT / checkpoint["path"]), verbose=False)
        self.clap.eval()
