"""Restore a local research archive into a new contained directory, preserving exact bytes."""
from __future__ import annotations
import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import zipfile
from research.artifacts import ROOT,sha256,write_json
from research.archive_workspace import MANIFEST_MEMBER,safe_path,validate_manifest,progress

def restore(archive_path,destination,workspace=ROOT):
    archive_path=Path(archive_path).resolve();destination=Path(destination).resolve()
    workspace=Path(workspace).resolve()
    if destination==workspace or not destination.is_relative_to(workspace):
        raise ValueError("Restoration target must be a new directory inside the workspace")
    partial=destination.with_name(destination.name+".partial")
    if destination.exists() or partial.exists():
        raise ValueError("Refusing to overwrite an existing restoration or partial restoration")
    before=archive_path.stat()
    with zipfile.ZipFile(archive_path) as archive:
        names=archive.namelist()
        if len(names)!=len(set(names)):raise ValueError("Duplicate ZIP member")
        manifest_bytes=archive.read(MANIFEST_MEMBER)
        manifest=json.loads(manifest_bytes);validate_manifest(manifest)
        expected={MANIFEST_MEMBER,*[r["path"] for r in manifest["files"]]}
        if set(names)!=expected:raise ValueError("Unexpected or missing ZIP member")
        for name in names:
            if PurePosixPath(name).as_posix()!=name:raise ValueError("Noncanonical archive member")
            safe_path(partial,name)
        partial.mkdir(parents=True,exist_ok=False)
        (partial/MANIFEST_MEMBER).write_bytes(manifest_bytes)
        progress("restoration_write_and_readback",0,manifest["file_count"])
        for index,row in enumerate(manifest["files"],1):
            target=safe_path(partial,row["path"]);target.parent.mkdir(parents=True,exist_ok=True)
            digest=hashlib.sha256();size=0
            with archive.open(row["path"]) as source,target.open("xb") as output:
                for block in iter(lambda:source.read(1024*1024),b""):
                    size+=len(block)
                    if size>row["bytes"]:raise ValueError("Member exceeds inventoried size")
                    output.write(block);digest.update(block)
                output.flush()
            if size!=row["bytes"] or digest.hexdigest()!=row["sha256"]:
                raise ValueError("Restored member identity differs: "+row["path"])
            # Read back the closed output, including line-ending sensitive source bytes.
            if target.stat().st_size!=row["bytes"] or sha256(target)!=row["sha256"]:
                raise ValueError("Restored file readback differs: "+row["path"])
            progress("restoration_write_and_readback",index,manifest["file_count"])
    after=archive_path.stat()
    if (before.st_size,before.st_mtime_ns)!=(after.st_size,after.st_mtime_ns):
        raise ValueError("Archive changed while restoring")
    archive_digest=sha256(archive_path)
    if destination.exists():raise ValueError("Restoration destination appeared during extraction")
    # Both resolved paths were checked above and remain inside the selected workspace.
    os.rename(partial,destination)
    return {"status":"verified","recorded_utc":dt.datetime.now(dt.timezone.utc).isoformat(),
            "archive":str(archive_path),"archive_sha256":archive_digest,"destination":str(destination),
            "files_restored_and_readback_verified":manifest["file_count"],"bytes_restored":manifest["total_bytes"],
            "snapshot_git_commit":manifest.get("git_commit"),"environment_reinstalled":False,
            "scope":"Exact working-byte restoration; Git history and relocated execution are separate checks."}

def main():
    parser=argparse.ArgumentParser();parser.add_argument("--archive",type=Path,required=True)
    parser.add_argument("--destination",type=Path,required=True);parser.add_argument("--receipt",type=Path,required=True)
    args=parser.parse_args()
    receipt=args.receipt.resolve()
    if not receipt.is_relative_to(ROOT) or receipt.exists():raise ValueError("Receipt must be a new workspace path")
    target=args.destination.resolve()
    if receipt.is_relative_to(target):raise ValueError("Keep the restoration receipt outside the restored snapshot")
    result=restore(args.archive,target)
    result["generator_sha256"]=sha256(__file__)
    write_json(receipt,result);print(json.dumps(result),flush=True)

if __name__=="__main__":main()
