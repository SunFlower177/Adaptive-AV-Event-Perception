"""Recorded historical A0-release/A0-fixed runner with pinned encoders."""
from __future__ import annotations
import argparse
import datetime as dt
import json
from pathlib import Path
import random
import time
from unittest.mock import patch
import numpy as np
import yaml
from research.artifacts import ROOT, RunRecord, sha256, write_json
from research.assets import checkpoint_lock
from research.audit import llp_rows, llp_labels
from research.evaluate import evaluate_llp, export_predictions
from research.runtime import configure
from research.annotation_eligibility import validate_population

def available_population(split):
    rows = llp_rows("test" if split == "test" else "val")
    if split in {"development", "confirmation"}:
        frozen = json.loads((ROOT / "configs/llp_development_split.json").read_text(encoding="utf-8"))
        rows = [r for r in rows if r["clip_id"] in frozen[split]]
    available, missing = [], []
    for row in rows:
        receipt = ROOT / "datasets/LLP/receipts" / (row["clip_id"] + ".json")
        if not receipt.exists():
            missing.append(row["clip_id"])
            continue
        record = json.loads(receipt.read_text(encoding="utf-8"))
        if record["status"] != "completed":
            missing.append(row["clip_id"])
            continue
        for media in ("video", "audio"):
            path = ROOT / row[media]
            if not path.is_file() or sha256(path) != record[media + "_sha256"]:
                raise RuntimeError(f"Altered or missing acquired media: {path}")
        available.append(row | {"receipt_sha256": sha256(receipt),
                                "video_sha256": record["video_sha256"], "audio_sha256": record["audio_sha256"]})
    return available, missing

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--run-id")
    parser.add_argument("--resume-from")
    parser.add_argument("--check-only",action="store_true")
    parser.add_argument("--limit", type=int)
    parser.add_argument("--population",type=Path,help="Frozen JSON clip ID list within the selected split")
    parser.add_argument("--purpose", choices=["smoke", "pilot", "evaluation"], default="smoke")
    args = parser.parse_args()
    config = yaml.safe_load(args.config.read_text(encoding="utf-8"))
    if config["dataset"] != "LLP" or config["variant"] not in {"A0-release", "A0-fixed"}:
        raise ValueError("This historical runner currently supports LLP A0-release/A0-fixed")
    if args.limit is not None and args.limit <= 0:
        raise ValueError("limit must be positive")
    population, missing = available_population(config["split"])
    expected_count=len(population)+len(missing)
    if args.population:
        ids=json.loads(args.population.read_text(encoding="utf-8"))
        by_id={r["clip_id"]:r for r in population}
        if len(ids)!=len(set(ids)) or not set(ids)<=set(by_id):
            raise ValueError("Frozen historical population invalid or unavailable")
        population=[by_id[key] for key in ids]
    if args.limit is not None:
        if len(population) < args.limit:
            raise RuntimeError(f"Requested {args.limit} valid clips, only {len(population)} available")
        population = population[:args.limit]
    if not population:
        raise RuntimeError("No verified benchmark media available")
    annotation_check=validate_population(population,llp_labels())
    config |= {"annotation_preflight":annotation_check,"purpose": args.purpose, "limit": args.limit, "expected_missing_ids": missing,
               "expected_population_size":expected_count,"selected_population_size":len(population),
               "coverage_fraction":len(population)/expected_count,
               "frozen_population_file":str(args.population) if args.population else None,
               "frozen_population_sha256":sha256(args.population) if args.population else None,
               "config_file_sha256":sha256(args.config),
               "checkpoint_policy":"Per-clip raw parser outputs and Python/NumPy/Torch random states"}
    configure()
    lock = checkpoint_lock()
    from research.baseline_resume import capture_rng,restore_rng,prepare_resume,copy_completed,validate_entries
    resume=prepare_resume(args.resume_from,config,population,lock) if args.resume_from else None
    if args.check_only:
        print(json.dumps({"valid":True,"clips":len(population),"reused_clips":len(resume["entries"]) if resume else 0,
                          "encoder_inference":False}),flush=True);return
    if resume:config["resume"]={"parent_run":args.resume_from,"parent_run_sha256":resume["run_sha256"]}
    run_id = args.run_id or config["variant"].lower() + "-" + args.purpose + "-" + dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%S%f")
    with RunRecord(run_id, config, population=population, checkpoints=lock, seed=config["seed"],
                   kind="baseline_" + args.purpose) as run:
        import torch
        from research.encoders import PinnedCLIPCLAP
        from video_parser_optmizer import VideoParserOptimizer
        from dataset import VideoDataset
        random.seed(config["seed"])
        np.random.seed(config["seed"])
        torch.manual_seed(config["seed"])
        torch.cuda.manual_seed_all(config["seed"])
        labels = llp_labels()
        model = PinnedCLIPCLAP(lock, alpha=config["alpha"])
        # Substitute initialization only. Parser methods and score math are unchanged.
        with patch("video_parser_optmizer.CLIP_CLAP_model", return_value=model):
            optimizer = VideoParserOptimizer(config["method"], "clip_clap", labels, "cuda:0",
                config["alpha"], config["filter_threshold"], config["threshold_stage1"],
                config["threshold_stage2"], config["gamma"], config["without_filter_classes"],
                config["without_refine_segments"], "LLP", config["fusion"])
        dataset = VideoDataset(str(ROOT / "datasets/LLP/video"), str(ROOT / "datasets/LLP/audio"), "clip_clap")
        dataset.videos_ids = [r["clip_id"] for r in population]
        torch.cuda.reset_peak_memory_stats()
        combined, visual, audio, times = [], [], [], []
        entries=list(resume["entries"]) if resume else []
        previous_peak=0
        if resume:copy_completed(resume,run.path)
        for entry in entries:
            saved=json.loads((run.path/entry["path"]).read_text(encoding="utf-8"))
            combined.append(saved["combined"]);visual.append(saved["video"]);audio.append(saved["audio"]);times.append(saved["timing"])
            previous_peak=max(previous_peak,saved["cuda_peak_bytes"])
        if entries:restore_rng(saved["rng_after"])
        write_json(run.path/"progress.json",{"clip_artifacts":entries})
        completed_count=len(entries)
        for idx, row in enumerate(population):
            if idx<completed_count:continue
            start = time.perf_counter()
            video, waveform, _ = dataset[idx]
            decoded = time.perf_counter()
            torch.cuda.synchronize()
            compute_start = time.perf_counter()
            outputs = optimizer(labels, video, waveform, row["source_id"])
            torch.cuda.synchronize()
            end = time.perf_counter()
            av, v, a = outputs
            combined.append(av)
            visual.append(v)
            audio.append(a)
            times.append({"clip_id": row["clip_id"], "decode_seconds": decoded-start,
                          "compute_seconds": end-compute_start, "end_to_end_seconds": end-start})
            output=run.path/"clips"/(row["clip_id"]+".json")
            write_json(output,{"clip_id":row["clip_id"],"source_id":row["source_id"],
                "combined":av,"video":v,"audio":a,"timing":times[-1],"rng_after":capture_rng(),
                "cuda_peak_bytes":torch.cuda.max_memory_allocated()})
            entries.append({"clip_id":row["clip_id"],"path":output.relative_to(run.path).as_posix(),"sha256":sha256(output)})
            write_json(run.path/"progress.json",{"clip_artifacts":entries})
            print(json.dumps({"clip": row["clip_id"], "compute_seconds": end-compute_start,
                              "completed_clips":len(entries)}), flush=True)
        validate_entries(run.path,entries,population)
        predictions = export_predictions(combined, visual, audio, variant=config["variant"])
        metrics = evaluate_llp(predictions, population, labels)
        diagnostics = {"timings": times, "labels": labels, "audio_before_export": audio,
                       "cuda_peak_bytes": max(previous_peak,torch.cuda.max_memory_allocated()),
                       "clip_artifacts":entries,"copied_clips":completed_count,
                       "resume_note":"Exact raw outputs/timings reused; random state restored after model construction; initialization is excluded from clip timing",
                       "mean_compute_seconds": float(np.mean([r["compute_seconds"] for r in times])),
                       "mean_end_to_end_seconds": float(np.mean([r["end_to_end_seconds"] for r in times])),
                       "synthetic": False, "not_full_benchmark": args.purpose != "evaluation" or len(population) != expected_count}
        run.finish(metrics=metrics, predictions=predictions, diagnostics=diagnostics)
        print(json.dumps({"run_id":run_id,"status":"completed","clips":len(population),
                          "metrics":metrics["aggregate"], "purpose":args.purpose}), flush=True)

if __name__ == "__main__":
    main()
