# Phase checkpoint: 2026-09-24

**User-requested safe pause; research is incomplete.** All experiment,
acquisition and queue workers are stopped. The goal will be marked PAUSED after
the checkpoint commit. Do not restart work without an explicit user resume.

Recorded: 2026-09-24T15:14:27.392119+00:00.
The local Asia/Tokyo date is now 25 September; the filename retains the phase
date requested by the user.

## Git and evidence

Current research-code commit: **57f8720a869e38262359f5a5260ac65aff619314**.
Branch: research/reliability-causal-av2a. Prior milestone: cc560c0.
Original snapshot: f05b9f62c80e813b032e5506d6b9eed47f1f9830 on upstream-snapshot.
Original implementation is unchanged. The only changed originally tracked file
is .gitignore, deliberately extended for research-generated artifacts.

This document is included in the following checkpoint documentation/artifact
commit. Resolve that exact complete snapshot through its stable tag:

    git rev-parse phase-checkpoint-2026-09-24

A committed file cannot embed the hash of its own containing commit. The exact
code revision above and tagged final checkpoint avoid that circular reference.

Evidence directory:
results/processed/checkpoints/pause-20260924T150107601656/.
It contains environment, dataset and experiment inventories, pre-pause records,
saved progress, source audit, log copies, and the feature-cache recovery catalog.
Raw runs remain in results/raw; datasets, checkpoints and caches remain on disk
under their existing Git exclusions.

## Environment status

Isolated .venv: Python 3.10.18, torch 2.7.1+cu128, torchvision 0.22.1,
torchaudio 2.7.1, NumPy 1.23.5, SciPy 1.14.1.
Hardware: RTX 5070 Ti, 16,303 MiB, driver 616.92, 64 GB system RAM.
Available disk at inventory: approximately 839.8 GiB.
System Python, GPU driver and global CUDA were not modified.

CLIP ViT-B/32 and CLAP are operational with pinned checkpoint revisions.
LanguageBind's image/audio/video checkpoints are downloaded and hash-verified:
5,548,297,881 bytes. CPU exact-key loading and finite inference passed;
GPU compatibility and task confirmation have not run.

Locks: configs/environment-windows-cu128.lock.txt plus media/checkpoint locks.
Dependency validation passed for all 101 installed packages.
**59 tests passed**, with two known legacy torchvision deprecation warnings.
No packages were installed during the pause procedure.

## Exact dataset availability

| Dataset / split | Usable | Planned | Unavailable or pending |
| --- | ---: | ---: | ---: |
| AVE / test | 402 | 402 | 0 |
| LLP / confirmation | 340 | 449 | 109 |
| LLP / development | 166 | 200 | 34 |
| LLP / test | 150 | 1200 | 1050 |

**LLP total: 656 unique usable clips. AVE total: 402 usable clips.**
Development and confirmation are frozen; all 25 categories are represented in
both. Their 34 and 109 acquisition failures remain disclosed without replacement.

Test acquisition is partial: 204 recorded attempts, 150 verified successes,
54 recorded failures, 996 pending/interrupted IDs. The current 150 test clips are
an availability checkpoint, **not a frozen final test subset**.
No confirmation/test quality metrics were used for selection.

Acquisition journal:
results/processed/acquisition/llp-batch-20260924T144407541958.json.
Its worker and owned downloader descendants were stopped; terminal receipts were
reconciled. Partial generated downloads remain on disk. dataset_availability.json
contains exact IDs and media hashes.

AVE uses canonical joint-event targets, not exhaustive unimodal truth.
Four local first-annotation labels disagree with the canonical annotations.

## Completed experiments

The manifest has **67 completed, 2 failed and 1 user-paused terminal run**.
experiment_inventory.json lists every ID, purpose, population, status and hash.
Failed and superseded diagnostic results are retained.

- A0-release/A0-fixed historical execution and 100-clip clean development comparison.
- Independently configurable A0-segment, A1/A2/A3, A4/A5 and all six required
  controls; unit and integration coverage.
- 100-distinct-clip LLP and AVE hardware pilots, separating fresh/cached features.
  These timing pilots did not evaluate dataset quality.
- A0-segment/A5 two-clip checks across fourteen conditions: 28 corruption smoke runs.
- Raw A4/A5 future-suffix checks at 2, 4 and 8 seconds, including changed future
  availability; earlier outputs were bitwise invariant in these tests.
- Thirty-two synthetic propagation sequences and a 100-clip real-burst diagnostic
  with 1,476 effect records, paired summaries and generated plots.
- 166-clip, 54-trial clean baseline normalization/scalar screen:
  sweep-static-clean-20260924T140255421225.
- 166-clip, nine-setting A4 clean screen:
  sweep-causal-clean-20260924T144830074686.
- Clean development reliability-proxy audit.
- LanguageBind CPU compatibility:
  languagebind-cpu-smoke-20260924T143318869209.
- Strict-event/per-class/duration diagnostics and deterministically selected
  failure plots from the earlier 100-clip A0-segment pilot.

Integrity checks passed for **70 terminal records and 900 indexed child files**;
no unmanifested runs remain. Sixty-six legacy records lack originally recorded
hashes for all output contents; available record/source-archive checks do not
retroactively prove every old output's original identity.

## A0/A1/A2/A3/A4/A5 status and incomplete work

| Arm | Current evidence | Remaining |
| --- | --- | --- |
| A0-release/fixed | Historical path, export correction, 100-clip pilot | Full population reproduction/discrepancy report |
| A0-segment | Real segments, clean equal-budget search | Complete robust selection, freeze, held-out evaluation |
| A1 | Reliability gate implemented/tested; proxy audit | Declared beta search and tuned-static task comparison |
| A2 | Bounded state implemented/tested; propagation diagnostic | Declared eta/Delta search; static/safeguarded task comparison |
| A3 | Combined implementation and smoke coverage | Declared joint search; benefit over best component |
| A4 | Causal implementation, raw suffix checks, clean scalar screen | Robust causal selection and continuous-stream evaluation |
| A5 | Causal fusion/bounded state, suffix/corruption smoke checks | Frozen-settings task/streaming comparison with A4 |

Full LLP clean/robust held-out results, required ablations, AVE transfer,
LanguageBind task confirmation and final thesis sections remain incomplete.
A1/A2/A3/A5 efficacy hypotheses remain unresolved.

## Baseline normalization findings and current best validation settings

The earlier default-parameter gap was large. A diagnostic bug was corrected:
candidate-relative inverse-logit/category renormalization must occur per frame
before pooling; renormalization and averaging do not commute. Old results remain.

The equal clean-only grid on the same 166 development clips selected:

| Protocol | alpha | Stage 1 | Verification | Type@segment F1 (%) |
| --- | ---: | ---: | ---: | ---: |
| Full vocabulary | 0.45 | 0.65 | 0.85 | 51.1828 |
| Candidate relative | 0.45 | 0.65 | 0.85 | 51.3194 |

Candidate-minus-full: 0.1366 percentage points,
exploratory paired 95% interval [-2.2289, 2.4205].
This selected-on-development interval excludes selection uncertainty.
The clean comparison does not show an intrinsic normalization advantage.

Best clean A4: **alpha 0.45, stage-1 threshold 0.85**, candidate window eight,
no verification; Type@segment F1 40.1453%.
Offline/causal values differ in context and verification and are not an isolated
latency tradeoff.

**No robust final setting is frozen.** Never rank this partial robustness grid.
Do not expand scalar ranges because an optimum is at a boundary.
A1/A2/A3 defaults remain beta=1, eta=0.2, Delta=0.1, not selected optima.
Declared grids: beta {0.5,1,2}, eta {0.1,0.2,0.5}, Delta {0.05,0.1,0.2}.

## Error-propagation findings so far

Real diagnostic: propagation-real-mechanism-20260924T135047619464.
Clean candidate sets are held fixed as an explicit oracle diagnostic; this is
not deployable candidate discovery. Rules: original, safeguarded BBSE, bounded
state and oracle-clean history.

Mean future decision changes after noise: original 0.68,
bounded 0.00; after severe blur:
1.41 versus 0.04.
Threshold-displacement AUC: noise 0.10716 versus
0.00799; blur 0.22533
versus 0.01051.

But clean candidate-conditional recall is 0.92486
for original versus 0.88771 for bounded.
Reduced propagation can accompany conservative detection. Recovery is censored
after the available five clean-score bins. Binary-history immunity is structural
for a method that does not use those binary decisions.

These are reasons to investigate, not proof of full-task robustness or novelty.
All numerical findings in this checkpoint were generated from stored summaries.

## Robustness sweep completion status

Run: **sweep-static-robust-20260924T141444984283**.
Status: **paused_by_user**, not completed or failed.
166 development clips; 54 trials per cell.
**5/28 cells complete, 23 remaining**:

- clean-seed13
- noise_10db-seed13
- noise_10db-seed37
- noise_10db-seed73
- noise_0db-seed13

All **270 trial-cell results**, **540 prediction/metric files**, progress.json,
terminal run.json, metrics/predictions/diagnostics and manifest state are saved.
**830 completed-cell feature caches** were located and hash-catalogued.

noise_0db-seed37 was in progress; it is not counted as completed. Its existing
segment/interval caches are retained. No completed predictions or metrics were
discarded. Unsaved original per-clip timing and attempted-interval lists were
kept in memory by the old runner and are unavailable; recovery explicitly leaves
them missing rather than inventing measurements.

The resume path checks config, population, encoders, semantic source files,
artifact hashes and feature hashes, copies completed cells into a new run, and
skips their inference/evaluation. The old paused run is immutable.
Read-only preflight passed: five reusable cells, 23 remaining, 830 caches,
zero encoder inference. Future runs flush feature records after each full cell.

## Streaming and follow-up status

Continuous raw replay is implemented with cross-splice context tests.
Fifteen frozen 100-second groups use 150 complete 44.1-kHz development clips;
16 clips are omitted by declared duration/rate/grouping requirements.
A4/A5 keep state across splices; privileged reset-at-splice controls are separate.

No real-encoder 100-second continuous run has started.
No causal robustness selection or LanguageBind GPU run has started.
The seven-stage queue stopped **while waiting, with zero stages started**:
results/processed/queues/queue-20260924T145149663546.json.

Do not restart the old queue as-is: its prerequisite is the immutable paused
run. Any queue after explicit resume must use the new completed resumed-run ID.
No worker or scheduled job can automatically cross this pause.

## Important bugs, fixes and safeguards

- Whole-video repeated audio and audio-export bug are documented. Segment audio,
  corrected export and deterministic preprocessing are engineering controls.
- Released singleton/gap decoding and non-one-to-one metrics remain historical
  comparisons; contiguous decoding and strict matching are explicit sensitivities.
- Original BBSE already has ridge lambda=1; no unregularized-inverse claim.
- Candidate-relative frame normalization/pooling order fixed; old artifacts retained.
- Prefix-local resampling, partial-tail timestamps and suffix tests verified.
- Known absence is shared by all methods; SNR/severity is not a gate input.
  Shifted audio labels and joint intersections are recomputed; AVE shifts excluded.
- Unimodal controls never fall back to the other modality.
- LanguageBind checkpoints are pinned; random video flip removed for matched runs.
- PowerShell terminating-stderr behavior previously killed a run on a dependency
  warning. Failed artifacts remain; success requires valid terminal run outputs.
- Safe checkpoint/resume support now preserves completed cells. Intentional
  worker exit codes during this user pause are not model failures.

## Unresolved risks

Availability bias and partial media tails; missing published validation IDs and
checkpoint details; uncalibrated confidence, confidently wrong predictions,
legitimate disagreement, and z-score invariance to positive affine raw-score
compression; A2 recall loss; A3 possibly adding no benefit; selection uncertainty;
limited legacy artifact/profiling provenance; and finite compute/storage.

LLP/AVE supplied classes do not establish truly unseen-category generalization.
Synthetic concatenations do not establish natural long-video reliability or
camera/codec transport latency. Novelty remains provisional against SCoPE and
existing reliability fusion, forgetting and online-adaptation literature.
No publication or superiority claim is supported.

## Exact next command/task when explicitly resumed

From D:/PythonProgram/AV2A-main, first perform the read-only check:

```powershell
.venv/Scripts/python.exe -m research.sweep --spec configs/search_static_robust.json --resume-from sweep-static-robust-20260924T141444984283 --check-resume-only
```

Only after the user resumes and that check passes, continue the same block:

```powershell
$env:OPENBLAS_NUM_THREADS='1'
$env:MKL_NUM_THREADS='1'
$env:OMP_NUM_THREADS='1'
.venv/Scripts/python.exe -m research.sweep --spec configs/search_static_robust.json --resume-from sweep-static-robust-20260924T141444984283
```

This starts one new resumed run, reusing all five completed cells. Its run ID
and logs are recorded automatically. Do not launch it while paused.

## Priorities for tomorrow, conditional on explicit resume

1. Verify checkpoint integrity; finish the remaining 23 baseline robustness cells.
2. Review the full family-balanced ranking and clean tradeoff; freeze controls
   separately. Do not tune on confirmation/test.
3. Resume pending test IDs with two bounded workers and verified receipts.
   First add/verify pending-ID selection: the existing batch command otherwise
   retries the full prefix. Do not replace unavailable clips.
4. Execute the declared component grid and strong controls after baseline freeze,
   retaining failures/negative evidence and permitting only the agreed revision.
5. Then causal robustness selection and raw continuous integration; full frozen
   LLP evaluation and AVE transfer.
6. Representative LanguageBind follows core work. OV-AVEBench, extra ablations,
   learned calibration and other P2 work remain deferred.

No robustness, streaming, LanguageBind, OV-AVEBench, ablation or acquisition
experiment restarts until the user explicitly resumes.
