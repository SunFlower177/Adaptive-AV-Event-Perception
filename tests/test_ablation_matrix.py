import yaml
from research.artifacts import ROOT
from research.ablation_matrix import planned_trials,static_identity

def test_static_reuse_requires_matching_scores_candidates_and_verifier():
    base=yaml.safe_load((ROOT/"configs/a2.yaml").read_text())|{"score_scope":"full_vocabulary"}
    static=base|{"variant":"control_static_threshold","threshold_rule":"static","eta":.5,"delta":.2,"gamma":4,"beta":2}
    trials=planned_trials(base,[{"trial_id":"static","config":static}])
    lookup={t["trial_id"]:t for t in trials}
    assert lookup["matched_static_threshold"]["reuse_parent_trial"]=="static"
    assert lookup["without_outer_threshold_clip"]["reuse_parent_trial"]=="A2"
    for changed in (static|{"alpha":.65},static|{"threshold_stage2":.85},static|{"candidate_filter":"none"}):
        got=planned_trials(base,[{"trial_id":"wrong","config":changed}])
        assert "reuse_parent_trial" not in next(t for t in got if t["trial_id"]=="matched_static_threshold")
    # A3 delta=0 still has dynamic fusion and cannot reuse the fixed-fusion static control.
    a3=base|{"variant":"A3","fusion_rule":"reliability"}
    assert static_identity(a3|{"threshold_rule":"static"})!=static_identity(static)
    assert "reuse_parent_trial" not in next(t for t in planned_trials(a3,[{"trial_id":"static","config":static}])
                                           if t["trial_id"]=="matched_static_threshold")


def test_ablation_error_counts_do_not_invent_recall_for_empty_truth():
    from research.report_ablations import count_errors
    values=count_errors([[1,1,0,0]],[[1,0,1,1]])
    assert values=={"target_bins":2,"true_positive_bins":1,"false_positive_bins":2,
                   "false_negative_bins":1,"positive_bin_recall":.5}
    empty=count_errors([[0,0]],[[1,0]])
    assert empty["positive_bin_recall"] is None and empty["false_positive_bins"]==1
