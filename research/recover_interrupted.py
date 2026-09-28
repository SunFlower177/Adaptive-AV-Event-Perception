"""Seal a demonstrably orphaned matrix run without inventing its finish time."""
import argparse,datetime as dt,json,shutil
from pathlib import Path
import psutil
from research.artifacts import ROOT,sha256,write_json,append_manifest
from research.sweep_resume import validate_cell_index
from research.check_integrity import verify_child_artifacts

def require_missing_pid(record):
    if not isinstance(record.get("process_id"),int):raise ValueError("Missing original PID")
    if psutil.pid_exists(record["process_id"]):raise ValueError("PID still exists; investigate identity before recovery")

def main():
    parser=argparse.ArgumentParser();parser.add_argument("--run-id",required=True)
    parser.add_argument("--queue",type=Path,action="append",default=[])
    args=parser.parse_args()
    if Path(args.run_id).name!=args.run_id:raise ValueError("Expected run ID")
    path=ROOT/"results/raw"/args.run_id
    record=json.loads((path/"run.json").read_text(encoding="utf-8"))
    if record["status"]!="running" or record["kind"]!="frozen_evaluation_matrix":
        raise ValueError("Only an orphaned running frozen matrix is supported")
    require_missing_pid(record)
    queues=[]
    for target in args.queue:
        target=target.resolve()
        if not target.is_relative_to((ROOT/"results/processed/queues").resolve()):raise ValueError("Nonlocal queue")
        queue=json.loads(target.read_text(encoding="utf-8"))
        if queue["status"] not in {"waiting","running"}:raise ValueError("Queue is already terminal")
        require_missing_pid(queue)
        if queue.get("stages"):raise ValueError("Nonempty queue needs individual child-run review")
        queues.append((target,queue))
    progress=json.loads((path/"progress.json").read_text(encoding="utf-8"))
    completed=validate_cell_index(progress,record["config"]["trials"],record["config"]["cells"])
    checked,errors=verify_child_artifacts(path,{"trial_artifacts":progress["trial_artifacts"]})
    encoded=json.loads((path/"encoded_cells.json").read_text(encoding="utf-8"))
    more,issues=verify_child_artifacts(path,encoded);checked+=more;errors+=issues
    if errors:raise ValueError(errors)
    if sha256(path/"source.zip")!=record["source_snapshot"]["archive_sha256"]:raise ValueError("Source archive changed")
    features=json.loads((path/"feature_records.json").read_text(encoding="utf-8"))
    expected={(c,r["clip_id"]) for c in completed for r in record["dataset_population"]}
    if {(r["cell_id"],r["clip_id"]) for r in features}!=expected or len(features)!=len(expected):
        raise ValueError("Incomplete completed-cache index")
    for item in features:
        cache=(ROOT/item["features"]["cache_path"].replace("\\","/")).resolve()
        if not cache.is_relative_to((ROOT/".cache/features").resolve()) or sha256(cache)!=item["cache_sha256"]:
            raise ValueError("Completed cache identity changed")
    stamp=dt.datetime.now(dt.timezone.utc)
    recovery=ROOT/"results/processed/resumption"/("orphan-"+stamp.strftime("%Y%m%dT%H%M%S%f"))
    recovery.mkdir(parents=True,exist_ok=False)
    originals={}
    for source in [path/"run.json",*[p for p,_ in queues]]:
        target=recovery/(source.parent.name+"-"+source.name)
        shutil.copy2(source,target);originals[source.relative_to(ROOT).as_posix()]={"copy":target.relative_to(ROOT).as_posix(),"sha256":sha256(target)}
    # Recheck immediately before mutation; a reused PID must not be treated as dead.
    for item in [record,*[r for _,r in queues]]:require_missing_pid(item)
    reason="Original process ID is absent; producer terminated without a terminal record. Cause and actual stop time unknown."
    record|={"status":"interrupted","finished_utc":stamp.isoformat(),"runtime_seconds":None,
             "error":reason,"recovered_utc":stamp.isoformat(),
             "finished_time_note":"Discovery time, not measured termination time; original runtime unavailable",
             "recovery_original_run_sha256":originals[(path/"run.json").relative_to(ROOT).as_posix()]["sha256"],
             "recovery_completed_cells":len(completed),
             "output_sha256":{p.name:sha256(p) for p in path.iterdir() if p.is_file() and p.name not in {"run.json","source.zip"} and not p.name.endswith(".tmp")}}
    write_json(path/"run.json",record)
    append_manifest({k:record[k] for k in ("run_id","kind","status","runtime_seconds","started_utc","finished_utc")}|
                    {"path":path.relative_to(ROOT/"results").as_posix(),"run_sha256":sha256(path/"run.json")})
    for target,queue in queues:
        queue|={"status":"interrupted","finished_utc":stamp.isoformat(),"error":reason,
                "finished_time_note":"Discovery time; no stages started","original_record_sha256":originals[target.relative_to(ROOT).as_posix()]["sha256"]}
        write_json(target,queue)
    report={"run_id":args.run_id,"discovered_utc":stamp.isoformat(),"completed_cells":len(completed),
            "completed_trial_cells":len(progress["trial_artifacts"]),"verified_child_files":checked,
            "verified_completed_segment_caches":len(features),"original_records":originals,
            "reason":reason,"runtime_seconds":None,"generator_sha256":sha256(ROOT/"research/recover_interrupted.py"),
            "scored_results_changed":False,"encoder_inference":False}
    write_json(recovery/"recovery.json",report)
    print(json.dumps({"report":str(recovery/"recovery.json"),**{k:report[k] for k in ("completed_cells","completed_trial_cells","verified_child_files","verified_completed_segment_caches")}}),flush=True)
if __name__=="__main__":main()
