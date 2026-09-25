"""Exhaustively check the event representation behind the original LLP matcher."""
from __future__ import annotations
import argparse,json
import numpy as np
from research.artifacts import ROOT,sha256,write_json

def match_matrix(left,right,threshold=.5):
    left=np.asarray(left,dtype=np.int16);right=np.asarray(right,dtype=np.int16)
    intersection=left@right.T
    union=left.sum(axis=1)[:,None]+right.sum(axis=1)[None,:]-intersection
    if np.any(union<=0):raise ValueError("Events must be nonempty")
    return intersection>=threshold*union

def audit():
    from eval_metrics import extract_event
    length=10
    sequences=((np.arange(2**length)[:,None]>>np.arange(length))&1).astype(np.int16)
    intervals=np.asarray([[int(start<=t<end) for t in range(length)]
        for start in range(length) for end in range(start+1,length+1)],dtype=np.int16)
    lookup={tuple(row):i for i,row in enumerate(intervals)}
    membership=np.zeros((len(sequences),len(intervals)),dtype=np.int16)
    for i,sequence in enumerate(sequences):
        events=extract_event(sequence,length)
        for event in events:membership[i,lookup[tuple(event.astype(int))]]=1
        if not np.array_equal(membership[i]@intervals,sequence):
            raise AssertionError("Original extraction does not reconstruct the binary sequence")
    valid=match_matrix(intervals,intervals)
    degrees=valid.astype(np.int16)@membership.T
    violations=int(np.sum(degrees>1))
    if violations:raise AssertionError("One interval can match multiple maximal events")
    return {"length":length,"binary_sequences":len(sequences),"nonempty_intervals":len(intervals),
        "interval_sequence_degree_checks":int(degrees.size),
        "binary_prediction_target_pairs_covered":int(len(sequences)**2),
        "maximum_matching_degree":int(degrees.max()),"degree_violations":violations,
        "scope":"Class-conditional maximal contiguous binary events, IoU >= 0.5, equal bin widths",
        "conclusion":"Every valid-matching graph has degree at most one, so original any-match and one-to-one counts agree",
        "limits":"Does not apply to arbitrary overlapping or adjacent unmerged event lists, lower IoU thresholds, or changed score aggregation",
        "generator_sha256":sha256(ROOT/"research/audit_event_matching.py"),
        "original_evaluator_sha256":sha256(ROOT/"eval_metrics.py"),
        "strict_evaluator_sha256":sha256(ROOT/"research/evaluate_ave.py"),
        "encoder_inference":False}

def main():
    parser=argparse.ArgumentParser();parser.parse_args()
    result=audit()
    target=ROOT/"results/processed/failures/event-matching-representation-audit.json"
    write_json(target,result);print(json.dumps(result),flush=True)

if __name__=="__main__":main()
