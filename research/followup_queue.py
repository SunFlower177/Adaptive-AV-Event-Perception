"""Sequential recorded follow-ups after a named experiment completes successfully."""
from __future__ import annotations
import argparse,datetime as dt,json,os,subprocess,sys,time
from pathlib import Path
import psutil
from research.artifacts import ROOT,sha256,write_json

ALLOWED_MODULES={"research.report_sweep","research.report_robust_selection","research.reliability_audit","research.causal_sweep",
                 "research.run_continuous","research.languagebind_smoke","research.check_integrity",
                 "research.report_matrix","research.report_shift_boundaries","research.causal_matrix","research.report_causal_matrix",
                 "research.compare_saved_predictions","research.diagnose_run","research.audit_detection_stages",
                 "research.audit_verification_modes","research.trace_verification","research.stream_ablations"}

def validate_stage(stage):
    if stage["module"] not in ALLOWED_MODULES:raise ValueError("Unsupported queued research module")
    if not all(isinstance(arg,str) for arg in stage["args"]):raise ValueError("Arguments must be strings")
    if stage["expectation"] not in ("completed_run","command_success"):
        raise ValueError("Unknown completion expectation")
    return [sys.executable,"-m",stage["module"],*stage["args"]]

def resolve_stage(stage,previous_runs):
    resolved=dict(stage);resolved["args"]=list(stage["args"])
    if "{previous_run_id}" in resolved["args"]:
        if len(previous_runs)!=1:raise ValueError("Previous stage must have exactly one completed run")
        resolved["args"]=[previous_runs[0]["run_id"] if arg=="{previous_run_id}" else arg for arg in resolved["args"]]
    return resolved

def completed_new_runs(before,after,module):
    found=[]
    for path in sorted(set(after)-set(before)):
        record=json.loads(path.read_text(encoding="utf-8"))
        command=record["command"][0].replace("\\","/")
        if not command.endswith(module.replace(".","/")+".py"):
            continue
        if record["status"]!="completed":raise RuntimeError("Queued stage left a non-completed run: "+record["run_id"])
        for name in ("metrics.json","predictions.json","diagnostics.json"):
            target=path.parent/name
            if not target.is_file() or record.get("output_sha256",{}).get(name)!=sha256(target):
                raise RuntimeError("Queued output missing or identity changed: "+str(target))
        found.append({"run_id":record["run_id"],"run_sha256":sha256(path)})
    if not found:raise RuntimeError("No completed artifact record from queued stage")
    return found

def main():
    parser=argparse.ArgumentParser();parser.add_argument("--spec",type=Path,required=True)
    args=parser.parse_args()
    spec=json.loads(args.spec.read_text(encoding="utf-8"))
    for stage in spec["stages"]:validate_stage(stage)
    parent=ROOT/"results/raw"/spec["wait_for_run"]/"run.json"
    if not parent.is_file():raise ValueError("The prerequisite experiment must already exist")
    stamp=dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%S%f")
    path=ROOT/"results/processed/queues"/("queue-"+stamp+".json")
    record={"status":"waiting","spec":spec,"spec_sha256":sha256(args.spec),"process_id":os.getpid(),
            "started_utc":dt.datetime.now(dt.timezone.utc).isoformat(),"stages":[]}
    write_json(path,record)
    deadline=time.monotonic()+spec.get("max_wait_hours",12)*3600
    try:
        while True:
            state=json.loads(parent.read_text(encoding="utf-8"))
            if state["status"]=="completed":break
            if state["status"]!="running":raise RuntimeError("Prerequisite did not complete successfully")
            try:
                process=psutil.Process(state["process_id"])
                alive=process.is_running() and str(ROOT).casefold() in " ".join(process.cmdline()).casefold()
            except (psutil.NoSuchProcess,psutil.AccessDenied):alive=False
            if not alive:raise RuntimeError("Prerequisite process is no longer running")
            if time.monotonic()>deadline:raise TimeoutError("Bounded prerequisite wait exceeded")
            time.sleep(15)
        record["parent_run_sha256"]=sha256(parent)
        record["status"]="running";write_json(path,record)
        env=dict(os.environ)|{"OPENBLAS_NUM_THREADS":"1","MKL_NUM_THREADS":"1","OMP_NUM_THREADS":"1"}
        previous_runs=[]
        for index,stage in enumerate(spec["stages"]):
            command=validate_stage(resolve_stage(stage,previous_runs))
            log=ROOT/"results/logs"/("queue-"+stamp+"-"+str(index)+".log")
            log.parent.mkdir(parents=True,exist_ok=True)
            before=list((ROOT/"results/raw").glob("*/run.json"))
            entry={"stage":stage,"command":command,"status":"running","log":log.relative_to(ROOT).as_posix()}
            record["stages"].append(entry);write_json(path,record)
            print(json.dumps({"stage":index,"module":stage["module"],"status":"starting"}),flush=True)
            tick=time.perf_counter()
            with log.open("w",encoding="utf-8") as output:
                process=subprocess.Popen(command,cwd=ROOT,env=env,stdout=output,stderr=subprocess.STDOUT,
                    creationflags=subprocess.CREATE_NO_WINDOW if os.name=="nt" else 0)
                entry["process_id"]=process.pid;write_json(path,record)
                code=process.wait()
            entry|={"returncode":code,"runtime_seconds":time.perf_counter()-tick,"log_sha256":sha256(log)}
            if code!=0:raise RuntimeError("Queued stage failed; inspect "+str(log))
            if stage["expectation"]=="completed_run":
                entry["runs"]=completed_new_runs(before,list((ROOT/"results/raw").glob("*/run.json")),stage["module"])
            previous_runs=entry.get("runs",[])
            entry["status"]="completed";write_json(path,record)
            print(json.dumps({"stage":index,"status":"completed","runtime_seconds":entry["runtime_seconds"]}),flush=True)
        record["status"]="completed"
    except BaseException as exc:
        record["status"]="failed";record["error"]=str(exc)
        if record["stages"] and record["stages"][-1]["status"]=="running":
            record["stages"][-1]["status"]="failed"
        raise
    finally:
        record["finished_utc"]=dt.datetime.now(dt.timezone.utc).isoformat()
        write_json(path,record)

if __name__=="__main__":main()
