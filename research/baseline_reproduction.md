# Baseline reproduction record

Current status: historical A0-release/A0-fixed test reproduction and matched A0-segment evaluation are complete on the same 947 annotation-valid available clips. Exact published-population reproduction is not claimed. The final historical review is linked below; earlier entries preserve the execution history.

## Source provenance

All nine core files (main, backbones, transforms, dataset, parser, label shift,
evaluation, utilities and environment) are byte-identical to official upstream
commit b0d6db8be35312a53c78592850f746c37c54ac3a, dated 2025-10-21.
The supplied 247-file snapshot is preserved at local commit
f05b9f62c80e813b032e5506d6b9eed47f1f9830 on upstream-snapshot.
Research runs use research/reliability-causal-av2a.

## Confirmed release behavior

- One whole-video audio embedding is repeated across ten segments.
- Audio JSON exports video_candidates, discarding collected audio_candidates.
- Candidate filtering reads the whole video; refinement reencodes completed intervals.
- Threshold history reuses binary decisions from its own changing thresholds.
- Score z-normalization uses category sample standard deviation, no epsilon.
- AVE vocabulary uses set ordering; dataset enumeration is unsorted.
- LanguageBind video preprocessing includes random horizontal flips.
- Duration, event extraction and evaluation assume ten one-second bins.
- Executed original interval methods: singleton [2] disappears; [2,3] becomes
  [2,4); positive bins [0,1,3,4] become [0,5), bridging one negative bin.
- LLP silently omits missing videos. Its matcher lacks an explicit assignment constraint, but binary contiguous events at IoU >= 0.5 force one-to-one counts; see the representation audit below.
- AVE accuracy uses only the first ground-truth and first predicted event.
  Eight local multi-annotation source IDs are confirmed in official annotations.
- Local LLP annotation files exactly match official files after newline normalization.

These are baseline/input/evaluation issues, not proposed research contributions.

## Execution path and definitions

main.py -> utils.load_data -> VideoDataset -> VideoParserOptimizer:
whole-clip audio -> global candidate filter -> ten visual frames -> score fusion
and iterative threshold updates -> interval decoder -> optional reencoding ->
JSON -> dataset evaluator.

A0-release retains historical behavior, including export/decoder quirks.
A0-fixed corrects the audio export and documented execution guards only.
A0-segment uses matched real segment inputs, deterministic timestamps and
preprocessing, full-vocabulary score normalization and contiguous event decoding.
Every A1/A2/A3 primary comparison shares these changes. Report their effects
separately from the proposed fusion/threshold mechanisms.

Original CLIP+CLAP command (replace the paths):

    python main.py --video_dir_path VIDEO --audio_dir_path AUDIO --gpu_id 0 --backbone clip_clap --candidates_file_path OUTPUT.json --alpha 0.45 --filter_threshold 0.5 --threshold_stage1 0.75 --threshold_stage2 0.75 --gamma 1 --dataset LLP --method bbse-cosine --fusion early --seed 42

Do not use the literal README placeholder LLP/AVE as an argument.

## Environment evidence

Original: Linux Conda, Python 3.10.14, torch 2.4.0/cu121.
Local compatibility port: Windows, Python 3.10.18, torch 2.7.1/cu128, torchvision
0.22.1, torchaudio 2.7.1. CUDA tensor execution on sm_120 passed. No driver or
system CUDA changes. Explicit legacy torchvision module alias may be needed
for pytorchvideo; test and record it instead of modifying upstream files.

The verified CLAP 1.1.6 wheel SHA256 is
8bfdad75cd13d900b229e9d7a918f1f0aa5f027b6dfdec58b94508a49ce892fc.
Its metadata requires numpy==1.23.5. SciPy 1.14.1 supports that version.
CLAP defaults to HTSAT-tiny, roberta-base and 630k-audioset-best.pt.
use_tensor=True skips waveform quantization. Audio is repeat-padded to 480000
samples; longer inputs use random truncation. The default weight download writes
into the package directory; research execution will specify the verified local
checkpoint explicitly.

Exact published validation IDs/checkpoint revisions are not documented.
Stop chasing exact paper numbers if those or missing media explain discrepancies.
Keep the observed matched population fixed and disclose differences.

Sources:
- https://github.com/eitan159/AV2A/tree/b0d6db8be35312a53c78592850f746c37c54ac3a
- https://pypi.org/pypi/laion-clap/1.1.6/json
- https://github.com/YapengTian/AVVP-ECCV20
- https://github.com/YapengTian/AVE-ECCV18

## Equal-budget normalization screen

The 166-clip clean screen selects alpha=0.45, stage1=0.65, stage2=0.85 in both 27-point grids. Type@segment F1: full vocabulary 51.1828%, candidate-relative 51.3194%. The selected-on-development difference is 0.1366 pp, exploratory interval [-2.2289, 2.4205], excluding selection uncertainty. The pooling-order bug was fixed before this screen. Robust selection remains incomplete.

## User-requested safe pause (24 September UTC / 25 September JST)

Research-code commit: 57f8720a869e38262359f5a5260ac65aff619314; final snapshot tag:
phase-checkpoint-2026-09-24. See PHASE_CHECKPOINT_2026-09-24.md for the handoff
and exact resume command. No experiment/acquisition worker is active.

The follow-up queue stopped with zero stages started. Robustness is paused at
5/28 cells: 270 trial-cell results, 540 hashed output files and 830 catalogued
feature caches preserved. The partial sixth cell is not complete. Resumption
reuses completed cells in a new run and continues the remaining 23.
Read-only preflight passed without encoder inference. Unsaved original
per-clip profiling is explicitly unavailable.

Usable media: LLP development 166, confirmation 340, test 150 (656 unique total);
AVE test 402. Test acquisition stopped after 204 recorded attempts: 150 successes,
54 failures, 996 pending/interrupted. Test population is not yet frozen.

59 tests pass; integrity covers 70 terminal records and 900 child files without
errors; all 101 installed packages pass consistency checks. Original AV2A
implementation is unchanged; .gitignore alone was extended for research outputs.
No robust settings or efficacy conclusions are frozen. No new experiment may
start without an explicit user resume. Tomorrow's conditional priorities are
baseline robustness completion, control freeze, pending acquisition, then
declared component evaluation.

## Resumed baseline search, 25 September 2026

The original paused record and tag remain intact. The resumed run is
sweep-static-robust-20260925T013740189165. Its first five cells reuse all 270
prior trial results byte-identically. Completed-cache recovery passed for all
830 catalogued files. Seven of 28 cells are complete at this documentation
update; the live progress.json, rather than this timestamped note, is authoritative.
No final robust scalar setting is frozen before the full grid completes.

## Matching-only audit of saved baseline outputs, 25 September

The pure matching audit retains the original active-class macro and per-video
aggregation, changing only event assignment to strict one-to-one matching.
On the saved 100-clip A0-fixed pilot it finds no differences above 1e-10
percentage points in any of the five event metrics. The report is
results/processed/failures/a0-fixed-reexport-20260924T134526306346-matching-only.json.

The earlier diagnostic's within-clip/dataset pooled-count scores are additional
metrics with different aggregation. Their differences from original metrics
must not be attributed solely to matching. Lack of a general one-to-one
assignment constraint in code does not establish an empirical metric error on
this observed binary-event population. Preserve both the implementation
observation and this negative matching audit.

## Detection-stage attribution from saved clean results

Generated [stage-attribution table](../results/processed/failures/sweep-static-clean-20260924T140255421225-clean-seed13-full_vocabulary-a0.45-t0.65-r0.85-stages.md)
from cached arrays and unchanged final predictions. Candidate exclusion is a
small source of joint missed bins in this clean-selected development sample.
Verification accounts for most final joint misses while removing many more false
positive bins. Thus the verifier's precision/recall tradeoff is central to final
quality; this does not show that verification should be removed.

Main offline A1/A2/A3 retain this same verification rule. Apparent threshold gains
can also change proposal boundaries or trigger its single-event shortcut and
all-rejected fallback. Interpret final metrics alongside stage-specific misses
and false positives. The causal arms have no retrospective verifier, so their
difference from offline AV2A is not an isolated change in temporal state.


## 2026-09-25: corrected exogenous-input recovery boundary

The saved real-burst audit now checks both current observation vectors and the
previous audio/visual embeddings used by temporal similarity. All 100 noise
bursts require zero-based bin 6 for pure persistent-state attribution; current
scores alone were restored at bin 5. Blur remains at bin 5 on all 100 clips.
No predictions or encoders were rerun. The old five-bin analysis remains an
input-carryover-plus-state diagnostic and is retained unchanged.

After complete restoration, original noise-burst predictions differ from the
clean counterfactual by 0.57 class-bins per clip, versus zero for bounded state;
bounded-minus-original is -0.57 [95% paired CI -0.82, -0.35]. Static-minus-bounded
suffix conditional F1 is -0.01931 percentage points [CI -0.13636, 0.07843].
These are default-scalar, oracle-candidate development diagnostics. They support
studying persistent state but do not establish useful adaptation over static
thresholds. Positive/negative history injections are unaffected by this audit.
Generated table:
[restored-input audit](../results/processed/mechanism/propagation-real-mechanism-20260924T135047619464-restored-input-audit.md).


## 2026-09-25: exported noise input audit

Read-only QA verified all 996 completed development noise waveforms (166 clips,
two SNRs, three realizations). They retain native rate, source duration and
FLOAT waveform encoding. Maximum absolute post-export SNR error is below
0.000001 dB for both requested levels; the silent-source absolute noise RMS
fallback also passes. The generated audit records every waveform/receipt hash
and noise-source selection.

The synthetic additions intentionally do not clip or peak-normalize: 202 of
498 zero-dB waveforms and 79 of 498 ten-dB waveforms contain samples outside
[-1,1]. CLAP is called with use_tensor=True, whose pinned installed source
bypasses its optional int16 quantization. This is controlled floating-waveform
noise stress, not a simulation of ADC saturation. SNR is specified at native
input rate, before resampling and the encoder frontend. No waveform, feature
or prediction was regenerated.

## 2026-09-25: baseline robustness complete and shared scalars frozen

The resumed baseline search completed all 28 cells and 1,512 trial-cell outputs
on 166 development clips. All 270 original trials (540 files) were verified
byte-identical after completion. The 830 originally recovered feature caches
were reused; no completed baseline cell was restarted. The resumed portion
took 3.708 hours.

Both normalization schemes, and their clean-only selections, choose
alpha=0.45, tau1=0.65,
tau2=0.85. Generated robustness scores are
43.92108 for full vocabulary
and 43.37938 for candidate
relative. Candidate minus full is -0.54170 percentage
points, with a paired 95% interval [-2.04181, 0.98694].
The overall normalization comparison is inconclusive. Audio-failure and visual
degradation families trade off; their intervals are exploratory and pointwise.
No global superiority claim follows from this development selection.

The immutable choice is configs/frozen/static_baseline.json. Keep full-vocabulary
coordinates as predeclared and retain the tuned candidate-relative control.
Do not expand the grid despite boundary threshold choices. The complete reports
are results/processed/selection/sweep-static-robust-20260925T013740189165.json and its paired-family report.

The CPU A4 robustness search also completed all 28 cells with nine settings,
copying the nine old clean trials instead of rerunning them. Its best setting is
A4-a0.45-t0.85, with development family mean 33.52373
and clean score 40.14530. A5 settings still await the
offline component freeze; this comparison is not an isolated causal cost.

The two-clip component integration sweep
sweep-components-clean-20260925T052330595024 passed all 70 new configurations;
140 child artifacts were verified, and both segment records were cache hits.
It supplies no efficacy evidence. Next is the 73-configuration, 28-cell
component development comparison: 70 new settings plus three copied controls.
Confirmation/test remain untouched.

## 2026-09-25: event-matching concern resolved for binary LLP scoring

The [representation audit](event_matching_audit.md) proves that maximal
contiguous binary events separated by a negative bin have at most one valid
IoU >= 0.5 match on either side. Exhaustive checks of all 1,024 ten-bin
sequences and 55 intervals (56,320 degree checks) pass. Thus the original
any-match and strict one-to-one counts agree for this representation. The
missing explicit assignment constraint is not a confirmed metric bug here.
Arbitrary overlapping/unmerged event lists and lower IoU thresholds are outside
this claim. Preserve original metrics; label pooled-count sensitivities by their
changed aggregation. The historical 100-clip negative audit remains intact.

## Historical reproduction durability, 25 September

Before the full 950-clip test reproduction, the research historical runner now
commits each clip's original parser outputs, measured clip timings and
Python/NumPy/Torch CPU/CUDA random states. Resume validates the same settings,
population, checkpoints and source files, copies completed clips byte for byte,
and restores the last committed random state after constructing the model.
The released root parser, transforms and metric files remain unchanged.
Interrupted partial clips are not marked complete. Encoder initialization is
outside the recorded per-clip compute timing; completed timings retain their
original values. Global integrity checks now include indexed clip artifacts.

A0-fixed continues to be derived from the same saved raw audio outputs, with
no duplicate encoder run. The reexport checks the parent's recorded hashes
and any available clip index. Legacy runs without originally recorded output
hashes retain that provenance limitation; no historical digest is invented.

The test config keeps the released default scalar settings. Metadata-only
preflight can run before the GPU becomes available; no test metric is used to
select a setting. Actual full-population historical inference remains pending.

## 2026-09-25: candidate-score ceiling hypothesis not supported as an explanation

An exact sample-standardization bound gives maximum sigmoid score
sigmoid((K-1)/sqrt(K)) for K>=2. An audited small eligible set could therefore
prevent original-history seeding or force the verifier's best-event fallback.
But across the selected/default candidate-relative settings, all 28 cells and
166 clips, the minimum nonempty set is five classes. None of 27,888 recorded
head/clip/cell/setting rows violates either threshold's theoretical ceiling.
The impossible-threshold explanation is not supported on this population.
See normalization_geometry.md and its generated JSON/CSV evidence. This does
not rule out score-distribution effects or ordinary verifier rejection.
The primary method and scalar search remain unchanged. Two new targeted
geometry tests pass; the last full regression suite remains 116 passed.

## 2026-09-25: complete component comparison and immutable scalar freeze

The complete 73-setting, 28-cell development run is
sweep-components-robust-20260925T052737642474: 2,044 trial-cell results on 166
clips, including 84 copied baseline-control trials. All 4,648 segment cache
records are hits and their recorded hashes pass verification. Runtime was
5,005.254 seconds (1.390 hours); genuinely new verifier intervals were encoded.
Global integrity now covers 75 terminal records and 8,656 indexed child files,
with zero errors. The 66 legacy runs without original output hashes retain
their documented provenance limit.

The declared family-balanced settings are now frozen in
configs/frozen/components.json, SHA-256
e3805d9846d77af3e06a61f5b581ab6d9ae3b7b3d2c536bf247f991a1a170997.
A1 selects beta=0.5; A2 eta=0.5, Delta=0.1;
A3 beta=0.5, eta=0.1, Delta=0.05. Shared alpha=0.45,
tau1=0.65, tau2=0.85 remain unchanged. The tuned static-threshold control
selects those same three base scalars. A3's predeclared best-component reference
is A1. No confirmation/test output was consulted; supported_method remains null.

A1 minus A0 family mean is +0.01139 pp, with exploratory paired 95% interval
[-0.04681, 0.07027]; its clean difference is -0.21368 pp.
A2 minus A0 is -0.53168 [-0.87346, -0.21830], and A2 minus safeguarded feedback
is -0.53442 [-0.82094, -0.26854]. A2 minus tuned static thresholds is
+0.07152 [-0.10224, 0.23743]. A3 minus A1 is
-0.48009 [-0.87144, -0.12310]. These are selected-on-development pointwise
intervals, excluding selection uncertainty. They do not support an efficacy
claim for A1/A2/A3; they are also not a final held-out verdict.

Decision: preserve negative findings and continue the original confirmation
protocol, without expanding the grid, changing the primary metric, or spending
the optional method revision. Complete task/recovery evidence before choosing
a supported method. Both clean-only alternatives and the 27 matched factorial
comparisons remain available as descriptive analyses.

The causal freeze uses A4 alpha=0.45, tau1=0.85 and transfers A3's beta/eta/Delta
to A5 without another search. configs/frozen/causal.json SHA-256 is
f5863cf91aa193ca113db91e0c9a8fdb947ddcb357150ac37fa45c422d220ec8.
Metadata-only preflight passed for 340 confirmation clips, 11 methods and 28
cells. CPU causal preflight passed for 166 clips/28 cells, reusing all 28
selected A4 cells. Neither preflight performed encoder inference.

Next: run the frozen LLP confirmation matrix and CPU A5 development replay;
then review complete confirmation before the frozen 950-clip test, raw streaming,
AVE transfer and representative LanguageBind work. The October 31 deadline
and P0/P1/P2 policy remain unchanged.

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

## 2026-09-28: strong-label availability sensitivity

Completed a label-only audit comparing the declared and acquired LLP populations
under the same strict interval eligibility. No predictions, feature extraction,
acquisition, reweighting or model selection were used. Existing weak-label
availability and eligible-population coverage reports remain unchanged.

- development: 200 declared eligible, 166 acquired eligible; largest absolute class/head prevalence shift is audio Baby_cry_infant_cry, -2.693 percentage points.
- confirmation: 448 declared eligible, 339 acquired eligible; largest absolute class/head prevalence shift is audio Speech, -2.276 percentage points.
- test: 1196 declared eligible, 947 acquired eligible; largest absolute class/head prevalence shift is visual Chicken_rooster, -1.026 percentage points.

See the generated [strong-availability table](../results/tables/llp-strong-availability.md),
full-precision JSON and class CSVs. It also reports positive class-bins per clip,
positive clip prevalence and maximal within-clip event-duration distributions
for audio, visual and joint annotations. Event duration weights events; other
means weight clips. Metadata for unavailable clips enables this descriptive
comparison but does not identify their unobserved model performance.

The planned test reference has 1,196 annotation-eligible clips rather than
1,200: four declared clips contain invalid intervals, including one unavailable
clip. This does not change the acquisition count of 950/1,200, the 250 failed
acquisitions, or the scored 947 clips. No declared ID or frozen population changed.
All classes remaining represented is insufficient to claim representative
sampling; similar aggregate occupancy does not remove class-specific shifts.
No random-missingness assumption or population-performance correction follows.

Command:

    .venv/Scripts/python.exe -m research.audit_annotation_availability

Two targeted tests pass, covering multimodal intersection,
separate clip event boundaries, duration/count consistency and empty-event
versus empty-population behavior. Logs are
results/logs/strong-annotation-availability-20260928.log and
results/logs/strong-annotation-availability-tests-20260928.log.

## 28 September: frozen held-out matched baseline

The 339-clip confirmation matrix completed all 28 cells. Tuned A0-segment
Type@segment F1 is 51.00805% clean and
44.07998% for the equal-family robustness mean.
The matched default-parameter control is 32.05313%
clean and 27.76247% for the family mean.
These values are generated from matrix-llp-confirmation-20260928T024627560649.json.
A0-default here is a matched segment-input control, not a claim to reproduce
the original released execution or published population exactly. Full
historical A0-release/A0-fixed test execution remains required.
All original checkpoint caches/trials remain intact, and the independent
frozen 947-clip matched test is running without retuning.


## 28 September: representative transfer preflights

AVE transfer preflight passes with 402 clips, 11 frozen groups and three
representative cells (clean, 0 dB noise, severe blur; seed 13). The 394-clip
source-disjoint sensitivity remains a saved-output report, not another run.

LanguageBind runner preflight passes with 339 eligible confirmation clips,
all 11 groups resolved and the same three cells. This is a capability check,
not an expansion of the planned baseline/final-candidate confirmation scope.
It verifies local checkpoints and population identity without loading models.
GPU compatibility and task accuracy remain unmeasured. Neither transfer study
has started. Keep the current GPU sequence and the one-working-day
LanguageBind compatibility timebox.

Exact commands, input/runner hashes and completed logs are indexed in
results/processed/frozen-transfer-readiness-20260928.json.

## 29 September: test continuation recovery

An interruption of unknown cause left stale running records for the frozen 947-clip test
and its driver. Six completed cells and their 66 trial-cell outputs pass recovery
integrity checks; no completed baseline or proposed-method cell is rerun.
The strict resume preflight passes and surviving partial-cell encoder caches
will be reused. Historical A0-release/A0-fixed full-test execution remains pending.
No baseline normalization finding or efficacy conclusion changes. Recovery:
results/processed/resumption/orphan-20260929T020636273311/readiness.json.


## 30 September: complete independent matched test

The frozen 947-clip, 28-cell test completed without changing development-selected
settings. A0-segment Type@segment F1 is 50.87828% clean and 43.96748% for the
equal-family robustness mean. The matched A0-default control is 32.31608%
clean and 27.77555% family mean. These compare matched segment-input controls;
they are not exact published-number or original-release reproduction.

The separately retained candidate-relative normalization control gives 49.96967%
clean and 42.70522% family mean. These descriptive test means do not isolate
every baseline discrepancy or add a new confirmatory contrast. The matched
full-vocabulary baseline remains primary under the predeclared protocol.
Historical A0-release/A0-fixed full-test execution and its discrepancy report
are still required. No completed cell is rerun.

Source identities, all-metric tables and the full-test quality gate are indexed
in results/processed/test-review-20260930.json. Raw media counts and annotation
eligibility remain 166/340/950 available and 166/339/947 eligible for LLP,
and 402 available AVE test clips; no replacement or new exclusion occurred.

## 30 September: raw continuous smoke found a serialization defect

The first actual raw smoke, continuous-smoke-20260930T053440610705, failed after
saving all 100 emissions. Its progress write rejected numpy.bool_ in the
transition diagnostic offset_eligible field. The one-line correction explicitly
casts this report field to Python bool; predictive code, scalars and frozen
source hashes remain unchanged. Reconstructing all 168 transition records from
the saved outputs confirms exact old/new value equality and strict JSON writing.
Fifteen targeted transition/continuous/resume/report/statistics tests pass.

Preserve the failed terminal record, manifest, source archive, logs and complete
100-emission file. Evidence:
results/processed/continuous-smoke-serialization-failure-20260930.json.
The failed run has no completed progress/metrics/diagnostics; per-emission
timings were never flushed and cannot be reconstructed. Do not claim a
successful experiment or use it for latency. Retry one development smoke with
the identical frozen settings after this reporting fix, under a new run/log ID.
No completed experiment or feature cache is invalidated.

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

## 30 September: LanguageBind GPU compatibility passed

languagebind-cuda-smoke-20260930T074237993249 completed with exit 0.
All image/audio/video checkpoints loaded with empty missing/unexpected/mismatched
key and error lists. Both single-frame and eight-frame branches returned finite
768-dimensional audio/visual features and three-label scores. This synthetic
compatibility input is not task accuracy or deployment latency. No package or
checkpoint installation was required. Terminal, source and output identities
pass: results/processed/languagebind-gpu-smoke-review-20260930.json.

An initial wrapper preflight aborted before launching a model because its broad
command-string worker guard matched embedded launcher text. Exact adjacent
Python module arguments replaced that guard; no experiment was duplicated.
The declared two-arm, 339-clip, three-condition LanguageBind evaluation is next.


## 30 September: LanguageBind sharing recovery verified

The original matrix-llp-confirmation-20260930T074548528123 failed at the
first corrupted condition with the predicted missing audio_transform. Its
339-clip clean cell and failed terminal record remain preserved. Integrity
verified four trial files, two encoded files and 5,772 distinct caches
(339 segment / 5,433 interval). Interval digests are recorded now; the
original writer did not record them.

The declared synthetic GPU sharing smoke completed with exact fresh/shared
image/video arrays, finite outputs and exact checkpoint loading. Strict resume
preflight passes unchanged. Successor matrix-llp-confirmation-20260930T082344905904
is running in session 39201; its four copied clean files, progress and feature
records match the parent byte-for-byte. No completed experiment was rerun.
Only noise0dB and severe blur remain; keep one encoder workload.

Audit deviation: schema inspection inadvertently displayed both clean aggregate
metric rows before the complete-block gate. The original scientific protocol,
scalars and failure-analysis rules were already frozen. Record this exposure;
no tuning, efficacy decision, scope change or new comparison follows.
No corrupted-cell quality has been viewed. Full review awaits terminal integrity.

Evidence: results/processed/languagebind-sharing-failure-review-20260930.json,
languagebind-sharing-gpu-smoke-review-20260930.json,
languagebind-resume-preflight-20260930.json and
languagebind-resume-copy-review-20260930.json. These names after the first
share the same results/processed directory. Exact continuation/report commands
are in CURRENT_EXECUTION_STATUS.md. Failed and completed artifacts are retained.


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


## 30 September: LanguageBind confirmation complete and reviewed

The strict-resume successor matrix-llp-confirmation-20260930T082344905904
finished all three conditions / six trial results on 339 unique sources,
with exit 0. Its original failed clean producer, clean outputs and caches
remain preserved; no completed cell was rerun. Terminal/source/protocol,
12 trial files, four successor encoded files, 1,017 original segment digests,
16,867 interval references and 17,884 distinct cache files pass. All 11,799
caches from the two-cell checkpoint and its output/index bytes are unchanged.
Global integrity: 108 terminal records / 11,808 child files, zero errors or
unmanifested runs. The 66 legacy output-hash limitations remain.

The primary equal-three-family original Type@segment contrast A1 minus
A0-segment is +0.0336871 pp [-0.0936675, +0.1610417] under the declared
centered one-column 95% bootstrap interval (2,000 resamples, seed 42).
Clean difference is -0.0034217 pp [-0.0230559, +0.0198998], pointwise.
No established accuracy gain, equivalence, new scalar choice or method
promotion follows. The main CLIP+CLAP conclusions remain unchanged.

The fixed seven-stage CPU diagnostic queue completed with exit 0; all
2,034 clean head-output records reconstruct exactly. Five PNGs were visually
checked and five PDFs saved. A clipped single-row comparison label was fixed
by a margin-only change; original render/source/report are retained and
statistical rows and source-report hashes are unchanged. The audit reader's
clean-spec and post-save metadata-wrapper assumptions were corrected against
the existing writer; failed log retained, no experiment output changed.

The earlier accidental exposure of two clean aggregate rows remains disclosed.
Methods/scalars/conditions and diagnostic selection predated it and were not
changed. Group scope was chosen after CLIP+CLAP evidence but before LanguageBind
accuracy; the same confirmation sources are reused. Representative conditions,
supplied vocabulary and missing original interval-writer hashes limit claims.

Evidence: [full integrity](../results/processed/languagebind-confirmation-integrity-20260930.json),
[complete review](../results/processed/languagebind-review-20260930.json),
[primary table](../results/tables/primary-evidence-languagebind-20260930.md).
The frozen 339-clip mechanism experiment is next, followed by required A2
ablations, historical baseline test reproduction and final reporting/archive.
No expanded LanguageBind, OV-AVEBench or calibration work is triggered.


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


## 30 September: frozen mechanism complete and reviewed

mechanism-confirmation-20260930T094714994684 completed with exit 0.
All 339 trajectory files and 1,017 feature records pass; 339 clean records match
the parent. All 6,330 effect rows reconcile with saved arrays; two PNGs checked
and two PDFs saved. Global integrity: 109 terminal records/12,147 child files,
zero errors/unmanifested runs; 66 legacy hash limitations remain.

Original binary-history injections cause persistent threshold displacement
and small average suffix-F1 losses under this controlled protocol. Bounded
state reduces raw-burst drift. Its binary-history immunity is structural;
static has no such state either. All four static-minus-bounded conditional
suffix-F1 intervals include zero with positive static point estimates. No
incremental adaptation benefit, equivalence or full-detector promotion follows.
Candidate-conditional diagnostic accuracy and pointwise uncertainty must remain
separate from the main task. Frozen scalars and protocol are unchanged.

Review: results/processed/frozen-mechanism-review-20260930.json.
Full interpretation/figures are in final_report.md and thesis_experiments.md.
The next P0 encoder task is the registered A2 ablation, then historical
A0-release/A0-fixed test reproduction and final reporting/archive. No extra
A3, wider LanguageBind, OV-AVEBench or calibration experiment is triggered.

## 30 September: A2 ablation complete and reviewed

ablations-a2-20260930T102233573699 completed 339 sources, five cells and 40 trial results
with exit 0. All 80 trial files/30 copied-control files, 1,695 original segment
records and 37,616 distinct caches pass. All 135,600 per-clip metric values and
40,680 error-count rows reconstruct. Two PNGs inspected/two PDFs saved.
Global integrity: 110 terminal records/12,227 child files, no errors or
unmanifested runs; 66 legacy output-hash limitations remain.

Every reduced-three-family Type contrast includes zero. Static minus A2 is
+0.07628 pp [-0.14175,+0.30700]. Agreement and combined temporal similarity
affect very few final bins; favorable secondary removals do not justify tuning
or a new selected method. No equivalence or incremental adaptation benefit is
established. Preserve the simpler-static explanation and negative main-test
findings. No additional A3 or optional expansion follows.

Review: results/processed/a2-ablation-review-20260930.json.
Full table/interpretation: final_report.md and thesis_experiments.md.
Historical947 baseline preflight passes with no encoder inference.
Next: original whole-video A0-release on the same 947 annotation-valid test
sources, exact A0-fixed re-export, and frozen engineering comparison report.
The original reader-import failure/log is preserved; no output was modified.

## 30 September: historical947 baseline reproduction complete

The original whole-video parser completed 947 annotation-valid LLP test clips in
a0-release-evaluation-20260930T104126931727; all source/output identities,
947 clip checkpoints, raw modality outputs, timings and random states reconcile.
The same media/source IDs and encoder checkpoints are used by the matched matrix.
A0-fixed is a0-fixed-reexport-20260930T105259579571, derived from preserved
parser audio with no encoder rerun. All four views' saved metric vectors
reconstruct exactly (37,880 metric values / 11,364 head records).

| Protocol | Audio segment | Visual segment | Joint segment | Original Type@segment |
| --- | ---: | ---: | ---: | ---: |
| A0-release | 36.24185 | 48.82737 | 55.91894 | 46.99605 |
| A0-fixed | 45.40965 | 48.82737 | 55.91894 | 50.05199 |
| A0-segment | 46.85392 | 52.57719 | 53.20374 | 50.87828 |
| Candidate-relative | 44.38710 | 54.23440 | 51.28751 | 49.96967 |

Correcting the audio export increases audio segment F1 by +9.16780 pp
[6.84743,11.38379], audio event F1 by +7.25507 [4.96168,9.50983],
and Type@segment by +3.05593 [2.28248,3.79460]. Visual and joint event lists
are exactly unchanged; their zero effects are a construction identity.
The released audio and visual event lists are identical but evaluated against
different modality targets, so their F1 values need not be identical. This
correction is engineering work and is never attributed to A1/A2/A3.

A0-segment minus A0-fixed is +0.82630 pp [-0.16386,1.80519] for Type,
-2.71520 [-4.67139,-0.89362] for joint segment F1 and
-2.69271 [-4.76131,-0.57176] for joint event F1. The matched segment pipeline
is not uniformly better. This contrast bundles input/decoder/normalization and
scalar differences: historical stage thresholds are .75/.75, whereas the frozen
matched pair is .65/.85; alpha=.45 is shared. It cannot isolate an individual
design change. Matched inputs still supply the appropriate control for A1-A3.

With all other selected scalars matched, candidate-relative minus full-vocabulary
normalization is -0.90861 pp [-1.87239,0.07120] in Type. Its audio and joint
segment effects are -2.46681 and -1.91623 pp, while visual segment improves by
+1.65721; the complete ten-metric table and all30 engineering contrasts are
retained. This does not overturn the earlier negative audit of the proposed
unreachable-threshold mechanism. No normalization choice is selected on test.

All intervals here are descriptive pointwise paired-video percentiles,
2,000 samples/seed42. The reporting protocol predates historical inference but
was written after matched-test review. One parser seed was preserved; these
intervals do not estimate between-seed variation. Missing media and the
annotation-valid restriction prevent exact published-population reproduction.

The original mean parser compute time is .603864s/clip, mean end-to-end .619890s,
and peak allocated GPU memory1,101,756,928bytes; initialization is excluded.
Lightweight CPU artifact work occurred concurrently. These figures are not a
controlled comparison with streaming latency or cache throughput.

A bookkeeping wrapper failed after the fixed export returned; its child exit
code was not durably saved and remains unknown. The completed manifest, outputs
and success log passed, so the export was not repeated. The continuation's
historical report and consolidated-evidence stages both exited0. All failures
and logs remain preserved. Global integrity:112 terminal records/13,174 child
files, no errors/unmanifested runs;66 legacy hash limitations remain.

The historical PNG and consolidated four-panel PNG were inspected; both PDFs
are saved. Evidence:
[historical review](../results/processed/historical-baseline-review-20260930.json),
[historical figure](../results/figures/a0-release-evaluation-20260930T104126931727-comparison.png),
[consolidated table](../results/tables/final-evidence-20260930.md),
[held-out overview](../results/figures/final-evidence-20260930-offline.png).
No further encoder experiment is required by the current P0 evidence.
Final synthesis, source index and archival/restoration verification remain.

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
