# Experiment protocol and completion gates

Status: engineering tests and a hardware pilot exist; no full benchmark claim.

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
| Primary offline | A0-segment, A1, A2, A3 | Frozen LLP development, confirmation, then test | Clean + compact corruptions | Two-clip smoke only |
| Causal | A4, A5 | Same LLP videos, then concatenated streams | Clean + compact corruptions | Two-clip smoke and raw causal integration |
| Controls | Tuned static fusion, static threshold, audio-only, visual-only, hard selection, safeguarded BBSE | Same population and conditions | Paired comparisons | All controls implemented and smoke-tested; full runs pending |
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

Report the original ten LLP metrics, plus strict one-to-one event matching as a
sensitivity analysis. Include modality-specific segment/event results, per-class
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
