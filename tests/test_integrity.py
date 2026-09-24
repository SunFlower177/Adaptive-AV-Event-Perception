import json
from research.artifacts import sha256
from research.check_integrity import verify_child_artifacts

def test_child_integrity_detects_changed_missing_and_escaping_outputs(tmp_path):
    run=tmp_path/"run";run.mkdir()
    metrics=run/"metrics-child.json";metrics.write_text("{}",encoding="utf-8")
    predictions=run/"predictions-child.json";predictions.write_text("{}",encoding="utf-8")
    payload={"trial_artifacts":[{"metrics_path":metrics.name,"metrics_sha256":sha256(metrics),
        "predictions_path":predictions.name,"predictions_sha256":sha256(predictions)}]}
    assert verify_child_artifacts(run,payload)==(2,[])
    metrics.write_text('{"changed":true}',encoding="utf-8")
    predictions.unlink()
    count,errors=verify_child_artifacts(run,payload)
    assert count==0 and len(errors)==2
    outside=tmp_path/"outside.json";outside.write_text("{}",encoding="utf-8")
    count,errors=verify_child_artifacts(run,{"stream_artifacts":[{"path":"../outside.json","sha256":sha256(outside)}]})
    assert count==0 and "escapes" in errors[0]
