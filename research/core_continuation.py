"""Guarded continuation of the required frozen LLP test block after confirmation."""
from __future__ import annotations
import argparse,datetime as dt,json,os,subprocess,sys,time
from contextlib import contextmanager
from pathlib import Path
import psutil
from research.artifacts import ROOT,sha256,write_json
from research.followup_queue import completed_new_runs

def interval_assessment(row):
    if row.get("degenerate_empirical_variance"):return "empirically_degenerate; no population certainty"
    if row["simultaneous_low"]>0:return "resolved increase"
    if row["simultaneous_high"]<0:return "resolved decrease"
    return "unresolved sign"

def validate_queue(record,spec):
    if record.get("spec_sha256")!=spec["prerequisite_spec_sha256"]:
        raise ValueError("Prerequisite queue specification changed")
    if record["spec"]["wait_for_run"]!=spec["confirmation_run"]:
        raise ValueError("Unexpected confirmation prerequisite")
    if record["status"]=="completed":
        if len(record["stages"])!=len(record["spec"]["stages"]) or any(r["status"]!="completed" for r in record["stages"]):
            raise ValueError("Incomplete prerequisite stages")
    elif record["status"] not in {"waiting","running"}:raise RuntimeError("Prerequisite queue failed")
    return record["status"]=="completed"

def alive(record):
    try:
        p=psutil.Process(record["process_id"])
        return p.is_running() and str(ROOT).casefold() in " ".join(p.cmdline()).casefold()
    except (psutil.NoSuchProcess,psutil.AccessDenied):return False

@contextmanager
def exclusive_lock():
    path=ROOT/".cache/core-test-continuation.lock";path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("a+b") as f:
        if not path.stat().st_size:f.write(b"0");f.flush()
        f.seek(0)
        if os.name=="nt":
            import msvcrt
            msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
        else:
            import fcntl
            fcntl.flock(f.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
        try:yield
        finally:
            f.seek(0)
            if os.name=="nt":msvcrt.locking(f.fileno(),msvcrt.LK_UNLCK,1)
            else:fcntl.flock(f.fileno(),fcntl.LOCK_UN)

def check_inputs(spec):
    for name,expected in spec["input_sha256"].items():
        if sha256(ROOT/name)!=expected:raise ValueError("Continuation input changed: "+name)

def review_confirmation(spec):
    path=ROOT/"results/raw"/spec["confirmation_run"]/"run.json"
    parent=json.loads(path.read_text(encoding="utf-8"));cfg=parent["config"]
    if parent["status"]!="completed" or (cfg["dataset"],cfg["split"],cfg["condition_scope"],cfg["backbone"])!=(
        "LLP","confirmation","robust","clip_clap"):raise ValueError("Requires full confirmation")
    if cfg["component_freeze_sha256"]!=spec["input_sha256"]["configs/frozen/components.json"]:
        raise ValueError("Confirmation component identity changed")
    report_path=ROOT/"results/processed/evaluation"/(spec["confirmation_run"]+".json")
    report=json.loads(report_path.read_text(encoding="utf-8"))
    if report["parent_run_sha256"]!=sha256(path) or report["population_filter"] is not None:
        raise ValueError("Wrong confirmation report identity/population")
    if report["n_clips"]!=len(parent["dataset_population"]):raise ValueError("Incomplete report population")
    block=report["simultaneous_primary_family_mean"]
    expected={("A0-segment","A1"),("A0-segment","A2"),("control_static_threshold","A2"),
              ("control_safeguarded_bbse","A2"),(cfg["a3_confirmatory_reference"],"A3")}
    if len(block["contrasts"])!=5 or {(r["reference"],r["candidate"]) for r in block["contrasts"]}!=expected:
        raise ValueError("Missing predeclared contrasts")
    contrasts=[r|{"interval_assessment":interval_assessment(r)} for r in block["contrasts"]]
    return {"parent_run":spec["confirmation_run"],"report_path":report_path.relative_to(ROOT).as_posix(),
        "report_sha256":sha256(report_path),"primary_contrasts":contrasts,
        "clean_contrasts":[r for r in report["paired_comparisons"] if r["metric"]=="avg_type" and r["family"]=="clean"],
        "supported_method":None,
        "decision":"Proceed with the independent frozen test replication irrespective of sign; no model or scalar revision",
        "limits":"Interval sign is not automatic scientific support; clean tradeoffs, static/recovery controls and transfer remain required"}

def matching_test_runs(spec):
    output=[]
    for path in (ROOT/"results/raw").glob("*/run.json"):
        record=json.loads(path.read_text(encoding="utf-8"));cfg=record.get("config",{})
        if record.get("kind")!="frozen_evaluation_matrix":continue
        if (cfg.get("dataset"),cfg.get("split"),cfg.get("backbone"),cfg.get("condition_scope"))!=("LLP","test","clip_clap","robust"):continue
        if cfg.get("component_freeze_sha256")!=spec["input_sha256"]["configs/frozen/components.json"]:continue
        if cfg.get("population_file_sha256")!=spec["input_sha256"]["configs/llp_test_annotation_valid.json"]:continue
        output.append(record)
    return output

def main():
    parser=argparse.ArgumentParser();parser.add_argument("--spec",type=Path,required=True);args=parser.parse_args()
    spec=json.loads(args.spec.read_text(encoding="utf-8"));check_inputs(spec)
    with exclusive_lock():
        stamp=dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%S%f")
        target=ROOT/"results/processed/queues"/("core-test-"+stamp+".json")
        journal={"status":"waiting","process_id":os.getpid(),"spec":spec,"spec_sha256":sha256(args.spec),
            "generator_sha256":sha256(ROOT/"research/core_continuation.py"),"stages":[],
            "started_utc":dt.datetime.now(dt.timezone.utc).isoformat()}
        write_json(target,journal)
        env=dict(os.environ)|{"OPENBLAS_NUM_THREADS":"1","MKL_NUM_THREADS":"1","OMP_NUM_THREADS":"1"}
        def execute(module,args,experiment=False):
            before=list((ROOT/"results/raw").glob("*/run.json"))
            command=[sys.executable,"-m",module,*args]
            log=ROOT/"results/logs"/("core-test-"+stamp+"-"+str(len(journal["stages"]))+".log")
            entry={"module":module,"command":command,"status":"running","log":log.relative_to(ROOT).as_posix()}
            journal["stages"].append(entry);write_json(target,journal)
            with log.open("w",encoding="utf-8") as f:
                child=subprocess.Popen(command,cwd=ROOT,env=env,stdout=f,stderr=subprocess.STDOUT,
                    creationflags=subprocess.CREATE_NO_WINDOW if os.name=="nt" else 0)
                entry["process_id"]=child.pid;write_json(target,journal);code=child.wait()
            entry|={"returncode":code,"log_sha256":sha256(log)}
            if code:raise RuntimeError("Stage failed; preserved log "+str(log))
            runs=completed_new_runs(before,list((ROOT/"results/raw").glob("*/run.json")),module) if experiment else []
            if experiment and len(runs)!=1:raise ValueError("Expected exactly one new completed experiment")
            entry|={"status":"completed","runs":runs};write_json(target,journal)
            return runs[0]["run_id"] if runs else None
        try:
            deadline=time.monotonic()+spec["max_wait_hours"]*3600
            while True:
                prior=json.loads((ROOT/spec["prerequisite_queue"]).read_text(encoding="utf-8"))
                if validate_queue(prior,spec):break
                if not alive(prior):raise RuntimeError("Prerequisite queue is no longer alive")
                if time.monotonic()>deadline:raise TimeoutError("Prerequisite wait exceeded")
                time.sleep(15)
            check_inputs(spec);journal["confirmation_review"]=review_confirmation(spec)
            journal["prerequisite_queue_sha256"]=sha256(ROOT/spec["prerequisite_queue"])
            journal["status"]="running";write_json(target,journal)
            execute("research.check_integrity",[])
            matches=matching_test_runs(spec)
            running=[r for r in matches if r["status"]=="running"]
            if len(running)>1:raise ValueError("Multiple matching live tests; do not duplicate")
            if running:
                while True:
                    path=ROOT/"results/raw"/running[0]["run_id"]/"run.json"
                    record=json.loads(path.read_text(encoding="utf-8"))
                    if record["status"]!="running":break
                    if not alive(record):raise RuntimeError("Matching test has an orphaned running record")
                    time.sleep(15)
                matches=matching_test_runs(spec)
            complete=[r for r in matches if r["status"]=="completed"]
            if len(complete)>1:raise ValueError("Multiple complete matching tests require provenance review")
            base=["--component-freeze","configs/frozen/components.json","--split","test","--population",
                  "configs/llp_test_annotation_valid.json","--condition-scope","robust"]
            if complete:
                test_id=complete[0]["run_id"];journal["reused_complete_test"]=test_id
            else:
                stopped=[r for r in matches if r["status"] in {"failed","interrupted","paused_by_user"}]
                if stopped:
                    last=max(stopped,key=lambda r:r["run_id"]);base+=["--resume-from",last["run_id"]]
                execute("research.evaluate_matrix",base+["--check-only"])
                test_id=execute("research.evaluate_matrix",base,True)
            journal["test_run"]=test_id;write_json(target,journal)
            execute("research.report_matrix",["--run-id",test_id])
            execute("research.report_matrix",["--run-id",test_id,"--population-filter","configs/llp_test_annotation_valid_duration985.json"])
            execute("research.report_shift_boundaries",["--run-id",test_id,"--trials","A0-segment","A1","A2","A3","--reference","A0-segment"])
            execute("research.reliability_audit",["--sweep-run",test_id,"--trial-id","A1"])
            causal_matches=[]
            for path in (ROOT/"results/raw").glob("*/run.json"):
                record=json.loads(path.read_text(encoding="utf-8"));cfg=record.get("config",{})
                if record.get("kind")=="frozen_causal_matrix" and cfg.get("parent_run")==test_id:
                    causal_matches.append(record)
            if len(causal_matches)>1:raise ValueError("Multiple test causal histories require provenance review")
            if causal_matches and causal_matches[0]["status"]=="completed":
                causal_id=causal_matches[0]["run_id"]
            else:
                causal_args=["--parent-run",test_id,"--causal-freeze","configs/frozen/causal.json"]
                if causal_matches:
                    old=causal_matches[0]
                    if old["status"]=="running":raise RuntimeError("Existing causal test is active; no duplicate launch")
                    causal_args+=["--resume-from",old["run_id"]]
                execute("research.causal_matrix",causal_args+["--check-only"])
                causal_id=execute("research.causal_matrix",causal_args,True)
            journal["causal_test_run"]=causal_id;write_json(target,journal)
            execute("research.report_causal_matrix",["--run-id",causal_id])
            execute("research.check_integrity",[])
            journal["status"]="completed"
            journal["next_task"]="Review full frozen test evidence, then raw continuous smoke and declared 8-run confirmation protocol; no automatic retuning"
        except BaseException as exc:
            journal["status"]="failed";journal["error"]=str(exc)
            if journal["stages"] and journal["stages"][-1]["status"]=="running":journal["stages"][-1]["status"]="failed"
            raise
        finally:
            journal["finished_utc"]=dt.datetime.now(dt.timezone.utc).isoformat();write_json(target,journal)
if __name__=="__main__":main()
