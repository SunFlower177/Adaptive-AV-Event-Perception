"""Freeze the declared 9.85-second tail-duration sensitivity without consulting scores."""
import argparse,json
from fractions import Fraction
from research.artifacts import ROOT,sha256,write_json

def minimum_duration(receipt):
    audio=Fraction(receipt["audio_samples"],receipt["native_audio_sample_rate"])
    video=[row for row in receipt["probe"]["streams"] if row["codec_type"]=="video"]
    if len(video)!=1:raise ValueError("Expected one video stream")
    stream=video[0]
    duration=(int(stream["duration_ts"])*Fraction(stream["time_base"])
              if "duration_ts" in stream and "time_base" in stream else Fraction(stream["duration"]))
    if min(audio,duration)<=0:raise ValueError("Nonpositive duration")
    return min(audio,duration)

def main():
    parser=argparse.ArgumentParser();parser.add_argument("--split",choices=["development","confirmation","test"],required=True)
    args=parser.parse_args()
    source=ROOT/"configs"/("llp_"+args.split+"_available.json")
    ids=json.loads(source.read_text(encoding="utf-8"))
    included=[];excluded=[];records=[]
    for clip_id in ids:
        receipt_path=ROOT/"datasets/LLP/receipts"/(clip_id+".json")
        receipt=json.loads(receipt_path.read_text(encoding="utf-8"))
        if receipt["status"]!="completed":raise ValueError("Frozen available clip no longer completed")
        try:
            duration=minimum_duration(receipt)
            entry={"clip_id":clip_id,"minimum_seconds":float(duration),"eligible":duration>=Fraction(197,20)}
        except (KeyError,ValueError,ZeroDivisionError) as exc:
            entry={"clip_id":clip_id,"eligible":False,"reason":"missing/invalid duration: "+str(exc)}
        entry["receipt_sha256"]=sha256(receipt_path);records.append(entry)
        (included if entry["eligible"] else excluded).append(clip_id)
    output=ROOT/"configs"/("llp_"+args.split+"_duration985.json")
    if output.exists() and json.loads(output.read_text(encoding="utf-8"))!=included:
        raise ValueError("Refusing silent revision of duration sensitivity")
    write_json(output,included)
    report={"split":args.split,"available":len(ids),"included":len(included),"excluded":excluded,
        "criterion":"min(extracted PCM sample count/native rate, acquisition-probe video-stream duration) >= 9.85 seconds",
        "scope":"Tail-duration sensitivity, not proof that every media frame decodes; primary acquisition validates midpoint coverage",
        "population_sha256":sha256(source),"sensitivity_sha256":sha256(output),"records":records,
        "no_predictions_used":True,"primary_population_unchanged":True}
    write_json(ROOT/"results/processed/populations"/("llp_"+args.split+"_duration985.json"),report)
    print(json.dumps({k:v for k,v in report.items() if k!="records"}),flush=True)

if __name__=="__main__":main()
