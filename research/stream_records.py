"""Lossless JSON encoding of one causal observation for later CPU-only controls."""
import numpy as np

ARRAY_KEYS=("audio_scores","visual_scores","audio_features","visual_features")
TIME_KEYS=("observed_audio_end","observed_visual_time","emission_time")

def pack_prefix(values):
    arrays={}
    for key in ARRAY_KEYS:
        array=np.asarray(values[key])
        if array.ndim!=1 or array.dtype.kind!="f" or array.dtype.itemsize not in (4,8) or not np.isfinite(array).all():
            raise ValueError("Expected finite floating causal vectors")
        arrays[key]={"dtype":array.dtype.str,"values":array.tolist()}
    return {"arrays":arrays,"times":{key:float(values[key]) for key in TIME_KEYS},
            "available":[bool(x) for x in values["available"]]}

def unpack_prefix(record):
    if set(record["arrays"])!=set(ARRAY_KEYS) or set(record["times"])!=set(TIME_KEYS):
        raise ValueError("Unexpected causal observation fields")
    result={}
    for key in ARRAY_KEYS:
        encoded=record["arrays"][key];dtype=np.dtype(encoded["dtype"])
        if dtype.kind!="f" or dtype.itemsize not in (4,8):raise ValueError("Unsupported causal vector dtype")
        result[key]=np.asarray(encoded["values"],dtype=dtype)
        if result[key].ndim!=1 or not np.isfinite(result[key]).all():raise ValueError("Invalid causal vector")
    result|={key:float(record["times"][key]) for key in TIME_KEYS}
    result["available"]=tuple(record["available"])
    if len(result["available"])!=2 or any(type(x) is not bool for x in result["available"]):
        raise ValueError("Invalid availability flags")
    if not all(np.isfinite(result[key]) for key in TIME_KEYS) or max(result["observed_audio_end"],result["observed_visual_time"])>result["emission_time"]:
        raise ValueError("Invalid/future timestamps")
    return result
