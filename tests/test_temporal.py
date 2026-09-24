import ast
import numpy as np
import torch
from numpy.testing import assert_allclose
from research.artifacts import ROOT
from research.temporal import (OriginalThreshold, BoundedThreshold, SafeguardedBBSE,
    fusion, bernoulli_disagreement, contiguous_events, decisiveness)
from label_shift import estimate_labelshift_ratio

def test_original_recurrence_matches_unmodified_source():
    tree=ast.parse((ROOT/"video_parser_optmizer.py").read_text(encoding="utf-8"))
    cls=next(n for n in tree.body if isinstance(n,ast.ClassDef))
    cls.body=[n for n in cls.body if isinstance(n,ast.FunctionDef) and n.name=="set_thresholds"]
    scope={"np":np,"cosine_similarity":torch.nn.functional.cosine_similarity,
           "estimate_labelshift_ratio":estimate_labelshift_ratio}
    exec(compile(ast.fix_missing_locations(ast.Module(body=[cls],type_ignores=[])),"<original>","exec"),scope)
    original=scope["VideoParserOptimizer"]()
    original.threshold_stage1, original.gamma, original.method=0.75,1.0,"bbse-cosine"
    rng=np.random.default_rng(812)
    scores=rng.uniform(0,1,(15,6))
    feats=rng.normal(size=(15,8))
    expected=original.set_thresholds(torch.tensor(scores),list(range(6)),torch.tensor(feats))
    state=OriginalThreshold(6)
    actual=[]
    for t,p in enumerate(scores):
        k=1 if t==0 else torch.nn.functional.cosine_similarity(torch.tensor(feats[t-1:t]),torch.tensor(feats[t:t+1])).item()
        _,threshold=state.step(p,temporal_similarity=k)
        actual.append(threshold)
    assert_allclose(actual,expected,atol=2e-14)

def test_fusion_equal_reliability_and_known_absence():
    p=np.array([0.8,0.5,0.2])
    result,alpha,_=fusion(p,p,mode="reliability")
    assert_allclose(alpha,0.45)
    assert_allclose(result,p)
    result,alpha,_=fusion(p,1-p,mode="reliability",available=(False,True))
    assert alpha==0
    assert_allclose(result,1-p)
    result,_,_=fusion(p,p,available=(False,False))
    assert not result.any()

def test_gate_uses_multilabel_bernoulli_disagreement():
    assert_allclose(bernoulli_disagreement([0,1],[1,0]),1,atol=1e-9)
    assert_allclose(bernoulli_disagreement([0.1,0.8],[0.1,0.8]),0)
    assert_allclose(decisiveness([0,0.5,1]),[1,0,1],atol=1e-9)

def test_bounded_state_long_adversarial_sequence_and_recovery():
    state=BoundedThreshold(4)
    for t in range(2000):
        p=np.ones(4) if t%17 else np.zeros(4)
        _,threshold=state.step(p,temporal_similarity=1)
        assert np.max(np.abs(state.state))<=1+1e-12
        assert np.max(np.abs(threshold-0.75))<=0.1+1e-12
    before=np.abs(state.state).max()
    for _ in range(20):
        state.step(np.ones(4),temporal_similarity=1,gate=np.zeros(4))
    assert np.abs(state.state).max()<=before*0.8**20+1e-12

def test_binary_history_injection_cannot_affect_proposed_state():
    normal,intervened=BoundedThreshold(3),BoundedThreshold(3)
    for t in range(30):
        p=np.array([0.9,0.72,0.2])
        y1,t1=normal.step(p)
        y2,t2=intervened.step(p,history_override=np.zeros(3) if t==0 else None)
        assert_allclose(t1,t2)
        assert_allclose(y1,y2)

def test_original_history_injection_changes_future_threshold():
    normal,intervened=OriginalThreshold(3),OriginalThreshold(3)
    p=np.array([0.9,0.72,0.2])
    normal.step(p)
    intervened.step(p,history_override=np.zeros(3))
    _,t1=normal.step(p)
    _,t2=intervened.step(p)
    assert not np.allclose(t1,t2)

def test_safeguarded_bbse_remains_bounded_with_finite_memory():
    state=SafeguardedBBSE(3)
    for t in range(200):
        _,tau=state.step(np.array([0.99,0.5,0.01]),temporal_similarity=(-1 if t%2 else 1))
        assert np.all((tau>=0.05)&(tau<=0.95))
        assert len(state.history)<=8

def test_contiguous_decoder_preserves_singletons_and_gaps():
    events=contiguous_events(np.array([[1],[0],[1]],dtype=bool),["Speech"])
    assert events==[{"event_label":"speech","start":0,"end":1},{"event_label":"speech","start":2,"end":3}]


def test_unimodal_controls_never_use_other_modality_when_missing():
    a=np.array([.9,.1]);v=np.array([.1,.9])
    audio,_,_=fusion(a,v,mode="audio",available=(False,True))
    visual,_,_=fusion(a,v,mode="visual",available=(True,False))
    np.testing.assert_array_equal(audio,[0,0])
    np.testing.assert_array_equal(visual,[0,0])
