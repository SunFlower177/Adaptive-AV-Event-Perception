"""Freeze synthetic continuous streams using media validity, never predictions."""
from __future__ import annotations
import argparse,collections,hashlib,json
from research.artifacts import ROOT,sha256,write_json
from research.populations import population_for

def build(rows,receipts,split,clips_per_stream=10,seed=42):
    if clips_per_stream<2:raise ValueError("A continuous stream needs at least two clips")
    eligible=[row for row in rows if receipts[row["clip_id"]]["audio_samples"]/
              receipts[row["clip_id"]]["native_audio_sample_rate"]>=10]
    rates=collections.Counter(receipts[row["clip_id"]]["native_audio_sample_rate"] for row in eligible)
    if not rates:raise ValueError("No complete native-rate audio")
    sample_rate=min(rates,key=lambda sr:(-rates[sr],sr))
    chosen=[row for row in eligible if receipts[row["clip_id"]]["native_audio_sample_rate"]==sample_rate]
    chosen.sort(key=lambda row:hashlib.sha256(f"{seed}:{row['clip_id']}".encode()).hexdigest())
    complete=len(chosen)//clips_per_stream*clips_per_stream
    groups=[{"stream_id":f"{split}-{i//clips_per_stream:03d}","clip_ids":[r["clip_id"] for r in chosen[i:i+clips_per_stream]]}
            for i in range(0,complete,clips_per_stream)]
    if not groups:raise ValueError("No complete stream group")
    return {"dataset":"LLP","split":split,"seed":seed,"sample_rate":sample_rate,
            "clips_per_stream":clips_per_stream,"streams":groups,"orders":["forward","reverse"],
            "selection":"most common native rate among complete >=10-second waveforms; SHA ranking; no model scores",
            "profiles":["clean","staged_noise_blur"],"condition_policy":"10-clip streams: clean 0:30, noise 0 dB 30:60, blur sigma4 60:90, clean 90:100",
            "label_protocol":"clean-source recovery; concatenated labels; no cross-clip annotation of natural continuity",
            "synthetic_stream_caveat":"Artificial hard cuts and ordering; not natural long-video generalization",
            "omitted_ids":sorted({r["clip_id"] for r in rows}-{r["clip_id"] for r in chosen[:complete]}),
            "group_cluster":"Bootstrap stream groups, averaging the two orders first; never resample individual seconds"}

def main():
    parser=argparse.ArgumentParser();parser.add_argument("--split",choices=["development","confirmation","test"],required=True)
    args=parser.parse_args()
    frozen=ROOT/"configs"/("llp_"+args.split+"_available.json")
    ids=json.loads(frozen.read_text(encoding="utf-8"))
    available,_=population_for("LLP",args.split);by_id={r["clip_id"]:r for r in available}
    rows=[by_id[key] for key in ids]
    receipts={r["clip_id"]:json.loads((ROOT/"datasets/LLP/receipts"/(r["clip_id"]+".json")).read_text(encoding="utf-8")) for r in rows}
    spec=build(rows,receipts,args.split)
    spec["population_sha256"]=sha256(frozen)
    path=ROOT/"configs"/("streams_llp_"+args.split+".json")
    if path.exists() and json.loads(path.read_text(encoding="utf-8"))!=spec:
        raise ValueError("Refusing silent stream population revision")
    write_json(path,spec)
    print(json.dumps({"streams":len(spec["streams"]),"seconds_per_stream":spec["clips_per_stream"]*10,
                      "sample_rate":spec["sample_rate"],"omitted_clips":len(spec["omitted_ids"])}),flush=True)

if __name__=="__main__":main()
