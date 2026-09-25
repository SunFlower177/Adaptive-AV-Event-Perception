"""Bounded public LLP acquisition; no population replacement or retry loops."""
from __future__ import annotations
import argparse,concurrent.futures,datetime as dt,json,shutil,os
from pathlib import Path
from research.acquire_llp import acquire
from research.audit import llp_rows
from research.artifacts import ROOT,sha256,write_json

def cleanup_sources(clip_id):
    """Delete only downloader-generated source.* after validating the final pair."""
    receipt_path=ROOT/"datasets/LLP/receipts"/(clip_id+".json")
    receipt=json.loads(receipt_path.read_text(encoding="utf-8"))
    if receipt["status"]!="completed":return []
    for modality in ("video","audio"):
        path=ROOT/receipt["row"][modality]
        if sha256(path)!=receipt[modality+"_sha256"]:
            raise ValueError("Refusing temporary cleanup after final media identity changed")
    incoming=(ROOT/"datasets/.incoming/LLP").resolve()
    work=(incoming/clip_id).resolve()
    if not work.is_relative_to(incoming):raise ValueError("Unsafe generated source path")
    removed=[]
    for path in sorted(work.glob("source.*")):
        resolved=path.resolve()
        if not path.is_file() or not resolved.is_relative_to(work):continue
        item={"file":path.relative_to(ROOT).as_posix(),"bytes":path.stat().st_size,"sha256":sha256(path)}
        # Persist identity before removing a generated file.
        history=work/"source_cleanup.jsonl"
        with history.open("a",encoding="utf-8") as stream:
            stream.write(json.dumps(item,sort_keys=True)+"\n")
        path.unlink()
        removed.append(item)
    return removed

def pending_rows(rows,parent,split):
    """Select only unrecorded IDs from the immutable paused acquisition journal."""
    if parent["status"] not in {"paused_by_user","interrupted"}:
        raise ValueError("Resume requires a paused/interrupted acquisition journal")
    if parent["config"]["split"]!=split:raise ValueError("Acquisition split changed")
    planned=parent["planned_ids"];pending=parent["pending_ids"]
    done=[r["clip_id"] for r in parent["results"]]
    if any(len(x)!=len(set(x)) for x in (planned,pending,done)):
        raise ValueError("Duplicate acquisition IDs")
    if not set(done)<=set(planned) or set(pending)!=set(planned)-set(done):
        raise ValueError("Pending IDs must be exactly the unrecorded planned IDs")
    by_id={r["clip_id"]:r for r in rows}
    if not set(planned)<=set(by_id):raise ValueError("Acquisition population changed")
    return [by_id[key] for key in planned if key in set(pending)]

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--split",choices=["confirmation","test"],required=True)
    parser.add_argument("--limit",type=int,required=True)
    parser.add_argument("--workers",type=int,default=2)
    parser.add_argument("--cleanup-generated-sources",action="store_true")
    parser.add_argument("--resume-from",type=Path,help="Use only pending IDs in a paused journal; retain recorded failures")
    parser.add_argument("--check-only",action="store_true",help="Print selected IDs/count without downloading")
    args=parser.parse_args()
    if not 1<=args.workers<=3 or args.limit<1:raise ValueError("Invalid bounded acquisition size")
    rows=llp_rows("test" if args.split=="test" else "val")
    if args.split=="confirmation":
        split=json.loads((ROOT/"configs/llp_development_split.json").read_text())
        rows=[row for row in rows if row["clip_id"] in split["confirmation"]]
    parent=None
    if args.resume_from:
        parent=json.loads(args.resume_from.read_text(encoding="utf-8"))
        rows=pending_rows(rows,parent,args.split)
    rows=rows[:args.limit]
    if args.check_only:
        print(json.dumps({"split":args.split,"selected":len(rows),"first_ids":[r["clip_id"] for r in rows[:3]],
            "excluded_recorded_attempts":len(parent["results"]) if parent else 0,"download_performed":False}),flush=True)
        return
    stamp=dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%S%f")
    output=ROOT/"results/processed/acquisition"/("llp-batch-"+stamp+".json")
    record={"config":{k:str(v) if isinstance(v,Path) else v for k,v in vars(args).items()},
            "planned_ids":[row["clip_id"] for row in rows],
            "pending_ids":[row["clip_id"] for row in rows],"process_id":os.getpid(),
            "status":"running","results":[],"code_sha256":sha256(__file__)}
    if parent:
        record["parent"]={"journal":str(args.resume_from),"sha256":sha256(args.resume_from),
                          "recorded_attempts_excluded":len(parent["results"])}
    write_json(output,record)
    def one(row):
        if shutil.disk_usage(ROOT).free<30*1024**3:raise RuntimeError("Below 30 GiB free; acquisition stopped")
        result=acquire(row,overwrite=True,download_mode="full")
        cleaned=cleanup_sources(row["clip_id"]) if result["status"]=="completed" and args.cleanup_generated_sources else []
        return {"clip_id":row["clip_id"],"status":result["status"],"error":result.get("error"),
                "generated_source_bytes_removed":sum(item["bytes"] for item in cleaned)}
    try:
        with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
            futures={pool.submit(one,row):row for row in rows}
            for future in concurrent.futures.as_completed(futures):
                row=futures[future]
                try:result=future.result()
                except Exception as exc:result={"clip_id":row["clip_id"],"status":"failed","error":str(exc)}
                record["results"].append(result)
                record["pending_ids"].remove(result["clip_id"])
                write_json(output,record)
                print(json.dumps(result),flush=True)
        record["status"]="completed"
        record["completed_media"]=sum(r["status"]=="completed" for r in record["results"])
    except BaseException as exc:
        record["status"]="interrupted";record["error"]=str(exc)
        raise
    finally:write_json(output,record)

if __name__=="__main__":main()
