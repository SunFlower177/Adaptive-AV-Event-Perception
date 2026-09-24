"""Acquire three bounded public DEMAND noise assets, preserving attribution and checksums."""
from __future__ import annotations
import hashlib,json,zipfile
from pathlib import Path
import requests
from research.artifacts import ROOT,sha256,write_json

ASSETS={"OOFFICE":"7b61cc2d182d5a654cb9c3101ddd4041",
        "NFIELD":"a740046c6f4e174e16f5d568aaec5024",
        "NRIVER":"54264db61d3fe073fb81f2e40e0d19b5"}

def main():
    records=[]
    for environment,expected_md5 in ASSETS.items():
        name=environment+"_16k.zip"
        url="https://zenodo.org/records/1227121/files/"+name+"?download=1"
        destination=ROOT/"datasets/DEMAND"/name
        destination.parent.mkdir(parents=True,exist_ok=True)
        if not destination.is_file():
            partial=destination.with_suffix(".zip.part")
            with requests.get(url,stream=True,timeout=(20,45)) as response:
                response.raise_for_status()
                total=0
                with partial.open("wb") as stream:
                    for chunk in response.iter_content(1024*1024):
                        total+=len(chunk)
                        if total>125*1024**2:raise RuntimeError("Noise archive exceeds the declared size bound")
                        stream.write(chunk)
            partial.replace(destination)
        if hashlib.md5(destination.read_bytes()).hexdigest()!=expected_md5:
            raise RuntimeError("DEMAND archive does not match the publisher checksum")
        with zipfile.ZipFile(destination) as archive:
            members=sorted(x for x in archive.namelist() if x.lower().endswith(".wav"))
            # Select one channel; never extract archive-provided paths.
            member=next((x for x in members if Path(x).name.lower()=="ch01.wav"),members[0])
            waveform=destination.parent/(environment+"-channel01.wav")
            if not waveform.exists():waveform.write_bytes(archive.read(member))
        records.append({"environment":environment,"source":url,"publisher_md5":expected_md5,
                        "archive_sha256":sha256(destination),"member":member,
                        "path":waveform.relative_to(ROOT).as_posix(),"sha256":sha256(waveform)})
        print(json.dumps({"environment":environment,"status":"completed","bytes":destination.stat().st_size}),flush=True)
    write_json(ROOT/"configs/noise-assets.lock.json",{
        "dataset":"DEMAND","doi":"10.5281/zenodo.1227121",
        "authors":["Joachim Thiemann","Nobutaka Ito","Emmanuel Vincent"],
        "license_as_stated_in_dataset_description":"CC BY-SA 3.0 Unported",
        "license_source":"https://zenodo.org/records/1227121",
        "use":"local nuisance-noise experiments; no raw media redistribution",
        "assets":records})

if __name__=="__main__":main()
