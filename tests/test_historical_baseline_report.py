import copy
import pytest
from research.report_historical_baseline import source_population, validate_fixed, validate_normalization_pair


def test_paired_populations_reject_duplicate_sources_and_match_media():
    rows = [{"clip_id": "a", "source_id": "s1", "video_sha256": "v1", "audio_sha256": "a1"},
            {"clip_id": "b", "source_id": "s2", "video_sha256": "v2", "audio_sha256": "a2"}]
    baseline = source_population({"dataset_population": rows})
    assert baseline == source_population({"dataset_population": list(reversed(rows))})
    changed = copy.deepcopy(rows)
    changed[1]["video_sha256"] = "changed"
    assert baseline != source_population({"dataset_population": changed})
    changed[1]["source_id"] = "s1"
    with pytest.raises(ValueError, match="unique"):
        source_population({"dataset_population": changed})


def test_fixed_derivation_rejects_other_heads_audio_and_scalar_changes():
    release = {"audio": [{"s": ["visual"]}], "video": [{"s": ["visual"]}], "combined": [{"s": ["joint"]}]}
    raw_audio = [{"s": ["original audio"]}]
    fixed = release | {"audio": raw_audio}
    config = {"variant": "A0-release", "alpha": .45, "threshold_stage1": .75}
    corrected = config | {"variant": "A0-fixed", "parent_run": "r", "parent_run_sha256": "sha",
                          "execution": "saved re-export"}
    validate_fixed(release, fixed, raw_audio, config, corrected, "r", "sha")
    for bad in (fixed | {"audio": release["audio"]}, fixed | {"combined": []}, fixed | {"video": []}):
        with pytest.raises(ValueError):
            validate_fixed(release, bad, raw_audio, config, corrected, "r", "sha")
    for bad in (corrected | {"alpha": .5}, corrected | {"parent_run_sha256": "different"}):
        with pytest.raises(ValueError):
            validate_fixed(release, fixed, raw_audio, config, bad, "r", "sha")


def test_normalization_pair_requires_every_other_setting_identical():
    full = {"variant": "A0-segment", "score_scope": "full_vocabulary", "alpha": .45,
            "threshold_stage1": .65, "threshold_stage2": .85}
    candidate = full | {"variant": "engineering_candidate_normalization", "score_scope": "candidate_subset"}
    validate_normalization_pair(full, candidate)
    for changed in (candidate | {"alpha": .65}, candidate | {"threshold_stage2": .75}):
        with pytest.raises(ValueError, match="unmatched"):
            validate_normalization_pair(full, changed)
