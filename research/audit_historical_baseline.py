"""Check the complete historical LLP release execution before displaying quality."""
import argparse
import datetime as dt
import hashlib
import json
import zipfile
import numpy as np
from research.artifacts import ROOT,sha256,write_json
from research.baseline_resume import SOURCES,validate_entries

def read(path):return json.loads(path.read_text(encoding="utf-8-sig"))

def main():
    parser=argparse.ArgumentParser();parser.add_argument("--run-id",required=True);args=parser.parse_args()
    path=ROOT/"results/raw"/args.run_id;r=read(path/"run.json")
    assert r["status"]=="completed" and r["kind"]=="baseline_evaluation"
    c=r["config"];assert (c["variant"],c["split"],c["purpose"])==("A0-release","test","evaluation")
    proto_path=ROOT/"configs/historical_baseline_test_protocol_20260930.json";protocol=read(proto_path)
    relative=proto_path.relative_to(ROOT).as_posix()
    assert r["source_snapshot"]["files"][relative]==sha256(proto_path)
    for name,digest in protocol["input_sha256"].items():assert sha256(ROOT/name)==digest,name
    for name in SOURCES:assert sha256(ROOT/name)==r["source_snapshot"]["files"][name],name
    assert sha256(path/"source.zip")==r["source_snapshot"]["archive_sha256"]
    with zipfile.ZipFile(path/"source.zip") as archive:
        for name,digest in r["source_snapshot"]["files"].items():
            assert hashlib.sha256(archive.read(name)).hexdigest()==digest,name
    for name,digest in r["output_sha256"].items():assert sha256(path/name)==digest,name
    population=r["dataset_population"];ids=read(ROOT/protocol["population"])
    assert [v["clip_id"] for v in population]==ids and len(ids)==len(set(ids))==947
    assert len({v["source_id"] for v in population})==947
    matrix=read(ROOT/"results/raw"/protocol["matched_matrix"]/"run.json")
    media=lambda rows:{v["clip_id"]:(v["source_id"],v["video_sha256"],v["audio_sha256"]) for v in rows}
    assert media(population)==media(matrix["dataset_population"]) and r["checkpoints"]==matrix["checkpoints"]
    for row in population:
        for kind in ("audio","video"):assert sha256(ROOT/row[kind])==row[kind+"_sha256"]
    progress=read(path/"progress.json");d=read(path/"diagnostics.json");pred=read(path/"predictions.json")
    entries=validate_entries(path,progress["clip_artifacts"],population)
    assert entries==d["clip_artifacts"] and len(entries)==947
    assert pred["audio"]==pred["video"]
    timings=[];raw={h:[] for h in ("combined","video","audio")}
    for e in entries:
        saved=read(path/e["path"]);timings.append(saved["timing"])
        for h in raw:raw[h].append(saved[h])
        assert np.isfinite(list(saved["timing"][k] for k in ("compute_seconds","decode_seconds","end_to_end_seconds"))).all()
    assert timings==d["timings"] and raw["audio"]==d["audio_before_export"]
    assert all(raw[h]==pred[h] for h in ("combined","video"))
    metrics=read(path/"metrics.json");assert metrics["n_clips"]==947
    assert [v["clip_id"] for v in metrics["per_clip"]]==ids
    assert np.isfinite(list(metrics["aggregate"].values())).all()
    for v in metrics["per_clip"]:assert np.isfinite(list(v["metrics"].values())).all()
    receipt=read(ROOT/"results/processed/historical-baseline-test-20260930-launch.json")
    assert receipt["status"]=="completed" and receipt["exit_code"]==0
    assert sha256(ROOT/receipt["log"])==receipt["log_sha256"]
    manifest={v["run_id"]:v for v in map(json.loads,(ROOT/"results/manifest.jsonl").read_text(encoding="utf-8").splitlines())}
    assert manifest[args.run_id]["status"]=="completed" and manifest[args.run_id]["run_sha256"]==sha256(path/"run.json")
    result={"status":"passed","recorded_utc":dt.datetime.now(dt.timezone.utc).isoformat(),
        "run_id":args.run_id,"run_sha256":sha256(path/"run.json"),"source_archive_sha256":sha256(path/"source.zip"),
        "protocol_sha256":sha256(proto_path),"clips":947,"clip_artifacts_and_random_state_records_verified":947,
        "all_raw_outputs_timings_and_original_audio_reconcile":True,"matched_matrix_population_and_checkpoints_equal":True,
        "source_semantics_unchanged":True,"quality_values_displayed":False,"new_inference":False,
        "launch_receipt_sha256":sha256(ROOT/"results/processed/historical-baseline-test-20260930-launch.json"),
        "audit_source_sha256":sha256(__file__),"next":"Derive fixed audio once from saved outputs; generate frozen engineering report"}
    write_json(ROOT/"results/processed/historical-baseline-test-integrity-20260930.json",result)
    print(json.dumps(result),flush=True)

if __name__=="__main__":main()
