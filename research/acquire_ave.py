"""Acquire the official AVE archive and canonical test metadata, with byte caps."""
from __future__ import annotations
import argparse
import datetime as dt
import importlib
import io
import json
from pathlib import Path
import shutil
import subprocess
import time
import zipfile
import h5py
import numpy as np
import requests
from research.artifacts import ROOT, sha256, write_json

ARCHIVE_ID = "1FjKwe79e0u96vdjIVwfRQ1V6SoDHe7kK"
ARCHIVE_BYTES = 5665119358
OFFICIAL_HASHES = {
    "Annotations.txt": "0d24a9ec5cd4ceb779ebd83d74e83ec8e55c5e468cede3f320fb57346c9dd321",
    "test_order.h5": "f9bb79defc1f784ca5dda9cdd3ee52af6d24ccb399a1cfab6bf0d373f5681076",
    "labels.h5": "998d314a6bb37f00c0a0d89fe5e63c409b50c32d669d20507249611d6671fdd8",
}

def canonical_metadata():
    folder = ROOT / "datasets/AVE/official"
    folder.mkdir(parents=True, exist_ok=True)
    for name, digest in OFFICIAL_HASHES.items():
        path = folder / name
        if not path.exists():
            response = requests.get(f"https://raw.githubusercontent.com/YapengTian/AVE-ECCV18/master/data/{name}", timeout=30)
            response.raise_for_status()
            if len(response.content) > 10_000_000:
                raise RuntimeError("Unexpectedly large annotation asset")
            path.write_bytes(response.content)
        if sha256(path) != digest:
            raise RuntimeError(f"Official metadata changed: {name}")
    rows = [line.split("&") for line in (folder / "Annotations.txt").read_text(encoding="utf-8").splitlines() if line]
    with h5py.File(folder / "test_order.h5", "r") as stream:
        order = stream["order"][:].astype(int)
    with h5py.File(folder / "labels.h5", "r") as stream:
        labels = stream["avadataset"][:]
    names = {}
    for idx, row in enumerate(rows):
        start, end = int(row[3]), int(row[4])
        if end <= start:
            continue
        active = np.unique(labels[idx, start:end].argmax(axis=-1))
        if len(active) != 1:
            raise RuntimeError("Canonical AVE annotation/HDF5 inconsistency")
        key = int(active[0])
        label = row[0].lower()
        if key in names and names[key] != label:
            raise RuntimeError("Ambiguous AVE label-index mapping")
        names[key] = label
    backgrounds = set(range(labels.shape[-1])) - set(names)
    if len(backgrounds) != 1:
        raise RuntimeError("Could not identify the canonical background label")
    local = json.loads((ROOT / "data/AVE/test_AVE.json").read_text(encoding="utf-8"))
    targets, mismatches = [], []
    for idx in order:
        label, source, _, start, end = rows[idx]
        canonical = {"class": label.lower(), "start": int(start), "end": int(end)}
        targets.append({"source_id": source, "official_row": int(idx), "event": canonical,
                        "segment_class_indices": labels[idx].argmax(axis=-1).astype(int).tolist()})
        if canonical != local[source][0]:
            mismatches.append({"source_id": source, "canonical": canonical, "release_first": local[source][0]})
    result = {"sources": OFFICIAL_HASHES, "class_names_by_index": names,
              "background_index": backgrounds.pop(), "targets": targets,
              "release_first_target_mismatches": mismatches}
    write_json(ROOT / "configs/ave_canonical_test.json", result)
    print(json.dumps({"canonical_test_examples": len(targets), "release_target_mismatches": len(mismatches)}), flush=True)
    return result

def download_archive():
    folder = ROOT / "datasets/AVE/downloads"
    folder.mkdir(parents=True, exist_ok=True)
    target, partial = folder / "AVE_Dataset.zip", folder / "AVE_Dataset.zip.part"
    receipt_path = folder / "archive_receipt.json"
    if target.exists():
        if target.stat().st_size != ARCHIVE_BYTES:
            raise RuntimeError("Unexpected archive already exists")
        if receipt_path.exists():
            receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
            if sha256(target) != receipt["sha256"]:
                raise RuntimeError("Existing archive checksum changed")
            return target
    if shutil.disk_usage(ROOT).free < 15 * 1024**3:
        raise RuntimeError("Insufficient free space for archive plus extracted test subset")
    confirmation = importlib.import_module("gdown.download").get_url_from_gdrive_confirmation
    started = time.perf_counter()
    for attempt in range(3):
        try:
            offset = partial.stat().st_size if partial.exists() else 0
            url = f"https://drive.google.com/uc?export=download&id={ARCHIVE_ID}"
            session = requests.Session()  # anonymous, memory-only cookies
            for _ in range(4):
                response = session.get(url, stream=True, timeout=(20, 45),
                                       headers={"Range": f"bytes={offset}-"} if offset else {})
                response.raise_for_status()
                if "Content-Disposition" in response.headers:
                    break
                body = response.raw.read(1_000_000).decode("utf-8", errors="replace")
                response.close()
                url = confirmation(body)
            else:
                raise RuntimeError("Could not retrieve anonymous public archive")
            if response.status_code == 206:
                header = response.headers.get("Content-Range", "")
                if not header.startswith(f"bytes {offset}-") or int(header.split("/")[-1]) != ARCHIVE_BYTES:
                    raise RuntimeError("Invalid partial download response")
            else:
                offset = 0
                if int(response.headers.get("Content-Length", "-1")) != ARCHIVE_BYTES:
                    raise RuntimeError("Archive size changed; stop for inspection")
            total = offset
            last_report = total
            with partial.open("ab" if offset else "wb") as stream:
                for chunk in response.iter_content(4 * 1024 * 1024):
                    if not chunk:
                        continue
                    if total + len(chunk) > ARCHIVE_BYTES:
                        raise RuntimeError("Archive exceeds the inspected size budget")
                    stream.write(chunk)
                    total += len(chunk)
                    if total - last_report >= 256 * 1024**2:
                        print(json.dumps({"archive_bytes_received": total, "expected_bytes": ARCHIVE_BYTES}), flush=True)
                        last_report = total
            response.close()
            session.close()
            if total != ARCHIVE_BYTES:
                raise RuntimeError("Incomplete archive")
            partial.replace(target)
            break
        except requests.RequestException as exc:
            print(json.dumps({"download_attempt": attempt + 1, "error_type": type(exc).__name__}), flush=True)
            if attempt == 2:
                raise
    if not target.is_file():
        raise RuntimeError("Archive download did not complete")
    receipt = {"source": f"https://drive.google.com/file/d/{ARCHIVE_ID}/view",
               "bytes": target.stat().st_size, "sha256": sha256(target),
               "runtime_seconds": time.perf_counter() - started,
               "utc": dt.datetime.now(dt.timezone.utc).isoformat(), "status": "completed"}
    write_json(receipt_path, receipt)
    return target

def extract_test(archive_path, canonical):
    wanted = {r["source_id"] for r in canonical["targets"]}
    receipts = ROOT / "datasets/AVE/receipts"
    receipts.mkdir(parents=True, exist_ok=True)
    results = []
    with zipfile.ZipFile(archive_path) as archive:
        selected = {}
        for member in archive.infolist():
            stem = Path(member.filename).stem
            if Path(member.filename).suffix.lower() == ".mp4" and stem in wanted:
                if stem in selected:
                    raise RuntimeError(f"Duplicate archive member for {stem}")
                selected[stem] = member
        if set(selected) != wanted:
            raise RuntimeError(f"Archive missing test sources: {sorted(wanted-set(selected))}")
        for source in sorted(wanted):
            video = ROOT / "datasets/AVE/video" / f"{source}.mp4"
            audio = ROOT / "datasets/AVE/audio" / f"{source}.wav"
            receipt_path = receipts / f"{source}.json"
            if receipt_path.exists():
                old = json.loads(receipt_path.read_text(encoding="utf-8"))
                if old.get("status") == "completed" and video.exists() and audio.exists():
                    if sha256(video) == old["video_sha256"] and sha256(audio) == old["audio_sha256"]:
                        results.append({"source_id":source,"status":"completed"})
                        continue
                    raise RuntimeError("Previously validated AVE files changed")
            record = {"source_id": source, "archive_member": selected[source].filename}
            try:
                video.parent.mkdir(parents=True, exist_ok=True)
                audio.parent.mkdir(parents=True, exist_ok=True)
                if video.exists() or audio.exists():
                    raise RuntimeError("Unverified existing output; inspect before overwriting")
                with archive.open(selected[source]) as origin, video.open("wb") as destination:
                    shutil.copyfileobj(origin, destination)
                result = subprocess.run(["ffmpeg","-nostdin","-v","error","-i",str(video),
                    "-vn","-ac","1","-c:a","pcm_s16le",str(audio)],capture_output=True,timeout=60)
                if result.returncode:
                    raise RuntimeError(result.stderr.decode(errors="replace")[-1000:])
                probe = subprocess.check_output(["ffprobe","-v","error","-show_format",
                    "-show_streams","-of","json",str(video)],timeout=30)
                record.update(status="completed", video_sha256=sha256(video), audio_sha256=sha256(audio),
                              probe=json.loads(probe))
            except Exception as exc:
                record.update(status="failed",error=str(exc))
            write_json(receipt_path, record)
            results.append({"source_id": source, "status": record["status"], "error": record.get("error")})
    write_json(ROOT / "results/processed/acquisition/ave-test.json", results)
    print(json.dumps({"ave_validated": sum(r["status"]=="completed" for r in results),"expected":len(wanted)}), flush=True)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--metadata-only",action="store_true")
    args = parser.parse_args()
    canonical = canonical_metadata()
    if not args.metadata_only:
        extract_test(download_archive(), canonical)

if __name__ == "__main__":
    main()
