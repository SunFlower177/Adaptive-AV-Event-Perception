"""Freeze available members of a predefined split without consulting predictions."""
from __future__ import annotations
import argparse,collections,json
from research.artifacts import ROOT,write_json,sha256
from research.populations import population_for,labels_for

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--split",choices=["development","confirmation","test"],required=True)
    args=parser.parse_args()
    rows,missing=population_for("LLP",args.split)
    counts=collections.Counter(label for row in rows for label in row["weak_labels"])
    output=ROOT/"configs"/("llp_"+args.split+"_available.json")
    ids=[row["clip_id"] for row in rows]
    if output.exists() and json.loads(output.read_text())!=ids:
        raise RuntimeError("Population is already frozen; an explicit versioned revision is required")
    write_json(output,ids)
    missing_rows=[]
    for clip_id in missing:
        path=ROOT/"datasets/LLP/receipts"/(clip_id+".json")
        record=json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
        missing_rows.append({"clip_id":clip_id,"reason":record.get("error","not acquired")})
    write_json(ROOT/"results/processed/populations"/("llp_"+args.split+".json"),
        {"expected":len(rows)+len(missing),"available":len(rows),"missing":missing_rows,
         "label_counts":dict(counts),"absent_classes":sorted(set(labels_for("LLP"))-set(counts)),
         "selection":"verified media availability within the predefined split; no model-based selection",
         "population_file":output.relative_to(ROOT).as_posix(),"population_sha256":sha256(output),
         "receipts":{row["clip_id"]:row["receipt_sha256"] for row in rows}})
    print(json.dumps({"split":args.split,"available":len(rows),"missing":len(missing),
                      "absent_classes":sorted(set(labels_for("LLP"))-set(counts))}),flush=True)

if __name__=="__main__":main()
