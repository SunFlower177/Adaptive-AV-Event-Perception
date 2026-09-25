# Dataset acquisition and evaluation populations

LLP: the provided official annotation files contain 649 validation and 1200 test
clips. Frozen development IDs are in configs/llp_development_split.json. Download
only each annotated ten-second YouTube interval, record failures, and never choose
evaluation clips based on model performance. The official repository supplies
a raw-video downloader; old VGGish/ResNet features cannot replace CLIP/CLAP inputs.

AVE: the provided AV2A test JSON contains 402 unique source IDs, with eight
multi-annotation IDs confirmed in the official Annotations.txt. The official
Google Drive archive is named AVE_Dataset.zip and its page was accessible on
24 September 2026. Canonical labels.h5 and test_order.h5 must be examined before
claiming agreement with the original AVE population/evaluator.

Acquisition commands:

    .venv/Scripts/python.exe -m research.acquire_llp --split development --limit 16
    .venv/Scripts/python.exe -m research.audit

The LLP downloader writes media and per-clip receipts under datasets/LLP, with
source interval, command, format policy, checksums, duration, sampling rate,
failure reason and runtime. Initial cap is 720p; all compared methods receive
the same acquired files. This cap and current YouTube encodings may differ from
the paper's historical media; disclose this during reproduction.

Waveforms retain the source sampling rate. Segment-local resampling must occur
after cropping the permitted observation window in strict causal experiments.
Acquisition does not use labels to repair, extend or time-warp short videos.
A file without a successful receipt is not a validated sample.

LLP code is GPL-3.0; that does not license the source videos. Preserve source
attribution and do not redistribute benchmark media. No account login, new
dataset agreement or paid service is accepted automatically.

Sources:
- https://github.com/YapengTian/AVVP-ECCV20
- https://github.com/YapengTian/AVE-ECCV18
- https://drive.google.com/file/d/1FjKwe79e0u96vdjIVwfRQ1V6SoDHe7kK/view

## Transfer source independence audit, 25 September

The source-ID audit found no AVE overlap with LLP development. Three AVE sources
overlap the declared LLP confirmation set and five overlap the declared LLP
test set. The available canonical AVE population is frozen at 402 clips; a
source-disjoint sensitivity of 394 clips excludes all eight before any AVE
quality evaluation. This checks source identity, not exact crop equivalence.

Use configs/ave_test_available.json for primary transfer and
configs/ave_test_disjoint_llp.json only as a reporting sensitivity from the same
saved outputs. Do not rerun encoders for that subset. Transfer is not a fully
independent replication of LLP evaluation when overlapping sources are retained.
Do not pool the two datasets as independent observations.

## Completed test acquisition and analysis readiness, 25 September

Pending-only acquisition finished all 996 remaining planned IDs: 800 completed,
196 failed, none pending. Together with the preserved 204 earlier attempts,
the final test population is **950/1,200** usable clips and **250 failures**.
Every planned ID has exactly one recorded attempt across the two journals.
No unavailable clip was replaced or retried. All 25 weak-label classes appear.

Frozen LLP populations are development 166, confirmation 340 and test 950:
**1,456 unique usable LLP clips**. AVE remains 402. Class availability does not
remove availability bias. Source checks find no overlap among LLP splits.
Seven available LLP evaluation sources also occur in AVE; the predeclared
394-source AVE sensitivity still conservatively excludes all eight overlaps
with declared LLP evaluation IDs, regardless of availability.

The duration sensitivity (minimum extracted audio and probed video-stream
duration >=9.85 seconds) contains development 157, confirmation 331 and test
925 clips. It changes reporting populations only; reuse saved predictions.
Frozen 100-second streams comprise 15 development, 33 confirmation and 91 test
groups of ten clips at 44.1 kHz. Test grouping omits 40 available clips under
the existing duration/rate/full-group contract. No quality scores informed
population selection. No held-out inference has started.

The expanded regression suite passed 83 tests with two known torchvision
deprecation warnings. Evidence: results/processed/resumption/ready-tests-20260925.json.
The baseline sweep and its waiting report/causal-CPU queue continue.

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
