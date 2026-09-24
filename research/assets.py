"""Explicit, pinned public checkpoint preparation. Never called by experiments."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
from research.artifacts import ROOT, sha256, write_json
from research.runtime import configure

PINS = {
    "lukewys/laion_clap": "b3708341862f581175dba5c356a4ebf74a9b6651",
    "roberta-base": "e2da8e2f811d1448a5b465c236feacd80ffbac7b",
}
TOKENIZER_FILES = {"config.json", "tokenizer.json", "tokenizer_config.json",
                   "special_tokens_map.json", "vocab.json", "vocab.txt", "merges.txt"}

def prepare():
    configure(offline=False)
    import clip
    from huggingface_hub import HfApi, hf_hub_download
    api = HfApi()
    lock_path = ROOT / "configs/checkpoints.lock.json"
    old = json.loads(lock_path.read_text(encoding="utf-8")) if lock_path.exists() else {}
    previous_pins = {key: value["revision"] for key, value in old.get("huggingface", {}).items()}
    repos = {}
    # CLAP 1.1.6 imports three tokenizers even with the RoBERTa text branch.
    for repo in ("bert-base-uncased", "facebook/bart-base", "roberta-base", "lukewys/laion_clap"):
        revision = previous_pins.get(repo, PINS.get(repo))
        info = api.model_info(repo, revision=revision, files_metadata=True)
        revision = info.sha
        selected = []
        for sibling in info.siblings:
            name = sibling.rfilename
            if repo == "lukewys/laion_clap":
                include = name == "630k-audioset-best.pt"
            else:
                include = name in TOKENIZER_FILES or (repo == "roberta-base" and name == "pytorch_model.bin")
            if not include:
                continue
            path = Path(hf_hub_download(repo, name, revision=revision))
            digest = sha256(path)
            expected = sibling.lfs.get("sha256") if sibling.lfs else None
            if expected and digest != expected:
                raise RuntimeError(f"Checkpoint checksum mismatch: {repo}/{name}")
            if not expected and sibling.blob_id:
                content = path.read_bytes()
                blob = hashlib.sha1(f"blob {len(content)}\0".encode() + content).hexdigest()
                if blob != sibling.blob_id:
                    raise RuntimeError(f"Git blob mismatch: {repo}/{name}")
            selected.append({"file": name, "path": path.relative_to(ROOT).as_posix(),
                             "sha256": digest, "bytes": path.stat().st_size})
        if not selected:
            raise RuntimeError(f"No requested assets available for {repo}")
        # The historical library hard-codes revision=main. Bind that cache ref to
        # the recorded revision, then all experiment processes run offline.
        ref = ROOT / ".cache/huggingface/hub" / ("models--" + repo.replace("/", "--")) / "refs/main"
        ref.parent.mkdir(parents=True, exist_ok=True)
        ref.write_text(revision, encoding="utf-8")
        repos[repo] = {"revision": revision, "files": selected}
        print(f"Prepared {repo}@{revision}", flush=True)
    url = clip.clip._MODELS["ViT-B/32"]
    path = Path(clip.clip._download(url, str(ROOT / "checkpoints/clip")))
    expected = url.split("/")[-2]
    if sha256(path) != expected:
        raise RuntimeError("CLIP SHA256 mismatch")
    lock = {"schema_version": 1, "huggingface": repos,
            "clip": {"name": "ViT-B/32", "source_commit": "d05afc436d78f1c48dc0dbf8e5980a9d471f35f6",
                     "url": url, "path": path.relative_to(ROOT).as_posix(), "sha256": expected,
                     "tokenizer_sha256": sha256(Path(clip.__file__).parent / "bpe_simple_vocab_16e6.txt.gz")}}
    write_json(lock_path, lock)
    print(f"Saved {lock_path}", flush=True)

def checkpoint_lock(*, verify: bool = True):
    path = ROOT / "configs/checkpoints.lock.json"
    if not path.exists():
        raise FileNotFoundError("Run python -m research.assets --prepare before experiments")
    lock = json.loads(path.read_text(encoding="utf-8"))
    if verify:
        for entry in [lock["clip"], *[f for repo in lock["huggingface"].values() for f in repo["files"]]]:
            local = ROOT / entry["path"]
            if not local.is_file() or sha256(local) != entry["sha256"]:
                raise RuntimeError(f"Missing or altered checkpoint: {local}")
    return lock

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--prepare", action="store_true", required=True)
    parser.parse_args()
    prepare()

if __name__ == "__main__":
    main()
