import copy
import pytest
from research.causal_matrix import validate_parent

def test_causal_matrix_requires_matching_backbone_and_disjoint_heldout_sources():
    frozen={"population":[{"clip_id":"development","source_id":"dev"}],"checkpoints":{"model":"fixed"}}
    parent={"status":"completed","kind":"frozen_evaluation_matrix","checkpoints":{"model":"fixed"},
        "config":{"dataset":"LLP","split":"confirmation","purpose":"evaluation","backbone":"clip_clap"},
        "dataset_population":[{"clip_id":"heldout","source_id":"other"}]}
    assert validate_parent(parent,frozen)=="confirmation"
    changed=copy.deepcopy(parent);changed["dataset_population"][0]["source_id"]="dev"
    with pytest.raises(ValueError):validate_parent(changed,frozen)
    changed=copy.deepcopy(parent);changed["config"]["backbone"]="language_bind"
    with pytest.raises(ValueError):validate_parent(changed,frozen)
    changed=copy.deepcopy(parent);changed["config"]["purpose"]="smoke"
    with pytest.raises(ValueError):validate_parent(changed,frozen)
