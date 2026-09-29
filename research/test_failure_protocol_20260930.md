# Full-test failure review protocol - 30 September 2026

Status: prepared before any partial test quality review; not executed.
This successor rebinds the [original 29 September declaration](test_failure_protocol.md)
to the resumed run after the second interruption. The original document, spec
and readiness record are preserved; analysis rules and sources are unchanged.
The frozen test remains the sole encoder workload. This is a required descriptive
failure analysis, not an extra tuning pass or a new confirmatory hypothesis.
The rules copy the completed confirmation audit, including both improvement
and decline examples. Selected extremes illustrate mechanisms; their magnitudes
do not estimate prevalence.

## Inputs and gate

Offline parent: matrix-llp-test-20260929T231354821493.
Its 947 clips, 28 cells and 11 groups remain frozen. Wait for the entire
results/processed/queues/core-test-20260929T231217122280.json block to finish,
including cached causal predictions, reports and integrity checks.

The 13-stage offline spec is [test_failure_audit_20260930.json](../configs/test_failure_audit_20260930.json).
The existing queue validates stage syntax and waits for its offline parent.
It does **not** enforce the stronger complete-driver requirement or its metadata
source hashes. Therefore the launch guard below is required. Do not start a
second waiting queue during the test.

[Readiness](../results/processed/test-failure-readiness-20260930.json) records
structural validation and unchanged analysis-source hashes. It does not claim
completed test inputs or successful analysis.

## Fixed analysis scope

- All 28 cells: paired binary changes for A1 against A0-segment, A2 against static,
  and cached A5 against A4. Report all three heads and retain losses.
- Clean: per-class strict segment/event counts and duration summaries for A0-segment,
  A1, A2, A3, A4 and A5; preserve original video averages and separate pooled metrics.
- Clean offline: stage attribution for A0-segment, A1, A2 and static; exact verifier
  reconstruction for these plus A3. The CPU trace path refuses encoder inference.
- Cases: at most one largest positive and one largest negative joint segment-F1
  difference per comparison, restricted to nonempty joint targets with clip-ID ties.
  If a direction has no eligible example, retain its absence. Add one baseline
  worst strict joint-event-F1 case using the established FN-bin/clip-ID tie breaks.
- All 28 offline cells: the existing A2 threshold-activity diagnostic, using frozen
  A2 and its matched static control. This does not replace the mechanism experiment.

No new confidence interval, quality-dependent figure rule, cutoff, reset policy or
scalar is introduced here. Contrast definitions and primary estimands remain frozen.

## Commands after the driver is completed

Run from the repository root. Unique log filenames prevent accidental replacement
of an earlier completed review; if any already exists, inspect and reuse its
verified outputs before executing that stage again. The following is a command
list, not a launched worker.

```powershell
$testDriver = Get-Content results/processed/queues/core-test-20260929T231217122280.json -Raw | ConvertFrom-Json
$testAuditSpec = Get-Content configs/test_failure_audit_20260930.json -Raw | ConvertFrom-Json
if ($testDriver.status -ne 'completed' -or $testDriver.test_run -ne $testAuditSpec.wait_for_run -or -not $testDriver.causal_test_run) {
    throw 'Full frozen test/report/causal/integrity block must complete first.'
}
foreach ($sourceIdentity in $testAuditSpec.source_sha256.PSObject.Properties) {
    if ((Get-FileHash -LiteralPath $sourceIdentity.Name -Algorithm SHA256).Hash.ToLowerInvariant() -ne $sourceIdentity.Value) {
        throw ('Analysis source changed: ' + $sourceIdentity.Name)
    }
}
$offlineTestRun = $testDriver.test_run
$causalTestRun = $testDriver.causal_test_run
$offlineFailureLog = 'results/logs/test-offline-failure-review-20260930.log'
if (Test-Path -LiteralPath $offlineFailureLog) { throw 'Inspect existing offline review before rerunning.' }
.venv/Scripts/python.exe -m research.followup_queue --spec configs/test_failure_audit_20260930.json *> $offlineFailureLog
if ($LASTEXITCODE -ne 0) { throw 'Offline review failed; preserve and inspect its stage journal/logs.' }

$causalCompareLog = 'results/logs/test-causal-failure-review-20260930.log'
if (Test-Path -LiteralPath $causalCompareLog) { throw 'Inspect existing causal comparison before rerunning.' }
.venv/Scripts/python.exe -m research.compare_saved_predictions --run-id $causalTestRun --reference A4 --candidate A5 --plot-cell clean-seed13 --plot-per-direction 1 *> $causalCompareLog
if ($LASTEXITCODE -ne 0) { throw 'Causal comparison failed.' }
foreach ($causalTrial in @('A4', 'A5')) {
    $causalDiagnosticLog = 'results/logs/test-clean-diagnostic-' + $causalTrial + '-20260930.log'
    if (Test-Path -LiteralPath $causalDiagnosticLog) { throw 'Inspect existing causal diagnostic before rerunning.' }
    .venv/Scripts/python.exe -m research.diagnose_run --run-id $causalTestRun --trial-id $causalTrial --cell-id clean-seed13 --plot-cases 0 *> $causalDiagnosticLog
    if ($LASTEXITCODE -ne 0) { throw ('Causal diagnostic failed: ' + $causalTrial) }
}

$failureSummaryLog = 'results/logs/test-failure-evidence-20260930.log'
if (Test-Path -LiteralPath $failureSummaryLog) { throw 'Inspect existing failure summary before rerunning.' }
.venv/Scripts/python.exe -m research.report_failure_evidence --offline-run $offlineTestRun --causal-run $causalTestRun --output-name test-failure-evidence-20260930 *> $failureSummaryLog
if ($LASTEXITCODE -ne 0) { throw 'Failure-evidence consistency checks failed.' }

$thresholdActivityLog = 'results/logs/test-threshold-activity-20260930.log'
if (Test-Path -LiteralPath $thresholdActivityLog) { throw 'Inspect existing threshold activity before rerunning.' }
.venv/Scripts/python.exe -m research.audit_threshold_activity --run-id $offlineTestRun --bounded-trial A2 --static-trial control_static_threshold *> $thresholdActivityLog
if ($LASTEXITCODE -ne 0) { throw 'Threshold-activity audit failed.' }
```

The date labels identify this protocol, not a promised execution date.
If the test is interrupted again, preserve this declaration and change only the
resolved complete-parent identities in a documented successor spec after checking
the same frozen population/settings. Never rerun inherited completed cells.

## Review and handoff

Verify terminal input hashes and figure/count identities; compare threshold stage
counts with the clean attribution. Inspect all generated PNGs and preserve PDFs.
Index logs, reports and figures with their hashes, then update the research report
and thesis Experiments with positive, negative and unresolved results. Keep the
independent test distinct from confirmation and report family/metric tradeoffs.

Run this CPU review before the raw continuous smoke, so it cannot contaminate live
latency measurements. It adds no encoder experiment and does not widen the declared
streaming/transfer/ablation scope. Subsequent GPU order stays in
[CURRENT_EXECUTION_STATUS.md](CURRENT_EXECUTION_STATUS.md).
