"""Bounded, resumable LLP acquisition from the official YouTube segment IDs."""
from __future__ import annotations
import argparse
import datetime as dt
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time
import wave
from research.artifacts import ROOT, sha256, write_json
from research.audit import llp_rows

def run_command(command, *, timeout=150):
    import psutil
    process = subprocess.Popen(command, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                               text=True, encoding="utf-8", errors="replace")
    try:
        stdout, stderr = process.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        # Windows venv launchers spawn another python, which may spawn FFmpeg.
        # Kill only this command's descendants; never leave orphan downloaders.
        parent = psutil.Process(process.pid)
        children = parent.children(recursive=True)
        for child in reversed(children):
            try:
                child.kill()
            except psutil.NoSuchProcess:
                pass
        process.kill()
        process.communicate(timeout=10)
        raise TimeoutError(f"Acquisition subprocess exceeded {timeout} seconds") from None
    output = re.sub(r"https?://\S+", "<URL>", stdout + "\n" + stderr)
    result = subprocess.CompletedProcess(command, process.returncode, stdout, stderr)
    if process.returncode:
        raise RuntimeError(output[-6000:])
    return result, output

def acquire(row, *, overwrite=False, download_mode="range"):
    video, audio = ROOT / row["video"], ROOT / row["audio"]
    receipt_path = ROOT / "datasets/LLP/receipts" / (row["clip_id"] + ".json")
    if receipt_path.exists():
        receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
        if receipt.get("status") == "completed" and video.is_file() and audio.is_file():
            if sha256(video) == receipt["video_sha256"] and sha256(audio) == receipt["audio_sha256"]:
                return receipt
            raise RuntimeError("Previously acquired media changed; refusing silent replacement")
    previous = json.loads(receipt_path.read_text(encoding="utf-8")) if receipt_path.exists() else None
    if (video.exists() or audio.exists()) and not (
        overwrite and previous and previous.get("status") == "failed"
        and previous.get("row", {}).get("clip_id") == row["clip_id"]
    ):
        raise FileExistsError("Existing media without a failed acquisition receipt; refusing replacement")
    if previous:
        stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%S%f")
        history = receipt_path.parent / "history" / (row["clip_id"] + "-" + stamp + ".json")
        write_json(history, previous)
    work = ROOT / "datasets/.incoming/LLP" / row["clip_id"]
    work.mkdir(parents=True, exist_ok=True)
    # All these files are our downloader's temporary output, never source/user media.
    incoming_root = (ROOT / "datasets/.incoming/LLP").resolve()
    if not work.resolve().is_relative_to(incoming_root):
        raise ValueError("Unsafe acquisition path")
    for generated in work.glob("source.*"):
        if generated.is_file() and generated.resolve().is_relative_to(incoming_root):
            generated.unlink()
    downloader = ROOT / ".bootstrap/Scripts/python.exe"
    deno = ROOT / ".tools/deno/deno.exe"
    if not downloader.is_file() or not deno.is_file():
        raise RuntimeError("Prepare the pinned project media tools before acquisition")
    command = [str(downloader), "-m", "yt_dlp", "--ignore-config", "--no-cache-dir",
               "--js-runtimes", "deno:" + str(deno),
               "--no-playlist", "--no-progress", "--socket-timeout", "20", "--retries", "1",
               "--fragment-retries", "1", "--download-sections",
               f"*{row['source_start']}-{row['source_end']}", "--force-keyframes-at-cuts",
               "--merge-output-format", "mp4", "-f", "bv*[height<=720][ext=mp4]+ba[ext=m4a]/b[height<=720][ext=mp4]",
               "-o", str(work / "source.%(ext)s"), f"https://www.youtube.com/watch?v={row['source_id']}"]
    if download_mode == "full":
        section_index=command.index("--download-sections")
        del command[section_index:section_index+3]
        command[command.index("-o"):command.index("-o")]=[
            "--max-filesize","150M","--match-filter","duration <= 1800"]
    elif download_mode != "range":
        raise ValueError("Unknown download mode")
    started = time.perf_counter()
    receipt = {"row": row, "acquired_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
               "command": command, "status": "running", "format_policy": "best available <=720p",
               "audio_policy": "native sampling rate; mono PCM16",
               "cut_policy": "ranged FFmpeg cut" if download_mode=="range" else "bounded whole-source download then local accurate cut",
               "download_mode":download_mode,"acquisition_code_sha256":sha256(Path(__file__)) ,
               "tool_lock": json.loads((ROOT/"configs/media-tools.lock.json").read_text(encoding="utf-8")),
               "attempt_history_preserved": previous is not None}
    try:
        _, output = run_command(command)
        receipt["downloader_log"] = output
        sources = [p for p in work.glob("source.*") if p.suffix.lower() in {".mp4", ".mkv", ".webm"}]
        if len(sources) != 1:
            raise RuntimeError(f"Expected one ranged media file, got {sources}")
        source = sources[0]
        if download_mode == "full":
            if source.stat().st_size>350*1024**2:
                raise RuntimeError("Whole-source download exceeded 350 MiB")
            cropped=work/"source.cropped.mp4"
            run_command(["ffmpeg","-nostdin","-v","error","-y","-ss",str(row["source_start"]),
                         "-i",str(source),"-t",str(row["duration_seconds"]),
                         "-map","0:v:0","-map","0:a:0","-c:v","libx264","-crf","23",
                         "-preset","medium","-c:a","aac",str(cropped)],timeout=60)
            source=cropped
        result, _ = run_command(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(source)])
        probe = json.loads(result.stdout)
        duration = float(probe["format"]["duration"])
        expected = row["duration_seconds"]
        modalities = {stream["codec_type"] for stream in probe["streams"]}
        if not {"video", "audio"} <= modalities:
            raise RuntimeError("Acquired file does not contain both audio and video")
        # Nominal integer YouTube duration can exceed decoded media by a fraction
        # of a second. Retain only clips covering every one-second bin midpoint.
        streams = [stream for stream in probe["streams"] if stream["codec_type"] in {"video", "audio"}]
        observed_end = min(float(stream.get("duration", duration)) +
                           float(stream.get("start_time", 0)) for stream in streams)
        if observed_end < expected - 0.5 or duration > expected + 0.25:
            raise RuntimeError(f"Media does not cover all bin midpoints: end={observed_end}")
        receipt["duration_policy"] = "v2: all nominal bin midpoints observed; no padding or time warp"
        receipt["observed_media_end"] = observed_end
        receipt["nominal_tail_missing_seconds"] = max(0, expected - observed_end)
        video.parent.mkdir(parents=True, exist_ok=True)
        audio.parent.mkdir(parents=True, exist_ok=True)
        # Preserve the ranged video bitstream; use a container suitable for Decord.
        run_command(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(source),
                     "-t", str(expected), "-map", "0:v:0", "-map", "0:a:0",
                     "-c", "copy", str(video)])
        run_command(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(video),
                     "-vn", "-ac", "1", "-c:a", "pcm_s16le", str(audio)])
        with wave.open(str(audio), "rb") as stream:
            sample_rate, samples = stream.getframerate(), stream.getnframes()
        if not expected - 0.5 <= samples / sample_rate <= expected + 0.25:
            raise RuntimeError("Extracted waveform length does not match the annotation interval")
        run_command(["ffmpeg", "-nostdin", "-v", "error", "-i", str(video), "-f", "null", "-"])
        receipt.update(status="completed", video_sha256=sha256(video), audio_sha256=sha256(audio),
                       probe=probe, native_audio_sample_rate=sample_rate, audio_samples=samples,
                       downloader_log=output)
    except Exception as exc:
        receipt.update(status="failed", error=str(exc))
    receipt["runtime_seconds"] = time.perf_counter() - started
    write_json(receipt_path, receipt)
    return receipt

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--split", choices=["development", "confirmation", "val", "test"], default="development")
    parser.add_argument("--limit", type=int, default=16, help="Maximum attempted clips, not successes")
    parser.add_argument("--offset", type=int, default=0)
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument("--clip-id",action="append",help="Restrict to these known split clip IDs")
    parser.add_argument("--download-mode",choices=["range","full"],default="range")
    args = parser.parse_args()
    if args.limit <= 0 or args.offset < 0:
        raise ValueError("Invalid acquisition bounds")
    if shutil.disk_usage(ROOT).free < 20 * 1024**3:
        raise RuntimeError("Fewer than 20 GiB free; stop acquisition")
    rows = llp_rows("test" if args.split == "test" else "val")
    if args.split in {"development", "confirmation"}:
        split = json.loads((ROOT / "configs/llp_development_split.json").read_text(encoding="utf-8"))
        rows = [r for r in rows if r["clip_id"] in split[args.split]]
    if args.clip_id:
        requested=set(args.clip_id)
        if not requested<={r["clip_id"] for r in rows}:
            raise ValueError("Requested clip outside the declared split")
        rows=[r for r in rows if r["clip_id"] in requested]
    rows = rows[args.offset:args.offset + args.limit]
    results = []
    for row in rows:
        result = acquire(row, overwrite=args.overwrite,download_mode=args.download_mode)
        results.append({"clip_id": row["clip_id"], "status": result["status"], "error": result.get("error")})
        print(json.dumps(results[-1]), flush=True)
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%S%f")
    write_json(ROOT / "results/processed/acquisition" / f"llp-{stamp}.json",
               {"config": vars(args), "results": results})
    if not any(r["status"] == "completed" for r in results):
        raise SystemExit(2)

if __name__ == "__main__":
    main()
