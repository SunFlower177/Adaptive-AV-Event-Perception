"""Validate terminal experiment identities and separately enumerate live runs."""
import json
import psutil
from research.artifacts import ROOT,sha256,write_json

def verify_child_artifacts(run_path,predictions):
    """Check explicitly indexed trial/stream files, including safe relative paths."""
    errors=[];checked=0
    groups=[(predictions.get("trial_artifacts",[]),("metrics","predictions")),
            (predictions.get("stream_artifacts",[]),(None,)),
            (predictions.get("clip_artifacts",[]),(None,))]
    for entries,kinds in groups:
        for entry in entries:
            for kind in kinds:
                name=entry["path"] if kind is None else entry[kind+"_path"]
                digest=entry["sha256"] if kind is None else entry[kind+"_sha256"]
                target=(run_path/name).resolve()
                if not target.is_relative_to(run_path.resolve()):
                    errors.append("child artifact escapes run directory: "+name)
                elif not target.is_file() or sha256(target)!=digest:
                    errors.append("child artifact identity mismatch: "+name)
                else:checked+=1
    return checked,errors

def main():
    manifest=[json.loads(line) for line in (ROOT/"results/manifest.jsonl").read_text(encoding="utf-8").splitlines()]
    latest={entry["run_id"]:entry for entry in manifest}
    errors=[];verified=[];legacy=[];active=[];child_files=0
    for run_id,entry in latest.items():
        path=ROOT/"results"/entry["path"]
        if sha256(path/"run.json")!=entry["run_sha256"]:
            errors.append({"run_id":run_id,"error":"terminal record identity mismatch"});continue
        record=json.loads((path/"run.json").read_text(encoding="utf-8"))
        if record["status"]!=entry["status"]:errors.append({"run_id":run_id,"error":"status mismatch"})
        if record["status"]=="completed":
            for name in ("metrics.json","predictions.json","diagnostics.json"):
                if not (path/name).is_file():errors.append({"run_id":run_id,"error":"missing "+name})
        for name,digest in record.get("output_sha256",{}).items():
            if not (path/name).is_file() or sha256(path/name)!=digest:
                errors.append({"run_id":run_id,"error":"output identity mismatch: "+name})
        if record["status"] in {"completed","paused_by_user"} and (path/"predictions.json").is_file():
            predictions=json.loads((path/"predictions.json").read_text(encoding="utf-8"))
            if isinstance(predictions,dict):
                count,child_errors=verify_child_artifacts(path,predictions)
                child_files+=count
                errors.extend({"run_id":run_id,"error":message} for message in child_errors)
        if record["status"] in {"completed","paused_by_user"} and (path/"diagnostics.json").is_file():
            details=json.loads((path/"diagnostics.json").read_text(encoding="utf-8"))
            if isinstance(details,dict) and details.get("clip_artifacts"):
                count,child_errors=verify_child_artifacts(path,{"clip_artifacts":details["clip_artifacts"]})
                child_files+=count
                errors.extend({"run_id":run_id,"error":message} for message in child_errors)
        if record["status"] in {"failed","interrupted","paused_by_user"} and not (path/"predictions.json").is_file() and (path/"progress.json").is_file():
            progress=json.loads((path/"progress.json").read_text(encoding="utf-8"))
            count,child_errors=verify_child_artifacts(path,progress);child_files+=count
            errors.extend({"run_id":run_id,"error":message} for message in child_errors)
        if (path/"encoded_cells.json").is_file():
            encoded=json.loads((path/"encoded_cells.json").read_text(encoding="utf-8"))
            count,child_errors=verify_child_artifacts(path,encoded);child_files+=count
            errors.extend({"run_id":run_id,"error":message} for message in child_errors)
        snapshot=record.get("source_snapshot")
        if snapshot and sha256(path/"source.zip")!=snapshot["archive_sha256"]:
            errors.append({"run_id":run_id,"error":"source archive identity mismatch"})
        if not record.get("output_sha256"):legacy.append(run_id)
        verified.append(run_id)
    for path in (ROOT/"results/raw").glob("*/run.json"):
        record=json.loads(path.read_text(encoding="utf-8"))
        if record["run_id"] in latest:continue
        alive=False
        if record.get("process_id"):
            try:
                process=psutil.Process(record["process_id"])
                alive=process.is_running() and str(ROOT).casefold() in " ".join(process.cmdline()).casefold()
            except (psutil.NoSuchProcess,psutil.AccessDenied):pass
        active.append({"run_id":record["run_id"],"status":record["status"],"process_alive_and_workspace":alive})
    result={"terminal_records":len(verified),"checked_child_files":child_files,"errors":errors,"unmanifested_runs":active,
            "legacy_runs_without_output_hashes":legacy,
            "legacy_limit":"Terminal record and available source archive checked; old output contents lack recorded hashes"}
    write_json(ROOT/"results/processed/artifact_integrity.json",result)
    print(json.dumps({"terminal_records":len(verified),"checked_child_files":child_files,"errors":errors,"unmanifested_runs":active,
                      "legacy_without_output_hashes":len(legacy)}),flush=True)
    if errors:raise SystemExit(2)

if __name__=="__main__":main()
