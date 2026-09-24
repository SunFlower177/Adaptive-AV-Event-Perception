"""Explicit-population LLP evaluation using the unchanged official metric functions."""
from __future__ import annotations
import csv
from functools import lru_cache
import numpy as np
from research.artifacts import ROOT

def export_predictions(combined, visual, audio, *, variant):
    if variant not in {"A0-release", "A0-fixed"}:
        raise ValueError(f"Unsupported historical export policy: {variant}")
    return {"combined": combined, "video": visual,
            "audio": visual if variant == "A0-release" else audio}

@lru_cache(maxsize=1)
def dense_annotations():
    records = {}
    for modality in ("audio", "visual"):
        with (ROOT / f"data/AVVP/AVVP_eval_{modality}.csv").open(encoding="utf-8", newline="") as stream:
            rows = list(csv.DictReader(stream, delimiter="\t"))
        grouped = {}
        for row in rows:
            grouped.setdefault(row["filename"], []).append(row)
        records[modality] = grouped
    return records

def llp_ground_truth(clip_id, labels):
    index = {name: i for i, name in enumerate(labels)}
    outputs = []
    for modality in ("audio", "visual"):
        truth = np.zeros((len(labels), 10), dtype=np.int8)
        for row in dense_annotations()[modality].get(clip_id, []):
            start, end = int(row["onset"]), int(row["offset"])
            if not 0 <= start < end <= 10:
                raise ValueError("Invalid annotation interval")
            truth[index[row["event_labels"]], start:end] = 1
        outputs.append(truth)
    return outputs[0], outputs[1], outputs[0] * outputs[1]

def events_to_array(events, labels, length=10):
    output = np.zeros((len(labels), length), dtype=np.int8)
    index = {name.casefold(): i for i, name in enumerate(labels)}
    for event in events:
        start, end = event["start"], event["end"]
        if int(start) != start or int(end) != end or not 0 <= start < end <= length:
            raise ValueError(f"Invalid prediction interval: {event}")
        output[index[event["event_label"].casefold()], int(start):int(end)] = 1
    return output

def llp_clip_metrics(predicted, truth):
    from eval_metrics import segment_level, event_level, calculate_llp_final
    if any(x.shape != (25, 10) for x in (*predicted, *truth)):
        raise ValueError("Historical LLP metrics require 25 classes and ten bins")
    seg = segment_level(*predicted, *truth)
    event = event_level(*predicted, *truth)
    return calculate_llp_final(*[[value] for value in (*seg, *event)])

def evaluate_llp(predictions, population, labels, *, truth_transform=None):
    by_head = {}
    for head in ("audio", "video", "combined"):
        rows = predictions[head]
        if len(rows) != len(population) or any(len(row) != 1 for row in rows):
            raise ValueError("Prediction/population mismatch")
        by_head[head] = {k: v for row in rows for k, v in row.items()}
        if len(by_head[head]) != len(rows):
            raise ValueError("Duplicate prediction IDs")
    per_clip = []
    for row in population:
        source = row["source_id"]
        predicted = tuple(events_to_array(by_head[h][source], labels) for h in ("audio", "video", "combined"))
        truth = llp_ground_truth(row["clip_id"], labels)
        if truth_transform is not None:
            truth = truth_transform(truth)
        per_clip.append({"clip_id": row["clip_id"], "source_id": source, "metrics": llp_clip_metrics(predicted, truth)})
    if not per_clip:
        raise ValueError("Cannot evaluate an empty population")
    aggregate = {name: float(np.mean([r["metrics"][name] for r in per_clip])) for name in per_clip[0]["metrics"]}
    return {"aggregate": aggregate, "per_clip": per_clip, "n_clips": len(per_clip),
            "metric_definition": "unchanged AV2A LLP segment_level/event_level; explicit population"}
