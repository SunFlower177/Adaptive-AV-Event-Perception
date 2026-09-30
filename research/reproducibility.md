# Reproducibility status

For current commands and populations use [REPRODUCE_RESULTS.md](REPRODUCE_RESULTS.md).
This file preserves the chronological engineering record; earlier pending states
and commands may be superseded. Final archive/restoration evidence is still pending.

The repository is under version control. Root AV2A implementation files remain
unchanged. All additions live under research/, configs/, scripts/, tests/ and results/.

Windows setup (workspace-only; no global CUDA or driver changes):

    powershell -ExecutionPolicy Bypass -File scripts/bootstrap.ps1
    .bootstrap/Scripts/uv.exe pip install --python .venv/Scripts/python.exe -r configs/requirements-encoders.txt
    .venv/Scripts/python.exe -m research.audit
    .venv/Scripts/python.exe -m pytest tests -q
    .venv/Scripts/python.exe -m research.assets --prepare
    .venv/Scripts/python.exe -m research.smoke --stage imports
    .venv/Scripts/python.exe -m research.smoke --stage gpu
    .venv/Scripts/python.exe -m research.smoke --stage model

Set UV_CACHE_DIR to the workspace .cache/uv directory before uv commands.
Encoder experiments use local caches and offline mode. Asset preparation is a
separate explicit network operation with revision and checksum records.

The first baseline import command reached the final print but failed because
Windows command-line quoting removed quotes around its string. Retain that log
as a failed invocation. Module-based commands avoid this issue. Imports also
revealed CLAP's implicit BERT/BART tokenizer downloads; those auxiliary tokenizers
must be pinned even though the selected text encoder is RoBERTa.

Expected populations and actual available media are distinct. The initial
manifest lists 2251 expected clips. Current acquisition and pilot evidence are
reported below; no complete held-out benchmark has run yet.

RunRecord creates immutable run directories with configurations, population,
checkpoint identities, environment/hardware, Git state, predictions, metrics,
diagnostics, runtime and completion status. Exceptions produce failure records.
A runner cannot claim completion without recording all required output files.
Results/manifest.jsonl indexes terminal runs; tables must be computed from these
artifacts, not copied by hand.


## Implemented experiment commands (PowerShell)

Run from the repository root, using the isolated research Python:

    .venv/Scripts/python.exe -m pytest tests -q
    .venv/Scripts/python.exe -m research.run_segment --config configs/a0_segment.yaml --population configs/smoke_population.json --purpose smoke
    .venv/Scripts/python.exe -m research.run_segment --config configs/a5.yaml --population configs/smoke_population.json --purpose smoke
    .venv/Scripts/python.exe -m research.verify_causality
    .venv/Scripts/python.exe -m research.runtime_pilot --dataset AVE --clips 100
    .venv/Scripts/python.exe -m research.error_propagation --sequences 32
    .venv/Scripts/python.exe -m research.report_engineering

Use configs/a1.yaml through a4.yaml to select the other independent arms.
Run IDs are unique; old runs are never overwritten. A second runtime pilot may
hit feature caches: it must not be reported as fresh encoder throughput.
Each new run now includes a source.zip snapshot and file hashes, covering
uncommitted research files in addition to its Git revision and dirty-state log.

The frozen smoke population contains only two videos and cannot support
benchmark claims. Full evaluation and controls remain pending; see experiments.md.

## Full development execution and recorded selection

Development media availability is frozen at 166/200 preselected clips, with
all 25 weak-label categories represented. The missing 34 have explicit receipts.
All 402 canonical AVE test clips are present. Both 100-clip LLP and AVE hardware
pilots have completed; these are throughput measurements, not complete benchmarks.

    .venv/Scripts/python.exe -m research.freeze_population --split development
    .venv/Scripts/python.exe -m research.acquire_llp_batch --split confirmation --limit 449 --workers 2 --cleanup-generated-sources
    .venv/Scripts/python.exe -m research.error_propagation_real --population configs/pilot_llp_population.json --purpose mechanism
    .venv/Scripts/python.exe -m research.report_mechanism --run-id propagation-real-mechanism-20260924T135047619464

Set process-local OPENBLAS_NUM_THREADS, MKL_NUM_THREADS and OMP_NUM_THREADS to
1 before scalar sweeps; the environment summary records them. The integration
audit verified identical metrics and prediction-file hashes for all 54 trials
with/without this setting on the two-clip smoke. It is not a clean timing
comparison because the second invocation also reused interval caches.

    .venv/Scripts/python.exe -m research.sweep --spec configs/search_static_clean.json
    .venv/Scripts/python.exe -m research.sweep --spec configs/search_static_robust.json

Sweep progress and all per-trial predictions/metrics are retained under the run
directory. A smoke --limit is explicitly tagged and cannot stand for full
development selection. The clean sweep is exploratory; freezing final settings
requires review of the full family-balanced robustness criterion.

PowerShell can return a nonzero shell status when native dependency warnings
are redirected despite successful Python completion. Validate run.json status
and required output hashes; never infer experimental success from the last
console line alone. Avoid ErrorActionPreference=Stop around model commands.

## Causal search, continuous replay, and queued integration

    python -m research.causal_sweep --spec configs/search_causal_clean.json --parent-run sweep-static-clean-20260924T140255421225
    python -m research.causal_sweep --spec configs/search_causal_robust.json --parent-run sweep-static-robust-20260924T141444984283
    python -m research.run_continuous --streams configs/streams_llp_development.json --limit-streams 1 --profile clean --purpose smoke
    python -m research.run_continuous --streams configs/streams_llp_development.json --limit-streams 1 --profile staged_noise_blur --purpose smoke
    python -m research.languagebind_smoke --device cuda
    python -m research.diagnose_run --run-id a0-segment-pilot-20260924T134529728638

The first causal search is complete; the others depend on the current GPU queue.
The cached causal runner requires a completed parent and the exact frozen
development population. It excludes all whole-video arrays. Prefix arrays are
not a substitute for raw streaming latency measurement.

To continue the declared follow-up sequence after the static sweep:

    python -m research.followup_queue --spec configs/after_static_sweep.json

Do not start a duplicate queue. Its JSON journal under results/processed/queues/
records PID, prerequisite, commands, per-stage logs, return codes and hashes.
It waits at most twelve hours for the named already-running prerequisite and
does not run follow-ups after a failed or missing prerequisite process.
Successful inference stages require new completed run records with matching
metrics/predictions/diagnostics hashes. It performs no parameter freeze or test
quality evaluation. Research conclusions still require review of the results.

    python -m research.check_integrity

This additionally verifies indexed trial and continuous-stream child files.
Legacy runs without original output hashes retain that explicit limitation.

## Resumed P0 stage

The checkpoint was verified before any work; evidence is in
results/processed/resumption/2026-09-25.json. The resumed robustness run is
sweep-static-robust-20260925T013740189165; do not start a duplicate.
Do not reuse the old follow-up queue, whose prerequisite is the paused parent.

Pending acquisition command (already running after the explicit resume):

    python -m research.acquire_llp_batch --split test --limit 996 --workers 2 --cleanup-generated-sources --resume-from results/processed/acquisition/llp-batch-20260924T144407541958.json

After full baseline completion and review, the prepared next steps are:

    python -m research.report_robust_selection --run-id sweep-static-robust-20260925T013740189165
    python -m research.freeze_static_baseline --parent-run sweep-static-robust-20260925T013740189165
    python -m research.component_search --baseline-freeze configs/frozen/static_baseline.json --condition-scope clean --limit 2
    python -m research.component_search --baseline-freeze configs/frozen/static_baseline.json --condition-scope robust

The freeze and component search have not yet run. A partial baseline cannot
produce the required freeze. The two-clip component call is a new integration
check, not a replay of previous completed experiments.

After the full component search completes, inspect the generated group report:

    python -m research.report_components --run-id COMPONENT_RUN --baseline-freeze configs/frozen/static_baseline.json

Only after reviewing the actual clean/family tradeoffs, add
--freeze-output configs/frozen/components.json. This fixes scalar settings and
the A3 comparison reference; it does not declare efficacy. Do not select from
confirmation/test results. Thesis draft text is in thesis_method.md and
thesis_experiments.md; final numerical tables remain generated from saved runs.

Prepared held-out commands (run only after development freezes and review):

    python -m research.evaluate_matrix --component-freeze configs/frozen/components.json --split confirmation --population configs/llp_confirmation_available.json --condition-scope robust --check-only
    python -m research.evaluate_matrix --component-freeze configs/frozen/components.json --split confirmation --population configs/llp_confirmation_available.json --condition-scope robust
    python -m research.report_matrix --run-id MATRIX_RUN

The matrix's --resume-from STOPPED_RUN reuses complete verified cells; the same
config, selected media and prediction semantics are required. Transfer uses
--dataset AVE --split test with an explicit frozen available-ID file and
--condition-scope representative. The existing ave_canonical_test.json is an
annotation document, not that ID-list file. Do not pass it as --population.

## Reusing causal clean results after resumed baseline completion

The completed nine-trial clean A4 search must not be repeated inside its
robustness search. causal_sweep now accepts --reuse-completed
sweep-causal-clean-20260924T144830074686. Read-only validation passed for all
nine trials, 18 child outputs and 166 exact encoder caches. Prediction modules,
prefix allowlist, extraction/grid function syntax trees, media, scalars and
corruption protocols must match. Only orchestration changes are permitted.

The new configs/after_resumed_static_sweep.json waits for the resumed static
parent, generates its two reports, then runs the remaining 27 causal cells on
cached prefix arrays using CPU only. It does not freeze settings or start a new
GPU experiment. The old paused queue/spec remains unchanged. Actual baseline
tradeoffs will be reviewed before component selection proceeds.

## Saved-score mechanism controls and transfer populations

    python -m research.mechanism_static_control --parent-run propagation-real-mechanism-20260924T135047619464

This new static analysis has completed as
mechanism-static-reanalysis-20260925T021550583952. Regenerate its tables without
repeating static inference:

    python -m research.mechanism_static_control --report-run mechanism-static-reanalysis-20260925T021550583952
    python -m research.report_static_proximity --run-id mechanism-static-reanalysis-20260925T021550583952

Metadata-only population commands:

    python -m research.source_overlap_audit
    python -m research.freeze_ave_population

The AVE populations are now frozen, so future transfer uses
configs/ave_test_available.json (402 clips). Derive the 394-source sensitivity:

    python -m research.report_matrix --run-id AVE_MATRIX_RUN --population-filter configs/ave_test_disjoint_llp.json

A filter must already have been archived at the source run's start. Future
source snapshots now include nested configs/frozen/ files. This corrects an
omission in the old flat config glob; no frozen subdirectory existed in the
old experiment snapshots. Prediction and feature-cache semantics are unchanged.

## Continuous observation reuse and transition diagnostics, before GPU replay

Confirmation stream groups are frozen in configs/streams_llp_confirmation.json:
33 groups of ten complete 44.1 kHz clips; ten available clips omitted by the
declared grouping contract. No model scores were used.

Continuous replay now records prefix-local vectors with their original floating
dtypes, masks and gates. Round-trip tests preserve causal decisions and state
outputs exactly, allowing later controls to replay these true cross-splice
inputs on CPU. Isolated-clip caches remain unsuitable at splice boundaries.
Logging stays outside model state and its overhead is included in a separate
four-model replay wall-time series. Per-model component timing, initialization,
source-open timing and one-second observation accumulation remain separate.

Annotation-bin transition diagnostics record candidate activation, first
detection, missed events, preactivation, offset censoring and negative-bin false
positives. A first-bin detection has zero extra bin delay but one second from
the annotation onset to emission. Always-positive detectors are not credited
as reactive detections when already active before onset. Conditional mean delay
among detected events is never reported without misses and false positives;
it is not a processing-latency measure or a Kaplan-Meier estimate.

Matching-only analysis of completed predictions, with no encoder/prediction rerun:

    python -m research.report_event_matching --run-id a0-fixed-reexport-20260924T134526306346

## Frozen final LLP population and resumable component cells

Completed metadata-only commands (do not reacquire the completed test set):

    python -m research.freeze_population --split test
    python -m research.freeze_duration_sensitivity --split test
    python -m research.build_streams --split test
    python -m research.source_overlap_audit

Use configs/llp_test_available.json (950 clips) for the primary test.
For saved matrix outputs, the already-archived duration sensitivity is:

    python -m research.report_matrix --run-id TEST_MATRIX_RUN --population-filter configs/llp_test_duration985.json

Equivalent confirmation/development filters contain 331/157 clips. All filters
must be in the source experiment's starting snapshot. Primary populations remain
unchanged. Duration eligibility is a tail sensitivity, not full-frame validation.

If a future component sweep stops, verify and reuse its completed cells:

    python -m research.component_search --baseline-freeze configs/frozen/static_baseline.json --condition-scope robust --resume-from STOPPED_COMPONENT_RUN --check-resume-only
    python -m research.component_search --baseline-freeze configs/frozen/static_baseline.json --condition-scope robust --resume-from STOPPED_COMPONENT_RUN

Resume requires a stopped producer, matching config/population/checkpoints and
semantic sources, valid source archive, child output identities and feature
cache hashes. Completed cells are copied without repeating their inference.
The same validation helper serves frozen held-out matrices.

## Causal freeze, cache reuse and live stream reports

After both development rankings are complete and reviewed:

    python -m research.freeze_causal --parent-run CAUSAL_ROBUST_RUN --component-freeze configs/frozen/components.json

This creates configs/frozen/causal.json and a4_frozen.yaml/a5_frozen.yaml.
Run the new development A5 comparison while copying measured A4 outputs:

    python -m research.causal_matrix --parent-run sweep-static-robust-20260925T013740189165 --causal-freeze configs/frozen/causal.json --check-only
    python -m research.causal_matrix --parent-run sweep-static-robust-20260925T013740189165 --causal-freeze configs/frozen/causal.json

For confirmation/test, substitute the corresponding completed frozen offline
matrix ID as --parent-run. The causal command performs no encoder inference.
Use --resume-from STOPPED_CAUSAL_MATRIX to preserve completed cells.

    python -m research.report_causal_matrix --run-id CAUSAL_MATRIX_RUN

Example live evaluation (after the raw integration smoke):

    python -m research.run_continuous --streams configs/streams_llp_confirmation.json --a4-config configs/frozen/a4_frozen.yaml --a5-config configs/frozen/a5_frozen.yaml --causal-freeze configs/frozen/causal.json --purpose evaluation --profile clean --order forward --realization-seed 13

Complete both clean orders at seed 13 and both staged_noise_blur orders at each
seed 13/37/73. Preserve each distinct run; do not repeat successful replicates.

    python -m research.report_continuous --runs RUN_1 RUN_2 RUN_3 RUN_4 RUN_5 RUN_6 RUN_7 RUN_8

--allow-partial permits an explicitly labeled integration report only. Generated
JSON/CSV/PNG/PDF summarize paired stream-group effects, processing/memory,
transition behavior and clean-counterfactual recovery. These commands are
prepared, not evidence that the experiments have completed.

Metadata-only availability tables and plots, with no model inference:

    python -m research.report_availability

The result describes the frozen declared populations; it is not a random-
missingness assumption or proof of representativeness.

Recovery suffixes also require the preceding audio/visual embeddings to match,
because temporal similarity uses them. The first clean current observation can
still carry one step of differing similarity. Candidate/history differences remain
part of the measured state effect; they are not reset to manufacture recovery.

Matrix-aware failure plots and recorded-scalar reliability analysis:

    python -m research.diagnose_run --run-id MATRIX_RUN --trial-id A1 --cell-id noise_0db-seed13 --plot-cases 3
    python -m research.reliability_audit --sweep-run MATRIX_RUN --trial-id A1

The trial ID must identify an actual stored reliability-fusion configuration.
The reliability report reads its alpha/beta instead of substituting defaults,
checks feature identity/coverage, and writes a separate trial-specific report.
It compares score error at the same alpha, not the independently tuned static
task control. Neither report performs encoder inference.

A new descriptive analysis of the saved 166-clip clean full-vocabulary selection
has completed, without rerunning that experiment:

    python -m research.diagnose_run --run-id sweep-static-clean-20260924T140255421225 --trial-id full_vocabulary-a0.45-t0.65-r0.85 --cell-id clean-seed13 --plot-cases 2

This is clean-selected development evidence, not the pending robust final setting.

Stage attribution from a saved offline matrix (no encoder inference):

    python -m research.audit_detection_stages --run-id MATRIX_RUN --trial-id A0-segment --cell-id clean-seed13

Use the actual stored trial ID. This reads final predictions, reconstructs only
stage-1 decisions from verified feature arrays, and checks that verification did
not introduce new bins. It separates known absence, candidate exclusion,
threshold misses and verification removal. The oracle segment ceiling uses
ground truth and is not a deployable method.


### Completed-stream reuse

Continuous replay now saves complete 100-second groups atomically. After a
stopped run, repeat its exact command with --resume-from STOPPED_RUN --check-only,
then remove --check-only. The runner validates source/config/population identity,
all immutable stream hashes, complete clip metrics, transitions and timings,
then copies completed groups byte for byte. A partial group is rerun because
its observation/state boundary is not committed; completed groups are skipped.
Initialization time is summed across attempts and GPU peak is the maximum
recorded attempt peak. These are explicitly separate from per-emission timing.
No real continuous run has yet exercised this resume path; synthetic artifact
tests verify copying and rejection of tampered, partial or duplicate records.


The predeclared temporal-shift boundary sensitivity is available from saved
outputs:

    python -m research.report_shift_boundaries --run-id FROZEN_MATRIX --trials A0-segment A1 A2 A3 --reference A0-segment

It separates zero-filled boundary-bin false positives from nine-bin interior
segment F1. Audio/joint targets are empty in filled bins; visual targets retain
their original labels. Excluding bins from scoring preserves model history,
candidates and observations; it is not a counterfactual model rerun. The original
event evaluator hard-codes ten bins, so no nine-bin event F1 is reported.
Interior contrasts are descriptive, with a different target support from the
primary full ten-bin scores. These diagnostics cannot replace the main metric
after seeing a favorable result. The full regression suite passes 107 tests.


Event-representation proof audit, with no model inference:

    python -m research.audit_event_matching

Baseline shift-boundary sensitivity from completed predictions:

    python -m research.report_shift_boundaries --run-id sweep-static-robust-20260925T013740189165 --trials full_vocabulary-a0.45-t0.65-r0.85 candidate_subset-a0.45-t0.65-r0.85 --reference full_vocabulary-a0.45-t0.65-r0.85


Frozen held-out mechanism replication (after completed LLP confirmation matrix):

    python -m research.frozen_mechanism --parent-run CONFIRMATION_MATRIX --check-only
    python -m research.frozen_mechanism --parent-run CONFIRMATION_MATRIX
    python -m research.report_frozen_mechanism --run-id MECHANISM_RUN

Use --resume-from STOPPED_MECHANISM with the identical parent/protocol to preserve
completed clips. This repeats no completed clip, and verifies its cached inputs
and trajectories. Whole-clip corruption caches are not equivalent to two-second
raw bursts. This is an oracle-candidate mechanism diagnostic, not task accuracy.
No real frozen mechanism result exists yet.

## Streaming timing preflight, 25 September

The raw feature encoder already synchronizes GPU work before returning NumPy
outputs, so per-emission encoder/decode timing includes completed GPU execution.
Added explicit synchronization around model initialization so outstanding text
embedding work is assigned to initialization, not the first observation.
No continuous quality experiment has run, and cached prediction semantics are
unchanged. Source opening/corruption preparation, four-model replay logging,
per-method components, and simulated one-second backlog remain separately named.
RSS belongs to the measurement process (including reporting buffers and all four
models), not an isolated deployment model. Bounded array-state claims refer to
the push pipeline, not to the benchmark's accumulated timing/metric records.


Full available-test historical reproduction, after the active GPU block:

    python -m research.run_baseline --config configs/a0_release_test.yaml --population configs/llp_test_available.json --purpose evaluation --check-only
    python -m research.run_baseline --config configs/a0_release_test.yaml --population configs/llp_test_available.json --purpose evaluation
    python -m research.reexport_baseline --parent RELEASE_RUN

If interrupted, repeat the identical baseline command with --resume-from
STOPPED_BASELINE_RUN --check-only, then remove --check-only. Completed raw
parser clips and generator state are retained. The old 100-clip pilot has no
per-clip checkpoint index and is not eligible for this new resume path; its
successful results remain preserved. The test population is disjoint.

## Exact archived bytes and Git line endings

The source/config identity guards hash raw bytes. On this Windows workspace,
research/features.py, research/temporal.py and the frozen baseline JSON have
CRLF working-file bytes, while their Git blobs have LF bytes. The three pairs
are text-identical after newline normalization, but their SHA-256 digests differ.
This was verified read-only on 25 September; active source/cache identities
remain unchanged.

Historical identity verification requires the archived source/config bytes as
well as the commit ID. Each completed run's source.zip records those bytes and
its run.json records the archive digest. For an isolated reproduction, verify
that digest, extract the archive into a new empty location, and supply the
recorded media/checkpoints and required annotations at their declared relative
paths. Evaluation snapshots include the frozen configuration files present
when that run started. Preserve the original dataset receipts and cached-array
metadata with any archival handoff.

Do not normalize files in an active run or relax byte guards to reuse a cache
under a different namespace. Fresh runs can record a new source identity, but
a historical resume must use its archived bytes. The final P0 handoff still
needs a complete input/output inventory and byte-preserving bundle; a Git commit
alone does not preserve every locally ignored source archive, cache or raw run.

## Local archival and saved-output diagnostics, 25 September

A byte-preserving ZIP64 handoff utility is prepared. It selects source,
annotations/configs, completed raw outputs, logs, generated reports and explicitly
listed inputs. It excludes installed environments, package caches, unrelated
Hugging Face state and incoming downloads. --include-inputs adds acquired media,
noise, exact feature/corruption caches, pinned model files, required local
model references and explicitly scoped cached literature evidence. Root
.gitattributes is preserved as source. This is a local handoff; it does not authorize public media
redistribution. Environment recreation still uses the pinned configs/scripts.

At the final safe checkpoint, finish and commit the research source/report
snapshot, then pass the existing artifact integrity audit. With no existing
results/processed/final-history.bundle, preserve and verify the branches/tags
before inventory. The generated bundle is locally ignored by Git but explicitly
included through results/processed in the byte archive:

    python -m research.check_integrity
    git -c safe.directory=D:/PythonProgram/AV2A-main bundle create results/processed/final-history.bundle --branches --tags
    git -c safe.directory=D:/PythonProgram/AV2A-main bundle verify results/processed/final-history.bundle
    python -m research.archive_workspace plan --include-inputs --output results/processed/final-archive-inventory.json
    python -m research.archive_workspace build --manifest results/processed/final-archive-inventory.json --output results/archives/av2a-final-local.zip
    python -m research.archive_workspace verify --archive results/archives/av2a-final-local.zip

The plan reports exact bytes before copying. Planning/building refuses a running
experiment or changed terminal record. A changed input aborts publication and
leaves a clearly named partial archive; completed files are never overwritten.
Every ZIP member is read back and hashed before the final ZIP is published.
Raw CRLF bytes are preserved. A core-only inventory without --include-inputs is
an analysis/source handoff, not a self-contained inference input bundle.
No final archive has been built yet because confirmation is active.

Four targeted archive tests and the paired-output test pass; the full regression
suite passes 123 tests with 16 warnings in 15.05 seconds. One additional trace
unit test passed afterward. The real clean verifier audit also reproduces every
saved final output for five methods on 166 clips, without encoder execution.

Reproducible selected failure analysis:

    python -m research.compare_saved_predictions --run-id sweep-components-robust-20260925T052737642474 --reference A0-selected --candidate A1-b0.50
    python -m research.compare_saved_predictions --run-id sweep-components-robust-20260925T052737642474 --reference A0-selected --candidate A2-e0.50-d0.10
    python -m research.compare_saved_predictions --run-id sweep-components-robust-20260925T052737642474 --reference static-a0.45-t0.65-r0.85 --candidate A2-e0.50-d0.10 --plot-per-direction 0
    python -m research.trace_verification --comparison-report results/processed/failures/sweep-components-robust-20260925T052737642474-compare-A1-b0.50-vs-A0-selected.json
    python -m research.trace_verification --comparison-report results/processed/failures/sweep-components-robust-20260925T052737642474-compare-A2-e0.50-d0.10-vs-A0-selected.json
    python -m research.audit_verification_modes --run-id sweep-components-robust-20260925T052737642474 --trials A0-selected A1-b0.50 A2-e0.50-d0.10 A3-b0.50-e0.10-d0.05 static-a0.45-t0.65-r0.85 --cell clean-seed13

Interval hashes are first durably catalogued by these traces/audits; recorded
segment hashes are checked, and final predictions must match saved outputs
exactly. Missing intervals cannot trigger new encoding.

## 2026-09-25: confirmation scoring failure and annotation eligibility

The first confirmation attempt, matrix-llp-confirmation-20260925T065616897176,
encoded all 340 clean clips and then failed during scoring. Zero cells and zero
complete held-out result tables were committed; no held-out score was inspected.
The exception is preserved in its terminal record/logs. Per-clip partial metrics
may have been computed internally before the exception, but were neither saved
nor used for any decision. The original 270 trials and every completed
development experiment remain unchanged.

The source audio annotations contain one reversed interval on available
confirmation media: 8DF2PxdT5tE_390_400, Cheering, [9,0).
Available test media contain three zero-length rows: Baue01N86wE_10_20 (Dog,
[1,1)), CaC2xvdLC34_250_260 (Speech, [9,9)), and Gg3pK71kApY_30_40
(Speech, [10,10)). Two other invalid rows are on unavailable media.
There are no invalid rows in the development population. The released NumPy
slicing convention silently makes these intervals empty; their intended
nonempty labels cannot be inferred reliably.

Decision: enforce the pre-existing strict research validator uniformly, before
reading held-out scores. Exclude an entire clip if either modality has any
invalid annotation interval; do not guess labels, replace clips, or alter the
original CSVs. This is materializing existing annotation eligibility, not
changing the metric or tuning the model. Preserve the original available-media
manifests and all raw annotations. The audit and new eligibility report are in
results/processed/populations/.

Media availability stays 166/340/950 LLP clips (1,456 unique), plus 402 AVE.
Annotation-eligible research populations are 166/339/947 (1,452 unique).
Duration-and-annotation sensitivities contain 157/330/922 clips. The new files
are configs/llp_SPLIT_annotation_valid.json and
configs/llp_SPLIT_annotation_valid_duration985.json.

Continuous groups retain their existing members/order/IDs and drop entire
groups containing an invalid clip; no regrouping or replacement.
The eligible groups are 15/32/88, containing 150/320/880 clips.
Use configs/streams_llp_SPLIT_annotation_valid.json. Derived mechanism and
ablation protocol files change only population references and record the
eligibility amendment; original protocol files remain intact. All factors,
interventions, scoring rules and frozen scalars are unchanged.

A cache-only recovery verified all 340 segment and 10,258 surviving interval
caches. Missing in-memory final predictions, combined per-clip timings and
attempt lists are explicitly unavailable; they are not reconstructed as original
profiling. Starting a new eligible-population run is necessary because the
failed attempt has zero complete cells and a different population. Its existing
arrays are reused; this does not restart the completed development robustness
sweep or invalidate its frozen choices.

Added label preflight before encoder work to frozen matrices, historical runs
and continuous streams. Future frozen matrix runs also flush and hash complete
encoding outputs before scoring, so this failure cannot discard final encoded
predictions again. All frozen inference/evaluation source hashes still match;
research/evaluate.py and the original metric functions remain unchanged.
The full suite passes 128 tests, 16 warnings, in 13.26 seconds. Metadata-only
preflights pass for the new confirmation/test/stream populations.

Exact next primary command:

    .venv/Scripts/python.exe -m research.evaluate_matrix --component-freeze configs/frozen/components.json --split confirmation --population configs/llp_confirmation_annotation_valid.json --condition-scope robust

Later mechanism/ablation commands must explicitly pass
--protocol configs/mechanism_confirmation_annotation_valid_protocol.json or
--protocol configs/ablation_annotation_valid_protocol.json, respectively.
Historical test execution uses configs/llp_test_annotation_valid.json.
Do not interpret the four annotation exclusions as acquisition failures.

## 2026-09-28: recover externally stopped confirmation, preserve completed cells

The preceding goal turn made research progress. On this continuation the goal
tracker is active. Its objective still contains the historical pause text,
which is superseded by the user's explicit resume instruction.

The recorded confirmation and both waiting queue PIDs (17612, 14248, 25668)
are absent from the current process table. Their status files were stale;
none was treated as live merely because it said running/waiting. The reason
and actual termination time are unknown. Original records are copied and
hashed under results/processed/resumption/orphan-20260928T024210920017/.
The matrix and queues are now honestly marked interrupted. The matrix runtime
remains unavailable; the discovery timestamp is not claimed as its stop time.

Verified 12 complete cells, 132 trial-cell results, 288 indexed trial/encoded
files, and 4,068 completed segment-cache records. Their outputs are unchanged.
Strict resume preflight passes for 339 clips, 11 frozen groups and 28 cells,
with 12 cells reusable and no encoder inference in the check.

The interrupted audio_dropout_50-seed73 cell additionally retains 315 valid
segment caches and 8,326 interval caches; 24 segment caches are absent.
These were catalogued without an encoder. Only missing work will encode.
Partial-cell final predictions and unflushed combined timings were never
durably stored and are not reconstructed as historical measurements.

Added an orphan-recovery utility that refuses a present PID and verifies
completed artifacts before terminalizing a record. Extended cache cataloguing
to explicitly partial interrupted cells. Global integrity now checks indexed
progress children for interrupted/failed runs lacking final predictions.
Two targeted recovery/integrity tests pass; the last full-suite result remains
128 passed. No inference/metric/streaming source or frozen scalar changed.

Exact resumption command:

    .venv/Scripts/python.exe -m research.evaluate_matrix --component-freeze configs/frozen/components.json --split confirmation --population configs/llp_confirmation_annotation_valid.json --condition-scope robust --resume-from matrix-llp-confirmation-20260925T073854199922

Create fresh dated follow-up specs pointing to the resumed run and new queue
journal. Preserve the original interrupted queue specs and records. Continue
to the frozen test block after the same full-confirmation report/integrity
gates; no parameter selection, new grid or optional study is introduced.

## 2026-09-28: complete-stream reporting validation and recovery definitions

Before any raw continuous evaluation, report_continuous now verifies every
declared stream group, exact clip/source coverage, all four model records,
ten clip slices, 100 ordered emissions, component/wall/source-open timings
and transition-head summaries. It also validates packed prefix causality and
matching input/output emission timestamps. A complete set of eight run headers
alone is insufficient evidence of complete evaluation. Reports record the
generator hash and verified groups. No predictive source, frozen scalar,
runner or completed experiment changed.

Nine targeted continuous-report/resume/statistics tests pass in 1.40 seconds
(14 existing Matplotlib/pyparsing deprecation warnings), including rejection
of missing groups/timings/head records and truncated/reordered emission logs.
Log: results/logs/stream-report-validation-tests-20260928.log.
The last full-suite count remains 128; this is a targeted follow-up.

Audited frozen mechanism channels against the deployed A2 path: reliability
and temporal similarity are computed over full-vocabulary scores before the
fixed clean candidate mask. No mismatch was found. This protocol uses only
clean/noise/blur observations with both modalities physically available;
it does not establish equivalence for missing-modality mechanism interventions.

Recovery estimands differ deliberately and must be labeled. The inherited
short-clip effect_metrics reports joint decision/threshold recovery after the
last mismatch, censored if no recovered end bin is observed. Real bursts are
eligible only with at least three fully input-restored bins, including the
previous embeddings. That eligibility rule does not require three recovered
model-state bins. Continuous paired_recovery separately reports decision and
threshold recovery and requires at least three remaining recovered bins with
no later mismatch. Neither finite horizon proves permanent recovery. Preserve
the short-clip rule and its earlier results; do not silently pool these measures.

## 2026-09-28: generated primary-evidence table

research/report_primary_evidence.py combines explicitly named completed reports
into results/tables/primary-evidence.md and CSV, with source/run hashes in
results/processed/primary-evidence.json. It reads saved estimates; it performs
no new prediction, encoder inference, bootstrap selection or cross-split pooling.
It rejects incomplete runs, changed source identities/outputs, sensitivity
subsets, missing/duplicate contrasts and inconsistent populations.

The table preserves all five offline primary contrasts and the separate A5-A4
contrast, shows clean pointwise tradeoffs alongside the primary family mean,
and distinguishes exploratory development intervals from held-out simultaneous
intervals. Interval sign is never an automatic support decision. An interval
containing zero does not demonstrate equivalence or noninferiority; no numerical
noninferiority margin is invented after seeing results. Representative transfer
conditions and cached causal replay retain their narrower scopes.

Four targeted tests pass (0.18 seconds), including a fixture in which pointwise
intervals are positive but simultaneous intervals include zero, changed-artifact
rejection, and degenerate-variance labeling. Log:
results/logs/primary-evidence-tests-20260928.log.

Only the two complete development reports are included so far (six contrasts).
Held-out confirmation remains in progress and is not partially summarized.
Regenerate with additional explicit complete reports after the main block:

    .venv/Scripts/python.exe -m research.report_primary_evidence --reports results/processed/selection/sweep-components-robust-20260925T052737642474-groups.json results/processed/evaluation/matrix-causal-development-20260925T065628901706.json

The generated development table confirms the existing negative/inconclusive
findings without changing frozen settings or the next experiment.

## 2026-09-28: publication figures from saved primary intervals

The explicit-source evidence generator now exports one paired-effect PNG/PDF
figure per source report. Each shows the declared family-mean effect alongside
the clean-performance tradeoff on the same horizontal scale, with a visible
zero reference. It draws the saved interval endpoints directly rather than
re-estimating, selecting or changing a statistic.

Development estimates are labeled exploratory with selection uncertainty
excluded. Future complete offline held-out sources use their saved approximate
simultaneous primary intervals; clean intervals stay pointwise. Cached causal
figures explicitly distinguish prefix replay from live latency. No interval sign
is converted into automatic method support.

Generated both current development figures and visually inspected their PNGs,
correcting excess whitespace and title spacing. Matching vector PDF exports and
all four artifact hashes are indexed in results/processed/primary-evidence.json.
Verified that all six comparison rows and both source-report identities equal
the previously committed evidence exactly. Existing raw results, predictions,
frozen parameters and inference sources remain unchanged. No inference or new
bootstrap computation was performed.

Command:

    .venv/Scripts/python.exe -m research.report_primary_evidence --reports results/processed/selection/sweep-components-robust-20260925T052737642474-groups.json results/processed/evaluation/matrix-causal-development-20260925T065628901706.json

Log: results/logs/primary-evidence-figures-20260928.log.
Figure links are included in results/tables/primary-evidence.md.
Do not treat these development-only figures as final held-out evidence.

## Confirmation reports and figures, 28 September

Complete source matrices: matrix-llp-confirmation-20260928T024627560649
and matrix-causal-confirmation-20260928T072631160958. Reports verify the complete
population and source/output identities before analysis. Reproduce the current
primary evidence with:

    .venv/Scripts/python.exe -m research.report_primary_evidence --reports results/processed/selection/sweep-components-robust-20260925T052737642474-groups.json results/processed/evaluation/matrix-causal-development-20260925T065628901706.json results/processed/evaluation/matrix-llp-confirmation-20260928T024627560649.json results/processed/evaluation/matrix-causal-confirmation-20260928T072631160958.json
    .venv/Scripts/python.exe -m research.audit_reliability_strata --parent-run matrix-llp-confirmation-20260928T024627560649 --trial-id A1
    .venv/Scripts/python.exe -m research.plot_reliability_strata --report results/processed/reliability/matrix-llp-confirmation-20260928T024627560649-trial-A1-strata.json

These are saved-artifact analyses, not new encoder experiments. Figure QA covers
offline/causal paired effects, representative score strata, full robustness
curves and the frozen duration subset. Correcting curve layout left all
14 checked statistical JSON/CSV files byte-identical. First-use transients
remain in future continuous timing records; no separate encoder warm-up is
implied. See decision_log.md and the dated reporting/test logs.

## Confirmation failure audit and metadata correction

Completed queue: results/processed/queues/queue-20260928T075329022649.json;
spec: configs/confirmation_failure_audit_20260928.json (14 saved-output stages).
The queue catalogues commands, exit codes and completed child-log hashes.
Clean causal count diagnostics were then generated by:

    .venv/Scripts/python.exe -m research.diagnose_run --run-id matrix-causal-confirmation-20260928T072631160958 --trial-id A4 --cell-id clean-seed13 --plot-cases 0
    .venv/Scripts/python.exe -m research.diagnose_run --run-id matrix-causal-confirmation-20260928T072631160958 --trial-id A5 --cell-id clean-seed13 --plot-cases 0

Generate the consolidated table from these existing reports:

    .venv/Scripts/python.exe -m research.report_failure_evidence --offline-run matrix-llp-confirmation-20260928T024627560649 --causal-run matrix-causal-confirmation-20260928T072631160958 --output-name confirmation-failure-evidence-20260928

The aggregator verifies completed parent identities/outputs and saved metric
hashes, recomputes pooled F1 from stored class counts, and cross-checks paired
change counts against independent stage/pooled diagnostics. No detector,
encoder or bootstrap is run. All six selected comparison PNGs and the
baseline failure PNG passed visual inspection; vector PDFs are also retained.

results/processed/reporting-errata-20260928.json identifies two frozen report
notes that incorrectly claimed per-cell pooled metrics. Their bytes, hashes
and numeric results are preserved, including the prior confirmation review
index. The future generator now describes the separate diagnose_run outputs
correctly. No frozen semantic source or running experiment setting changed.
Command:

    .venv/Scripts/python.exe -m research.audit_threshold_activity --run-id matrix-llp-confirmation-20260928T024627560649 --bounded-trial A2 --static-trial control_static_threshold

The JSON and full-precision CSV share the run ID plus A2-threshold-activity;
the completed log is results/logs/confirmation-threshold-activity-20260928.log.
No parameter revision follows this post-hoc diagnostic.

The raw continuous development smoke preflight passed on one 10-clip group
without encoder inference; its log is continuous-development-preflight-20260928.log.

## Optional isolated PDF-reading utilities

Paper inspection uses pypdf/pypdfium2 from .tools/pdf-review only; Pillow is
reused from the locked research runtime. No runtime PATH/PYTHONPATH variable
is changed. Install and reproduce the selected-page extraction/rendering with:

    .bootstrap/Scripts/uv.exe --cache-dir .cache/uv pip install --python .venv/Scripts/python.exe --target .tools/pdf-review --no-deps -r configs/requirements-pdf-review.txt
    .venv/Scripts/python.exe scripts/read_paper_pdf.py --pdf .cache/literature/jeong26a.pdf --render-pages 5 36 --output .cache/literature/jeong26a-review
    .venv/Scripts/python.exe scripts/read_paper_pdf.py --pdf .cache/literature/dai25-label-shift.pdf --render-pages 2 4 5 --output .cache/literature/dai25-review

The source URLs and exact downloaded SHA-256 identities are in
results/processed/literature-review-20260928.json. The reader records source,
script, package versions and generated artifacts. It does not claim that
successful extraction constitutes a scientific review. The five generated
page PNGs match the visually inspected images byte-for-byte. Original PDFs
and extracted text stay in ignored local cache; they are not redistributed
as project-authored output. All 101 experiment packages were verified unchanged.

## 28 September: frozen mechanism and ablation readiness verified

Both --check-only commands passed against the completed 339-clip confirmation
parent. The frozen mechanism validates five rules and two raw bursts. The
required A2 ablation validates five condition/seed cells and eight trials;
anchor, analytically inactive outer threshold clipping, and matched static
threshold results will be copied from the parent. The other five factors
reuse segment arrays but may require previously unseen verifier intervals.

    .venv/Scripts/python.exe -m research.frozen_mechanism --parent-run matrix-llp-confirmation-20260928T024627560649 --protocol configs/mechanism_confirmation_annotation_valid_protocol.json --check-only
    .venv/Scripts/python.exe -m research.ablation_matrix --parent-run matrix-llp-confirmation-20260928T024627560649 --group A2 --protocol configs/ablation_annotation_valid_protocol.json --check-only

Protocols match the versions archived before confirmation. Source outputs,
population, checkpoints and required saved arrays validate. No encoder was
called and neither experiment has started. Preserve the integrated mechanism
runner rather than create a separate synthetic-only experiment while waiting.
The existing test/report block retains the GPU; subsequent P0 order is unchanged.
A3's conditional ablation repeat is not triggered by current incremental
evidence; its primary test comparisons still run.

Readiness results, commands and hashes:
results/processed/frozen-followup-readiness-20260928.json. Logs:
results/logs/frozen-mechanism-preflight-20260928.log and
results/logs/frozen-ablations-preflight-20260928.log.

## 2026-09-29: recover interrupted frozen test without discarding completed work

The recorded test worker (12904), continuation driver (1612) and active child
launcher (2036) are absent. Tool session 41639 is also unavailable; no replacement
experiment worker was found. The actual termination cause and time are unknown.
The original running record, driver journal and logs are copied and hashed in
results/processed/resumption/orphan-20260929T020636273311/. The matrix and driver
are now recorded as interrupted; discovery time is not claimed as stop time.

Recovery verified six completed cells, 66 trial-cell results, 144 indexed trial/
encoded files and 5,682 segment caches. The incomplete noise_0db-seed73 cell
retains 177 valid segment caches and 5,607 interval caches; 770 segment caches
are missing. Cached scores were checked for shape/finiteness and identity,
without reviewing partial test quality. Unflushed partial-cell timings and
predictions are not reconstructed as historical measurements.

Strict resume preflight passes for 947 clips, 11 frozen groups and 28 cells,
with six cells reused and no encoder inference. The dated continuation spec
preserves the same full-confirmation prerequisite, frozen inputs, test/report/
cached-causal block and P0 order. No predictive code, scalar or population changed.

    .venv/Scripts/python.exe -m research.core_continuation --spec configs/continue_frozen_llp_test_20260929.json

The driver chooses the interrupted test as its --resume-from parent. Recovery
counts, log hashes and the exact command are indexed in the recovery directory's
readiness.json. CURRENT_EXECUTION_STATUS.md records actual launch state.


## 2026-09-30: second test recovery and host continuity

The second recovery preserves 21 completed cells / 231 trial-cell results.
The exact recovery and preflight commands were:

```powershell
.venv/Scripts/python.exe -m research.recover_interrupted --run-id matrix-llp-test-20260929T021704961641
.venv/Scripts/python.exe -m research.recover_encoded_cell --failed-run matrix-llp-test-20260929T021704961641 --cell occlusion_50-seed37 --allow-incomplete
.venv/Scripts/python.exe -m research.evaluate_matrix --component-freeze configs/frozen/components.json --split test --population configs/llp_test_annotation_valid.json --condition-scope robust --resume-from matrix-llp-test-20260929T021704961641 --check-only
.venv/Scripts/python.exe -m research.core_continuation --spec configs/continue_frozen_llp_test_20260930.json
```

These commands already succeeded or launched the live continuation; they are
a record, not a request to run a duplicate. Current process/session identities
are in CURRENT_EXECUTION_STATUS.md. Recovery evidence is under
results/processed/resumption/orphan-20260929T230741115372/; the successor
inheritance audit is test-resume-verification-20260930.json in the same
resumption parent directory. It verifies 462 copied trial files and 19,887
feature records, plus identical progress/metric entries and unchanged semantic
sources. The partial cell retained 268 segment and 8,394 interval caches.
Unflushed partial predictions and timings are not completed results.

Later host evidence in
results/processed/resumption/host-interruptions-20260930.json links both test
interruptions to recorded shutdown requests shortly after the last log writes,
followed by EventLog stops and later boots. This supports host shutdown as the
explanation without inventing exact worker stop times. No OS setting changed.
Preserve manifests and cache identities across any further host interruption.

The fixed failure-analysis successor is research/test_failure_protocol_20260930.md;
its original declaration remains preserved. It may run only after the entire
new test/report/cached-causal/integrity block succeeds. Quality remains unread
during the partial test.


## Separate independent-test evidence export

The report exporter accepts --output-name primary-evidence-test-20260930 to
write a dated summary JSON/CSV/Markdown while retaining the earlier
primary-evidence files and their recorded hashes. Only the output basename
changed; contrast extraction and per-source figure calculations are unchanged.
The four existing primary-evidence tests passed on 30 September.
The exact command and 28 new reviewed artifacts are indexed in
results/processed/test-review-20260930.json. Reuse verified completed exports;
do not rerun old sources just to extend the summary.

## 30 September: continuous checkpoint access failure recovered without reruns

The first confirmation run continuous-evaluation-20260930T054156901648 failed
with Windows PermissionError (WinError 5) while replacing progress.json after
stream seven. The prior six-stream checkpoint and complete seven-stream
temporary were preserved. A sharing/access conflict is consistent with the
failure, but the log does not identify the lock holder.

The recovery CLI verifies the failed manifest/source/output identities, every
completed stream and emission structure, and exact preservation of all previous
checkpoint entries before promotion. Both original snapshots and the unchanged
failed terminal record are backed up. All seven streams / 700 emissions and
their recorded timings are recovered; resume preflight confirms seven copied
streams, with no encoder inference or partial quality review.

    .venv/Scripts/python.exe -m research.recover_continuous_progress --run-id continuous-evaluation-20260930T054156901648 --apply

Atomic JSON writes now retry only Windows access/sharing PermissionError codes
5/32/33, for at most six attempts and 0.91 seconds of delay. Permanent/unrelated
errors still fail while preserving the old and temporary snapshots. The fix is
outside per-emission timing and changes no predictor. Fifteen focused tests and
the full 146-test suite pass; sixteen existing dependency warnings remain.
Review: results/processed/continuous-checkpoint-recovery-review-20260930.json.

The successor queue resumes the first run from seven complete streams; the
other seven runs were never launched. Scope, population, settings and quality
review gate are unchanged. After source/input guards and a worker-exclusivity
check, launch:

    .venv/Scripts/python.exe -m research.followup_queue --spec configs/continuous_confirmation_resume_queue_20260930.json

Do not restart the original queue. The failed journal and all results remain
preserved. Review all eight completed runs together, then generate the complete
stream report and required saved-prefix controls. P0 and October 31 remain.

## 30 September: streaming review complete; AVE transfer next

All eight raw confirmation runs and eight required CPU control replays are
complete and reviewed. Global integrity passes 103 terminal records / 11,714
child files; copied stream/timing and 51,200 anchor-record identities pass.
The 192 frozen clean/staged suffix comparisons preserve all earlier 30-second
observations, predictions and saved state, with nonvacuous later input changes.
The streaming figure was visually checked; complete generated tables and
21 artifact hashes are indexed in results/processed/streaming-review-20260930.json.

A5 improves the predeclared staged original Type@segment contrast against A4.
Static thresholds retain most of that gain, with unresolved incremental bounded
adaptation; the near-zero positive CI endpoint is retained. Dynamic fusion has
a small favorable pointwise staged diagnostic. W4 helps in a sensitivity but
W8 remains frozen. A5 lowers false positives while missing more events.
No universal method promotion, equivalence claim, retuning or additional
complex method revision follows. Prefer the simple static-threshold comparator
as a central explanation/reference, without claiming it is proven optimal.

Raw processing/recovery and their limitations are in the report and thesis
Experiments. Current default-scalar causality evidence remains preserved; the
new frozen-stream audit supplements it. Full 146-test suite passed before the
new audit; six focused tests including that audit additionally pass. The
queue allowlist change separately passes its existing regression test.

Reproduce the new compact table without inference:

    .venv/Scripts/python.exe -m research.report_streaming_evidence --continuous-report results/processed/streaming/continuous-60adc240d77fdfeb.json --ablation-report results/processed/ablations/stream-ablations-86bb05aff02e6f8b.json --output-name streaming-evidence-20260930

Reproduce the new suffix audit from complete source files:

    .venv/Scripts/python.exe -m research.audit_stream_causality --report results/processed/streaming/continuous-60adc240d77fdfeb.json

The next encoder task is the already approved 402-clip AVE transfer, all 11 frozen
groups on clean/noise 0 dB/severe blur at seed 13, followed by the 394-clip
source-disjoint saved-prediction sensitivity:

    .venv/Scripts/python.exe -m research.evaluate_matrix --component-freeze configs/frozen/components.json --dataset AVE --split test --population configs/ave_test_available.json --condition-scope representative

No AVE test tuning. Then representative LanguageBind GPU smoke/confirmation,
frozen mechanism, required offline A2 ablations, historical baseline and final
statistics/failure/report/archive work remain. No conditional extra A3 ablation
or P1/P2 expansion is triggered. Deadline remains 31 October 2026.

## Continuous failure illustrations

    .venv/Scripts/python.exe -m research.illustrate_continuous_failures --continuous-report results/processed/streaming/continuous-60adc240d77fdfeb.json

Saved emissions only; verifies parent and child identities and reconstructs all
640 representative-run A4/A5 clip metrics. Deterministic extreme signed joint-F1
selection is illustrative, not inferential. See continuous-failure-review-20260930.json.

## 30 September: AVE complete; LanguageBind is next

AVE run matrix-ave-test-20260930T063934423413 completed with exit 0:
402 clips, eleven frozen groups, three conditions, 33 trial-cell results.
All 66 trial files, six encoded files and 1,206 original segment-cache hashes
pass; 36,519 interval references have finite payloads and matching saved metadata.
The interval writer did not record original digests; their current 37,725-file
combined catalog preserves that limitation. Both previously completed cells
are byte-identical. Global integrity passes 104 terminal records / 11,786 child
files, no errors or unmanifested runs; 66 legacy hash limitations remain.

The first read-only audit completed and persisted every cache check before
failing on the UTF-8 BOM in the PowerShell launch receipt. Reading that receipt
with utf-8-sig verifies its exit code and log hash. The failure and recovery are
recorded in results/processed/ave-transfer-integrity-20260930.json; neither
inference nor completed experiment results were rerun.

Full and source-disjoint reports, canonical diagnostics and the primary evidence
export completed with exit 0. Seven PNGs were inspected; seven PDFs were saved.
All 39,798 head metrics reconstruct exactly. All five primary effects are
negative point estimates with intervals including zero; the 394-clip
source-disjoint sensitivity agrees. No improvement/equivalence claim, method
promotion, test tuning or extra A3 ablation follows. Review:
results/processed/ave-review-20260930.json.

Reproduce only the saved-output exports when needed:

    .venv/Scripts/python.exe -m research.report_matrix --run-id matrix-ave-test-20260930T063934423413
    .venv/Scripts/python.exe -m research.report_matrix --run-id matrix-ave-test-20260930T063934423413 --population-filter configs/ave_test_disjoint_llp.json
    .venv/Scripts/python.exe -m research.illustrate_ave_transfer --run-id matrix-ave-test-20260930T063934423413
    .venv/Scripts/python.exe -m research.report_primary_evidence --reports results/processed/evaluation/matrix-ave-test-20260930T063934423413.json --output-name primary-evidence-ave-20260930

The next encoder command is:

    .venv/Scripts/python.exe -m research.languagebind_smoke --device cuda

After successful finite outputs/exact checkpoint loading, execute the existing
two-arm LanguageBind protocol (339 clips, three conditions, frozen scalars).
Its scope was chosen before LanguageBind accuracy, after CLIP+CLAP evidence.
The GPU smoke is still pending at this record. Keep one encoder workload and
the one-working-day compatibility timebox. Then frozen mechanism, offline
A2 ablations, historical baseline, final report/archive remain. October 31
and P0/P1/P2 priorities are unchanged.


### Historical test report ready; inference still pending

The old report_baseline module is specific to the 100-clip development pilot.
A separate saved-output test report and protocol are now prepared:

    python -m research.run_baseline --config configs/a0_release_test.yaml --population configs/llp_test_annotation_valid.json --purpose evaluation
    python -m research.reexport_baseline --parent RELEASE_TEST_RUN
    python -m research.report_historical_baseline --release RELEASE_TEST_RUN --fixed FIXED_REEXPORT_RUN --matrix matrix-llp-test-20260929T231354821493

Do not execute the first command while another encoder is running. This remains
after LanguageBind, frozen mechanism and the required offline A2 ablation.
The 947-clip historical parser experiment has not yet run. Whole-video original
inputs are not equivalent to the cached segment inputs; corrected audio reuses
saved raw parser outputs and must not trigger a second encoder run.

The reporting protocol is configs/historical_baseline_test_protocol_20260930.json.
It was declared after matched-test review and before historical test inference.
All ten original LLP metrics and three engineering contrasts are reported:
fixed minus release, segment minus fixed, candidate-relative minus full.
Intervals are descriptive pointwise paired-video intervals (2,000, seed 42),
with no multiplicity-adjusted efficacy or between-seed claim.

Only release-to-fixed isolates the export correction. Fixed-to-segment bundles
inputs, decoding, normalization and scalar changes. The normalization pair
has identical scalar/config values except its explicit scope/variant; a source
check of the completed matrix verifies this without recomputing any metric.
Exact saved-event metric reconstruction, source/media/checkpoint identity and
unaltered joint/visual re-export heads are required before report output.

Three regression tests pass, including rejection of duplicate sources,
mismatched media/scalars/parent identity and altered export heads. Existing
pilot files satisfy the same re-export contract. CLI import passes. No historical
test accuracy, derived report, figure or visual QA exists yet.
Readiness: results/processed/historical-baseline-report-readiness-20260930.json.


## Source-indexed method schematics

    .venv/Scripts/python.exe -m research.plot_method_protocols

Two PNG/PDF figures now document information access and threshold update order.
The source index is results/processed/method-schematics-20260930.json; final
PNG visual review and output/source hashes are recorded in
results/processed/method-schematics-review-20260930.json. Both are linked from
thesis_method.md. Frozen two-second audio and eight-bin candidate labels are
checked by the generator. Verifier bypass, fixed supplied vocabulary, prior-state
readout and score-only bounded-state update are explicit.

These are implementation schematics, not experiments or efficacy/novelty
evidence. The historical A0-release pipeline and all per-head admissibility
details remain separately specified in the text and source.


### Full regression suite after compatibility and reporting additions

All 155 repository tests pass, with 16 existing dependency warnings, in
12.16 seconds. CUDA was hidden only in the test child process; real preprocessing
used a stubbed LanguageBind network. No competing encoder, package installation
or experiment rerun occurred. This checks cross-module compatibility after the
new sharing, prefix/reporting and historical-provenance tests; it does not
substitute for real-GPU compatibility or completed task-quality evidence.

Receipt: results/processed/full-suite-after-languagebind-recovery-20260930.json.
Log: results/logs/full-suite-after-languagebind-recovery-20260930.log.
Earlier focused/full logs remain preserved. Frozen scientific settings are
unchanged. Further test repetition requires a relevant change or new failure.


### Archive coverage correction before final handoff

A source review found that the initial archive collector omitted root
.gitattributes and the cached literature evidence referenced by the audit.
Both are now included explicitly (literature under --include-inputs); unrelated
cache credentials/state remain excluded. The literature subtree currently holds
31 files / 14,020,528 bytes. Five archive tests pass, and the real workspace
guard correctly refuses the still-running LanguageBind matrix. No final
inventory, ZIP or history bundle has been created.

After all required work is complete and committed, create and verify
results/processed/final-history.bundle from --branches --tags before the final
inventory. It is ignored by Git to avoid a recursive history artifact, but the
archive includes it through results/processed. Record the bundle's refs/hash,
including checkpoint 731625a and phase-checkpoint-2026-09-24, in the final audit.
Refuse an existing bundle path rather than overwriting an older handoff.

When restoring into a fresh location, preserve the ZIP's raw working-file bytes.
Git history may be restored separately; do not perform a checkout over those
files and assume source hashes survived line-ending normalization. The complete
current rerun/handoff guide and restoration verification remain final P0 work.
Evidence: results/processed/archive-coverage-review-20260930.json.


## Completed LanguageBind reproduction and report gate

Do not rerun completed matrix-llp-confirmation-20260930T082344905904.
Its original failed clean producer and strict-resume command are archived.
The complete saved-artifact gate is reproducible with:

    .venv/Scripts/python.exe -m research.audit_languagebind_confirmation

It verifies the original scientific protocol, exact population/media, output
and source snapshots, first-two-cell bytes and cache identities. It does not
run an encoder or display quality. Global check_integrity must precede it.
The saved-output matrix/primary commands and resolved seven-stage diagnostic
spec are configs/languagebind_failure_queue_20260930.json and the review index:
results/processed/languagebind-review-20260930.json. They have already run;
rerender only for an actual reporting change. The original primary exporter
ran under its frozen hash; its later change is solely the single-row left
margin. Original clipped render/source/report and exact numerical equality
are preserved in results/processed/languagebind-primary-render-fix-20260930.json.


## 30 September: pinned environment reconstructed in isolation

The 101-package lock installs into .tools/reproduction-check using the existing
Python 3.10.18 base interpreter. Its exact package versions, CLIP VCS revision
and tokenizer bytes match the original environment. Thirteen CPU imports pass;
all 156 tests pass with 16 dependency warnings in 20.60 seconds. CUDA was hidden
in test/import child processes and no encoder weights were loaded. The original
experiment package versions and frozen predictive source hashes remain unchanged.

The first new verifier omitted runtime.configure before CLAP import and
inherited HF_HOME=D:/hf_cache. Thirteen auxiliary-tokenizer files totalling
1,589,063 bytes have creation/modification times within that check. Both
helpers/tests had finished before the stop guard ran; no process was terminated.
Original logs/source and the defect record are preserved, with no external
deletion. This first pass supports package/test identity, not offline isolation.

The corrected helper invokes the unchanged project offline cache setup before
imports, rejects external overrides, and checks actual resolved library cache
paths. Original and fresh checks both pass with identical workspace-local
HF/transformers paths. Only those inadequate import checks were repeated;
the successful test suite and all experiments were not rerun.

Evidence: [environment rebuild review](../results/processed/environment-rebuild-review-20260930.json).
This proves fresh package reconstruction on this host; source relocation,
archive restoration and cross-hardware GPU/timing replication are separate.
The isolated verification environment is excluded from the final archive,
whose environment will be recreated from the pinned lock.

## 1 October 2026: exact-byte handoff and relocated verification passed

Scientific/literature freeze remains30September at7fee3b362066120f2f38c2c22e566fdacd3e8689.
The1,382,226-file scientific archive and complete restoration both pass readback.
Archive SHA256 bd28fb9c254baf6b0e9a1e17f4408da8d5355dc33c36badfbfa7b1a587f721f8.
The original Git bundle's three refs and full bare-repository fsck pass.

All11 relocated CPU stages pass:101 locked packages/13 imports,160 tests with
16 warnings in14.11seconds, five frozen configurations, nine representative
cache hits with inference forbidden,112-record/13,174-child artifact integrity
and exact final evidence rows/Markdown/CSV/PNG reproduction. This is same-host
verification using the existing base Python, not fresh-machine/GPU replication.

All29 curated final runs and33 review/lock/population identities were rechecked.
The nine original baseline files and444 Python/configuration files are unchanged.
Only manuscript provenance/status prose changes; all numerical tables remain
identical. Five old smoke records lack source archives, five interrupted/paused
records lack runtimes,66 lack original output hashes, and the fixed-export
child exit status remains unknown. No historical field is fabricated.

Evidence: results/processed/final-handoff-review-20261001.json and
research/completion_evidence.md. The original archive remains immutable;
the final documentation/proof supplement and separate closure Git bundle are
identified in research/REPRODUCE_RESULTS.md. The actual supplement receipt and
tag research-complete-2026-10-01 are the final release checks.
No new inference, resampling, model download or environment installation occurred.
No positive method claim or optional experiment is added.
