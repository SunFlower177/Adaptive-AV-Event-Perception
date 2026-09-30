# Experiment protocol and completion gates

Current status: all required scientific inference and reports are complete and reviewed. Final archival handoff remains pending. This file preserves the chronological protocol log; use [thesis_experiments.md](thesis_experiments.md) for the consolidated current experiment description and findings.

## Populations and selection

LLP validation has 649 expected clips. A label-covered 200-clip development
subset and disjoint 449-clip confirmation subset were frozen before inference.
The official 1,200-clip LLP test population remains separate. Acquisition
receipts define availability; missing IDs must be reported, and all compared
methods must use an identical frozen available population. Report class coverage
and availability bias. Never compare changing downloaded subsets as paired runs.

AVE has 402 canonical test IDs. Its 100-clip hardware pilot extracts features
without computing task accuracy. It is not used for hyperparameter selection.
Four local first-annotation targets disagree with canonical AVE labels; report
historical and canonical evaluations separately.

## Main matrix

| Block | Arms | Population | Conditions | Status |
| --- | --- | --- | --- | --- |
| Historical reproduction | A0-release, A0-fixed | Matched LLP | Clean | 100-clip development comparison complete; full population pending |
| Primary offline | A0-segment, A1, A2, A3 | Frozen LLP development, confirmation, then test | Clean + compact corruptions | Development and 339-clip confirmation complete; frozen 947-clip test running |
| Causal | A4, A5 | Same LLP videos, then concatenated streams | Clean + compact corruptions | Raw suffix checks and cached development/confirmation complete; continuous latency/recovery pending |
| Controls | Tuned static fusion, static threshold, audio-only, visual-only, hard selection, safeguarded BBSE | Same population and conditions | Paired comparisons | All controls included in full development/confirmation; frozen test running |
| Transfer | Frozen main configurations | AVE canonical 402 | Clean + representative conditions | Acquisition and runtime pilot complete; accuracy pending |
| Backbone confirmation | A0-segment and preferred method | Matched representative subset | Clean + selected corruptions | CPU checkpoint/inference compatibility passed; task confirmation pending |
| Mechanism | Original, safeguarded, bounded, oracle-clean history | Fixed score sequences and real corruption pairs | Wrong history entries and score bursts | Synthetic and 100-clip real-burst diagnostics complete; held-out confirmation pending |

## Frozen small search spaces

Initial method defaults are specified in method.md and configs/a*.yaml.
Predeclared innovation grid: beta {0.5,1,2}, eta {0.1,0.2,0.5},
Delta {0.05,0.1,0.2}; at most 27 A3 combinations, three A1 and nine A2.
Before interpreting innovations, tune the static baseline over the 27 combinations
alpha {0.25,0.45,0.65}, stage-1 threshold {0.65,0.75,0.85},
stage-2 threshold {0.65,0.75,0.85}. This grid is declared before that search.
Freeze shared baseline choices before comparing A1/A2, and retain default
AV2A-parameter results alongside tuned controls. No expanding a grid because its
best point lies at an edge.

Primary development criterion: equal-weight mean of clean and each corruption
family's Type@segment F1, with severity/realization averaging within family.
Inspect the clean-versus-robustness tradeoff. Freeze a clean-only selection
sensitivity analysis too. Confirmation/test results must not guide revisions.
If insufficient development class coverage remains after acquisition, report
the deficiency and reduce claims rather than secretly replacing missing IDs.

## Robustness and label validity

Use three fixed realization seeds (13,37,73) for stochastic corruptions.
Reuse identical raw corruptions and features across methods. Deterministic
conditions need no repeated encoder extraction.

Core: environmental noise at 10/0 dB; audio dropout 30/50%; complete known
audio absence; delivered silence; Gaussian blur sigma 2/4 at 224 pixels;
occlusion 30/50%; visual dropout 30%; audio shifts -1/+1 seconds. Clean audio
with degraded vision and degraded audio with clean vision are the corresponding
single-modality conditions, not duplicate observations in the aggregate.

The primary sensor-failure protocol measures recovery of original source events
under nuisance corruption. Its labels refer explicitly to the clean source.
It does NOT claim exhaustive labels for the newly mixed recording. Added noise
may itself contain recognizable events; record this as a limitation and avoid
describing these scores as observed-mixture event recognition.

For content-changing shifts, shift the audio labels by the same offset, use
zero-filled boundaries without wraparound, and recompute audio-visual label
intersection. Report boundary effects separately. For causal experiments, define
timestamps on the delivered misaligned stream: an advanced prerecorded audio
track is a desynchronization stress test, not a claim of access to future physical
events in deployment. Any clean-reference shift score is a separate alignment-
recovery diagnostic and must never be mixed with transformed-label scores.

Known transport absence can be provided to every method. Noise SNR, blur
strength, occlusion area and corruption masks without a physical availability
signal must not be fed to the method as reliability or oracle metadata.

## Ablations

Separate engineering changes: audio windows versus repeated full-clip audio,
native midpoint versus released frame sampling, normalization scope, singleton/
gap decoding, audio export and canonical annotation choice. The candidate-
relative normalization diagnostic is algebraic and subject to input-score
quantization; it is not a bitwise reproduction claim.

Method ablations: fixed versus dynamic fusion; hard versus soft selection;
static versus original versus safeguarded versus bounded state; visual-only
versus audio/visual temporal similarity; agreement gate; uncertainty gate;
bounded displacement; memory/window length. Match candidate sets and verification.
Do not tune every ablation independently on test data.

## Mechanism, statistics and decision criteria

History interventions must leave encoder scores fixed and change exactly one
early binary history entry. Also perturb actual scores/raw inputs; structural
immunity to a history variable that A2 does not use is insufficient evidence.
Measure future decision differences, threshold displacement, future FP/FN changes,
and recovery with censoring at sequence end. An oracle-clean-history diagnostic
may access clean counterfactual state; clearly separate it from deployable arms.

Report the original ten LLP metrics, plus pooled-count sensitivities with
explicit aggregation. One-to-one event counts agree under the original binary
representation at IoU >= 0.5 (see event_matching_audit.md). Include modality-specific segment/event results, per-class
and per-duration failures, calibration diagnostics, corruption curves and
available-modality comparisons. Rank calibration confidence cautiously because
the scores are not probabilities.

Use paired video/source-level bootstrap intervals (2,000 draws, seed 42).
Average realizations within each video before resampling. Preserve per-video
vectors so paired comparisons can be regenerated. Name primary contrasts
A1 versus tuned static, A2 versus original/static/safeguarded, A3 versus its
best component, and A5 versus A4. Apply Holm adjustment to predeclared confirmatory
tests if reporting p-values; emphasize intervals and effect sizes.

A1 is supported only if it beats a tuned static gate on the declared robustness
criterion with credible paired uncertainty and useful reliability diagnostics.
A2 must improve the task tradeoff and real-corruption recovery over both original
and safeguarded controls; boundedness alone is insufficient.
Prefer A3 only if its benefit over the best component warrants extra complexity.
A4/A5 require raw future-suffix invariance, bounded online memory, honest
end-to-end latency and performance under transitions without oracle resets.

## Normalization control screen, declared before search

Apply the same existing 27-point static alpha/stage-1/stage-2 grid independently
to full-vocabulary and candidate-relative score normalization. This is a baseline
engineering comparison, with 54 total trials and no expansion of scalar ranges.
Use configs/search_static_clean.json for the exploratory clean screen and
configs/search_static_robust.json for the 28-cell family-balanced development
criterion. The latter averages seeds within severity, severities within family,
then the eight families equally. Confirmation and test remain untouched.

Every sweep stores resolved configs, the fixed population, per-cell/per-trial
predictions and metrics with hashes, cache provenance, console logs and terminal
status. A partial sweep cannot produce a final ranking. Search integration smokes
are labeled separately. Freeze any selected configuration in a distinct recorded
step; do not silently overwrite historical defaults.

## Causal baseline search, declared before causal quality search (24 September)

Streaming has no retrospective verification, so the offline stage-1 optimum
need not be an appropriate A4 control. Search only the existing alpha values
{0.25, 0.45, 0.65} and stage-1 thresholds {0.65, 0.75, 0.85}: nine A4 trials.
Keep the primary candidate window at eight observations. Use the same frozen
166 development clips and the same eight-family, 28-cell robustness objective.
A clean-only screen remains exploratory. Neither expands the original ranges.

A5 inherits the selected A4 alpha and stage-1 threshold. Its beta, eta and delta
transfer from the offline component selection; do not run an additional causal
component grid. Report clean and family-specific tradeoffs. All selection is
development-only and requires a separate freeze step before confirmation/test.

The causal sweep reads only prefix-local arrays from completed encoder runs.
It excludes global scores and interval verification and reconstructs only the
common known-availability flags. It performs no encoder inference and is not a
latency benchmark. Real raw continuous replay measures deployment processing.

Synthetic continuous groups contain ten complete, common-native-rate clips,
selected by availability and SHA ordering. Preserve model and native audio
window state across splices. Compare forward/reverse orders and staged
clean/noise/blur/recovery profiles. An explicitly privileged reset-at-splice
control resets candidate/threshold state but retains continuous audio context.
Bootstrap stream groups, averaging order/realization replicates within groups.
Do not interpret artificial cuts as natural long-video generalization.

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

## Component execution and control budget, declared before component search

After reviewing the complete robust baseline grid, freeze the full-vocabulary
A0-segment scalar setting using the existing family-balanced objective.
Full-vocabulary coordinates remain primary across offline/causal methods.
Always retain the independently tuned candidate-relative engineering control,
including if it is stronger; do not hide a baseline deficit.

A1 uses three beta settings; A2 nine eta/Delta settings; A3 27 combinations,
all with the shared frozen alpha/stage-1/verification thresholds. No new values
or encoder changes. The static-threshold control receives the same existing
27-point alpha/stage-1/stage-2 grid so the comparator is not deliberately weak.
Audio-only, visual-only, hard selection and safeguarded BBSE retain the shared
baseline scalar settings and their predeclared internal rules.

This is 70 new component/control configurations. Copy three completed static
results from the parent: tuned A0 (also the best static-fusion control), default
matched A0, and best candidate-relative engineering control. Do not rerun them.
Segment encodings must exist in the completed parent cache; only genuinely new
verification intervals may require encoder inference. Share exact intervals.

Select within groups on development only. For A3's confirmatory comparator,
choose the best individual component on development before held-out evaluation;
also report contrasts with both components. A positive development ranking is
not confirmatory evidence. Use paired video/source uncertainty and report the
clean-versus-corruption tradeoff, not only the selection aggregate.

For robust intervals, average realizations within each video's severity,
severities within family, then families equally; bootstrap videos afterward.
Do not treat seeds, frames or corruption cells as independent videos. Report
these as pairwise intervals unless simultaneous coverage is separately supplied.

## Explicit resumption, 25 September 2026

The user's resume instruction revokes the preceding pause restriction.
Read the phase checkpoint, deadline plan, decision log and goal objective first.
Verified branch research/reliability-causal-av2a; HEAD and tag at
731625aa73983c4322e8e32b5b63ff10a6cf27e3; initially clean working tree.
All 1,726 checkpoint inventory files, 70 terminal records, 900 indexed child
artifacts and 830 completed-cell feature caches passed identity checks.

The exact recorded preflight passed, then resumed the remaining 23 cells as
sweep-static-robust-20260925T013740189165. All 270 prior trial-cell results were
copied byte-identically; their five cells are skipped. The old paused run and
checkpoint document remain immutable. No completed experiment was rerun.

Pending-only test acquisition resumes the 996 unrecorded IDs from the paused
journal, excluding all 204 recorded attempts (both successes and failures).
This is dataset preparation, not test-quality evaluation. Two bounded workers
preserve receipts and cleanup only verified generated source files.

Prepare component/statistics code while the baseline sweep owns the GPU.
No parameter freeze or innovation selection occurs before the full 28-cell
ranking is available. Keep the October 31 deadline and existing P0/P1/P2 order.

## Held-out runner and uncertainty additions, before held-out evaluation

The prepared evaluate_matrix runner evaluates all frozen offline groups together,
sharing segment and interval encodings. A separate completed development freeze
is mandatory. LLP evaluation requires disjoint development source IDs and an
explicit available-population file. It can resume verified complete cells from
a stopped incomplete run without repeating them. Final test acquisition must
finish before the final test population is frozen.

Representative transfer conditions are clean, 0 dB environmental noise and
severe Gaussian blur, each at seed 13. These cover both asymmetric degradation
cases without a new severity search. AVE shifts remain forbidden. Cross-dataset
source overlap is recorded and must receive a disjoint-source sensitivity
analysis if nonempty; it must not be silently described as independent transfer.

In addition to pairwise video-bootstrap intervals, report approximate simultaneous
intervals over the five predeclared primary offline family-mean contrasts:
A1-A0, A2-A0, A2-static, A2-safeguarded, A3-best-individual. Resample the same
video indices jointly and use the centered maximum absolute statistic with
fixed empirical standard errors (2,000 draws, seed 42). This procedure is
specified before any held-out analysis. It is an approximate bootstrap interval,
not exact coverage; zero empirical variance does not establish population
certainty. No p-values are reported. Secondary metrics/families retain clearly
labeled pairwise intervals conditional on the fixed noise assets and grid.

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

## Population freeze before held-out evaluation, 25 September

LLP test: 950/1,200 usable, 250 unavailable, all 25 weak labels represented.
Primary development/confirmation/test populations: 166/340/950.
Predeclared 9.85-second duration sensitivities: 157/331/925; compute these from
saved predictions, not new model runs. Continuous complete-rate groups:
15/33/91, ten clips per group, 100 seconds per stream. Omitted clips and selection
rules are recorded in the frozen specs. No quality scores informed these choices.

## Frozen causal evaluation and continuous analysis readiness, 25 September

Prepared and tested the remaining P0 causal reporting path without starting a
new GPU block. A4 is frozen only after its complete nine-setting, 28-cell
development ranking; A5 inherits A4 alpha/stage-1 threshold and the joint A3
development beta/eta/delta. There is no additional A5 scalar search.

The causal matrix reads only existing prefix-local cache arrays. It copies
already-completed selected A4 development outputs, computes the new A5 outputs,
and evaluates both on held-out caches once those exist. It supports stopped-cell
resume and explicitly records any legacy cache whose content hash was first
recorded at replay rather than original creation. Cached replay is not latency.

Continuous evaluation now requires frozen settings, writes durable progress
after each complete stream, and records inputs for later CPU-only controls.
The full report requires eight runs: clean in both orders with seed 13, and
staged noise/blur in both orders with seeds 13/37/73. It averages replicates
within stream groups before paired resampling. Missing/duplicate runs cannot
silently receive the complete-protocol label.

The primary continuous contrast is A5 minus A4 in staged-profile original
Type@segment F1, with ten clip-slice scores averaged per stream. Full-stream
strict event metrics, oracle resets, clean performance and transition summaries
are additional analyses. Processing summaries distinguish measured component
costs, four-model replay/logging, initialization/source opening, and simulated
serial backlog after one-second accumulation. They do not measure camera delay.

Recovery uses the matched clean counterfactual only after the final observation
vectors become exactly identical. Require at least three remaining observed
bins with no future mismatch; threshold recovery requires every class within
0.001. Preserve finite-horizon censoring, changed decisions and threshold
displacement together. Recovery-group exclusions and censored rates are explicit;
low drift alone remains insufficient evidence for useful adaptation.

Regression evidence: 92 tests passed. Sixteen dependency deprecation warnings
are recorded (two torchvision; fourteen Matplotlib/pyparsing surfaced by the
report integration fixture). No packages or main inference modules changed.
Actual continuous quality/latency/recovery results remain pending.

Recovery suffixes also require the preceding audio/visual embeddings to match,
because temporal similarity uses them. The first clean current observation can
still carry one step of differing similarity. Candidate/history differences remain
part of the measured state effect; they are not reset to manufacture recovery.

Required one-factor ablations are now specified in
[ablation_protocol.md](ablation_protocol.md) and configs/ablation_protocol.json.
Main control outputs must be reused. These reduced-condition diagnostics do not
replace the complete primary robustness comparisons or justify new searches.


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


## 2026-09-25: stream sensitivities and verification status

Prepared six fixed-setting CPU stream controls: W=4/16 for A4 and A5, beta=0
for A5, and Delta=0 for A5. Exact raw cross-splice vectors are replayed; saved
A4/A5 emissions are reused. Collection reporting requires the eight declared
parent replicates and resamples complete stream groups. A separate analytical
CLI fixture verifies paired effects and rejection of incomplete collections.
No quality ablation has run. The latest full suite passes 105 tests; the new
collection-report fixture additionally passes its focused test.

The input-restoration audit is reproducible with:

    python -m research.audit_mechanism_recovery --parent-run propagation-real-mechanism-20260924T135047619464 --static-run mechanism-static-reanalysis-20260925T021550583952
    python -m research.plot_mechanism_recovery --audit results/processed/mechanism/propagation-real-mechanism-20260924T135047619464-restored-input-audit.json

The PNG/PDF figure was visually checked. It separates changed decisions from
candidate-conditional suffix accuracy changes and explicitly retains the
static counterexample. Continuous recovery now rejects input-restored horizons
shorter than the declared three observed bins, rather than counting them as
eligible recovery observations.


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


## Frozen-setting mechanism confirmation, declared before confirmation inference

configs/mechanism_confirmation_protocol.json fixes the held-out joint-head
diagnostic. Use all available confirmation clips and the frozen A2 settings;
compare original, safeguarded, bounded, oracle-clean history and matched static.
Two raw bursts (noise 0 dB and severe blur, bins 2-3, fixed seed 13) and the
existing early history interventions retain the pilot's intervention design.
The primary robustness matrix supplies three-realization evidence; this
mechanism replication uses one fixed realization per clip.

Hold clean candidates fixed and label that privileged condition explicitly.
Start persistent-state attribution only after current and previous exogenous
inputs match, with at least three remaining bins. Reuse clean parent caches;
full-clip noisy caches cannot substitute for raw bursts. The frozen-setting
execution runner remains to be completed after the main component selection;
the earlier default-setting 100-clip results remain unchanged.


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

## 2026-09-25: frozen mechanism replication ready

The live component run is sweep-components-robust-20260925T052737642474,
with 73 settings and 28 cells. No partial ranking is used for selection.
The baseline and A4 robustness searches are complete, with their original
completed cells reused. Held-out task comparisons remain pending.

The frozen mechanism runner now implements the predeclared confirmation
protocol: all 340 clips, A2-selected scalars, shared clean oracle candidates,
two raw-input bursts, wrong-positive/negative history interventions, five
rules including static, and complete current/previous input restoration before
persistent-state recovery. It copies completed clip artifacts on verified resume.
The report retains candidate-conditional accuracy/recall alongside drift and
pointwise paired intervals. The real experiment has not run; its required
completed confirmation parent does not yet exist.

The full regression suite passes 113 tests with 16 dependency warnings in
12.14 seconds (results/logs/frozen-mechanism-tests-20260925.log). No packages or
active inference semantics changed. Event matching is no longer listed as a
confirmed binary-LLP metric defect; see event_matching_audit.md.

## 2026-09-25: durability and measurement checks

The full regression suite passes 116 tests with 16 dependency warnings in
12.27 seconds. Metadata-only historical preflight verifies all 950 frozen LLP
test clips. No historical test inference has started. Per-clip baseline resume
now preserves raw parser outputs and generator state; streaming initialization
is explicitly GPU-synchronized before per-observation timing begins.

All active component inference-source hashes still match the run's archived
snapshot. The historical runner's availability function is AST-identical to
its archived version. These additions do not invalidate existing feature caches.
The latest integrity audit checks 74 terminal records and 4,568 child files with
zero errors; the component sweep is the sole live experiment.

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

## 2026-09-25: causal result and saved-output failure diagnosis

The frozen CPU replay matrix-causal-development-20260925T065628901706 completed
28 cells, copying all selected A4 results and encoding no new features.
A4/A5 family means are 33.52373/31.34645; clean scores 40.14530/37.61415.
A5 minus A4 is -2.17728 pp, paired 95% interval [-2.77902, -1.58161].
This is negative exploratory development evidence, not live latency and not
a reason to retune A5 after freezing its declared transfer settings.

The selected A1 proxy correlates with joint-target squared-score preference:
pooled Spearman 0.576 clean, 0.588 at 0 dB noise, 0.597 severe blur (seed 13).
Mean alpha is 0.4450/0.4425/0.4529. Dynamic-minus-static mean squared-score errors
are -0.000236/-0.000277/-0.000320. These descriptive surrogate improvements
do not translate into a resolved final-F1 gain. Scores are not calibrated
probabilities, and pooling mostly negative class bins can influence this
surrogate; it is not an alternative primary outcome.

Saved decisions show A1 audio/visual outputs exactly equal A0 in all 28 cells.
On clean data, A1 changes 15 joint class-bins across five clips: five lost TPs
and ten added FPs, no beneficial final changes. The all-cell comparison has
903 changed joint bins, but these repeat the same videos across conditions.
They must not be treated as 1,162,000 independent observations.

Tuned A2 versus tuned static thresholds changes 45 audio, 17 visual and 12 joint
bins on clean data, across 11/6/3 clips respectively. Across all repeated cells,
joint decisions differ at 440 of 1,162,000 supplied-class bins. Background-heavy
denominators alone do not establish equivalence; the declared paired task
contrast remains inconclusive.

The paired-case figures select the largest clean joint-F1 decline and gain
among clips with joint targets, breaking ties by ID. A1 has no clean gain case.
A cache-only reconstruction reproduces all selected final predictions exactly.
In 1NAoH6dROvo_30_40, A1 adds car[3,4) at stage 1 while leaving the original
cheering[0,5) proposal intact. Every interval fails tau2=0.85. The original
fallback picks cheering (0.760989); the extra car interval scores 0.769031 and
wins A1's fallback. Five TPs are lost and one FP added. This is a fallback
ranking change, not a singleton-shortcut example.

A2's selected vacuum-cleaner decline and helicopter improvement also use the
all-rejected fallback. They demonstrate possible amplification through changed
intervals, not the population frequency or sign of its effect. A separate
complete clean audit reconstructs five methods x 166 clips with exact saved
outputs. Joint fallback occurs in 45/166 clips for A0, A1, A2 and static, and
44/166 for A3; no single/empty-event bypass occurs in these clean head/trial
records. Prevalence does not show that removing fallback would improve F1.

The current GPU job is matrix-llp-confirmation-20260925T065616897176 (340 clips,
11 frozen groups, 28 cells). No partial held-out metric was read or used.
Do not modify frozen inference semantics during execution.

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

## 2026-09-25: eligible confirmation running; gated CPU follow-ups

The frozen 339-clip confirmation matrix is running as
matrix-llp-confirmation-20260925T073854199922, started from clean commit e0875f7.
Its clean cell completed with 339/339 segment-cache hits and 10,222/10,222
interval-cache hits; subsequent robustness cells are in progress.
No held-out quality result has been inspected or used for any choice.

configs/after_eligible_confirmation.json schedules reports only after the full
parent run completes successfully: the primary report, the predeclared
330-clip duration sensitivity, shift-boundary and reliability diagnostics,
then frozen CPU-only A4/A5 replay and its paired report, followed by integrity
validation. It neither starts another GPU experiment nor changes a scalar.
The queue journals each stage, command, output run identity and log hash, and
fails closed on a failed parent/stage. A report's previous-run placeholder must
resolve to exactly one completed immediately preceding experiment. Existing
queue and dependency tests pass (2 tests); the last full suite remains 128
passed, not a newly claimed full-suite count.

After reviewing this complete confirmation block, proceed with the frozen
947-clip test matrix using configs/llp_test_annotation_valid.json. Keep all
negative findings, the original failed 340-clip attempt and its recovered
caches. Mechanism and ablation runners must use the annotation-valid derived
protocols recorded above. The October 31 deadline and P0-first policy remain.

## 2026-09-25: manuscript population and parameter tables

Generated research/report_annotation_population.py without reading predictions.
The 166/339/947 annotation-eligible LLP splits each retain all 25 classes in
weak labels and in audio, visual and joint strong annotations. The CSV records
per-class clip, bin and event coverage; coverage is not representativeness.
research/report_method_settings.py produces the 13-arm parameter appendix
directly from hash-matched complete development freezes, marking unused
parameters explicitly. Neither script performs inference or selection.

Updated thesis_method.md's obsolete pending-component status and reconciled
the thesis_experiments.md main population, stream-group and interval descriptions
with the already recorded eligibility amendment and simultaneous-interval
protocol. The continuous text now distinguishes synthetic cross-splice binary
event runs from physical continuity. No inference, metric or frozen source
changed. The confirmation encoder matrix remains the sole GPU workload.

## 2026-09-25: guarded continuation to the frozen test block

configs/continue_frozen_llp_test.json and research/core_continuation.py queue the
required 947-clip LLP test replication after the complete confirmation follow-up
queue succeeds. The prerequisite is
results/processed/queues/queue-20260925T074833558437.json, with exact spec identity.
The driver verifies all prerequisite stages, frozen input hashes, complete
primary confirmation report and its five predeclared simultaneous contrasts.
It records interval signs and clean tradeoffs in its journal without declaring
a supported method. Independent frozen test replication is required regardless
of those signs, so no scalar choice depends on the held-out results.

The test block retains all 11 groups and 28 cells. Its reports include the
922-clip duration sensitivity, shift boundaries, reliability diagnostics and
CPU-only A4/A5 replay. Existing complete matching runs are reused; a matching
live run is awaited; stopped cells use the runner's strict --resume-from
preflight. An OS file lock prevents two copies of this continuation driver.
Any failed prerequisite, identity check or child stage stops the driver and
preserves logs/journal state. There is no automatic retry loop, new acquisition,
method revision, streaming or transfer block in this driver.

Two focused tests pass for prerequisite completion/spec identity and cautious
interval classification. No full-suite rerun is claimed. Launch command:

    .venv/Scripts/python.exe -m research.core_continuation --spec configs/continue_frozen_llp_test.json

After completion, read its exact test/causal run IDs and all resulting reports,
update the hypothesis assessment, then continue with raw continuous smoke and
the fixed eight-run confirmation protocol. The goal remains incomplete.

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

## 2026-09-28: verified resumption is executing

Resumed run matrix-llp-confirmation-20260928T024627560649 is live and has
13/28 confirmation cells complete. All 132 inherited trial-cell entries and
264 copied files match the interrupted parent. The recovered thirteenth cell
used 315 segment-cache hits and encoded only
24 missing segments.

Fresh live follow-up records are queue-20260928T024731318464.json and
core-test-20260928T024821574978.json under results/processed/queues/.
They use the dated 20260928 specs and retain the original scientific gates.
The platform goal tracker is active. CURRENT_EXECUTION_STATUS.md is the
authoritative operational handoff; old dated status records are historical.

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

## Completed confirmation and analysis boundary

The 28-cell offline confirmation has 339 clips and 11 frozen groups; all five
primary simultaneous intervals include zero. The matched cached A4/A5 matrix
is also complete, with an A5 accuracy deficit. No parameter revision follows.
Primary evidence, duration sensitivity, shifted-boundary counts and A1 score
reliability/strata reports are generated from the complete records. See
results/tables/primary-evidence.md and final_report.md for generated values.
The independent 947-clip test is running under the original guarded driver.
No raw continuous, AVE transfer, LanguageBind GPU or ablation block has started.

## 28 September: saved-output confirmation failure analysis

Completed the 14-stage confirmation_failure_audit_20260928 queue plus clean
A4/A5 pooled-count and duration reports. Paired changes cover all 28 cells;
stage attribution, verifier-mode counts, class/duration metrics and selected
case figures are clean-only. No inference or new bootstrap was performed.
The generated confirmation-failure-evidence-20260928 tables preserve both
original and pooled metric aggregations and check count identities. Negative
and positive cases remain visible; no result changes frozen configurations.
The live 947-clip test is not partially analyzed.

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

## 28 September: four frozen test cells verified

The running matrix-llp-test-20260928T072948119542 has completed clean-seed13
and noise_10db at seeds 13, 37 and 73: 947 clips and 11 groups per cell.
The existing worker has advanced to noise_0db-seed13. A read-only audit verifies
44 trial-cell results / 88 indexed trial files, eight encoded-cell files and
3,788 segment-cache records. Earlier indexed entries, archived source and
11 frozen semantic source hashes pass. This is artifact integrity evidence;
partial test quality remains unreviewed.

The audit is results/processed/test-progress-integrity-20260928T112233.json.
Earlier progress snapshots remain intact. CURRENT_EXECUTION_STATUS.md gives
the live worker/driver and exact next task; no new run or retuning was introduced.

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


## 2026-09-29: frozen test resumed with verified inherited cells

Recovery commit c7e18d8 preserves the stopped test and driver histories. The new
guarded driver passed global integrity (81 terminal records, 9,960 child files,
zero errors/unmanifested runs; 66 legacy records lack original output hashes)
and strict resume preflight before starting matrix-llp-test-20260929T021704961641.

All six inherited cells were copied without inference: 66 trial-cell entries,
132 byte-identical trial files and 5,682 byte-identical feature records. The
parent retains its 12 indexed encoded-cell files. The source archive and all
11 frozen semantic hashes pass. The partial seventh cell reuses the surviving
177 segment / 5,607 interval caches and continues missing inference. This is
not a completed seventh cell or a quality review.

Verification: results/processed/resumption/test-resume-verification-20260929.json.
Live worker/session/log identities are in CURRENT_EXECUTION_STATUS.md. Continue
the existing block; no duplicate test, scalar change or optional experiment.


## 2026-09-29: fix full-test failure review before quality inspection

Prepared configs/test_failure_audit_20260929.json and
research/test_failure_protocol.md from the completed confirmation audit, with
the same paired changes, clean stage attribution and deterministic gain/loss
case rules. Thirteen offline queue stages pass structural validation; all five
analysis-source hashes match their confirmation versions. Causal comparisons,
clean A4/A5 diagnostics, consolidated evidence and threshold activity use the
existing generators after the full driver completes.

No analysis was launched and no partial test quality was read. The existing
queue waits only for the offline parent; the documented launch guard additionally
requires the complete test/report/causal/integrity driver. CPU review precedes
raw continuous latency work. Readiness is structural, not evidence of a completed
experiment: results/processed/test-failure-readiness-20260929.json.


## 2026-09-29: recovered seventh test cell completed and verified

noise_0db-seed73 is complete in matrix-llp-test-20260929T021704961641.
The test now has 7/28 cells and 77 trial-cell results; the existing worker moved
to audio_dropout_30-seed13 without a new launch. Clean and all three 10 dB and
0 dB noise realizations are complete. No quality values were inspected.

The resumed run's 154 trial files and two encoded-cell files pass their indexed
hashes. All 66 inherited trial entries and 5,682 feature records are unchanged.
The stopped parent retains its 12 original encoded-cell files. The seventh
cell's 947 segment-cache hashes pass; exactly 177 segment and 5,607 interval
cache hits match the recovered catalog and retain their original hashes.
Fresh inference covered the missing 770 segment caches and 23,751 intervals.

All 11 frozen semantic sources and the source archive still match. The
point-in-time audit is results/processed/test-progress-integrity-20260929-cell7.json.
Its live run/progress hashes are observation identities, not terminal hashes.
Mixed cached/fresh runtime and unknown interrupted timings cannot support a
live-latency claim. Continue the same test/report block with unchanged settings.


## 2026-09-29: eighth test cell verified

audio_dropout_30-seed13 completed, bringing the frozen test to 8/28 cells and
88 trial-cell results. All 176 trial files and four encoded-cell files in the
resumed run pass their indexed hashes. The new cell's 947 segment caches verify;
all required clip/cell records are present (7,576). Reconstructing the seven-cell
progress bytes matches the preceding audit's SHA-256, confirming its index and
metric entries are unchanged. Source archive and all 11 semantic hashes pass.

Audit: results/processed/test-progress-integrity-20260929-cell8.json.
No quality values were inspected. The same live worker has moved to
audio_dropout_30-seed37; no new launch or setting change occurred.


## 2026-09-29: ninth test cell verified

audio_dropout_30-seed37 completed: 9/28 cells and 99 trial-cell results.
All 198 trial files and six encoded-cell files in the resumed run pass their
indexed hashes; all 947 new segment-cache hashes pass. Coverage is complete
for the nine cells (8,523 records). Reconstructing the eight-cell progress
bytes matches the previous audit hash, confirming earlier index/metric
entries are unchanged. Source archive and all 11 semantic hashes also match.

Audit: results/processed/test-progress-integrity-20260929-cell9.json.
No quality values were inspected. The same live worker continues with
audio_dropout_30-seed73; no restart or setting change occurred.


## 2026-09-29: tenth test cell verified

audio_dropout_30-seed73 completed: 10/28 cells and 110 trial-cell results.
All three 30% audio-dropout realizations are complete. All 220 trial files and
eight encoded-cell files in the resumed run pass their indexed hashes; all
947 new segment-cache hashes pass. The ten-cell feature index covers 9,470
records. Reconstructed nine-cell progress bytes match the previous audit hash,
confirming earlier index and metric entries remain unchanged. The source archive
and all 11 frozen semantic hashes also match.

Audit: results/processed/test-progress-integrity-20260929-cell10.json.
No quality values were inspected. The same worker continues with
audio_dropout_50-seed13; no restart, scalar change or new workload occurred.


## 2026-09-29: eleventh test cell verified

audio_dropout_50-seed13 completed: 11/28 cells and 121 trial-cell results.
All 242 trial files and ten encoded-cell files in the resumed run pass their
indexed hashes; all 947 new segment-cache hashes pass. The eleven-cell feature
index covers 10,417 records. Reconstructed ten-cell progress bytes match the
previous audit hash, confirming earlier index and metric entries are unchanged.
The source archive and all 11 frozen semantic hashes also match.

Audit: results/processed/test-progress-integrity-20260929-cell11.json.
No quality values were inspected. The same worker continues with
audio_dropout_50-seed37; no restart, scalar change or new workload occurred.


## 2026-09-29: twelfth test cell verified

audio_dropout_50-seed37 completed: 12/28 cells and 132 trial-cell results.
All 264 trial files and twelve encoded-cell files in the resumed run pass their
indexed hashes; all 947 new segment-cache hashes pass. The twelve-cell feature
index covers 11,364 records. Reconstructed eleven-cell progress bytes match the
previous audit hash, confirming earlier index and metric entries are unchanged.
The source archive and all 11 frozen semantic hashes also match.

Audit: results/processed/test-progress-integrity-20260929-cell12.json.
No quality values were inspected. The same worker continues with
audio_dropout_50-seed73; no restart, scalar change or new workload occurred.


## 2026-09-29: thirteenth test cell verified

audio_dropout_50-seed73 completed: 13/28 cells and 143 trial-cell results.
All three 50% audio-dropout realizations are complete. All 286 trial files and
fourteen encoded-cell files in the resumed run pass their indexed hashes; all
947 new segment-cache hashes pass. The thirteen-cell feature index covers
12,311 records. Reconstructed twelve-cell progress bytes match the previous
audit hash, confirming earlier index and metric entries are unchanged.
The source archive and all 11 frozen semantic hashes also match.

Audit: results/processed/test-progress-integrity-20260929-cell13.json.
No quality values were inspected. The same worker continues with
audio_unavailable-seed13; no restart, scalar change or new workload occurred.


## 2026-09-29: fourteenth test cell verified

audio_unavailable-seed13 completed: 14/28 cells and 154 trial-cell results.
All 308 trial files and sixteen encoded-cell files in the resumed run pass their
indexed hashes; all 947 new segment-cache hashes pass. The fourteen-cell feature
index covers 13,258 records. Reconstructed thirteen-cell progress bytes match
the previous audit hash, confirming earlier index and metric entries are
unchanged. The source archive and all 11 frozen semantic hashes also match.

Audit: results/processed/test-progress-integrity-20260929-cell14.json.
No quality values were inspected. The same worker continues with
audio_silence-seed13; no restart, scalar change or new workload occurred.
The full test/report/causal/integrity block remains incomplete.


## 2026-09-29: fifteenth test cell verified

audio_silence-seed13 completed: 15/28 cells and 165 trial-cell results.
All 330 trial files and eighteen encoded-cell files in the resumed run pass
their indexed hashes; all 947 new segment-cache hashes pass. The fifteen-cell
feature index covers 14,205 records. Reconstructed fourteen-cell progress bytes
match the previous audit hash, confirming earlier index and metric entries are
unchanged. The source archive and all 11 frozen semantic hashes also match.

Audit: results/processed/test-progress-integrity-20260929-cell15.json.
No quality values were inspected. The same worker continues with
blur_moderate-seed13; no restart, scalar change or new workload occurred.
Clean, noise, dropout, unavailable-audio and silence cells are saved. Visual and
temporal-shift conditions and the full test/report/causal/integrity block remain
incomplete.


## 2026-09-29: sixteenth test cell verified

blur_moderate-seed13 completed: 16/28 cells and 176 trial-cell results.
All 352 trial files and twenty encoded-cell files in the resumed run pass
their indexed hashes; all 947 new segment-cache hashes pass. The sixteen-cell
feature index covers 15,152 records. Reconstructed fifteen-cell progress bytes
match the previous audit hash, confirming earlier index and metric entries are
unchanged. The source archive and all 11 frozen semantic hashes also match.

Audit: results/processed/test-progress-integrity-20260929-cell16.json.
No quality values were inspected. The same worker continues with
blur_severe-seed13; no restart, scalar change or new workload occurred.
Severe blur, occlusion, visual dropout, temporal shifts and the full
test/report/causal/integrity block remain incomplete.


## 2026-09-29: seventeenth test cell verified

blur_severe-seed13 completed: 17/28 cells and 187 trial-cell results.
All 374 trial files and twenty-two encoded-cell files in the resumed run pass
their indexed hashes; all 947 new segment-cache hashes pass. The seventeen-cell
feature index covers 16,099 records. Reconstructed sixteen-cell progress bytes
match the previous audit hash, confirming earlier index and metric entries are
unchanged. The source archive and all 11 frozen semantic hashes also match.

Audit: results/processed/test-progress-integrity-20260929-cell17.json.
No quality values were inspected. The same worker continues with
occlusion_30-seed13; no restart, scalar change or new workload occurred.
Both blur severities are saved. Occlusion, visual dropout, temporal shifts and
the full test/report/causal/integrity block remain incomplete.


## 2026-09-29: eighteenth test cell verified

occlusion_30-seed13 completed: 18/28 cells and 198 trial-cell results.
All 396 trial files and twenty-four encoded-cell files in the resumed run pass
their indexed hashes; all 947 new segment-cache hashes pass. The eighteen-cell
feature index covers 17,046 records. Reconstructed seventeen-cell progress bytes
match the previous audit hash, confirming earlier index and metric entries are
unchanged. The source archive and all 11 frozen semantic hashes also match.

Audit: results/processed/test-progress-integrity-20260929-cell18.json.
No quality values were inspected. The same worker continues with
occlusion_30-seed37; no restart, scalar change or new workload occurred.
Remaining occlusion realizations, visual dropout, temporal shifts and the full
test/report/causal/integrity block remain incomplete.


## 2026-09-29: nineteenth test cell verified

occlusion_30-seed37 completed: 19/28 cells and 209 trial-cell results.
All 418 trial files and twenty-six encoded-cell files in the resumed run pass
their indexed hashes; all 947 new segment-cache hashes pass. The nineteen-cell
feature index covers 17,993 records. Reconstructed eighteen-cell progress bytes
match the previous audit hash, confirming earlier index and metric entries are
unchanged. The source archive and all 11 frozen semantic hashes also match.

Audit: results/processed/test-progress-integrity-20260929-cell19.json.
No quality values were inspected. The same worker continues with
occlusion_30-seed73; no restart, scalar change or new workload occurred.
Remaining occlusion realizations, visual dropout, temporal shifts and the full
test/report/causal/integrity block remain incomplete.


## 2026-09-29: twentieth test cell verified

occlusion_30-seed73 completed: 20/28 cells and 220 trial-cell results.
All 440 trial files and twenty-eight encoded-cell files in the resumed run pass
their indexed hashes; all 947 new segment-cache hashes pass. The twenty-cell
feature index covers 18,940 records. Reconstructed nineteen-cell progress bytes
match the previous audit hash, confirming earlier index and metric entries are
unchanged. The source archive and all 11 frozen semantic hashes also match.

Audit: results/processed/test-progress-integrity-20260929-cell20.json.
No quality values were inspected. The same worker continues with
occlusion_50-seed13; no restart, scalar change or new workload occurred.
All three 30% occlusion realizations are saved. The remaining 50% occlusion,
visual dropout and temporal-shift cells, full test reports, cached causal
evaluation and final integrity check remain incomplete.


## 2026-09-29: twenty-first test cell verified

occlusion_50-seed13 completed: 21/28 cells and 231 trial-cell results.
All 462 trial files and thirty encoded-cell files in the resumed run pass
their indexed hashes; all 947 new segment-cache hashes pass. The twenty-one-cell
feature index covers 19,887 records. Reconstructed twenty-cell progress bytes
match the previous audit hash, confirming earlier index and metric entries are
unchanged. The source archive and all 11 frozen semantic hashes also match.

Audit: results/processed/test-progress-integrity-20260929-cell21.json.
No quality values were inspected. The same worker continues with
occlusion_50-seed37; no restart, scalar change or new workload occurred.
The remaining 50% occlusion, visual dropout and temporal-shift cells, full test
reports, cached causal evaluation and final integrity check remain incomplete.


## 2026-09-30: second frozen-test interruption recovered

The test worker 25396, continuation driver 20412, both launchers and tool
session 95017 disappeared. A process scan found no replacement workload.
Cause and actual stop time are unknown; discovery was 29 September UTC /
30 September Asia/Tokyo. The log last reported 261/947 clips in
occlusion_50-seed37, while 268 valid segment caches survived.

Recovery preserved the original run record, driver journal and logs, then
recorded interruption without an invented return code or runtime. All 21
completed cells (231 trial-cell results), 492 indexed files and 19,887 completed
segment-cache records pass hashes. Previous progress/metric entries still match
the cell-21 audit. The partial cell retains 268 segment / 8,394 interval caches;
679 segment caches remain missing. No partial quality was inspected.

Strict resume preflight passes 947 clips, 11 groups, 28 cells and 21 reused
cells. Next: the unchanged full test/report/cached-causal/integrity continuation
using configs/continue_frozen_llp_test_20260930.json. Preserve the old failure
analysis specification and rebind its unchanged rules to the successor before
later execution. No additional experiment scope or scalar change.

Evidence: results/processed/resumption/orphan-20260929T230741115372/readiness.json.


## 2026-09-30: frozen test successor verified and live

Recovery checkpoint 322c254 precedes the launch of
matrix-llp-test-20260929T231354821493. Driver 16668 / worker 13204 run in session
60143, with journal results/processed/queues/core-test-20260929T231217122280.json.
The driver passed integrity (82 terminal records, 10,452 child files, no errors
or unmanifested runs; 66 previously documented legacy unhashed records) and
strict resume preflight before continuing occlusion_50-seed37.

All 21 inherited cells / 231 trial-cell results, 462 copied trial files,
19,887 feature records and progress/metric index bytes match the interrupted
parent. The source archive and 11 frozen semantic hashes pass. The immediate
parent retains its 30 encoded-cell files; the earlier parent retains 12.
Audit: results/processed/resumption/test-resume-verification-20260930.json.

The unexecuted failure-analysis successor is
configs/test_failure_audit_20260930.json, documented in
research/test_failure_protocol_20260930.md. All 13 stages retain the original
selection rules and source hashes, with only run/driver references rebound.
PowerShell syntax passes. The original declaration remains preserved. No test
quality was inspected, no completed experiment was rerun, and no scalar changed.
The full test/report/cached-causal/integrity block remains incomplete.


## 2026-09-30: host shutdown evidence for both test interruptions

Read-only Windows System events show Start-menu shutdown requests at
2026-09-28T13:25:40Z (record 81936) and 2026-09-29T14:57:31Z (record 82159).
The corresponding test logs last changed about 54 and 87 seconds earlier.
EventLog service-stop records follow, and later boot/service-start records
confirm host continuity was lost. The current boot was 2026-09-29T23:03:18Z.

This supports host shutdown as the interruption explanation. It does not
measure each worker's exit time or establish an experiment exception. Original
recovery records remain intact; discovery time stays distinct from stop time,
and missing partial-cell timings are not reconstructed. No system setting,
frozen method, experiment or analysis rule changed. The live resumed worker
continues. Evidence: results/processed/resumption/host-interruptions-20260930.json.


## 2026-09-30: twenty-second test cell verified

occlusion_50-seed37 completed: 22/28 cells and 242 trial-cell results.
All 484 trial files and two encoded-cell files in the latest successor pass
their indexed hashes; all 947 cell segment-cache hashes pass. The full feature
index covers 20,834 records. Reconstructed 21-cell progress bytes match the
previous audit SHA-256, confirming earlier index and metric entries unchanged.
The source archive and all 11 frozen semantic hashes also match.

The resumed cell reused all 268 surviving segment and 8,394 interval caches;
their recorded hashes remain unchanged. It encoded the missing 679 segments
and 20,995 intervals. Historical partial timings remain unknown; mixed cached
and fresh runtime is not streaming latency evidence. The immediate interrupted
parent retains 30 encoded-cell files and its parent retains 12.

Audit: results/processed/test-progress-integrity-20260930-cell22.json.
No quality values were inspected. The same worker continues with
occlusion_50-seed73. The last 50% occlusion realization, visual dropout,
temporal shifts and full test/report/causal/integrity block remain incomplete.


## 2026-09-30: twenty-third test cell verified

occlusion_50-seed73 completed: 23/28 cells and 253 trial-cell results.
All 506 trial files and four encoded-cell files in the latest successor pass
their indexed hashes; all 947 new segment-cache hashes pass. The feature index
covers 21,781 records. Reconstructed 22-cell progress bytes match the prior
SHA-256, confirming earlier index and metric entries unchanged. The source
archive and all 11 frozen semantic hashes also match.

Audit: results/processed/test-progress-integrity-20260930-cell23.json.
All six 30%/50% occlusion realizations are saved. No quality values were
inspected. The same worker continues with visual_dropout_30-seed13.
The three visual-dropout and two temporal-shift cells, full test reports,
cached causal evaluation and final integrity check remain incomplete.


## 2026-09-30: twenty-fourth test cell verified

visual_dropout_30-seed13 completed: 24/28 cells and 264 trial-cell results.
All 528 trial files and six encoded-cell files in the latest successor pass
their indexed hashes; all 947 new segment-cache hashes pass. The feature index
covers 22,728 records. Reconstructed 23-cell progress bytes match the prior
SHA-256, confirming earlier index and metric entries unchanged. The source
archive and all 11 frozen semantic hashes also match.

Audit: results/processed/test-progress-integrity-20260930-cell24.json.
No quality values were inspected. The same worker continues with
visual_dropout_30-seed37. The two remaining visual-dropout and two temporal-shift
cells, full test reports, cached causal evaluation and final integrity check
remain incomplete.


## 2026-09-30: twenty-fifth test cell verified

visual_dropout_30-seed37 completed: 25/28 cells and 275 trial-cell results.
All 550 trial files and eight encoded-cell files in the latest successor pass
their indexed hashes; all 947 new segment-cache hashes pass. The feature index
covers 23,675 records. Reconstructed 24-cell progress bytes match the prior
SHA-256, confirming earlier index and metric entries unchanged. The source
archive and all 11 frozen semantic hashes also match.

Audit: results/processed/test-progress-integrity-20260930-cell25.json.
No quality values were inspected. The same worker continues with
visual_dropout_30-seed73. The final visual-dropout and two temporal-shift cells,
full test reports, cached causal evaluation and final integrity check remain
incomplete.


## 2026-09-30: twenty-sixth test cell verified

visual_dropout_30-seed73 completed: 26/28 cells and 286 trial-cell results.
All 572 trial files and ten encoded-cell files in the latest successor pass
their indexed hashes; all 947 new segment-cache hashes pass. The feature index
covers 24,622 records. Reconstructed 25-cell progress bytes match the prior
SHA-256, confirming earlier index and metric entries unchanged. The source
archive and all 11 frozen semantic hashes also match.

Audit: results/processed/test-progress-integrity-20260930-cell26.json.
All three visual-dropout realizations are saved. No quality values were
inspected. The same worker continues with audio_shift_minus1-seed13.
The two temporal-shift cells, full test reports, cached causal evaluation
and final integrity check remain incomplete.


## 2026-09-30: twenty-seventh test cell verified

audio_shift_minus1-seed13 completed: 27/28 cells and 297 trial-cell results.
All 594 trial files and twelve encoded-cell files in the latest successor pass
their indexed hashes; all 947 new segment-cache hashes pass. The feature index
covers 25,569 records. Reconstructed 26-cell progress bytes match the prior
SHA-256, confirming earlier index and metric entries unchanged. The source
archive and all 11 frozen semantic hashes also match.

Audit: results/processed/test-progress-integrity-20260930-cell27.json.
No quality values were inspected. The same worker continues with the final
cell, audio_shift_plus1-seed13. This cell, full test reports, cached causal
evaluation and final integrity check remain incomplete.


## 2026-09-30: full offline test matrix completed and verified

matrix-llp-test-20260929T231354821493 completed all 28 cells, 947 clips
and 11 frozen groups: 308 trial-cell results. All 616 trial files and fourteen
current-run encoded-cell files match their indexed hashes. The feature index
covers 26,516 clip/cell records; all 947 final-cell segment-cache hashes pass.
The reconstructed prior 27-cell progress matches its recorded SHA-256.
Earlier result entries, source archive and all 11 frozen semantic hashes are
unchanged. The terminal record matches the manifest, all eight terminal output
hashes pass, and the final trial index equals the progress index.

Audit: results/processed/test-progress-integrity-20260930-cell28.json.
Original interrupted histories, completed cells and recovered caches remain
preserved. Resumed runtime is not a live-latency measurement.

The driver completed primary, duration, shift-boundary and reliability reports
and started cached causal test matrix-causal-test-20260930T050419445614,
without new encoder inference. Its report and final integrity stage remain
pending. No test quality was inspected. Review the whole block before the
unchanged fixed CPU failure protocol, then raw continuous latency/recovery.
No frozen setting, hypothesis, case-selection rule or P0 scope changed.


## 2026-09-30: complete independent test reviewed; no innovation promoted

The full 11-stage offline/report/cached-causal/integrity driver completed before
quality review. Gate: results/processed/test-block-integrity-20260930.json.
Global integrity verifies 84 terminal records / 11,194 child files, no errors;
26,516 cached causal identities match the offline parent. Both interrupted
histories and all inherited results remain preserved.

The five primary offline family-mean intervals show unresolved A1 versus
A0-segment, negative A2 versus A0-segment and safeguarded BBSE, unresolved
A2 versus static thresholds, and negative A3 versus A1. Cached A5 is negative
versus A4 on family mean and clean. The 922-clip duration sensitivity preserves
the five offline signs. Shift metrics have mixed secondary effects; A1's
score-error proxy improves without a resolved primary detection gain.
No superiority for A1, equivalence/noninferiority, retuning or method promotion
is claimed. Conditional extra A3 ablation is not triggered; required P0 work
remains unchanged.

Exact effects, intervals, 28 artifact hashes and four-figure visual QA:
results/processed/test-review-20260930.json and
results/tables/primary-evidence-test-20260930.md.
The exporter gained --output-name only; four existing tests pass. All 33
earlier indexed confirmation artifacts remain unchanged. Reproduce the new
summary with:

    .venv/Scripts/python.exe -m research.report_primary_evidence --reports results/processed/evaluation/matrix-llp-test-20260929T231354821493.json results/processed/evaluation/matrix-causal-test-20260930T050419445614.json --output-name primary-evidence-test-20260930

The fixed CPU failure protocol was launched with its existing gate/source-hash
checks in session 66750. Queue queue-20260930T051415576305.json completed all
13 offline stages; the final threshold-activity command is active. Inspect and
index its complete outputs before raw continuous latency/recovery. Commands
remain in research/test_failure_protocol_20260930.md.

## 30 September: saved-output test failure review complete

The fixed protocol and its output review are complete: 947 clips, all 28 cells,
14,205 exact clean verifier reconstructions, 48,827 distinct cache hashes,
336 paired child files, seven inspected PNGs/PDFs and nineteen indexed logs.
Evidence: results/processed/test-failure-review-20260930.json.
Stage-count identities and A2 threshold-activity counts reconcile. The expired
final shell session has no retained exit code; its complete output and success
summary were verified without rerunning a stage. Gains and losses mediated by
interval verification are documented in failure_analysis.md and the report.
Pooled A5 segment gains do not override original-metric losses.
No frozen setting, case rule, method promotion or scope changed.

Proceed to the declared raw continuous development smoke, then the eight-run
confirmation protocol with exclusive inference/latency measurement. AVE,
representative LanguageBind, frozen mechanism, required ablations, historical
baseline and final reporting/archive remain P0. Deadline: 31 October 2026.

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

## 30 September: raw smoke passed; continuous confirmation ready

The retry continuous-smoke-20260930T053828347601 completed one 100-second
development stream with ten clips, four model/reset outputs, 400 component
timings, 100 replay-wall timings and ten source-open records. All terminal/child
hashes and complete-payload checks passed; saved emissions exactly equal the
failed attempt's emitted values. Timestamp checks are causal. No failed timing
was reconstructed. This is integration evidence, not final latency/accuracy.
Review: results/processed/continuous-development-smoke-review-20260930.json.

The existing 32-group / 320-clip confirmation population passes actual
--check-only preflight. The dated sequential queue spec instantiates the already
declared eight runs: clean forward/reverse at seed 13; staged noise/blur
forward/reverse at seeds 13, 37 and 73. It changes no frozen settings or scope.
Config: configs/continuous_confirmation_queue_20260930.json.
Verify the spec's source/input hashes and absence of competing workers, then:

    .venv/Scripts/python.exe -m research.followup_queue --spec configs/continuous_confirmation_queue_20260930.json

Keep exclusive inference/latency execution and do not inspect partial quality.
After all eight complete, verify records/stream hashes and run
research.report_continuous --runs with all eight recorded run IDs, without
--allow-partial. Preserve paired group resampling, exact-input recovery gates,
finite-horizon censoring, negative findings and the distinction between simulated
backlog and measured camera/transport latency. Then run required CPU stream
controls from saved raw-prefix observations. Other P0 priorities are unchanged.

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

## 30 September: complete raw streaming block; required simpler controls next

All eight declared confirmation runs completed: 32 groups, 320 unique clips,
256 stream files and 25,600 emissions. The seven recovered streams and all
copied timings are identical to their preserved parent. Complete-block integrity
passes 95 terminal records and 11,458 child files, with no errors/unmanifested
runs; the 66 legacy hash limitations remain. The previous integrity report is
preserved as an immutable copy. Gate:
results/processed/continuous-confirmation-integrity-20260930.json.

The complete report is results/processed/streaming/continuous-60adc240d77fdfeb.json.
The predeclared staged-profile original clip Type@segment contrast is
A5 minus A4 = +10.58842 percentage points
[pointwise paired 95% CI +9.43079, +11.96879],
using 32 stream groups and averaging order/seed replicates before
bootstrap. This supports the A5-versus-A4 contrast in this synthetic continuous
setting; it does not reverse the negative isolated-clip result, establish
natural long-video generalization or identify which proposed component is
necessary. Oracle resets strongly improve A4, consistent with a state-carryover
problem; they reset both candidate and threshold state, so they do not isolate
history error by themselves. Full latency/recovery review remains in progress.
The generated PNG was inspected and is readable; PDF and all tables are saved.

The six predeclared streaming controls (W=4/16 for A4 and A5; fixed fusion and
static threshold for A5) are now the next required analysis. Every one of the
eight parent-specific preflights passes 32 groups, two copied anchors and six
new CPU controls. No encoder inference is required. The existing queue accepts
research.stream_ablations; its regression test passes. Launch after input/source
identity guards:

    .venv/Scripts/python.exe -m research.followup_queue --spec configs/stream_ablation_queue_20260930.json

After eight successful stages, run research.report_stream_ablations --runs with
the eight child IDs, without inspecting partial quality. Keep all settings
fixed. These controls decide whether the complex A5 is needed or a simpler
threshold/fusion rule explains the gain. Other P0 tasks and October 31 remain.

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

## 30 September: AVE transfer launched with frozen settings

Running matrix-ave-test-20260930T063934423413, tool session 14300, worker PID 22288;
402 unique-source test clips, 11 frozen groups, 3 representative conditions.
All transfer-input hashes passed before launch. No partial quality review or
test tuning. Log: results/logs/ave-frozen-transfer-20260930.log.
Canonical 402 and frozen source-disjoint 394 reports will use the same completed
predictions. Exact post-run commands are in CURRENT_EXECUTION_STATUS.md.
Other encoder workloads remain idle. Deadline/P0 order is unchanged.

## 30 September: narrow LanguageBind transfer scope recorded before accuracy

LanguageBind will compare A0-segment and A1 on the existing 339-clip
confirmation population, clean/noise 0 dB/severe blur at seed 13.
The existing 11-arm capability preflight does not widen this scope.
A1 is selected as the simplest remaining offline candidate after the
known CLIP+CLAP results; its benefit remains unresolved, and no method
is promoted. This is explicitly post-CLIP-evidence scope selection,
not a fresh independent population replication or backbone tuning.
Exact settings, hashes, primary interval and limitations are frozen in
configs/languagebind_confirmation_protocol_20260930.json and explained
in research/languagebind_confirmation_protocol_20260930.md.
Run only after the active AVE block and review; GPU smoke first,
approximately one-working-day compatibility timebox retained.

## 30 September: continuous failure examples complete

Saved-output illustrations now complement the aggregate streaming results.
The fixed staged-forward seed-13 case rule selects a rooster recall loss
(four true-positive bins lost; joint F1 57.14286 to 0) and an accordion-clip
precision gain (thirteen false-positive bins removed, all target bins retained;
joint F1 25 to 100). Candidate masks match in the displayed rooster/dog
classes, while their thresholds differ. These are selected illustrations,
not prevalence estimates or isolated evidence of the error-feedback mechanism.

All 640 A4/A5 clip metrics reconstruct exactly; the 32 source-stream hashes and
selected-class decisions pass. Four PNGs were visually inspected and four PDFs
saved. [Failure analysis](failure_analysis.md) gives the exact cases and
selection rule; [review](../results/processed/continuous-failure-review-20260930.json)
indexes artifacts. No encoder/detector rerun or setting change occurred.

### Frozen mechanism figure preparation (30 September; experiment pending)

The saved-summary exporter is ready: research.plot_frozen_mechanism. After the
registered 339-clip experiment and report_frozen_mechanism complete, run:

    .venv/Scripts/python.exe -m research.plot_frozen_mechanism --report results/processed/mechanism/<completed-run-id>-summary.json

It exports state sensitivity, observed-horizon recovery censoring and the
already computed paired suffix-F1 control intervals. No extra inference,
parameter selection or confidence intervals are introduced. Static-minus-bounded
is oriented explicitly so a positive value favors the simpler control. Candidate
conditioning, eligibility differences and structural immunity to history
injection appear on the figures. Import/CLI validation passed; actual source-data
execution and visual inspection remain pending. The 100-clip development plot
is not a substitute for this frozen confirmation result.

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

## 30 September: frozen LanguageBind confirmation launched

GPU compatibility passed before matrix-llp-confirmation-20260930T074548528123
started. It is running in tool session 52485 (worker 10592), with first clean
clip logged and no quality reviewed. Startup protocol/source/population checks
pass for 339 sources, two methods and three cells. Retain the complete-block
quality gate, one encoder workload and unchanged scalars. Log:
results/logs/languagebind-confirmation-20260930.log. Recovery instructions and
the exact post-run report command are in CURRENT_EXECUTION_STATUS.md.

### 30 September: prospective LanguageBind condition-sharing compatibility issue

While the first clean cell is still running, code inspection and CPU regression
reproduced a missing audio_transform on recipients of the matrix's model/text
sharing. Fresh first-cell instances are unaffected. This is not yet an observed
terminal experiment failure. Preserve the current worker and let its atomic
clean cell finish; inspect its actual terminal status before any recovery.

An explicit compatibility launcher supplies the same stateless AudioTransform
as a class fallback for reused recipients. Original predictive sources, feature
identities, evaluate_matrix and strict resume checks remain byte-identical.
Five CPU tests pass (real preprocessing, stub network), including missing-field
reproduction and exact fresh/shared outputs for image/eight-frame inputs.
A separate real-GPU sharing smoke is prepared but has NOT run. No competing
encoder or task-quality inspection was introduced.

The immutable original protocol remains intact; a separate engineering
amendment records exact sources, tests and gates:
configs/languagebind_sharing_compatibility_20260930.json.
Only after an observed stop, preserved cell audit, successful GPU sharing smoke
and strict check-only resume may the new launcher resume remaining cells.
If the observed failure differs, diagnose it rather than assuming this cause.
No new scalar, method, population, condition or primary metric is selected.

### 30 September: LanguageBind saved-output analysis fixed before quality

The seven-stage CPU failure protocol is declared while the clean matrix cell
is still running; no LanguageBind quality has been viewed. It retains paired
changes for all three conditions, clean A0/A1 per-class/duration and stage
diagnostics, exact verifier reconstruction, and fixed gain/loss/baseline
failure selection. All modules already support saved LanguageBind arrays.
Missing caches remain errors, never triggers for encoder inference.

The primary evidence exporter now accepts exactly the declared representative
LanguageBind A0-segment/A1 pair while preserving the full-family guard for
core LLP. It retains the centered one-column primary interval and explicitly
discloses method-scope selection after CLIP+CLAP results. Five focused tests
pass, including rejection of truncated core reports and consistent mixed-source
CSV columns. No existing report or figure was regenerated.

Protocol: configs/languagebind_failure_audit_20260930.json.
Readiness: results/processed/languagebind-reporting-readiness-20260930.json.
Bind the template to the eventual complete terminal successor only after
artifact gates; then execute all stages and inspect the figures. Pending
LanguageBind compatibility recovery remains a separate prerequisite.

### 30 September: offline ablation still requires exclusive encoder access

A read-only interval-request probe checked two clean clip/factor sets and
29 distinct requested paths, stopping at the first missing verifier interval:
-7tDh-UQR7Q_50_60, [1,8). Existing segment arrays were verified; no labels,
metrics, encoder inference or prediction artifacts were produced. This proves
that the declared 1,695 clip-cell ablation cannot run entirely from existing
interval caches while LanguageBind uses the GPU. It is not a count of all
missing intervals or a full-cache integrity audit. Keep the existing execution
order and wait for exclusive encoder access. Evidence:
results/processed/ablation-cache-coverage-probe-20260930.json.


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


### Frozen offline ablation figure export

The existing paired ablation report has a figure exporter:

    python -m research.plot_ablations --report results/processed/ablations/ABLATION_RUN.json

It displays existing Type@segment intervals for clean/noise/blur and their
equal-family mean, plus six original per-head segment/event metric intervals.
No encoder or new statistical comparison is introduced. Positive differences
favor the removed-factor/static control; pointwise intervals are descriptive,
and the analytically inactive outer clip is identified as a copied arm.
The reduced three-family mean is distinct from the main eight-family endpoint.

Import/CLI and declared cell-family checks pass. The ablation experiment,
actual-data export and visual QA remain pending. Source/protocol identities
and exact next command:
results/processed/ablation-figure-readiness-20260930.json.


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


## 30 September: two LanguageBind cells verified; blur is active

The resumed matrix-llp-confirmation-20260930T082344905904 completed noise0dB
and entered severe blur with the same live encoder. Together with inherited
clean outputs, two of three cells are durable. The cell-2 audit verified eight
trial files, two successor encoded files, 678 segment records and 11,121
interval references (11,799 distinct caches). All 5,772 clean caches and
inherited clean predictions/metrics/index records are unchanged. The original
failed producer's two clean encoded files stay preserved in its directory.

No quality value was displayed by this audit. The earlier accidental clean-row
exposure remains disclosed; no corrupted-condition quality was inspected.
Original protocol/source hashes pass, and the compatibility launcher has
continued into an actually shared corrupted receiver. Keep the current blur
worker running, then perform the terminal complete-matrix gate and unchanged
report/failure protocol. Integrity:
results/processed/languagebind-cell2-integrity-20260930.json.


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


## 30 September: frozen held-out mechanism started

After completed LanguageBind review and commit 67c74b6, the previously frozen
339-clip mechanism protocol started as mechanism-confirmation-20260930T094714994684.
Only this encoder worker is active (session 60390). Clean features are reused;
two brief raw noise/blur bursts require their distinct feature identities.
Five threshold rules and FP/FN history interventions use the fixed clean
candidate set without deployment verification. All scalar/protocol/source
identities pass; first durable child artifacts pass. No partial quality review.

The exact invocation and receipt are in CURRENT_EXECUTION_STATUS.md and
results/processed/frozen-mechanism-confirmation-20260930-launch.json.
Let it finish, verify terminal/children/cache identities, generate the frozen
report/figures and assess structural versus task effects. Then run registered
A2 ablations. This launch is not completion or evidence for an improvement.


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


## 30 September: registered A2 ablation started

After completed mechanism review and commit 8763666,
ablations-a2-20260930T102233573699 started in session 71601 (encoder PID 18008).
Startup checks confirm 339 clips, five cells, eight arms and unchanged source/
protocol/parent identities. Anchor, inactive outer-clip removal and matched
static threshold copy identical parent results. Existing segment caches are
reused; altered event proposals may require new verifier intervals.

No partial ablation quality is inspected and no conditional A3 expansion is
triggered. Continue this worker through all five cells, then check every
artifact and copied-arm identity before reporting/plotting and whole-block
review. Historical A0-release/A0-fixed test reproduction follows.
Receipt and exact command are in CURRENT_EXECUTION_STATUS.md.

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

## 30 September: historical test and consolidated evidence reviewed

Historical a0-release-evaluation-20260930T104126931727 and fixed re-export
a0-fixed-reexport-20260930T105259579571 are complete on the same947 test sources.
All raw/child/source identities and all37,880 saved per-clip metric values pass.
Audio correction raises Type by3.05593pp [2.28248,3.79460], an engineering effect.
Matched segment versus fixed Type remains unresolved, with lower joint scores.
Candidate-relative normalization has unresolved Type and mixed head effects.
No research setting is changed or promoted.

The complete 18 held-out contrasts, 18 raw-stream contrasts, seven A2 factors
and all30 historical engineering contrasts are consolidated without new
inference/statistics. Historical and combined PNGs reviewed/PDFs saved.
Global integrity:112 terminal records/13,174 child files, zero errors/orphans;
66 legacy limitations remain. Fixed-export wrapper failure retained; completed
export was verified and not repeated, child exit code unknown. Reports exit0.

Reviews: results/processed/historical-baseline-review-20260930.json and
results/processed/final-evidence-review-20260930.json.
Next P0: coherent final thesis/report synthesis, complete reproduction index,
exact-byte archive, restoration/relocation and17-criterion completion audit.
No new robustness/streaming/transfer/ablation inference is required.

## 30 September: scientific synthesis and complete source index

The final report and Experiments chapter are consolidated into a coherent
negative/conditional finding, with all headline comparison rows rendered from
the reviewed reports. Earlier chronological drafts are preserved byte-for-byte.
All54 main-chapter local links resolve. The novelty matrix now reflects complete
mechanism, transfer and factor evidence; no full-method promotion is justified.

The final reproduction index covers112 terminal runs,29 main completed runs,
four queues,15 block reviews and352 derived tables/figures. Commands resolve
to existing modules; no inference/statistical rerun occurred. A Windows path
reader error in the initial index attempt was corrected; the failed log remains.

All17 goal criteria were reconciled. Scientific evidence is complete within
the approved scope; criterion15 and associated archival verification remain
unproved. Next: committed safe snapshot, Git bundle, exact-byte archive,
restoration/readback, relocated CPU verification and final completion audit.
The ongoing archive-size collector is read-only preparation, not an experiment.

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
