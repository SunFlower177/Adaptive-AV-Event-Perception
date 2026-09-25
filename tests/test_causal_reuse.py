import pytest
from research.causal_reuse import function_tree,literal_assignment

def test_causal_reuse_computation_fingerprint_ignores_layout_but_not_semantics():
    first="PREFIX_KEYS=('audio',)\ndef f(x):\n    return x+1\n"
    reformatted="# orchestration comment\nPREFIX_KEYS = ('audio',)\n\ndef f(x):\n    return x + 1\n"
    changed=first.replace("x+1","x+2")
    assert function_tree(first,"f")==function_tree(reformatted,"f")
    assert function_tree(first,"f")!=function_tree(changed,"f")
    assert literal_assignment(first,"PREFIX_KEYS")==literal_assignment(reformatted,"PREFIX_KEYS")
    assert literal_assignment(first.replace("'audio'","'global_audio'"),"PREFIX_KEYS")!=literal_assignment(first,"PREFIX_KEYS")
    with pytest.raises(ValueError):function_tree(first,"absent")
