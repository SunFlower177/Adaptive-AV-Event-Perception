"""Read-only QA of completed native-rate noise waveforms, before encoder processing."""
import argparse,json,hashlib
from collections import defaultdict
import numpy as np
import soundfile as sf
from research.artifacts import ROOT,sha256,write_json
from research.compare_runs import read_run
from research.corruptions import specification

def main():
    parser=argparse.ArgumentParser();parser.add_argument("--population-run",required=True);args=parser.parse_args()
    parent,_,_,path=read_run(args.population_run)
    if parent["config"]["dataset"]!="LLP" or parent["config"]["split"]!="development":
        raise ValueError("Use a completed development population")
    noise=json.loads((ROOT/"configs/noise-assets.lock.json").read_text(encoding="utf-8"))
    code=sha256(ROOT/"research/corruptions.py")
    rows=[];hashes={};sources={}
    for item in parent["dataset_population"]:
        original=ROOT/item["audio"]
        if sha256(original)!=item["audio_sha256"]:raise ValueError("Original audio changed")
        x,sr=sf.read(original,dtype="float32",always_2d=True);x=x.mean(axis=1).astype(np.float64)
        for condition in ("noise_10db","noise_0db"):
            for seed in (13,37,73):
                spec=specification(condition,seed)
                identity={"source":item["audio_sha256"],"spec":spec,"code":code,"noise":noise}
                key=hashlib.sha256(json.dumps(identity,sort_keys=True).encode()).hexdigest()
                wave=ROOT/".cache/corruptions"/(key+".wav");receipt=wave.with_suffix(".json")
                record=json.loads(receipt.read_text(encoding="utf-8"))
                if record["identity"]!=identity or sha256(wave)!=record["audio_sha256"]:raise ValueError("Noise waveform identity changed")
                info=sf.info(wave)
                if info.subtype!="FLOAT" or info.channels!=1 or info.samplerate!=sr:raise ValueError("Unexpected waveform format")
                y,ysr=sf.read(wave,dtype="float32")
                if y.shape!=x.shape or ysr!=sr:raise ValueError("Noise duration/rate differs from source")
                additive=y.astype(np.float64)-x;errors=[];fallback=0
                for start in range(0,len(x),sr):
                    sx=x[start:start+sr];sn=additive[start:start+sr]
                    rx=float(np.sqrt(np.mean(sx*sx)));rn=float(np.sqrt(np.mean(sn*sn)))
                    if rn<=0:raise ValueError("Missing noise energy")
                    if rx>1e-8:errors.append(abs(20*np.log10(rx/rn)-spec["noise_db"]))
                    else:
                        fallback+=1
                        if not np.isclose(rn,1e-3,rtol=1e-5,atol=1e-9):raise ValueError("Silent-source noise fallback mismatch")
                maximum=max(errors,default=0.)
                if maximum>1e-3:raise ValueError("Post-export SNR exceeds 0.001 dB tolerance")
                rows.append({"clip_id":item["clip_id"],"condition":condition,"seed":seed,
                    "max_absolute_snr_error_db":maximum,"silent_source_bins":fallback,
                    "peak_absolute":float(np.max(np.abs(y))),"samples_outside_unit_range":int(np.count_nonzero(np.abs(y)>1)),
                    "waveform_sha256":record["audio_sha256"],"receipt_sha256":sha256(receipt)})
                hashes[wave.relative_to(ROOT).as_posix()]=record["audio_sha256"]
                asset=record["details"]["noise_asset"]
                sources[asset["path"]]=sources.get(asset["path"],0)+1
    grouped=defaultdict(list)
    for row in rows:grouped[row["condition"]].append(row)
    summary=[{"condition":condition,"waveforms":len(values),
        "max_absolute_snr_error_db":max(r["max_absolute_snr_error_db"] for r in values),
        "silent_source_bins":sum(r["silent_source_bins"] for r in values),
        "waveforms_with_samples_above_unit_range":sum(r["samples_outside_unit_range"]>0 for r in values),
        "maximum_absolute_sample":max(r["peak_absolute"] for r in values)}
        for condition,values in sorted(grouped.items())]
    report={"population_run":args.population_run,"population_run_sha256":sha256(path/"run.json"),
        "n_clips":len(parent["dataset_population"]),"waveforms":len(rows),"summary":summary,"per_waveform":rows,
        "noise_asset_waveform_counts":sources,"waveform_sha256":hashes,"corruption_source_sha256":code,
        "generator_sha256":sha256(ROOT/"research/audit_noise_inputs.py"),
        "clap_hook_sha256":sha256(ROOT/".venv/Lib/site-packages/laion_clap/hook.py"),
        "scope":"Native-rate sensor waveform after float export, before CLAP resampling/frontend; no encoder inference or cache generation",
        "validation":"SNR tolerance 0.001 dB per nonsilent bin; silent-source additive RMS 0.001; no clipping or peak renormalization"}
    target=ROOT/"results/processed/populations"/("noise-input-audit-"+args.population_run+".json");write_json(target,report)
    print(json.dumps({"report":str(target),"summary":summary,"noise_asset_counts":sources}),flush=True)

if __name__=="__main__":main()
