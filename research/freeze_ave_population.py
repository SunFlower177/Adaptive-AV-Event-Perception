"""Freeze canonical AVE availability and a predeclared source-disjoint sensitivity."""
import json
from pathlib import Path
from research.artifacts import ROOT,sha256,write_json
from research.populations import population_for
from research.audit import dataset_manifest

def immutable_ids(path,ids):
    if path.exists() and json.loads(path.read_text(encoding="utf-8"))!=ids:
        raise ValueError("Refusing to silently replace frozen AVE population")
    write_json(path,ids)

def main():
    rows,missing=population_for("AVE","test")
    canonical=json.loads((ROOT/"configs/ave_canonical_test.json").read_text(encoding="utf-8"))
    expected={r["source_id"] for r in canonical["targets"]}
    if {r["source_id"] for r in rows}|set(missing)!=expected:
        raise ValueError("Available/absent AVE sources differ from canonical test")
    manifest,_=dataset_manifest()
    llp_sources={r["source_id"] for r in manifest["rows"] if r["dataset"]=="LLP"}
    selected=[r for r in rows if r["source_id"] not in llp_sources]
    full_path=ROOT/"configs/ave_test_available.json"
    disjoint_path=ROOT/"configs/ave_test_disjoint_llp.json"
    immutable_ids(full_path,[r["clip_id"] for r in rows])
    immutable_ids(disjoint_path,[r["clip_id"] for r in selected])
    report={"expected":len(expected),"available":len(rows),"missing":missing,"disjoint_available":len(selected),
        "excluded_source_ids":sorted({r["source_id"] for r in rows}&llp_sources),
        "scope":"Disjoint from all declared LLP validation and test source IDs, independent of acquisition outcomes or scores",
        "primary_policy":"Retain all canonical available AVE clips; disjoint subset is a sensitivity from the same saved predictions",
        "population_files_sha256":{p.relative_to(ROOT).as_posix():sha256(p) for p in (full_path,disjoint_path)},
        "canonical_annotation_sha256":sha256(ROOT/"configs/ave_canonical_test.json"),
        "receipts":{r["clip_id"]:r["receipt_sha256"] for r in rows}}
    write_json(ROOT/"results/processed/populations/ave_test.json",report)
    print(json.dumps({k:v for k,v in report.items() if k not in {"receipts","population_files_sha256"}}),flush=True)

if __name__=="__main__":main()
