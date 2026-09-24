"""Machine audit and immutable expected dataset manifests; no silent filtering."""
from __future__ import annotations
import argparse
import ast
import csv
import hashlib
import json
from pathlib import Path
from research.artifacts import ROOT, environment_summary, sha256, write_json

def llp_labels():
    tree = ast.parse((ROOT / "utils.py").read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and isinstance(node.value, ast.List):
            if any(isinstance(t, ast.Name) and t.id == "labels" for t in node.targets):
                labels = ast.literal_eval(node.value)
                if labels:
                    return labels
    raise RuntimeError("Cannot locate the released LLP vocabulary")

def llp_rows(split: str) -> list[dict]:
    file = ROOT / "data" / "AVVP" / f"AVVP_{split}_pd.csv"
    with file.open(encoding="utf-8", newline="") as stream:
        raw = list(csv.DictReader(stream, delimiter="\t"))
    rows = []
    for record in raw:
        source, start, end = record["filename"].rsplit("_", 2)
        clip_id = record["filename"]
        video = ROOT / "datasets" / "LLP" / "video" / f"{clip_id}.mp4"
        audio = ROOT / "datasets" / "LLP" / "audio" / f"{clip_id}.wav"
        rows.append({"dataset": "LLP", "split": split, "clip_id": clip_id, "source_id": source,
                     "source_start": float(start), "source_end": float(end),
                     "duration_seconds": float(end) - float(start),
                     "weak_labels": record["event_labels"].split(","),
                     "video": video.relative_to(ROOT).as_posix(), "audio": audio.relative_to(ROOT).as_posix(),
                     "media_status": "present_unverified" if video.is_file() and audio.is_file() else "missing"})
    if len({r["clip_id"] for r in rows}) != len(rows):
        raise ValueError("Duplicate LLP clip IDs")
    return sorted(rows, key=lambda r: r["clip_id"])

def development_split(rows: list[dict], seed: int = 42, n: int = 200):
    # Label coverage only: no scores, model predictions or test data are used.
    rank = lambda r: hashlib.sha256(f"{seed}:{r['clip_id']}".encode()).hexdigest()
    ranked = sorted(rows, key=rank)
    needed = set(llp_labels())
    chosen = []
    for row in ranked:
        if needed.intersection(row["weak_labels"]):
            chosen.append(row["clip_id"])
            needed.difference_update(row["weak_labels"])
        if not needed:
            break
    if needed or len(chosen) > n or n >= len(rows):
        raise ValueError("Invalid class-covered development population")
    chosen_set = set(chosen)
    for row in ranked:
        if len(chosen) == n:
            break
        if row["clip_id"] not in chosen_set:
            chosen.append(row["clip_id"])
            chosen_set.add(row["clip_id"])
    return {"seed": seed, "algorithm": "sha256 ranking; greedy weak-label coverage then fill",
            "development": sorted(chosen), "confirmation": sorted(r["clip_id"] for r in rows if r["clip_id"] not in chosen_set)}

def dataset_manifest():
    val, test = llp_rows("val"), llp_rows("test")
    if {r["source_id"] for r in val} & {r["source_id"] for r in test}:
        raise ValueError("LLP source overlap across validation and test")
    raw = json.loads((ROOT / "data/AVE/test_AVE.json").read_text(encoding="utf-8"))
    ave = []
    for source, labels in sorted(raw.items()):
        video = f"datasets/AVE/video/{source}.mp4"
        audio = f"datasets/AVE/audio/{source}.wav"
        ave.append({"dataset": "AVE", "split": "test", "clip_id": source, "source_id": source,
                    "duration_seconds": 10, "video": video, "audio": audio,
                    "annotations": labels, "media_status": "present_unverified" if
                    (ROOT / video).is_file() and (ROOT / audio).is_file() else "missing"})
    annotations = [ROOT / "data/AVE/test_AVE.json", *sorted((ROOT / "data/AVVP").glob("*.csv"))]
    return {"schema_version": 1, "status": "expected_population_not_evaluated",
            "annotation_sha256": {p.relative_to(ROOT).as_posix(): sha256(p) for p in annotations},
            "labels": {"LLP": llp_labels(), "AVE": sorted({v["class"] for x in raw.values() for v in x})},
            "rows": val + test + ave}, development_split(val)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=ROOT / "results/processed/audit")
    args = parser.parse_args()
    manifest, split = dataset_manifest()
    args.output.mkdir(parents=True, exist_ok=True)
    write_json(args.output / "environment.json", environment_summary())
    write_json(args.output / "dataset_manifest.json", manifest)
    frozen = ROOT / "configs/llp_development_split.json"
    if frozen.exists() and json.loads(frozen.read_text(encoding="utf-8")) != split:
        raise RuntimeError("Refusing to change the frozen development split")
    write_json(frozen, split)
    summary = {"expected_clips": len(manifest["rows"]),
               "present_media_pairs": sum(r["media_status"] == "present_unverified" for r in manifest["rows"]),
               "development": len(split["development"]), "confirmation": len(split["confirmation"])}
    write_json(args.output / "summary.json", summary)
    print(json.dumps(summary))

if __name__ == "__main__":
    main()
