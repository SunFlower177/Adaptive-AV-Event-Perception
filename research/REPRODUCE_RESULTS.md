# Reproduce the AV2A research results

This is the current handoff guide, updated 30 September 2026. The historical
[reproducibility log](reproducibility.md) preserves earlier commands and
failures; its old populations and queued continuations are not current
instructions. All currently required inference blocks are complete and reviewed.
Scientific synthesis and the complete run index are prepared; final archival
restoration and completion verification remain pending. See [current status](CURRENT_EXECUTION_STATUS.md).

The [complete machine-readable index](../results/processed/reproduction-index-final-20260930.json)
covers all 112 terminal runs, 29 curated completed runs, four completed queues,
15 block reviews and 352 tables/figures. It records exact commands, resolved-config
references, environment/checkpoint/population locations, source archives and
hashes. The earlier 25-run index is preserved as a historical snapshot.

Historical commands record what happened, including strict resumes. Do not
execute completed experiments again in this workspace. Inference examples are
for a separate restored workspace when an independent replication is intended.
Legacy hash limitations and the fixed-export wrapper's unrecorded child exit
status remain explicit; a new index does not retroactively authenticate them.

## Files required

Use the final verified local archive when it becomes available. It must include
source/configuration bytes, terminal manifests and complete raw run directories,
logs, reports, cached features, acquired media with receipts, pinned model
assets, and literature evidence. The Git bundle separately preserves branches
and tags, including checkpoint 731625a / phase-checkpoint-2026-09-24.

The package environments are rebuilt rather than embedded. Git alone omits
datasets, raw results, logs and caches. Frozen configuration validation reads
the preserved development runs and their source/output identities, so those
records are required even if selection is not repeated.

Preserve archive bytes. Do not checkout Git files over a restored workspace:
CRLF/LF changes can invalidate recorded source identities and cache keys.
The original nine audited AV2A core files and the upstream snapshot remain
separate from the research implementations. Relocation and archive restoration
have not yet received the final empirical handoff check.

The input archive is for local/private research preservation. Dataset code
licenses do not grant video redistribution rights. If media access cannot be
shared, obtain the same permitted sources and validate their receipt hashes.
A current redownload with different bytes is a new input realization, not an
exact replication. Do not replace missing videos or silently change populations.
See [dataset access and availability](datasets.md).

## Environment

All commands run from the restored repository root in PowerShell.
The experiment interpreter is Python 3.10.18, with PyTorch 2.7.1+cu128,
torchvision 0.22.1+cu128 and torchaudio 2.7.1+cu128. The measured machine used
RTX 5070 Ti 16 GB, driver 616.92 and 64 GB RAM. Every raw run records its
actual environment, hardware, thread variables and Git state in run.json.
Different hardware does not establish identical latency or bitwise inference.

A fresh environment uses the existing local bootstrap and the full
[101-package freeze](../configs/environment-windows-cu128.lock.txt).
These commands install packages and require network access. The full lock was
successfully installed into a fresh .tools/reproduction-check environment on
this host; the original environment was not upgraded:

    powershell -ExecutionPolicy Bypass -File scripts/bootstrap.ps1
    .bootstrap/Scripts/uv.exe pip install --python .venv/Scripts/python.exe --extra-index-url https://download.pytorch.org/whl/cu128 --index-strategy unsafe-best-match -r configs/environment-windows-cu128.lock.txt

The bootstrap pins uv 0.8.22 and Python 3.10.18, then installs the core tools
and CUDA wheels. The second command pins transitive encoder dependencies,
including the CLIP Git revision. Keep installation caches under this workspace
as configured by the bootstrap. Acquisition tools have a separate
[media environment freeze](../configs/environment-media.lock.txt); optional
PDF readers are isolated and are not experiment dependencies.
The fresh package environment matches all 101 locked distributions, CLIP's
Git commit and tokenizer bytes; thirteen CPU imports and all 156 tests pass.
[Rebuild review](../results/processed/environment-rebuild-review-20260930.json)
records exact commands, log hashes and the initial cache-policy correction.
This used the existing Python 3.10.18 base interpreter on the same host;
fresh-machine and relocated archive restoration remain unverified.

Before CPU import verification set CUDA_VISIBLE_DEVICES=-1 in its child
environment and invoke research.verify_environment_lock --output with a new
JSON path. This verifier applies the repository's offline workspace-cache
setup before imports and rejects external cache overrides. Its first version
omitted that step, and CLAP import created approximately 1.59 MB of auxiliary
tokenizer files under inherited D:/hf_cache. Those checks had already finished
when stopping was attempted. The initial logs/source and correction are
preserved; external files were not deleted. Both corrected original/fresh
environment checks pass. This was an audit-helper defect, not a modification
of the experiment runner's unchanged cache configuration.

Models resolve local pinned caches with network access disabled in
research.runtime.configure. Restore assets using
configs/checkpoints.lock.json and configs/languagebind-checkpoints.lock.json.
Do not rerun asset discovery to obtain whatever revision is current.
All experiment runners verify the recorded model hashes before use.

After restoration, check the environment and artifact identities before inference:

    .venv/Scripts/python.exe --version
    .venv/Scripts/python.exe -m pytest tests -q
    .venv/Scripts/python.exe -m research.check_integrity

The latest full suite in the rebuilt environment passed all 156 tests with
16 dependency warnings in 20.60 seconds; CUDA was hidden in that child process. The integrity checker validates terminal records,
source archives, indexed outputs and child files. Its explicit 66 legacy
missing-output-hash limitations must remain disclosed. Full cache and media
checks are separately indexed in each completed block's review.

For prediction sweeps, use process-local thread limits consistently:

    $env:OPENBLAS_NUM_THREADS = '1'
    $env:MKL_NUM_THREADS = '1'
    $env:OMP_NUM_THREADS = '1'

Do not set ErrorActionPreference=Stop around native model invocations:
PowerShell warning redirection previously caused false shell failures.
Prefer the Python exit status plus completed run.json, manifest and output
hashes. Never treat a tool observation timeout as a failed experiment.

## Populations and frozen settings

| Population | Acquired media | Annotation-valid primary evaluation | Primary ID list |
| --- | ---: | ---: | --- |
| LLP development | 166 | 166 | configs/llp_development_annotation_valid.json |
| LLP confirmation | 340 | 339 | configs/llp_confirmation_annotation_valid.json |
| LLP test | 950 | 947 | configs/llp_test_annotation_valid.json |
| AVE test | 402 | 402 | configs/ave_test_available.json |

There are 1,456 acquired LLP clips and 1,452 annotation-valid clips.
LLP test acquisition has 250 recorded failures among 1,200 attempted sources.
Four clips with invalid strong-annotation geometry were excluded by a
predeclared eligibility rule, not by performance. Duration sensitivities use
157 / 330 / 922 eligible LLP clips. AVE's saved-output source-disjoint
sensitivity uses 394 clips. Do not feed ave_canonical_test.json to --population;
it contains canonical annotation metadata, not an ID list.

Selection uses development only. Restore these immutable freezes and their
completed parents:

| Freeze | Completed development parent |
| --- | --- |
| configs/frozen/static_baseline.json | sweep-static-robust-20260925T013740189165 |
| configs/frozen/components.json | sweep-components-robust-20260925T052737642474 |
| configs/frozen/causal.json | sweep-causal-robust-20260925T052021369662 |

Matched A0 uses alpha .45, first-stage threshold .65 and verification threshold
.85. A1 beta=.5; A2 eta=.5 and delta=.1; A3 beta=.5, eta=.1, delta=.05.
Causal A4/A5 use threshold .85, a two-second audio buffer and eight-bin candidate
memory. A5 transfers beta=.5, eta=.1, delta=.05. The complete serialized
configurations, including controls, are authoritative. Baseline normalization
changes and the historical A0-release path are separate engineering comparisons.

## Completed task results and saved-output reproduction

| Block | Complete run / review |
| --- | --- |
| LLP offline confirmation | matrix-llp-confirmation-20260928T024627560649 |
| LLP offline test | matrix-llp-test-20260929T231354821493 |
| LLP causal confirmation | matrix-causal-confirmation-20260928T072631160958 |
| LLP causal test | matrix-causal-test-20260930T050419445614 |
| AVE transfer | matrix-ave-test-20260930T063934423413 |
| LanguageBind transfer | matrix-llp-confirmation-20260930T082344905904 |
| Frozen mechanism | mechanism-confirmation-20260930T094714994684 |
| Required A2 factors | ablations-a2-20260930T102233573699 |
| Historical A0-release | a0-release-evaluation-20260930T104126931727 |
| Historical A0-fixed re-export | a0-fixed-reexport-20260930T105259579571 |
| Raw continuous streams and six controls | results/processed/streaming-review-20260930.json |

To regenerate reports from complete saved outputs in a separate analysis copy:

    .venv/Scripts/python.exe -m research.report_matrix --run-id matrix-llp-test-20260929T231354821493
    .venv/Scripts/python.exe -m research.report_causal_matrix --run-id matrix-causal-test-20260930T050419445614
    .venv/Scripts/python.exe -m research.report_matrix --run-id matrix-ave-test-20260930T063934423413 --population-filter configs/ave_test_disjoint_llp.json
    .venv/Scripts/python.exe -m research.report_primary_evidence --reports results/processed/evaluation/matrix-llp-test-20260929T231354821493.json --output-name replicated-primary-test

The same matrix reporter handles offline confirmation, AVE primary and
LanguageBind by their complete IDs. Generated statistics resample paired
unique videos after averaging severities/realizations within families.
Use the report's declared original or canonical metric, population, comparison
and interval definition; do not substitute a favorable secondary interval.
LanguageBind's centered one-column interval remains its primary interval.

Failure-analysis commands are indexed in the completed queues and their
original protocol documents. The LanguageBind queue has seven stages; the
LLP test queue has thirteen. Those helpers consume saved outputs/features
and refuse missing verifier caches. They do not silently start an encoder.
The full LanguageBind cache/protocol gate can be checked with:

    .venv/Scripts/python.exe -m research.audit_languagebind_confirmation

The original primary-evidence exporter was executed before a documented
margin-only label correction. Both versions and numerical equality are saved.
Detailed interpretation and failure selection are in
[the report](final_report.md) and [failure analysis](failure_analysis.md).

## Independent prediction replication

These examples create NEW run directories in a separate restored workspace.
They are not instructions to rerun completed experiments in the active project.
Start with --check-only where supported, then remove it after the guard passes.
No parameter search or new freeze is needed to replicate a fixed configuration.

    .venv/Scripts/python.exe -m research.evaluate_matrix --component-freeze configs/frozen/components.json --split confirmation --population configs/llp_confirmation_annotation_valid.json --condition-scope robust --check-only
    .venv/Scripts/python.exe -m research.evaluate_matrix --component-freeze configs/frozen/components.json --split test --population configs/llp_test_annotation_valid.json --condition-scope robust --check-only
    .venv/Scripts/python.exe -m research.causal_matrix --parent-run matrix-llp-test-20260929T231354821493 --causal-freeze configs/frozen/causal.json --check-only
    .venv/Scripts/python.exe -m research.evaluate_matrix --component-freeze configs/frozen/components.json --dataset AVE --split test --population configs/ave_test_available.json --condition-scope representative --check-only
    .venv/Scripts/python.exe -m research.languagebind_matrix --component-freeze configs/frozen/components.json --dataset LLP --split confirmation --population configs/llp_confirmation_annotation_valid.json --condition-scope representative --backbone language_bind --groups A0-segment A1 --check-only

Retain the LanguageBind compatibility launcher: it provides the tested
stateless processor fallback for model sharing without changing scientific
preprocessing or cache identities. Its repair and both GPU smoke results are
archived; compatibility is not efficacy evidence.

All 28 LLP cells use the frozen seed/severity protocol. Reuse only exact
matching feature identities; CLIP+CLAP and LanguageBind caches are not
interchangeable. Cached causal matrices read prefix-local arrays, omit global
context and evaluate emissions. They do not measure live encoder latency.

For a truly stopped incomplete run, inspect run.json, its terminal manifest
entry, progress and the actual process. Use the same command with
--resume-from STOPPED_RUN and --check-only first. Complete cells/clips must
be copied unchanged. The historical interrupted/failed producers stay preserved.
Do not reuse old process IDs, launch a second encoder, or restart after an
observation timeout.

## Raw continuous and required controls

The raw protocol has 32 disjoint groups of ten native ten-second confirmation
clips, two orders, clean seed 13 and staged-noise/blur seeds 13/37/73.
Use configs/streams_llp_confirmation_annotation_valid.json. Its eight completed
runs, exact commands and six-control stages are in the reproduction index,
derived from the completed queue journals. For an independent fresh replay,
use their stage arguments with new output runs and omit the historical
--resume-from argument. Do not run the old recovery queue wholesale.

Every raw replay passes the frozen A4/A5 configs and causal freeze explicitly.
No competing workload is permitted during latency measurements. The reader
pushes native audio chunks and timestamp-selected frames into the causal API;
it does not substitute cached feature throughput for end-to-end processing.

After all eight raw runs are complete, pass all eight IDs to
research.report_continuous --runs; do not use --allow-partial. Pass all eight
corresponding control-run IDs to research.report_stream_ablations --runs.
The source-indexed reports are:

- results/processed/streaming/continuous-60adc240d77fdfeb.json
- results/processed/ablations/stream-ablations-86bb05aff02e6f8b.json
- results/processed/streaming/continuous-60adc240d77fdfeb-prefix-audit.json

The compact table is generated by research.report_streaming_evidence using
--continuous-report, --ablation-report and --output-name. Confidence intervals
resample the 32 groups after averaging orders/seeds. Recovery is right-censored;
recovered output does not mean correct output. Synthetic 100-second splices
are not naturally occurring long videos. Report encoder/init/I/O timing,
resident memory and bounded state with their distinct measured scopes.

## Completed follow-up blocks and remaining handoff

The frozen mechanism study is complete:
mechanism-confirmation-20260930T094714994684, governed by
configs/mechanism_confirmation_annotation_valid_protocol.json. Its complete
artifact/trajectory review and both figures are indexed above; do not rerun it.
The registered A2 ablation is complete and reviewed:
ablations-a2-20260930T102233573699, indexed by
results/processed/a2-ablation-review-20260930.json. To regenerate its report in a
separate analysis copy, use research.report_ablations --run-id with that ID,
then research.plot_ablations --report with its processed report path.
research.audit_threshold_ablations and research.review_threshold_ablations
verify saved identities/metrics with --run-id; neither performs inference.
Historical A0 test reproduction is complete:
a0-release-evaluation-20260930T104126931727 and
a0-fixed-reexport-20260930T105259579571. The exact full reconstruction and30
engineering contrasts are reviewed in
results/processed/historical-baseline-review-20260930.json.
Do not rerun either. Its fixed-export bookkeeping wrapper failed after the
completed child; child exit status was not saved. Outputs/manifest/log verified.
The report-only continuation completed successfully.

Fresh package reconstruction is verified on this host. Final archive names,
size/hash receipts, relocation/restoration evidence, final source
commit and detached verification receipts must be added here before completion.
The current guide/index are not an archive-restoration certificate.


## Final packaging utilities (prepared, actual archive pending)

The fixed final evidence consolidation command is:

    .venv/Scripts/python.exe -m research.report_final_evidence --historical-report results/processed/baseline/<completed-release-run>-comparison.json

It requires the completed historical report, preserves all18 held-out contrasts,
all declared continuous controls, all seven A2 removals and the historical
engineering rows, and computes no new inference or intervals. All existing
primary source rows reconcile; the combined export is complete in results/processed/final-evidence-20260930.json
and reviewed in results/processed/final-evidence-review-20260930.json.

After a terminal, committed snapshot, create and verify the Git bundle before
archive inventory. The byte-preserving restoration command is:

    .venv/Scripts/python.exe -m research.restore_archive --archive results/archives/av2a-final-local.zip --destination .tools/final-restoration --receipt results/processed/final-archive-restoration.json

The target and partial-target must not exist; failures preserve partial data.
Every member must stay within the new directory, match its recorded byte count
and hash, and pass closed-file readback before the directory is published.
This restores bytes only. Git references and relocated CPU execution must be
verified separately; do not checkout Git over restored source bytes.
Five existing archive tests and four restoration tests pass. Actual archive
and restoration have not yet been run. Readiness:
results/processed/final-evidence-restoration-readiness-20260930.json.


## Consolidated manuscript sources

research.synthesize_manuscript reads the unchanged final evidence, streaming
summary, frozen mechanism summary and preserved protocol draft, then renders
research/final_report.md and research/thesis_experiments.md. It does not run
encoders or estimate intervals. Its input/output identities are in
results/processed/manuscript-synthesis-20260930.json. The original chronological
drafts are preserved with hashes. Run it only in a separate analysis copy if
regeneration is needed; current reviewed manuscripts should remain intact.

research.index_reproduction records historical invocation syntax, including
resume arguments. It is an index, not a batch command queue. All 112 commands
resolve to existing repository modules. Some historical source versions differ
from the current worktree; use the recorded source archive for that run when
reproducing historical behavior. Final matched predictions retain their frozen
scientific source identities, even though later reporting helpers were added.

## Snapshot and detached verification boundary

The pre-freeze estimate is75.21GB across1,382,219 explicit files. Allow at least
151GB plus filesystem/ZIP overhead for the archive and a full restore; the
measured workspace has830.49GB free. The installed environment is excluded.

The archive embeds its exact-byte inventory and the verified Git bundle.
Its commit is the scientific snapshot before packaging. The inventory itself
is not committed as a giant Git blob; its detached hash and archive receipt
identify it. Archive/restore/relocation receipts and final closure documentation
necessarily follow this frozen snapshot. Preserve those detached files beside
the archive; they cannot be included in the archive whose final hash they attest.
Do not rebuild a verified archive merely to embed its own verification receipt.
