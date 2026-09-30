"""Verify completed threshold ablations and copied parent controls without inference."""
import argparse
import datetime as dt
import hashlib
import json
import zipfile
from pathlib import Path
import numpy as np
from research.artifacts import ROOT, sha256, write_json
from research.check_integrity import verify_child_artifacts
from research.sweep_resume import SEMANTIC_SOURCES, validate_cell_index
from research.threshold_ablations import FACTORS, outer_clip_redundant

def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--run-id",required=True)
    args=parser.parse_args()
    base=ROOT/"results/raw"/args.run_id
    r=read(base/"run.json"); c=r["config"]
    assert r["status"]=="completed" and r["kind"]=="threshold_ablation_matrix"
    parent_path=ROOT/"results/raw"/c["parent_run"]
    parent=read(parent_path/"run.json")
    assert parent["status"]=="completed" and sha256(parent_path/"run.json")==c["parent_run_sha256"]
    protocol_path=Path(c["protocol"])
    if not protocol_path.is_absolute():protocol_path=ROOT/protocol_path
    relative=protocol_path.resolve().relative_to(ROOT).as_posix()
    assert sha256(protocol_path)==c["protocol_sha256"]==parent["source_snapshot"]["files"][relative]
    protocol=read(protocol_path)
    for name in (*SEMANTIC_SOURCES,"research/ablation_matrix.py","research/threshold_ablations.py"):
        assert sha256(ROOT/name)==r["source_snapshot"]["files"][name],name
    for record,directory in ((r,base),(parent,parent_path)):
        assert sha256(directory/"source.zip")==record["source_snapshot"]["archive_sha256"]
        with zipfile.ZipFile(directory/"source.zip") as archive:
            for name,digest in record["source_snapshot"]["files"].items():
                assert hashlib.sha256(archive.read(name)).hexdigest()==digest,name
        for name,digest in record["output_sha256"].items():assert sha256(directory/name)==digest,name
    ids=read(ROOT/protocol["offline_population"]); population=r["dataset_population"]
    assert population==parent["dataset_population"]
    assert [row["clip_id"] for row in population]==ids and len(ids)==len(set(ids))==339
    assert len({row["source_id"] for row in population})==339
    rows={row["clip_id"]:row for row in population}
    for row in population:
        for kind in ("audio","video"):assert sha256(ROOT/row[kind])==row[kind+"_sha256"]
    desired={(v["name"],seed) for v in protocol["offline_conditions"] for seed in v["seeds"]}
    assert c["cells"]==[cell for cell in parent["config"]["cells"] if
        (cell["corruption"]["name"],cell["corruption"]["realization_seed"]) in desired]
    assert len(c["cells"])==5
    assert r["checkpoints"]==parent["checkpoints"]
    trials={v["trial_id"]:v for v in c["trials"]}
    assert len(trials)==8 and set(trials)=={"anchor",*FACTORS}
    anchor=next(t["config"] for t in parent["config"]["trials"] if t["trial_id"]=="A2")
    assert all(t["config"]==anchor for t in trials.values()) and outer_clip_redundant(anchor)
    assert [v["id"] for v in protocol["threshold_factors"]]==list(FACTORS)
    pred=read(base/"predictions.json"); progress=read(base/"progress.json")
    metrics=read(base/"metrics.json"); diagnostics=read(base/"diagnostics.json")
    validate_cell_index(progress,c["trials"],c["cells"])
    assert pred["trial_artifacts"]==progress["trial_artifacts"]
    assert metrics["cell_metrics"]==progress["cell_metrics"] and progress["completed_cells"]==5
    count,errors=verify_child_artifacts(base,pred)
    assert count==80 and not errors
    parent_index={(v["cell_id"],v["trial_id"]):v for v in read(parent_path/"predictions.json")["trial_artifacts"]}
    copied=0
    for entry in pred["trial_artifacts"]:
        trial=trials[entry["trial_id"]]
        if "reuse_parent_trial" in trial:
            source=parent_index[entry["cell_id"],trial["reuse_parent_trial"]]
            for kind in ("metrics","predictions"):
                assert entry[kind+"_sha256"]==source[kind+"_sha256"]==sha256(parent_path/source[kind+"_path"])
                copied+=1
    assert copied==30
    features=read(base/"feature_records.json")
    assert features==diagnostics["feature_records"] and len(features)==1695
    parent_features={(v["cell_id"],v["clip_id"]):v for v in read(parent_path/"diagnostics.json")["feature_records"]}
    catalog={};seen=set();intervals=0
    cells={v["cell_id"]:v for v in c["cells"]}
    for index,item in enumerate(features):
        pair=item["cell_id"],item["clip_id"]
        assert pair not in seen
        seen.add(pair)
        original=parent_features[pair]
        assert item["features"]==original["features"] and item["cache_sha256"]==original["cache_sha256"]
        f=item["features"];spec=f["spec"];row=rows[item["clip_id"]]
        spec_hash=hashlib.sha256(json.dumps(spec,sort_keys=True).encode()).hexdigest()
        assert spec_hash==f["spec_hash"]
        condition=cells[item["cell_id"]]["corruption"]
        if condition["name"]=="clean":assert "corruption" not in spec
        else:assert spec["corruption"]==condition
        def check(scope,metadata,original_digest=None):
            identity={"spec":spec_hash,"video":row["video_sha256"],"audio":row["audio_sha256"],"scope":scope}
            key=hashlib.sha256(json.dumps(identity,sort_keys=True).encode()).hexdigest()
            path=ROOT/".cache/features"/(key+".npz")
            if key not in catalog:
                digest=sha256(path)
                with np.load(path,allow_pickle=False) as saved:
                    actual=json.loads(str(saved["metadata"]))
                    assert all(np.isfinite(saved[k]).all() for k in saved.files if k!="metadata")
                    assert all(k in saved.files for k in ("audio_scores","visual_scores"))
                    assert actual=={k:v for k,v in metadata.items() if k not in
                        {"cache_hit","cache_path","corruption","availability_note"}}
                    if isinstance(scope,str):
                        assert actual["clip_id"]==row["clip_id"] and actual["spec"]==spec
                    else:
                        start,end=scope["refinement"]
                        assert actual["start"]==start and actual["end"]==end and actual["scope"]=="offline_refinement"
                        assert start<actual["observed_audio_end"]<=end+1e-9
                        assert start<=actual["observed_visual_end"]<end+1e-9
                catalog[key]={"path":path.relative_to(ROOT).as_posix(),"sha256":digest,
                              "original_writer_hash_available":original_digest is not None}
            if original_digest:assert catalog[key]["sha256"]==original_digest
            return path
        path=check("segments_and_offline_global",f,item["cache_sha256"])
        assert path.resolve()==(ROOT/f["cache_path"]).resolve()
        for interval in item["intervals"]:
            check({"refinement":[int(interval["start"]),int(interval["end"])]},interval["metadata"])
            intervals+=1
        if (index+1)%300==0:print(json.dumps({"feature_records_checked":index+1}),flush=True)
    assert seen=={(cell["cell_id"],clip) for cell in c["cells"] for clip in ids}
    latest={v["run_id"]:v for v in map(json.loads,(ROOT/"results/manifest.jsonl").read_text(encoding="utf-8").splitlines())}
    assert latest[args.run_id]["status"]=="completed" and latest[args.run_id]["run_sha256"]==sha256(base/"run.json")
    global_path=ROOT/"results/processed/artifact_integrity.json"; integrity=read(global_path)
    assert not integrity["errors"] and not integrity["unmanifested_runs"]
    out=ROOT/"results/processed/ablations"
    catalog_path=out/(args.run_id+"-cache-catalog.json")
    write_json(catalog_path,{"run_id":args.run_id,"caches":catalog})
    review={"status":"passed","recorded_utc":dt.datetime.now(dt.timezone.utc).isoformat(),
        "run_id":args.run_id,"run_sha256":sha256(base/"run.json"),"source_archive_sha256":sha256(base/"source.zip"),
        "protocol_sha256":c["protocol_sha256"],"parent_run_sha256":c["parent_run_sha256"],
        "clips":339,"cells":5,"trial_results":40,"child_files_verified":count,
        "copied_control_files_identical":copied,"segment_records_identical_to_parent":len(features),
        "interval_references_verified":intervals,"distinct_cache_files_verified":len(catalog),
        "cache_catalog":catalog_path.relative_to(ROOT).as_posix(),"cache_catalog_sha256":sha256(catalog_path),
        "global_integrity_sha256":sha256(global_path),"audit_source_sha256":sha256(__file__),
        "new_inference":False,"quality_values_displayed":False,
        "interval_hash_limit":"Current identity/metadata/finite checks cannot retroactively supply original interval-writer hashes."}
    write_json(out/(args.run_id+"-integrity.json"),review)
    print(json.dumps(review),flush=True)

if __name__=="__main__":main()
