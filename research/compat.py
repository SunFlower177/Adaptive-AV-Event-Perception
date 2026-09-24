"""Explicit compatibility shims for the unmodified historical source."""
import importlib
import sys

def enable_legacy_torchvision():
    # pytorchvideo 0.1.5 imports the public module removed in torchvision 0.17.
    # The functions now live in _functional_tensor; no preprocessing is changed.
    try:
        importlib.import_module("torchvision.transforms.functional_tensor")
    except ModuleNotFoundError:
        sys.modules["torchvision.transforms.functional_tensor"] = importlib.import_module(
            "torchvision.transforms._functional_tensor")
