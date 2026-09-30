"""Verify an isolated experiment environment without loading encoder weights."""
from __future__ import annotations
import argparse
import datetime as dt
import importlib
import importlib.metadata as metadata
import json
import os
import platform
import re
import sys
from pathlib import Path
from packaging.requirements import Requirement
from research.artifacts import ROOT, sha256, write_json

def canonical(name):
    return re.sub(r"[-_.]+","-",name).lower()

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--lock",type=Path,default=ROOT/"configs/environment-windows-cu128.lock.txt")
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    if os.environ.get("CUDA_VISIBLE_DEVICES")!="-1":
        raise ValueError("Run this environment check with CUDA_VISIBLE_DEVICES=-1 in the child process")
    requirements=[Requirement(line) for line in args.lock.read_text(encoding="utf-8-sig").splitlines()
                  if line.strip() and not line.lstrip().startswith("#")]
    installed={canonical(d.metadata["Name"]):d for d in metadata.distributions()}
    expected={canonical(r.name):r for r in requirements}
    if len(expected)!=len(requirements):raise ValueError("Duplicate package lock names")
    checked={}
    for name,requirement in expected.items():
        distribution=installed.get(name)
        if distribution is None:raise ValueError("Missing locked package: "+name)
        version=distribution.version
        entry={"version":version}
        if requirement.url:
            if not requirement.url.startswith("git+"):raise ValueError("Unsupported direct reference")
            repo,revision=requirement.url[4:].rsplit("@",1)
            direct=json.loads(distribution.read_text("direct_url.json"))
            if direct["url"]!=repo or direct.get("vcs_info",{}).get("commit_id")!=revision:
                raise ValueError("VCS source identity mismatch: "+name)
            entry["direct_url"]=direct
        elif not requirement.specifier.contains(version,prereleases=True):
            raise ValueError("Locked version mismatch: "+name+" "+version)
        checked[name]=entry
    extras=sorted(set(installed)-set(expected))
    if extras:raise ValueError("Unrecorded installed distributions: "+", ".join(extras))
    if platform.python_version()!="3.10.18":raise ValueError("Experiment Python version mismatch")
    from research.runtime import configure
    configure(offline=True)
    for name in ("HF_HUB_CACHE","HUGGINGFACE_HUB_CACHE","TRANSFORMERS_CACHE","HF_MODULES_CACHE"):
        if os.environ.get(name) and not Path(os.environ[name]).resolve().is_relative_to((ROOT/".cache").resolve()):
            raise ValueError("External inherited cache override; correct the child environment first: "+name)
    from research.compat import enable_legacy_torchvision
    enable_legacy_torchvision()
    imports=("torch","torchvision","torchaudio","numpy","scipy","clip","laion_clap",
             "transformers","decord","av","librosa","cv2","h5py")
    imported={name:importlib.import_module(name) for name in imports}
    from huggingface_hub import constants as hf_constants
    from transformers.utils import hub as transformer_hub
    resolved={"HF_HOME":hf_constants.HF_HOME,"HF_HUB_CACHE":hf_constants.HF_HUB_CACHE,
              "TRANSFORMERS_CACHE":transformer_hub.TRANSFORMERS_CACHE}
    for name,value in resolved.items():
        if not Path(value).resolve().is_relative_to((ROOT/".cache").resolve()):
            raise ValueError("Import resolved an external cache path: "+name)
    if os.environ.get("HF_HUB_OFFLINE")!="1" or os.environ.get("TRANSFORMERS_OFFLINE")!="1":
        raise ValueError("Offline import policy was not applied")
    torch=imported["torch"]
    if torch.version.cuda!="12.8" or torch.cuda.is_available():
        raise ValueError("Expected CUDA 12.8 wheels with GPUs hidden for this CPU-only check")
    clip=imported["clip"]
    tokenizer=Path(clip.__file__).parent/"bpe_simple_vocab_16e6.txt.gz"
    checkpoint=json.loads((ROOT/"configs/checkpoints.lock.json").read_text(encoding="utf-8"))
    if sha256(tokenizer)!=checkpoint["clip"]["tokenizer_sha256"]:
        raise ValueError("CLIP tokenizer payload differs")
    result={"status":"passed","recorded_utc":dt.datetime.now(dt.timezone.utc).isoformat(),
            "executable":sys.executable,"prefix":sys.prefix,"base_prefix":sys.base_prefix,
            "python":platform.python_version(),"platform":platform.platform(),
            "lock_sha256":sha256(args.lock),"verifier_sha256":sha256(__file__),
            "packages":checked,"package_count":len(checked),"imports_checked":list(imported),
            "cuda_wheel_runtime":torch.version.cuda,"gpu_visible":False,
            "clip_tokenizer_sha256":sha256(tokenizer),
            "encoder_weights_loaded":False,"offline_cache_paths":resolved,
            "scope":"Package/VCS/tokenizer identity and CPU imports only; no relocated archive, GPU inference or latency claim."}
    write_json(args.output,result)
    print(json.dumps({"status":"passed","packages":len(checked),"imports":len(imported),"output":str(args.output)}),flush=True)

if __name__=="__main__":main()
