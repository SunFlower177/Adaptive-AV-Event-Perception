"""The declared small component grids and fixed comparison controls."""
from __future__ import annotations
import itertools
from research.engine import ARMS,validate_config

def component_trials(base):
    if base["variant"]!="A0-segment" or base.get("score_scope")!="full_vocabulary":
        raise ValueError("Components require the frozen matched full-vocabulary baseline")
    trials=[]
    def add(name,variant,**changes):
        fusion,threshold=ARMS[variant]
        config=dict(base)|{"variant":variant,"fusion_rule":fusion,"threshold_rule":threshold}|changes
        validate_config(config)
        trials.append({"trial_id":name,"group":variant,"config":config})
    for beta in (.5,1.,2.):add(f"A1-b{beta:.2f}","A1",beta=beta)
    for eta,delta in itertools.product((.1,.2,.5),(.05,.1,.2)):
        add(f"A2-e{eta:.2f}-d{delta:.2f}","A2",eta=eta,delta=delta)
    for beta,eta,delta in itertools.product((.5,1.,2.),(.1,.2,.5),(.05,.1,.2)):
        add(f"A3-b{beta:.2f}-e{eta:.2f}-d{delta:.2f}","A3",beta=beta,eta=eta,delta=delta)
    # A strong static-threshold comparison receives the existing 27 scalar combinations.
    for alpha,tau1,tau2 in itertools.product((.25,.45,.65),(.65,.75,.85),(.65,.75,.85)):
        add(f"static-a{alpha:.2f}-t{tau1:.2f}-r{tau2:.2f}","control_static_threshold",
            alpha=alpha,threshold_stage1=tau1,threshold_stage2=tau2)
    for arm in ("control_audio_only","control_visual_only","control_hard_selection","control_safeguarded_bbse"):
        add(arm,arm)
    return trials
