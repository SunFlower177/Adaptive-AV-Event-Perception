import pytest
from research.followup_queue import resolve_stage,validate_stage

def test_queue_reports_exact_previous_completed_run_without_mutating_spec():
    stage={"module":"research.report_causal_matrix","args":["--run-id","{previous_run_id}"],"expectation":"command_success"}
    resolved=resolve_stage(stage,[{"run_id":"measured-run","run_sha256":"hash"}])
    assert resolved["args"]==["--run-id","measured-run"]
    assert stage["args"][-1]=="{previous_run_id}"
    assert validate_stage(resolved)[-1]=="measured-run"
    with pytest.raises(ValueError):resolve_stage(stage,[])
    with pytest.raises(ValueError):resolve_stage(stage,[{"run_id":"a"},{"run_id":"b"}])
    with pytest.raises(ValueError):validate_stage(stage|{"module":"unapproved.module"})
