"""Recorded LanguageBind compatibility smoke, separate from benchmark evaluation."""
import argparse,datetime as dt,json,time
import numpy as np
from research.artifacts import RunRecord
from research.languagebind_assets import checkpoint_lock
from research.languagebind_features import LanguageBindFeatures
from research.runtime import configure

def main():
    parser=argparse.ArgumentParser();parser.add_argument("--device",choices=["cpu","cuda"],default="cpu")
    args=parser.parse_args()
    configure()
    import torch,psutil
    torch.set_num_threads(2);torch.manual_seed(42)
    lock=checkpoint_lock();labels=["Speech","Dog","Violin_fiddle"]
    config={"purpose":"compatibility_smoke","backbone":"language_bind","device":args.device,
            "input":"synthetic constant audio and seeded RGB frames; not accuracy data","labels":labels}
    run_id="languagebind-"+args.device+"-smoke-"+dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%S%f")
    with RunRecord(run_id,config,population=[],checkpoints=lock,seed=42,kind="backbone_smoke") as run:
        encoder=LanguageBindFeatures(labels,lock,device=args.device)
        tick=time.perf_counter();_=encoder.model;loaded=time.perf_counter()-tick
        rng=np.random.default_rng(42);predictions={};records={}
        for mode,count in (("image",1),("video",8)):
            frames=rng.integers(0,256,(count,224,224,3),dtype=np.uint8)
            waveform=np.zeros(96000,dtype=np.float32)
            tick=time.perf_counter();outputs=encoder.encode(waveform,frames);elapsed=time.perf_counter()-tick
            if any(value.shape[0]!=1 for value in outputs.values()):raise ValueError("Unexpected branch batch shape")
            predictions[mode]={key:value.tolist() for key,value in outputs.items()}
            records[mode]={"shapes":{key:list(value.shape) for key,value in outputs.items()},"runtime_seconds":elapsed}
        run.finish(metrics={"finite_outputs":True,"exact_checkpoint_keys":True,"model_load_seconds":loaded,
                            "rss_after_bytes":psutil.Process().memory_info().rss,"not_quality_evaluation":True},
                   predictions=predictions,diagnostics={"branches":records,"feature_spec":encoder.spec,
                                                       "checkpoint_loading":encoder.model.loading_info})
        print(json.dumps({"run_id":run_id,"status":"completed","device":args.device,"branches":records}),flush=True)

if __name__=="__main__":main()
