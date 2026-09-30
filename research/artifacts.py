"""Small, explicit experiment records. Benchmark runners must use RunRecord."""
from __future__ import annotations
import contextlib
import datetime as dt
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import time
import traceback
import zipfile

ROOT = Path(__file__).resolve().parents[1]

def sha256(path: str | Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()

def write_json(path: str | Path, value) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")
    # Windows readers/scanners may briefly deny replacement of an existing file.
    # Keep the old snapshot intact and leave the complete temporary on exhaustion.
    delays = (0.01, 0.05, 0.1, 0.25, 0.5)
    for attempt in range(len(delays) + 1):
        try:
            os.replace(temporary, path)
            break
        except PermissionError as exc:
            if getattr(exc, "winerror", None) not in {5, 32, 33} or attempt == len(delays):
                raise
            time.sleep(delays[attempt])

def command_output(args: list[str]) -> dict:
    try:
        result = subprocess.run(args, cwd=ROOT, text=True, encoding="utf-8",
                                errors="replace", capture_output=True, timeout=30)
        return {"returncode": result.returncode, "stdout": result.stdout.strip(),
                "stderr": result.stderr.strip()}
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {"error": str(exc)}

def environment_summary() -> dict:
    import psutil
    git = ["git", "-c", f"safe.directory={ROOT.as_posix()}"]
    packages = sorted(({"name": d.metadata["Name"], "version": d.version}
                       for d in importlib.metadata.distributions()), key=lambda d: d["name"].lower())
    return {
        "utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "python": sys.version, "executable": sys.executable, "platform": platform.platform(),
        "packages": packages,
        "thread_environment": {key:os.environ.get(key) for key in
            ("OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS","NUMEXPR_NUM_THREADS")},
        "hardware": {"ram_bytes": psutil.virtual_memory().total, "cpu_logical": os.cpu_count(),
                     "disk_free_bytes": shutil.disk_usage(ROOT).free,
                     "gpu": command_output(["nvidia-smi", "--query-gpu=name,driver_version,memory.total",
                                            "--format=csv,noheader"])},
        "git": {"revision": command_output(git + ["rev-parse", "HEAD"]),
                "branch": command_output(git + ["branch", "--show-current"]),
                "status": command_output(git + ["status", "--porcelain"]),
                "diff": command_output(git + ["diff", "--no-ext-diff"])},
    }

def append_manifest(record: dict, root: Path = ROOT / "results") -> None:
    # One runner owns writes. An append is a single OS write; no shared GPU jobs.
    root.mkdir(parents=True, exist_ok=True)
    payload = (json.dumps(record, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")
    descriptor = os.open(root / "manifest.jsonl", os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o644)
    try:
        if os.write(descriptor, payload) != len(payload):
            raise OSError("Incomplete manifest append")
    finally:
        os.close(descriptor)

class TeeStream:
    """Preserve each run's console output even when a shell log is reused."""
    def __init__(self,original,record):
        self.original,self.record=original,record
    def write(self,text):
        self.record.write(text)
        return self.original.write(text)
    def flush(self):
        self.record.flush();self.original.flush()
    def __getattr__(self,name):
        return getattr(self.original,name)

class RunRecord:
    """Refuses to overwrite a run. Exceptions retain a failed terminal record."""
    def __init__(self, run_id: str, config: dict, *, population: list, checkpoints: dict,
                 seed: int, kind: str, root: Path = ROOT / "results"):
        if not run_id or Path(run_id).name != run_id or run_id in {".", ".."}:
            raise ValueError("run_id must be one filename component")
        self.root, self.run_id = Path(root), run_id
        self.path = self.root / "raw" / run_id
        self.config, self.population = config, population
        self.checkpoints, self.seed, self.kind = checkpoints, seed, kind
        self.metrics = None
        self.started = 0.0

    def __enter__(self):
        self.path.mkdir(parents=True, exist_ok=False)
        self.started = time.perf_counter()
        patterns = ["*.py", "*.yml", "research/*.py", "configs/**/*", "scripts/*", "tests/*.py"]
        source_files = sorted({p for pattern in patterns for p in ROOT.glob(pattern) if p.is_file()})
        with zipfile.ZipFile(self.path / "source.zip", "w", compression=zipfile.ZIP_DEFLATED) as archive:
            for source in source_files:
                archive.write(source, source.relative_to(ROOT).as_posix())
        source_snapshot = {"archive_sha256": sha256(self.path / "source.zip"),
                           "files": {p.relative_to(ROOT).as_posix(): sha256(p) for p in source_files}}
        self.record = {
            "run_id": self.run_id, "kind": self.kind, "status": "running",
            "process_id": os.getpid(),
            "started_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
            "command": sys.argv, "seed": self.seed, "config": self.config,
            "dataset_population": self.population, "checkpoints": self.checkpoints,
            "environment": environment_summary(), "source_snapshot": source_snapshot, "runtime_seconds": None,
        }
        write_json(self.path / "run.json", self.record)
        write_json(self.path / "config.json", self.config)
        write_json(self.path / "population.json", self.population)
        self.original_stdout,self.original_stderr=sys.stdout,sys.stderr
        self.stdout_log=(self.path/"stdout.log").open("w",encoding="utf-8",buffering=1)
        self.stderr_log=(self.path/"stderr.log").open("w",encoding="utf-8",buffering=1)
        sys.stdout=TeeStream(self.original_stdout,self.stdout_log)
        sys.stderr=TeeStream(self.original_stderr,self.stderr_log)
        return self

    def finish(self, *, metrics, predictions, diagnostics):
        if metrics is None or predictions is None or diagnostics is None:
            raise ValueError("Successful runs require metrics, predictions and diagnostics")
        write_json(self.path / "metrics.json", metrics)
        write_json(self.path / "predictions.json", predictions)
        write_json(self.path / "diagnostics.json", diagnostics)
        self.metrics = metrics

    def __exit__(self, exc_type, exc, tb):
        if exc is not None:
            self.stderr_log.write("".join(traceback.format_exception(exc_type,exc,tb)))
        sys.stdout,sys.stderr=self.original_stdout,self.original_stderr
        self.stdout_log.close();self.stderr_log.close()
        self.record["console_logs"]=["stdout.log","stderr.log"]
        self.record["output_sha256"]={name:sha256(self.path/name) for name in
            ("metrics.json","predictions.json","diagnostics.json","config.json","population.json","stdout.log","stderr.log","encoded_cells.json")
            if (self.path/name).is_file()}
        self.record["runtime_seconds"] = time.perf_counter() - self.started
        self.record["finished_utc"] = dt.datetime.now(dt.timezone.utc).isoformat()
        self.record["status"] = "completed" if exc is None and self.metrics is not None else "failed"
        if exc is not None:
            self.record["error"] = "".join(traceback.format_exception(exc_type, exc, tb))
        elif self.metrics is None:
            self.record["error"] = "Runner exited without recording required outputs"
        write_json(self.path / "run.json", self.record)
        append_manifest({k: self.record[k] for k in
                         ("run_id", "kind", "status", "runtime_seconds", "started_utc", "finished_utc")}
                        | {"path": self.path.relative_to(self.root).as_posix(),
                           "run_sha256": sha256(self.path / "run.json")}, self.root)
        if exc is None and self.metrics is None:
            raise RuntimeError(self.record["error"])
        return False
