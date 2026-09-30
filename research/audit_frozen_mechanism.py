"""Full saved-artifact/cache gate for completed frozen mechanism runs; no inference."""
import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path
import zipfile
import numpy as np
from research.artifacts import ROOT,sha256,write_json
from research.check_integrity import verify_child_artifacts
from research.frozen_mechanism import SOURCES,RULES

def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))

def main():
    parser=argparse.ArgumentParser();parser.add_argument("--run-id",required=True)
    args=parser.parse_args()
    if Path(args.run_id).name!=args.run_id:raise ValueError("Expected a run ID")
    base=ROOT/"results/raw"/args.run_id;r=read(base/"run.json")
    assert r["status"]=="completed" and r["kind"]=="frozen_mechanism_confirmation"
    config=r["config"];protocol=read(ROOT/config["protocol"])
    assert sha256(ROOT/config["protocol"])==config["protocol_sha256"]
    assert tuple(config["rules"])==tuple(protocol["rules"])==RULES
    parent_path=ROOT/"results/raw"/config["parent_run"];parent=read(parent_path/"run.json")
    assert sha256(parent_path/"run.json")==config["parent_run_sha256"]
    assert parent["source_snapshot"]["files"][config["protocol"]]==config["protocol_sha256"]
    assert r["dataset_population"]==parent["dataset_population"]
    rows=r["dataset_population"];ids=read(ROOT/protocol["population"])
    assert [v["clip_id"] for v in rows]==ids and len(ids)==len(set(ids))==339
    assert len({v["source_id"] for v in rows})==339
    for row in rows:
        for name in ("audio","video"):assert sha256(ROOT/row[name])==row[name+"_sha256"]
    assert config["base"]==next(t["config"] for t in parent["config"]["trials"] if t["trial_id"]=="A2")
    for name in SOURCES:assert sha256(ROOT/name)==r["source_snapshot"]["files"][name],name
    for name,digest in r["output_sha256"].items():assert sha256(base/name)==digest,name
    assert sha256(base/"source.zip")==r["source_snapshot"]["archive_sha256"]
    with zipfile.ZipFile(base/"source.zip") as archive:
        for name,digest in r["source_snapshot"]["files"].items():
            assert hashlib.sha256(archive.read(name)).hexdigest()==digest,name
    pred=read(base/"predictions.json");count,errors=verify_child_artifacts(base,pred)
    assert count==339 and not errors
    entries=pred["stream_artifacts"]
    assert read(base/"progress.json")["stream_artifacts"]==entries
    assert [v["clip_id"] for v in entries]==ids
    clean={v["clip_id"]:v for v in read(parent_path/"feature_records.json") if v["cell_id"]=="clean-seed13"}
    caches={};feature_count=0;effect_rows=[]
    for index,(entry,row) in enumerate(zip(entries,rows)):
        child=read(base/entry["path"])
        assert child["clip_id"]==row["clip_id"] and child["source_id"]==row["source_id"]
        assert child["feature_records"][0]==clean[row["clip_id"]]
        assert len(child["feature_records"])==3
        effect_rows.extend(child["effects"])
        for j,item in enumerate(child["feature_records"]):
            f=item["features"];spec=f["spec"];sh=hashlib.sha256(json.dumps(spec,sort_keys=True).encode()).hexdigest()
            assert sh==f["spec_hash"]
            if j==0:assert "corruption" not in spec
            else:
                burst=protocol["raw_bursts"][j-1]
                assert item["condition"]==burst["name"]
                c=spec["corruption"]
                assert c["name"]==burst["name"] and c["realization_seed"]==burst["seed"] and c["active_bins"]==burst["active_bins"]
                assert f["corruption"]==c
            identity={"spec":sh,"video":row["video_sha256"],"audio":row["audio_sha256"],"scope":"segments_and_offline_global"}
            key=hashlib.sha256(json.dumps(identity,sort_keys=True).encode()).hexdigest()
            path=ROOT/".cache/features"/(key+".npz")
            assert path.resolve()==(ROOT/f["cache_path"]).resolve()
            digest=sha256(path);assert digest==item["cache_sha256"]
            with np.load(path,allow_pickle=False) as saved:
                meta=json.loads(str(saved["metadata"]))
                assert meta["spec"]==spec and meta["spec_hash"]==sh and meta["clip_id"]==row["clip_id"]
                assert meta=={k:v for k,v in f.items() if k not in {"cache_hit","cache_path","corruption","availability_note"}}
                assert all(np.isfinite(saved[name]).all() for name in saved.files if name!="metadata")
                assert saved["audio_scores"].shape==saved["visual_scores"].shape==(10,25)
            caches[key]={"path":path.relative_to(ROOT).as_posix(),"sha256":digest}
            feature_count+=1
        for trajectory in child["trajectories"].values():
            assert all(np.isfinite(np.asarray(value)).all() for value in trajectory.values())
        if (index+1)%100==0:print(json.dumps({"checked_clips":index+1}),flush=True)
    assert read(base/"metrics.json")["per_clip_condition"]==effect_rows
    assert feature_count==len(caches)==1017
    global_check=read(ROOT/"results/processed/artifact_integrity.json")
    assert not global_check["errors"] and not global_check["unmanifested_runs"]
    manifest=[json.loads(x) for x in (ROOT/"results/manifest.jsonl").read_text(encoding="utf-8").splitlines()]
    m=[v for v in manifest if v["run_id"]==args.run_id][-1]
    assert m["run_sha256"]==sha256(base/"run.json") and m["status"]=="completed"
    catalog=ROOT/"results/processed/mechanism"/(args.run_id+"-cache-catalog.json")
    write_json(catalog,{"run_id":args.run_id,"caches":caches})
    output=ROOT/"results/processed/mechanism"/(args.run_id+"-integrity.json")
    result={"run_id":args.run_id,"status":"passed","recorded_utc":dt.datetime.now(dt.timezone.utc).isoformat(),
            "run_sha256":sha256(base/"run.json"),"source_archive_sha256":sha256(base/"source.zip"),
            "protocol_sha256":config["protocol_sha256"],"clips":339,"unique_sources":339,
            "child_files_verified":count,"feature_records_original_hash_and_payload_verified":feature_count,
            "clean_feature_records_identical_to_parent":339,"distinct_cache_files":len(caches),
            "cache_catalog":catalog.relative_to(ROOT).as_posix(),"cache_catalog_sha256":sha256(catalog),
            "all_source_population_protocol_scalars_unchanged":True,
            "aggregate_effect_rows_equal_child_outputs":True,"quality_values_displayed":False,
            "global_integrity_sha256":sha256(ROOT/"results/processed/artifact_integrity.json"),
            "audit_source_sha256":sha256(__file__),
            "scope":"Controlled joint threshold trajectories with fixed candidates from clean global inputs and no verifier; not deployment task performance."}
    write_json(output,result);print(json.dumps(result),flush=True)

if __name__=="__main__":main()
