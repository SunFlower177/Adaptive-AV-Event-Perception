"""Byte-preserving local handoff; explicit assets only, no environment/cache blanket copy."""
from __future__ import annotations
import argparse,datetime as dt,hashlib,json,os,subprocess,zipfile
from pathlib import Path,PurePosixPath
from research.artifacts import ROOT,sha256,write_json

CORE_DIRS=("research","configs","scripts","tests","data","figs","languagebind")
RESULT_DIRS=("results/raw","results/logs","results/processed","results/tables","results/figures")
OMIT_PARTS={"__pycache__", ".git", ".pytest_cache"}
OMIT_SUFFIXES={".pyc",".pyo",".tmp",".partial"}
MANIFEST_MEMBER="ARCHIVE_MANIFEST.json"

def progress(stage,completed,total=None):
    if completed == 0 or completed % 10000 == 0 or completed == total:
        print(json.dumps({"archive_stage":stage,"completed_files":completed,
                          "total_files":total,"utc":dt.datetime.now(dt.timezone.utc).isoformat()}),flush=True)

def safe_path(root,name):
    normalized=str(name).replace("\\","/")
    path=PurePosixPath(normalized)
    if not normalized or path.is_absolute() or ".." in path.parts or ":" in normalized:
        raise ValueError("Unsafe relative archive path")
    target=(root/path).resolve()
    if not target.is_relative_to(root.resolve()):
        raise ValueError("Archive input escapes workspace")
    return target

def terminal_guard(root):
    manifest=root/"results/manifest.jsonl"
    if not manifest.is_file():raise ValueError("Missing terminal manifest")
    latest={r["run_id"]:r for r in map(json.loads,manifest.read_text(encoding="utf-8").splitlines())}
    for path in (root/"results/raw").glob("*/run.json"):
        record=json.loads(path.read_text(encoding="utf-8"))
        if record["status"]=="running":
            raise ValueError("Archive requires a safe checkpoint; running record: "+record["run_id"])
        entry=latest.get(record["run_id"])
        if entry is None or entry["run_sha256"]!=sha256(path) or entry["status"]!=record["status"]:
            raise ValueError("Unindexed or changed terminal record: "+record["run_id"])
    for entry in latest.values():
        path=safe_path(root,"results/"+entry["path"])/"run.json"
        if not path.is_file() or sha256(path)!=entry["run_sha256"]:
            raise ValueError("Missing or changed manifest target")
    return len(latest)

def walk_files(root,relative):
    directory=safe_path(root,relative)
    if not directory.is_dir():return []
    return [p for p in directory.rglob("*") if p.is_file()
            and not OMIT_PARTS.intersection(p.relative_to(root).parts)
            and p.suffix not in OMIT_SUFFIXES]

def collect_paths(root,include_inputs):
    paths={}
    def add(path,category):
        if not path.is_file():raise ValueError("Missing required archive input: "+str(path))
        name=path.relative_to(root).as_posix()
        safe_path(root,name)
        if name in paths and paths[name]!=category:return
        paths[name]=category
    for p in root.iterdir():
        if p.is_file() and (p.suffix in {".py",".md",".yml",".yaml"} or p.name in {".gitignore",".gitattributes"}):
            add(p,"source")
    for directory in CORE_DIRS:
        for p in walk_files(root,directory):add(p,"source")
    add(root/"results/manifest.jsonl","terminal_manifest")
    for directory in RESULT_DIRS:
        for p in walk_files(root,directory):add(p,"result")
    if include_inputs:
        for p in walk_files(root,".cache/literature"):add(p,"literature_source_asset")
        for directory in ("datasets/LLP","datasets/AVE","datasets/DEMAND",
                          ".cache/features",".cache/corruptions"):
            for p in walk_files(root,directory):add(p,"media_or_derived_input")
        for lock_name in ("checkpoints.lock.json","languagebind-checkpoints.lock.json"):
            lock_path=root/"configs"/lock_name
            if not lock_path.is_file():continue
            lock=json.loads(lock_path.read_text(encoding="utf-8"))
            entries=[]
            if "clip" in lock:entries.append(lock["clip"])
            for group in ("huggingface","models"):
                for model in lock.get(group,{}).values():entries.extend(model["files"])
            for entry in entries:
                path=root/entry["path"];safe_path(root,entry["path"])
                if sha256(path)!=entry["sha256"]:raise ValueError("Pinned asset changed: "+entry["path"])
                add(path,"pinned_encoder_asset")
            # The CLAP library resolves these explicit local main references.
            for repo,model in lock.get("huggingface",{}).items():
                ref=root/".cache/huggingface/hub"/("models--"+repo.replace("/","--"))/"refs/main"
                if ref.read_text(encoding="utf-8").strip()!=model["revision"]:
                    raise ValueError("Pinned model reference changed")
                add(ref,"pinned_encoder_reference")
    if len({name.casefold() for name in paths})!=len(paths):
        raise ValueError("Case-colliding archive paths")
    return paths

def inventory(root,include_inputs=False,excluded=()):
    count=terminal_guard(root)
    git=["git","-c","safe.directory="+root.as_posix()]
    def output(args):
        result=subprocess.run(git+args,cwd=root,capture_output=True,text=True,encoding="utf-8",check=True)
        return result.stdout.strip()
    paths=collect_paths(root,include_inputs)
    for name in excluded:paths.pop(name,None)
    files=[]
    progress("inventory",0,len(paths))
    for index,(name,category) in enumerate(sorted(paths.items()),1):
        path=safe_path(root,name);before=path.stat()
        digest=sha256(path);after=path.stat()
        if (before.st_size,before.st_mtime_ns)!=(after.st_size,after.st_mtime_ns):
            raise ValueError("Input changed during inventory: "+name)
        files.append({"path":name,"bytes":after.st_size,"sha256":digest,"category":category})
        progress("inventory",index,len(paths))
    terminal_guard(root)
    return {"schema_version":1,"created_utc":dt.datetime.now(dt.timezone.utc).isoformat(),
        "git_commit":output(["rev-parse","HEAD"]),"git_status":output(["status","--porcelain"]),
        "terminal_records":count,"include_inputs":include_inputs,"files":files,
        "total_bytes":sum(f["bytes"] for f in files),"file_count":len(files),
        "scope":"Local research archive; no public redistribution authorization",
        "excluded":[".git internals",".venv/.bootstrap/.tools binaries","package download caches",
                    "unlisted Hugging Face cache files","datasets/.incoming","results/archives"],
        "reproduction":"Recreate the pinned environment using configs/scripts; no installed environment is embedded.",
        "provenance_limit":"Inventory hashes establish current archival identity; they do not retroactively authenticate legacy outputs."}

def validate_manifest(manifest):
    entries=manifest["files"]
    names=[r["path"] for r in entries]
    if len({n.casefold() for n in names})!=len(names) or MANIFEST_MEMBER in names:
        raise ValueError("Duplicate or reserved archive member")
    for name in names:
        normalized=name.replace("\\","/");p=PurePosixPath(normalized)
        if p.is_absolute() or ".." in p.parts or ":" in normalized or normalized!=name:
            raise ValueError("Unsafe archive member")
    if manifest["file_count"]!=len(entries) or manifest["total_bytes"]!=sum(r["bytes"] for r in entries):
        raise ValueError("Inventory totals mismatch")

def verify_archive(path,expected_manifest=None):
    with zipfile.ZipFile(path) as archive:
        names=archive.namelist()
        if len(set(names))!=len(names):raise ValueError("Duplicate ZIP member")
        manifest=json.loads(archive.read(MANIFEST_MEMBER))
        validate_manifest(manifest)
        if expected_manifest is not None and manifest!=expected_manifest:
            raise ValueError("Embedded inventory changed")
        if set(names)!={MANIFEST_MEMBER,*[r["path"] for r in manifest["files"]]}:
            raise ValueError("Unexpected or missing archive members")
        progress("archive_readback",0,manifest["file_count"])
        for index,row in enumerate(manifest["files"],1):
            digest=hashlib.sha256();size=0
            with archive.open(row["path"]) as stream:
                for block in iter(lambda:stream.read(1024*1024),b""):
                    digest.update(block);size+=len(block)
            if digest.hexdigest()!=row["sha256"] or size!=row["bytes"]:
                raise ValueError("Archived file identity mismatch: "+row["path"])
            progress("archive_readback",index,manifest["file_count"])
    return {"verified_files":len(manifest["files"]),"uncompressed_bytes":manifest["total_bytes"],
            "archive_bytes":path.stat().st_size,"archive_sha256":sha256(path)}

def build_archive(root,manifest,destination):
    validate_manifest(manifest);terminal_guard(root)
    destination=destination.resolve()
    if not destination.is_relative_to((root/"results/archives").resolve()):
        raise ValueError("Local bundle output must be inside results/archives")
    partial=destination.with_name(destination.name+".partial")
    if destination.exists() or partial.exists():raise ValueError("Refusing archive overwrite")
    destination.parent.mkdir(parents=True,exist_ok=True)
    # Store bytes once: no expensive recompression of media, arrays or source ZIPs.
    with zipfile.ZipFile(partial,"x",compression=zipfile.ZIP_STORED,allowZip64=True) as archive:
        archive.writestr(MANIFEST_MEMBER,json.dumps(manifest,indent=2,sort_keys=True).encode("utf-8"))
        progress("archive_write",0,manifest["file_count"])
        for index,row in enumerate(manifest["files"],1):
            source=safe_path(root,row["path"])
            if not source.is_file():raise ValueError("Missing inventoried file")
            digest=hashlib.sha256();size=0
            with source.open("rb") as incoming,archive.open(row["path"],"w",force_zip64=True) as outgoing:
                for block in iter(lambda:incoming.read(1024*1024),b""):
                    digest.update(block);size+=len(block);outgoing.write(block)
            if digest.hexdigest()!=row["sha256"] or size!=row["bytes"]:
                raise ValueError("Input changed since inventory: "+row["path"])
            progress("archive_write",index,manifest["file_count"])
    terminal_guard(root)
    verified=verify_archive(partial,manifest)
    # Publish only after every member has passed byte-identity verification.
    if destination.exists():raise ValueError("Archive output appeared during writing")
    os.rename(partial,destination)
    return verified

def main():
    parser=argparse.ArgumentParser();sub=parser.add_subparsers(dest="command",required=True)
    p=sub.add_parser("plan");p.add_argument("--output",type=Path,required=True)
    p.add_argument("--include-inputs",action="store_true")
    p=sub.add_parser("build");p.add_argument("--manifest",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
    p=sub.add_parser("verify");p.add_argument("--archive",type=Path,required=True)
    args=parser.parse_args()
    if args.command=="plan":
        target=args.output.resolve();relative=target.relative_to(ROOT).as_posix()
        if target.exists():raise ValueError("Refusing inventory overwrite")
        result=inventory(ROOT,args.include_inputs,excluded=(relative,))
        write_json(target,result)
        print(json.dumps({k:result[k] for k in ("file_count","total_bytes","terminal_records","include_inputs")}),flush=True)
    elif args.command=="build":
        manifest=json.loads(args.manifest.read_text(encoding="utf-8"))
        result=build_archive(ROOT,manifest,args.output)
        write_json(args.output.with_suffix(args.output.suffix+".receipt.json"),result)
        print(json.dumps(result),flush=True)
    else:print(json.dumps(verify_archive(args.archive)),flush=True)
if __name__=="__main__":main()
