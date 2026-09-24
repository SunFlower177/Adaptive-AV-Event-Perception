"""Verified experiment populations with frozen label order."""
from __future__ import annotations
import json
from research.artifacts import ROOT,sha256
from research.audit import dataset_manifest,llp_labels

def labels_for(dataset):
    if dataset=="LLP":return llp_labels()
    if dataset=="AVE":
        canonical=json.loads((ROOT/"configs/ave_canonical_test.json").read_text(encoding="utf-8"))
        return [canonical["class_names_by_index"][str(i)] for i in range(canonical["background_index"])]
    raise ValueError("Unknown dataset")

def population_for(dataset,split):
    if dataset=="LLP":
        from research.run_baseline import available_population
        return available_population(split)
    if dataset!="AVE" or split!="test":raise ValueError("Unsupported dataset/split")
    manifest,_=dataset_manifest()
    available,missing=[],[]
    for row in manifest["rows"]:
        if row["dataset"]!="AVE":continue
        receipt=ROOT/"datasets/AVE/receipts"/(row["clip_id"]+".json")
        if not receipt.is_file():
            missing.append(row["clip_id"]);continue
        record=json.loads(receipt.read_text(encoding="utf-8"))
        if record["status"]!="completed":
            missing.append(row["clip_id"]);continue
        for media in ("video","audio"):
            path=ROOT/row[media]
            if not path.is_file() or sha256(path)!=record[media+"_sha256"]:
                raise ValueError(f"Acquired AVE {media} failed identity validation: {row['clip_id']}")
        available.append(row|{"receipt_sha256":sha256(receipt),
            "video_sha256":record["video_sha256"],"audio_sha256":record["audio_sha256"]})
    return available,missing
