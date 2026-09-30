"""Annotation-bin onset/offset diagnostics, separate from processing latency."""
from __future__ import annotations
import numpy as np

def binary_array(value):
    array=np.asarray(value)
    if array.ndim!=2 or not np.isin(array,[0,1]).all():raise ValueError("Expected binary T-by-C decisions")
    return array.astype(bool)

def transition_records(prediction,truth,candidates=None):
    p,y=binary_array(prediction),binary_array(truth)
    if p.shape!=y.shape or not len(p):raise ValueError("Mismatched/empty transition sequence")
    active=None if candidates is None else binary_array(candidates)
    if active is not None and active.shape!=p.shape:raise ValueError("Candidate shape mismatch")
    length,classes=y.shape;rows=[]
    for c in range(classes):
        changes=np.diff(np.r_[False,y[:,c],False].astype(int))
        starts=np.flatnonzero(changes==1);ends=np.flatnonzero(changes==-1)
        for i,(start,end) in enumerate(zip(starts,ends)):
            hits=np.flatnonzero(p[start:end,c])
            hit=int(start+hits[0]) if len(hits) else None
            next_onset=int(starts[i+1]) if i+1<len(starts) else length
            gap_end=next_onset
            clear=np.flatnonzero(~p[end:gap_end,c])
            on_at_end=bool(p[end-1,c])
            offset_eligible=bool(on_at_end and gap_end>end)
            row={"category_index":c,"start_bin":int(start),"end_bin":int(end),
                "event_length_bins":int(end-start),"first_detected_bin":hit,
                "missed_during_event":hit is None,"event_positive_bin_recall":float(p[start:end,c].mean()),
                "preactive_before_onset":bool(p[start-1,c]) if start else None,
                "onset_delay_bins":None if hit is None else int(hit-start),
                "first_detection_emission_delay_seconds":None if hit is None else int(hit+1-start),
                "onset_observation_horizon_bins":int(end-start),
                "active_at_last_event_bin":on_at_end,"offset_eligible":offset_eligible,
                "offset_negative_horizon_bins":int(gap_end-end),
                "offset_delay_bins":int(clear[0]) if offset_eligible and len(clear) else None,
                "offset_right_censored":bool(offset_eligible and not len(clear)),
                "following_gap_false_positive_bins":int(p[end:gap_end,c].sum())}
            if active is not None:
                candidate_hits=np.flatnonzero(active[start:end,c])
                row|={"candidate_preactive":bool(active[start-1,c]) if start else None,
                      "candidate_activation_delay_bins":int(candidate_hits[0]) if len(candidate_hits) else None}
            rows.append(row)
    return rows

def transition_summary(prediction,truth,records):
    p,y=binary_array(prediction),binary_array(truth)
    if p.shape!=y.shape:raise ValueError("Mismatched transition summary")
    detected=[r for r in records if not r["missed_during_event"]]
    reactive=[r for r in detected if r["preactive_before_onset"] is False]
    offsets=[r for r in records if r["offset_eligible"]]
    negative=int((~y).sum())
    return {"n_events":len(records),"n_detected_events":len(detected),"n_missed_events":len(records)-len(detected),
        "n_detected_preactive":sum(r["preactive_before_onset"] is True for r in detected),
        "n_onsets_at_sequence_start":sum(r["preactive_before_onset"] is None for r in records),
        "detected_nonpreactive_mean_onset_delay_bins":float(np.mean([r["onset_delay_bins"] for r in reactive])) if reactive else None,
        "n_detected_nonpreactive":len(reactive),"n_offset_eligible":len(offsets),
        "n_offset_censored":sum(r["offset_right_censored"] for r in offsets),
        "negative_class_bins":negative,"false_positive_class_bins":int((p&~y).sum()),
        "negative_bin_false_positive_rate":float((p&~y).sum()/negative) if negative else None,
        "interpretation":"Conditional detection delay is not processing latency; preactivation, misses, censoring and false positives must be reported together"}
