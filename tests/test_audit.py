from research.audit import dataset_manifest, development_split, llp_rows

def test_frozen_development_has_coverage_and_no_leakage():
    manifest, split = dataset_manifest()
    assert len(split["development"]) == 200
    assert len(split["confirmation"]) == 449
    assert not set(split["development"]) & set(split["confirmation"])
    dev = [r for r in llp_rows("val") if r["clip_id"] in split["development"]]
    assert set.union(*(set(r["weak_labels"]) for r in dev)) == set(manifest["labels"]["LLP"])
    assert split == development_split(list(reversed(llp_rows("val"))))
    assert not set(split["development"]) & {r["clip_id"] for r in llp_rows("test")}

def test_expected_populations_are_not_successful_runs():
    manifest, _ = dataset_manifest()
    assert len(manifest["rows"]) == 649 + 1200 + 402
    assert manifest["status"] == "expected_population_not_evaluated"
    assert len(manifest["labels"]["AVE"]) == 28
