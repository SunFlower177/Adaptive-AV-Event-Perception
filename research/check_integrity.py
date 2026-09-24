"""Validate terminal experiment identities and separately enumerate live runs."""
import json
import psutil
from research.artifacts import ROOT,sha256,write_json

def main():
    manifest=[json.loads(line) for line in (ROOT/"results/manifest.jsonl").read_text(encoding="utf-8").splitlines()]
    latest={entry["run_id"]:entry for entry in manifest}
    errors=[];verified=[];legacy=[];active=[]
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
    result={"terminal_records":len(verified),"errors":errors,"unmanifested_runs":active,
            "legacy_runs_without_output_hashes":legacy,
            "legacy_limit":"Terminal record and available source archive checked; old output contents lack recorded hashes"}
    write_json(ROOT/"results/processed/artifact_integrity.json",result)
    print(json.dumps({"terminal_records":len(verified),"errors":errors,"unmanifested_runs":active,
                      "legacy_without_output_hashes":len(legacy)}),flush=True)
    if errors:raise SystemExit(2)

if __name__=="__main__":main()
