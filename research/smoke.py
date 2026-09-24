"""Engineering smoke tests; synthetic inputs never count as benchmark results."""
from __future__ import annotations
import argparse
import datetime as dt
import importlib
import json
import numpy as np
from research.artifacts import ROOT, RunRecord
from research.runtime import configure

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage", choices=["imports", "gpu", "model"], default="imports")
    parser.add_argument("--run-id")
    args = parser.parse_args()
    configure()
    run_id = args.run_id or f"smoke-{args.stage}-" + dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%S%f")
    lock = {}
    if args.stage == "model":
        from research.assets import checkpoint_lock
        lock = checkpoint_lock()
    with RunRecord(run_id, vars(args), population=[], checkpoints=lock, seed=42,
                   kind="engineering_smoke") as record:
        import torch
        torch.manual_seed(42)
        np.random.seed(42)
        diagnostics = {}
        if args.stage == "imports":
            from research.compat import enable_legacy_torchvision
            enable_legacy_torchvision()
            modules = ["clip", "laion_clap", "dataset", "video_parser_optmizer", "eval_metrics"]
            for module in modules:
                importlib.import_module(module)
            diagnostics["imports"] = modules
        elif args.stage == "gpu":
            assert torch.cuda.is_available()
            x = torch.arange(1024, device="cuda", dtype=torch.float32)
            actual = float((x * x).sum())
            torch.cuda.synchronize()
            assert actual == 357389824.0
            diagnostics = {"gpu": torch.cuda.get_device_name(0),
                           "capability": list(torch.cuda.get_device_capability(0)),
                           "supported_architectures": torch.cuda.get_arch_list(),
                           "cuda": torch.version.cuda, "torch": torch.__version__}
        else:
            from research.audit import llp_labels
            from research.encoders import PinnedCLIPCLAP
            from data_transforms import clip_image_transforms
            torch.cuda.reset_peak_memory_stats()
            model = PinnedCLIPCLAP(lock)
            time = np.arange(48000 * 2, dtype=np.float32) / 48000
            audio = torch.from_numpy((0.1 * np.sin(2 * np.pi * 440 * time))[None]).cuda()
            frames = torch.randint(0, 256, (2, 3, 240, 320), dtype=torch.uint8)
            visual = clip_image_transforms(frames).cuda()
            with torch.no_grad():
                scores = model(llp_labels(), visual, audio, similarity_type="combined", vision_mode="image")
            assert scores["combined"].shape == (2, 25)
            assert all(torch.isfinite(x).all() for x in scores.values())
            diagnostics = {"shapes": {k: list(v.shape) for k, v in scores.items()},
                           "scores": {k: v.detach().cpu().float().tolist() for k,v in scores.items() if "features" not in k},
                           "peak_cuda_bytes": torch.cuda.max_memory_allocated(),
                           "synthetic_only": True}
        record.finish(metrics={"passed": True}, predictions=[], diagnostics=diagnostics)
        print(json.dumps({"run_id": run_id, "stage": args.stage, "status": "completed"}))

if __name__ == "__main__":
    main()
