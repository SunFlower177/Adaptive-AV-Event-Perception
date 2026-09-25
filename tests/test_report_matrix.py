import pytest
from research.artifacts import write_json
from research.report_matrix import load_vectors,primary_contrasts

def test_report_preserves_paired_vectors_and_declared_reference(tmp_path):
    cells=[{"cell_id":"clean","family":"clean","corruption":{"name":"clean"}}]
    index=[]
    for group,offset in (("A0-segment",0),("A2",3)):
        name=group+".json"
        write_json(tmp_path/name,{"per_clip":[
            {"clip_id":"v1","source_id":"s1","metrics":{"avg_type":20+offset}},
            {"clip_id":"v2","source_id":"s2","metrics":{"avg_type":40+offset}}]})
        index.append({"trial_id":group,"cell_id":"clean","metrics_path":name})
    ids,names,vectors=load_vectors(tmp_path,index,cells,["A0-segment","A2"],{"v1":"s1","v2":"s2"})
    assert ids==["v1","v2"] and names==["avg_type"]
    cellscores={}
    subset,_,values=load_vectors(tmp_path,index,cells,["A0-segment","A2"],
        {"v1":"s1","v2":"s2"},{"v2"},cellscores,"avg_type")
    assert subset==["v2"] and values["A2"]["avg_type"]["clean"].tolist()==[43]
    assert cellscores[("A0-segment","clean")]==40
    assert (vectors["A2"]["avg_type"]["family_mean"]-vectors["A0-segment"]["avg_type"]["family_mean"]).tolist()==[3,3]
    with pytest.raises(ValueError,match="source identities"):
        load_vectors(tmp_path,index,cells,["A0-segment","A2"],{"v1":"wrong","v2":"s2"})
    assert primary_contrasts(["A0-segment","A2","A3"],"A2")==[("A0-segment","A2"),("A2","A3")]
    with pytest.raises(ValueError):primary_contrasts(["A0-segment","A2"],"test_winner")
