import ast
from pathlib import Path
from research.artifacts import ROOT

def original_interval_parser():
    tree = ast.parse((ROOT / "video_parser_optmizer.py").read_text(encoding="utf-8"))
    cls = next(node for node in tree.body if isinstance(node, ast.ClassDef))
    methods = {"optimize_video_events", "increment_end_times", "merge_consecutive_segments", "filter_events"}
    cls.body = [n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name in methods]
    scope = {}
    exec(compile(ast.fix_missing_locations(ast.Module(body=[cls], type_ignores=[])), "<original>", "exec"), scope)
    return scope["VideoParserOptimizer"]()

def decode(times):
    parser = original_interval_parser()
    events = {f"frame-{t}": ["Speech"] for t in times}
    for function in (parser.optimize_video_events, parser.increment_end_times,
                     parser.merge_consecutive_segments, parser.filter_events):
        events = function(events)
    return events

def test_historical_singleton_loss_is_preserved():
    assert decode([2]) == {}
    assert decode([2, 3]) == {"Speech": [[2, 4]]}

def test_historical_gap_merge_is_preserved():
    assert decode([0, 1, 3, 4]) == {"Speech": [[0, 5]]}

def test_root_audio_export_remains_historically_wrong():
    tree = ast.parse((ROOT / "main.py").read_text(encoding="utf-8"))
    assignments = [n for n in ast.walk(tree) if isinstance(n, ast.Assign) and
                   any(isinstance(t, ast.Name) and t.id == "predictions" for t in n.targets)]
    dictionary = assignments[0].value
    mapping = {k.value: v.id for k, v in zip(dictionary.keys, dictionary.values)}
    assert mapping["audio"] == "video_candidates"
