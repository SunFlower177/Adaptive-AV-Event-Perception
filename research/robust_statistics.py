"""Paired video-level robustness aggregation with declared family weights."""
from __future__ import annotations
from collections import defaultdict
import json
import numpy as np
from research.artifacts import sha256
from research.statistics import paired_bootstrap

def family_vectors(cell_rows,cells,metric="avg_type"):
    expected={c["cell_id"]:c for c in cells}
    rows={r["cell_id"]:r for r in cell_rows}
    if len(rows)!=len(cell_rows) or set(rows)!=set(expected):
        raise ValueError("Missing, duplicate or unexpected robustness cells")
    ids=None;source_ids=None;families=defaultdict(lambda:defaultdict(list))
    for key,cell in expected.items():
        per_clip=rows[key]["per_clip"]
        values={r["clip_id"]:r for r in per_clip}
        if len(values)!=len(per_clip):raise ValueError("Duplicate video in a cell")
        current=sorted(values)
        if ids is None:
            ids=current;source_ids=[values[x]["source_id"] for x in ids]
            if len(source_ids)!=len(set(source_ids)):
                raise ValueError("Repeated sources require a source-cluster bootstrap")
        if current!=ids or [values[x]["source_id"] for x in ids]!=source_ids:
            raise ValueError("Unmatched video/source populations")
        vector=np.array([values[x]["metrics"][metric] for x in ids],dtype=float)
        if not len(vector) or not np.isfinite(vector).all():raise ValueError("Invalid paired metric vector")
        condition=cell["corruption"]["name"]
        families[cell["family"]][condition].append(vector)
    output={}
    for family,conditions in families.items():
        output[family]=np.mean([np.mean(realizations,axis=0) for realizations in conditions.values()],axis=0)
    output["family_mean"]=np.mean(list(output.values()),axis=0)
    return ids,output

def trial_vectors(path,index,trial_id,cells,metric="avg_type"):
    entries=[row for row in index if row["trial_id"]==trial_id]
    rows=[]
    for entry in entries:
        target=(path/entry["metrics_path"]).resolve()
        if not target.is_relative_to(path.resolve()) or sha256(target)!=entry["metrics_sha256"]:
            raise ValueError("Trial metric artifact identity mismatch")
        metrics=json.loads(target.read_text(encoding="utf-8"))
        rows.append({"cell_id":entry["cell_id"],"per_clip":metrics["per_clip"]})
    return family_vectors(rows,cells,metric)

def paired_family_comparison(reference,candidate):
    ids0,v0=reference;ids1,v1=candidate
    if ids0!=ids1 or set(v0)!=set(v1):raise ValueError("Unmatched paired robustness vectors")
    return [{"family":family,**paired_bootstrap(v1[family],v0[family])} for family in v0]
