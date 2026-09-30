"""Full saved-artifact gate for the frozen LanguageBind comparison; no inference."""
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import zipfile
import numpy as np
from research.artifacts import ROOT, sha256, write_json
from research.check_integrity import verify_child_artifacts

def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))

def digest_object(value):
    return hashlib.sha256((json.dumps(value, indent=2, sort_keys=True, allow_nan=False)+"\n").replace("\n",os.linesep).encode()).hexdigest()

def main():
    run_id="matrix-llp-confirmation-20260930T082344905904"
    base=ROOT/"results/raw"/run_id
    r=read(base/"run.json"); protocol_path=ROOT/"configs/languagebind_confirmation_protocol_20260930.json"
    protocol=read(protocol_path); amendment=read(ROOT/"configs/languagebind_sharing_compatibility_20260930.json")
    assert r["status"]=="completed"
    assert sha256(protocol_path)==amendment["original_protocol_sha256"]
    for name,digest in (protocol["input_sha256"]|amendment["new_source_sha256"]).items():
        assert sha256(ROOT/name)==digest, name
        assert r["source_snapshot"]["files"][name]==digest, name
    assert r["config"]["cells"]==protocol["conditions"]
    assert r["config"]["trials"]==protocol["resolved_trials"]
    population=r["dataset_population"]; ids=read(ROOT/protocol["population"])
    assert len(population)==len(ids)==protocol["n_clips"]==339
    assert [v["clip_id"] for v in population]==ids
    assert len({v["source_id"] for v in population})==339
    rows={v["clip_id"]:v for v in population}
    for row in population:
        for kind in ("audio","video"):
            assert sha256(ROOT/row[kind])==row[kind+"_sha256"]
    assert sha256(base/"source.zip")==r["source_snapshot"]["archive_sha256"]
    with zipfile.ZipFile(base/"source.zip") as z:
        for name,digest in r["source_snapshot"]["files"].items():
            assert hashlib.sha256(z.read(name)).hexdigest()==digest, name
    for name,digest in r["output_sha256"].items():
        assert sha256(base/name)==digest, name
    pred=read(base/"predictions.json"); prog=read(base/"progress.json"); features=read(base/"feature_records.json")
    trial_count,errors=verify_child_artifacts(base,pred)
    assert trial_count==12 and not errors
    encoded_count,errors=verify_child_artifacts(base,read(base/"encoded_cells.json"))
    assert encoded_count==4 and not errors
    assert prog["completed_cells"]==3 and len(pred["trial_artifacts"])==6 and len(features)==1017
    cell2=read(ROOT/"results/processed/languagebind-cell2-integrity-20260930.json")
    assert digest_object({"completed_cells":2,"trial_artifacts":prog["trial_artifacts"][:4],"cell_metrics":prog["cell_metrics"][:4]})==cell2["progress_sha256"]
    assert digest_object(features[:678])==cell2["feature_records_sha256"]
    old_path=ROOT/cell2["cache_catalog"]
    assert sha256(old_path)==cell2["cache_catalog_sha256"]
    old=read(old_path)["caches"]; catalog={}; new_checked=0; interval_refs=0
    seen=set()
    for index,item in enumerate(features):
        key=(item["cell_id"],item["clip_id"])
        assert key not in seen;seen.add(key)
        row=rows[item["clip_id"]]; f=item["features"]; spec=f["spec"]
        sh=hashlib.sha256(json.dumps(spec,sort_keys=True).encode()).hexdigest()
        assert sh==f["spec_hash"]
        condition=next(c for c in protocol["conditions"] if c["cell_id"]==item["cell_id"])
        if condition["corruption"]["name"]=="clean":
            assert "corruption" not in spec
        else:
            assert spec["corruption"]==condition["corruption"]
            assert f["corruption"]==condition["corruption"]
            assert f["availability_note"]=="Only known sensor dropout/absence or filled shift boundaries are flagged"
        def check(scope, original=None, recorded_metadata=None):
            nonlocal new_checked
            identity={"spec":sh,"video":row["video_sha256"],"audio":row["audio_sha256"],"scope":scope}
            key=hashlib.sha256(json.dumps(identity,sort_keys=True).encode()).hexdigest()
            path=ROOT/".cache/features"/(key+".npz")
            digest=sha256(path)
            if original:assert digest==original
            if key in old:assert digest==old[key]["sha256"]
            if key not in catalog:
                if key not in old:
                    with np.load(path,allow_pickle=False) as saved:
                        metadata=json.loads(str(saved["metadata"]))
                        assert all(np.isfinite(saved[name]).all() for name in saved.files if name!="metadata")
                        assert all(name in saved.files for name in ("audio_scores","visual_scores"))
                        if isinstance(scope,str):
                            assert metadata["spec"]==spec and metadata["spec_hash"]==sh
                            assert metadata["clip_id"]==row["clip_id"]
                        else:
                            start,end=scope["refinement"]
                            assert metadata["start"]==start and metadata["end"]==end
                            assert metadata["scope"]=="offline_refinement"
                            assert start < metadata["observed_audio_end"] <= end+1e-9
                            assert start <= metadata["observed_visual_end"] < end+1e-9
                        if recorded_metadata:
                            assert metadata=={k:v for k,v in recorded_metadata.items() if k not in {"cache_hit","cache_path","corruption","availability_note"}}
                    new_checked+=1
                catalog[key]={"path":path.relative_to(ROOT).as_posix(),"sha256":digest,"original_writer_hash_available":bool(original)}
            return path
        path=check("segments_and_offline_global",item["cache_sha256"],f)
        assert path.resolve()==(ROOT/f["cache_path"]).resolve()
        for interval in item["intervals"]:
            check({"refinement":[int(interval["start"]),int(interval["end"])]},recorded_metadata=interval["metadata"])
            interval_refs+=1
        if (index+1)%200==0:print(json.dumps({"feature_records_checked":index+1}),flush=True)
    assert set(old)<=set(catalog) and len(old)==11799
    for cell in protocol["conditions"]:
        assert {clip for c,clip in seen if c==cell["cell_id"]}==set(ids)
    receipt=read(ROOT/"results/processed/languagebind-confirmation-resume-20260930-launch.json")
    assert receipt["status"]=="completed" and receipt["exit_code"]==0
    assert sha256(ROOT/receipt["log"])==receipt["log_sha256"]
    global_integrity=read(ROOT/"results/processed/artifact_integrity.json")
    assert not global_integrity["errors"] and not global_integrity["unmanifested_runs"]
    manifest=[json.loads(line) for line in (ROOT/"results/manifest.jsonl").read_text().splitlines()]
    entry=[x for x in manifest if x["run_id"]==run_id][-1]
    assert entry["status"]=="completed" and entry["run_sha256"]==sha256(base/"run.json")
    now=dt.datetime.now(dt.timezone.utc).isoformat()
    catalog_path=ROOT/"results/processed/languagebind-confirmation-cache-catalog-20260930.json"
    write_json(catalog_path,{"run_id":run_id,"recorded_utc":now,"caches":catalog})
    review={"run_id":run_id,"status":"passed","recorded_utc":now,"run_sha256":sha256(base/"run.json"),
            "source_archive_sha256":sha256(base/"source.zip"),"protocol_sha256":sha256(protocol_path),
            "clips":339,"unique_sources":339,"cells":3,"trial_results":6,"trial_files_verified":trial_count,
            "successor_encoded_files_verified":encoded_count,"parent_clean_encoded_files_preserved":2,
            "segment_records_original_hash_verified":len(features),"interval_references_verified":interval_refs,
            "distinct_cache_files_verified":len(catalog),"previous_cache_files_unchanged":len(old),
            "new_cache_finite_identity_metadata_checks":new_checked,"first_two_cells_unchanged":True,
            "cache_catalog":catalog_path.relative_to(ROOT).as_posix(),"cache_catalog_sha256":sha256(catalog_path),
            "global_integrity_sha256":sha256(ROOT/"results/processed/artifact_integrity.json"),
            "audit_source_sha256":sha256(Path(__file__)),"quality_values_displayed":False,
            "prior_quality_exposure":receipt["quality_gate_deviation"],
            "interval_hash_limit":"Interval digests recorded now and identity/finite/metadata checks do not retroactively supply original writer hashes."}
    write_json(ROOT/"results/processed/languagebind-confirmation-integrity-20260930.json",review)
    print(json.dumps(review),flush=True)

if __name__=="__main__":main()
