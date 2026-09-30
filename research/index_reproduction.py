"""Index all terminal runs and current result artifacts without repeating experiments."""
import datetime as dt
import hashlib
import json
from pathlib import Path
from research.artifacts import ROOT,sha256,write_json

def read(path):return json.loads(path.read_text(encoding="utf-8-sig"))
def portable(args):
    result=[]
    for arg in args:
        text=str(arg).replace(chr(92),"/")
        prefix=ROOT.as_posix()+"/"
        result.append(text[len(prefix):] if text.lower().startswith(prefix.lower()) else str(arg))
    if result and result[0].startswith("research/") and result[0].endswith(".py"):
        module=result[0][:-3].replace("/",".")
        return [".venv/Scripts/python.exe","-m",module,*result[1:]]
    return result

def main():
    old_path=ROOT/"results/processed/reproduction-index-20260930.json";old=read(old_path)
    output=ROOT/"results/processed/reproduction-index-final-20260930.json"
    if output.exists():raise FileExistsError("Preserve the previous index; do not overwrite")
    manifest_path=ROOT/"results/manifest.jsonl"
    latest={v["run_id"]:v for v in map(json.loads,manifest_path.read_text(encoding="utf-8").splitlines())}
    terminal={}
    for run_id,entry in sorted(latest.items()):
        directory=ROOT/"results"/entry["path"];record=read(directory/"run.json")
        if sha256(directory/"run.json")!=entry["run_sha256"] or record["status"]!=entry["status"]:
            raise ValueError("Terminal identity differs: "+run_id)
        if record["status"]=="running":raise ValueError("Cannot finalize a live inference index")
        snapshot=record.get("source_snapshot")
        if snapshot and sha256(directory/"source.zip")!=snapshot["archive_sha256"]:
            raise ValueError("Source archive changed")
        cmd=portable(record["command"])
        if cmd[:2]!=[".venv/Scripts/python.exe","-m"] or not (ROOT/Path(*cmd[2].split(".")).with_suffix(".py")).is_file():
            raise ValueError("No existing portable module for "+run_id)
        terminal[run_id]={"run_id":run_id,"kind":record["kind"],"status":record["status"],
            "run_json":(directory/"run.json").relative_to(ROOT).as_posix(),"run_sha256":sha256(directory/"run.json"),
            "recorded_command":record["command"],"portable_historical_command":cmd,
            "n_clips":len(record["dataset_population"]),"seed":record["seed"],
            "runtime_seconds":record.get("runtime_seconds"),"source_commit":record["environment"]["git"],
            "source_archive_sha256":snapshot["archive_sha256"] if snapshot else None,
            "output_sha256":record.get("output_sha256",{}),
            "resolved_config_location":"run.json/config",
            "config_canonical_json_sha256":hashlib.sha256(json.dumps(record["config"],sort_keys=True,allow_nan=False).encode()).hexdigest(),
            "environment_location":"run.json/environment","checkpoints_location":"run.json/checkpoints",
            "population_location":"run.json/dataset_population",
            "recovery_warning":"Historical invocation, not authorization to rerun. Preserve failed/resumed producers; use a separate restored analysis/replication workspace.",
            "legacy_output_hash_limit":not bool(record.get("output_sha256"))}
    roles={name:v["run_id"] for name,v in old["completed_runs"].items()}
    roles.update(frozen_mechanism="mechanism-confirmation-20260930T094714994684",
                 a2_factors="ablations-a2-20260930T102233573699",
                 historical_release_test="a0-release-evaluation-20260930T104126931727",
                 historical_fixed_test="a0-fixed-reexport-20260930T105259579571")
    for name,entry in old["completed_runs"].items():
        current=terminal[entry["run_id"]]
        if entry["run_sha256"]!=current["run_sha256"] or entry["source_archive_sha256"]!=current["source_archive_sha256"]:
            raise ValueError("Earlier reproduction entry changed")
    for item in old["completed_queues"].values():
        if sha256(ROOT/item["path"])!=item["sha256"]:raise ValueError("Completed queue changed")
    reviews=[
        "confirmation-review-20260928.json","confirmation-failure-review-20260928.json",
        "test-review-20260930.json","test-failure-review-20260930.json",
        "streaming-review-20260930.json","continuous-failure-review-20260930.json",
        "ave-review-20260930.json","languagebind-review-20260930.json",
        "frozen-mechanism-review-20260930.json","a2-ablation-review-20260930.json",
        "historical-baseline-review-20260930.json","final-evidence-review-20260930.json",
        "literature-review-20260930.json","environment-rebuild-review-20260930.json",
        "method-schematics-review-20260930.json"]
    reviewed={f"results/processed/{name}":sha256(ROOT/"results/processed"/name) for name in reviews}
    locks={name:sha256(ROOT/name) for name in old["locks_and_populations_sha256"]}
    if locks!=old["locks_and_populations_sha256"]:raise ValueError("An indexed input lock changed")
    for path in (ROOT/"configs").glob("*protocol*json"):locks[path.relative_to(ROOT).as_posix()]=sha256(path)
    artifacts={}
    for directory in ("results/tables","results/figures"):
        for path in sorted((ROOT/directory).rglob("*")):
            if path.is_file() and path.suffix in {".json",".csv",".tsv",".md",".png",".pdf",".svg"}:
                artifacts[path.relative_to(ROOT).as_posix()]={"sha256":sha256(path),"bytes":path.stat().st_size}
    global_path=ROOT/"results/processed/artifact_integrity.json";integrity=read(global_path)
    if integrity["errors"] or integrity["unmanifested_runs"] or integrity["terminal_records"]!=len(terminal):
        raise ValueError("Global terminal gate differs")
    result={"recorded_utc":dt.datetime.now(dt.timezone.utc).isoformat(),
        "status":"complete scientific run index; final archive/restoration receipts remain detached",
        "earlier_index_sha256":sha256(old_path),"manifest_sha256":sha256(manifest_path),
        "global_integrity_sha256":sha256(global_path),"generator_sha256":sha256(__file__),
        "completed_runs":{k:terminal[v] for k,v in roles.items()},"terminal_runs":terminal,
        "completed_queues":old["completed_queues"],"locks_and_populations_sha256":locks,
        "review_sha256":reviewed,"derived_artifacts":artifacts,
        "limits":["No encoder/statistical rerun occurred while indexing",
                  "Legacy output hashes remain absent where recorded",
                  "Runtime and timing scopes differ by run; do not sum as controlled GPU cost",
                  "Historical commands may resume old runs; follow the guide in a separate replica",
                  "Use per-run source.zip for historical code; current exact bytes for frozen final comparisons",
                  "Archive does not embed installed environments or grant media redistribution rights"]}
    write_json(output,result)
    print(json.dumps({"index":str(output),"terminal_runs":len(terminal),"curated_completed_runs":len(roles),
                      "completed_queues":len(old["completed_queues"]),"review_files":len(reviewed),"derived_artifacts":len(artifacts)}),flush=True)

if __name__=="__main__":main()
