# Reproduce the AV2A research results

This is the current handoff guide, updated 1 October 2026.
The scientific findings and literature cutoff remain 30 September 2026. The historical
[reproducibility log](reproducibility.md) preserves earlier commands and
failures; its old populations and queued continuations are not current
instructions. All currently required inference blocks are complete and reviewed.
Scientific synthesis, archive restoration and relocated verification are complete.
The [handoff review](../results/processed/final-handoff-review-20261001.json)
records the actual checks; [current status](CURRENT_EXECUTION_STATUS.md) identifies
the completion release.

The [complete machine-readable index](../results/processed/reproduction-index-final-20260930.json)
covers all 112 terminal runs, 29 curated completed runs, four completed queues,
15 block reviews and 352 tables/figures. It records exact commands, resolved-config
references, environment/checkpoint/population locations, source archives and
hashes. The earlier 25-run index is preserved as a historical snapshot.

Historical commands record what happened, including strict resumes. Do not
execute completed experiments again in this workspace. Inference examples are
for a separate restored workspace when an independent replication is intended.
Legacy hash limitations and the fixed-export wrapper's unrecorded child exit
status remain explicit. Five early smoke runs lack original source archives;
five interrupted/paused records lack runtime fields. All 29 curated final runs
have the required metadata. Later verification does not reconstruct those gaps.

## Files required

The verified local archive is results/archives/av2a-final-local.zip. It includes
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
separate from the research implementations. Archive restoration and relocated
CPU checks have passed; source-byte and artifact identities are recorded in the
[handoff review](../results/processed/final-handoff-review-20261001.json).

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
Git commit and tokenizer bytes. The first rebuilt-environment run passed 156
tests; the later relocated full suite, including four restoration tests, passed
all 160 tests with 16 dependency warnings in 14.11 seconds. Thirteen CPU imports pass.
[Rebuild review](../results/processed/environment-rebuild-review-20260930.json)
records exact commands, log hashes and the initial cache-policy correction.
This used the existing Python 3.10.18 base interpreter on the same host.
Exact-byte archive restoration and relocated CPU execution are now verified;
fresh-machine and cross-hardware GPU replication are not claimed.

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

The latest relocated full suite passed all 160 tests with 16 dependency warnings
in 14.11 seconds; CUDA was hidden in that child process. The earlier original-root
rebuilt-environment run passed 156 tests in 20.60 seconds.
The integrity checker validates terminal records,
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

## Completed follow-up blocks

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

Fresh package reconstruction, exact-byte restoration and relocated checks are
verified on this host. The complete proof is indexed in
results/processed/final-handoff-review-20261001.json. The scientific archive and
postarchive documentation/history identities are separated below.


## Verified packaging and restoration

The fixed final evidence consolidation command is:

    .venv/Scripts/python.exe -m research.report_final_evidence --historical-report results/processed/baseline/a0-release-evaluation-20260930T104126931727-comparison.json

It requires the completed historical report, preserves all18 held-out contrasts,
all declared continuous controls, all seven A2 removals and the historical
engineering rows, and computes no new inference or intervals. All existing
primary source rows reconcile; the combined export is complete in results/processed/final-evidence-20260930.json
and reviewed in results/processed/final-evidence-review-20260930.json.

The scientific snapshot was committed and its Git bundle verified before archive
inventory. The following command completed successfully in this workspace;
do not repeat it against the existing destination:

    .venv/Scripts/python.exe -m research.restore_archive --archive results/archives/av2a-final-local.zip --destination .tools/final-restoration --receipt results/processed/final-archive-restoration.json

The target and partial-target must not exist; failures preserve partial data.
Every member must stay within the new directory, match its recorded byte count
and hash, and pass closed-file readback before the directory is published.
This restores bytes only. Git references and relocated CPU execution must be
verified separately; do not checkout Git over restored source bytes.
All 1,382,226 payload files passed archive readback and restored-file readback.
The archive checksum matched after restoration. The complete relocated suite
passes all 160 tests, including the five archive and four restoration tests.
The earlier readiness receipt remains historical; the completed proof is
results/processed/final-handoff-review-20261001.json.


## Consolidated manuscript sources

research.synthesize_manuscript reads the unchanged final evidence, streaming
summary, frozen mechanism summary and preserved protocol draft, then renders
research/final_report.md and research/thesis_experiments.md. It does not run
encoders or estimate intervals. Its input/output identities are in
results/processed/manuscript-synthesis-20260930.json. The later provenance and
handoff-status prose updates preserve every numerical table line and are recorded
in results/processed/manuscript-provenance-correction-20261001.json and
results/processed/manuscript-handoff-update-20261001.json. The original chronological
drafts are preserved with hashes. Run it only in a separate analysis copy if
regeneration is needed; current reviewed manuscripts should remain intact.

research.index_reproduction records historical invocation syntax, including
resume arguments. It is an index, not a batch command queue. All 112 commands
resolve to existing repository modules. Some historical source versions differ
from the current worktree; use the recorded source archive for that run when
reproducing historical behavior. Final matched predictions retain their frozen
scientific source identities, even though later reporting helpers were added.

## Snapshot and detached verification boundary

The scientific snapshot is commit7fee3b362066120f2f38c2c22e566fdacd3e8689.
Checkpoint731625aa73983c4322e8e32b5b63ff10a6cf27e3 and tag
phase-checkpoint-2026-09-24 remain preserved. The completion release uses
tag research-complete-2026-10-01; its final Git bundle records the closure commit.

| Artifact | Identity / role |
| --- | --- |
| results/archives/av2a-final-local.zip | Immutable scientific snapshot;76,036,844,167 bytes; SHA256 bd28fb9c254baf6b0e9a1e17f4408da8d5355dc33c36badfbfa7b1a587f721f8 |
| Embedded ARCHIVE_MANIFEST.json |1,382,226 payload files /75,291,156,154 bytes; embedded manifest SHA256 af2f564d3e7effb44dc8b1daad6469cbbcd9d0f8acef2b84b0054fd6349b05bb |
| results/processed/final-archive-inventory.json | Standalone inventory SHA256 dced6c8e23f6c0846d410b6cc28de80cae08da6082b822c503a284923d5aa716; parsed content equals embedded manifest; newline serialization differs |
| results/processed/final-history.bundle | Original snapshot history;76,343,794 bytes; SHA256 29501ec8168f683370cb8ce253acf5fa07d6374d133f133138769a9a9d60def4 |
| results/archives/av2a-handoff-supplement-20261001.zip | Corrected documentation and postarchive verification; consult its detached receipt, results/processed/handoff-supplement-receipt-20261001.json |
| results/archives/av2a-final-closure.bundle | Final branches/tags and closure commit; consult results/archives/final-closure-history-20261001.json |

The installed environment is excluded. Archive plus restored payload consumes
151,328,000,321 bytes before filesystem overhead, rebuilt environments and the
small supplement. The earlier disk audit had830.49GB free; this is a recorded
prepackaging measurement, not a claim about current free space.

The archive embeds its exact-byte inventory and the original verified Git bundle.
The full manifest is intentionally Git-ignored. Restoration to
.tools/final-restoration preserved every file and the manifest bytes.
The bare-history clone independently passed ref equality and git fsck --full;
no checkout was performed over line-ending-sensitive source bytes.

The postarchive supplement contains the corrected manuscript provenance/status
text, final guide and completion evidence, verification helpers, journals and
logs. Its manifest identifies the immutable base archive and every included file.
Keep the supplement receipt and final history bundle beside it. A receipt cannot
be included in the archive whose own final checksum it attests.

For an independent copy, first restore and verify the base archive into a new
contained directory. Verify the supplement's checksum and member hashes against
its receipt/manifest, then apply only its listed files to that restored copy.
This intentionally updates documentation and the manuscript-text generator;
recorded predictive sources, configs, caches and numerical results are unchanged.
Keep the original ZIP and embedded inventory as the scientific snapshot record.
Restore the final Git bundle separately as a bare repository to inspect history
and tags; do not checkout Git over byte-verified prediction sources.

The11 relocated stages all exited0: module root,101-package/13-import check,
160 tests, five frozen check-only configurations, nine representative cache hits,
112-record/13,174-child integrity audit, and final evidence regeneration.
The regenerated18 held-out,18 continuous,seven factor,four historical-view and
30 historical-contrast rows match their source report. Markdown/CSV bytes and
PNG pixels match; PDF timestamp byte identity is not asserted.
The nine cache probes cover clean/noise/blur for LLP CLIP+CLAP, AVE CLIP+CLAP
and LLP LanguageBind; cache misses and encoder loading were forbidden.
They demonstrate representative relocation lookup, while complete archive
readback establishes preservation of all payload bytes.

This is same-host validation with the existing base Python and a rebuilt package
environment. It does not establish fresh-machine or cross-hardware GPU inference
identity. Historical provenance gaps and the media-access restrictions above remain.
