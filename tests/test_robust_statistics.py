import pytest
from research.robust_statistics import family_vectors,paired_family_comparison

def example():
    cells=[{"cell_id":key,"family":family,"corruption":{"name":condition}}
        for key,family,condition in [("clean","clean","clean"),("a","noise","low"),("b","noise","low"),("c","noise","high")]]
    rows=[{"cell_id":c["cell_id"],"per_clip":[{"clip_id":clip,"source_id":clip,"metrics":{"avg_type":value+offset}}
        for clip,offset in [("v0",0),("v1",10)]]} for c,value in zip(cells,[10,20,40,90])]
    return cells,rows

def test_seeds_and_severities_are_averaged_within_each_paired_video():
    cells,rows=example();ids,vectors=family_vectors(rows,cells)
    assert ids==["v0","v1"]
    assert vectors["noise"].tolist()==[60.,70.]
    assert vectors["family_mean"].tolist()==[35.,45.]
    contrasts=paired_family_comparison((ids,vectors),(ids,{k:v+2 for k,v in vectors.items()}))
    assert all(r["mean_difference"]==r["ci95_low"]==r["ci95_high"]==2 for r in contrasts)

def test_robust_pairing_rejects_partial_unmatched_or_duplicate_source_data():
    cells,rows=example()
    with pytest.raises(ValueError):family_vectors(rows[:-1],cells)
    rows[1]["per_clip"].pop()
    with pytest.raises(ValueError):family_vectors(rows,cells)
    cells,rows=example()
    for cell in rows:cell["per_clip"][1]["source_id"]="v0"
    with pytest.raises(ValueError,match="cluster"):family_vectors(rows,cells)
