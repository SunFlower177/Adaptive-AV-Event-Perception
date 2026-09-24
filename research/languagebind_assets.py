"""Explicit preparation of the three public, pinned LanguageBind branches."""
from __future__ import annotations
import argparse,hashlib,json
from pathlib import Path
from research.artifacts import ROOT,sha256,write_json
from research.runtime import configure

def prepare():
    plan=json.loads((ROOT/"configs/languagebind-assets.plan.json").read_text(encoding="utf-8"))
    models={item["repo"]:item for item in plan["models"]}
    if len(models)!=3 or any(item["gated"] for item in models.values()):
        raise ValueError("Expected the three reviewed public ungated branches")
    if sum(f["bytes"] for model in models.values() for f in model["files"])>6*1024**3:
        raise ValueError("LanguageBind assets exceed the reviewed 6 GiB ceiling")
    configure(offline=False)
    from huggingface_hub import hf_hub_download
    lock={"schema_version":1,"source":"Official LanguageBind Hugging Face models",
          "historical_tokenizer_alias":"lb203/LanguageBind_Image resolves to LanguageBind/LanguageBind_Image",
          "models":{}}
    for repo,model in models.items():
        files=[]
        for entry in model["files"]:
            path=Path(hf_hub_download(repo,entry["file"],revision=model["revision"]))
            digest=sha256(path)
            if entry["expected_lfs_sha256"]:
                if digest!=entry["expected_lfs_sha256"]:raise ValueError("Model LFS identity mismatch")
            else:
                data=path.read_bytes()
                blob=hashlib.sha1(f"blob {len(data)}\0".encode()+data).hexdigest()
                if blob!=entry["git_blob"]:raise ValueError("Model Git blob identity mismatch")
            files.append({"file":entry["file"],"path":path.relative_to(ROOT).as_posix(),
                          "bytes":path.stat().st_size,"sha256":digest})
            print(json.dumps({"repo":repo,"file":entry["file"],"bytes":path.stat().st_size,
                              "status":"verified"}),flush=True)
        lock["models"][repo]={"revision":model["revision"],"license":model["license"],"files":files,
                             "directory":str((ROOT/files[0]["path"]).parent.relative_to(ROOT))}
        write_json(ROOT/"results/processed/languagebind_asset_progress.json",lock)
    write_json(ROOT/"configs/languagebind-checkpoints.lock.json",lock)
    print(json.dumps({"status":"completed","bytes":sum(f["bytes"] for m in lock["models"].values() for f in m["files"])}),flush=True)

def checkpoint_lock(verify=True):
    lock=json.loads((ROOT/"configs/languagebind-checkpoints.lock.json").read_text(encoding="utf-8"))
    if verify:
        for model in lock["models"].values():
            for entry in model["files"]:
                if sha256(ROOT/entry["path"])!=entry["sha256"]:raise ValueError("Missing or altered LanguageBind asset")
    return lock

def main():
    parser=argparse.ArgumentParser();parser.add_argument("--prepare",required=True,action="store_true")
    parser.parse_args();prepare()

if __name__=="__main__":main()
