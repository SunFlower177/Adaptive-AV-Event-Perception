# Failure analysis log

## Retained execution failures

The first CLAP checkpoint smoke failed under PyTorch's restricted checkpoint
loader. Inspection identified NumPy scalar/dtype metadata. The subsequent
initializer uses a narrow safe-global context; restricted loading remains on.
The failed run remains in results/manifest.jsonl.

The first LLP batch exposed a Windows subprocess timeout problem: the downloader
parent exited but its FFmpeg child survived and held capture pipes open.
The stalled processes were verified by ownership/age, interrupted, and recorded.
The replacement handles descendants, uses pinned Python 3.13 media tools and
portable Deno, archives previous receipts, and refuses to replace successful
verified media. Private/login-required videos remain missing; no personal
cookies or credentials are used.

Some ranged YouTube downloads contain only audio even when the command reports
success. Acquisition rejects these rather than treating them as valid pairs.

## Scientific diagnostics

The paired two-clip smoke showed substantially more visual false positives with
the matched pipeline than with historical AV2A. Examples include co-active
Dog/Cat/Motorcycle around a rooster clip and extra classes around a vacuum
cleaner clip. Candidate-relative re-normalization recovered part of the gap.
This is evidence to investigate normalization/decoding/frame sampling, not to
change the proposed method or select parameters on two examples.

The A1 smoke predictions did not improve the combined metric on either example.
This is retained without a positive interpretation. A2/A3 changed unimodal
outputs and did not show a useful improvement in that tiny smoke population.
No accuracy hypothesis can be resolved from these clips.

The synthetic propagation experiment deliberately includes score bursts as well
as binary-history interventions. Its generated trajectories show that bounded
state displacement decays in that controlled construction. Safeguarded history
can re-diverge after initially recovering because changed decisions re-enter its
history. Whether these effects matter on actual corrupted videos remains open.

## Required next analyses

Use frozen larger populations; inspect false positives/negatives before and after
verification, by class and event duration. Plot alpha against modality-specific
errors without using ground truth to drive inference. Compare original and
counterfactual clean histories on raw-corruption pairs. Quantify missing-video
class bias, partial-tail sensitivity, availability flags and event-decoder effects.

## Larger pilot and real-burst diagnostics (24 September)

The 100-clip development comparison confirms that normalization sensitivity
extends beyond the first two examples. The corrected candidate-relative
diagnostic normalizes each frame before pooling during verification. The earlier
diagnostic had inverted a pooled sigmoid score; its archived results remain
available but should not be interpreted as the corrected control.

The 100-clip real-burst diagnostic holds candidates fixed using clean full-video
features. Original and safeguarded recurrences show persistent displacement after
the encoder score sequence returns to its clean value. The bounded state has
smaller effects but also lower clean candidate-conditional recall. Five clean
suffix bins cannot resolve long recovery times; report right censoring. A2's
task-level benefit remains unproven.

A PowerShell warning terminated the first real-burst launch under a terminating
error preference. Its failed run and interruption reconciliation are retained.
The successful retry is a separate run. A later shell nonzero status caused by
nonterminating stderr warnings is distinguished from Python run completion using
run.json and artifact validation.

## Deterministic descriptive failure plots

The report script research.diagnose_run reads saved LLP predictions, checks exact
population coverage, applies the run's declared label transformation, and
computes pooled segment counts, strict one-to-one event counts, per-class
support, and target-event bin recall by duration. These pooled metrics are
distinct from the original LLP video/class-macro metrics.

Examples are selected by lowest strict joint-event F1 among nonempty joint
targets, then greatest missed-bin count, then clip ID. The earlier untuned
100-clip A0-segment pilot was used to validate the reporting path. Its selected
6puZFsJvC64_70_80 plot shows correct audio banjo bins alongside missed joint
banjo/clapping and joint false positives. This selected case illustrates a
possible modality/fusion error, not its population frequency or proof that a
dynamic gate would fix it. The generated plot was visually checked for labels,
layout and legend consistency. Re-run on frozen held-out methods before the
final failure analysis.

## Static-control challenge to the propagation interpretation (25 September)

A new CPU-only reanalysis derives static decisions from the saved real-burst
scores and reads all existing rule predictions unchanged. It performs no encoder
inference and no rerun of completed rule experiments. Generated evidence:
[static-control table](../results/processed/mechanism/mechanism-static-reanalysis-20260925T021550583952.md).

At default settings the bounded detector behaves nearly like a static detector;
their clean candidate-conditional F1/recall are almost identical. Static state has
zero lingering threshold displacement by construction. The prior reduced-drift
finding therefore does not establish that A2's adaptation is useful. This is
development/default-scalar oracle-candidate evidence, not a final rejection of
every tuned A2 setting. Preserve the negative interpretation and complete the
already-declared tuned static-threshold comparison; do not expand the search.

## Saved 166-clip clean selection

The matrix-aware diagnostic now reads the previously completed full-vocabulary
clean selection directly. Its report and two selected failure figures are under
the sweep-static-clean-20260924T140255421225-clean-seed13-full_vocabulary-a0.45-t0.65-r0.85
output stem. No encoder or prediction experiment was rerun.

The CFODHCyurtc_140_150 visualization shows detected audio accordion alongside
missed annotated joint accordion/guitar and a predicted joint singing false
positive under the dataset labels. This is a selected failure, not an estimate
of its prevalence or proof that reliability gating would fix it. The plot was
visually checked. Its pooled diagnostic F1 values are not the headline original
Type@segment metric. Final frozen held-out methods still need the same analysis.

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


## Shift boundary audit of tuned development baselines (25 September)

The completed transformed-label shift analysis separates filled boundary bins
from the nine interior bins. Audio false positives at these filled bins are zero
in both selected baselines. Joint false-positive class-bins are 177/151 for full
vocabulary and 146/121 for candidate-relative normalization in -1/+1 shifts
(N=166 clips). The joint decision uses available-modality fallback, whereas the
transformed joint target is empty there. These are delivered-boundary errors,
not evidence of acoustic event recognition in absent audio.

Candidate-minus-full interior Type@segment F1 is +0.44539 percentage points,
with paired 95% CI [-1.69402, 2.66471]; this descriptive comparison is inconclusive.
The full ten-bin primary metric remains unchanged. Do not choose a favorable
scoring support after observing outcomes. Generated JSON and three tables use
the stem sweep-static-robust-20260925T013740189165-shift-boundaries-f0a0df3272.

The original event matcher's missing explicit assignment constraint is not a
confirmed defect under maximal binary runs at IoU >= 0.5. The proof and exhaustive
representation audit are in event_matching_audit.md.


Saved-output noise/blur cases (25 September): the same deterministic worst-joint
event rule selects 6puZFsJvC64_70_80 and CFODHCyurtc_140_150 in clean, zero-dB
noise seed 13 and severe blur. The latter retains missed joint accordion and
guitar throughout; noise retains a joint singing false positive, while blur
produces a short car false positive. The two new CFODHCyurtc figures were
visually checked. These are persistent difficult cases selected by absolute
error, not examples of the largest corruption-caused deterioration. Conditions
are identified by their output directory and report; captions must state them.
The report's pooled F1 is an additional aggregation, not the original LLP
per-video class-macro headline metric.

Commands use --run-id sweep-static-robust-20260925T013740189165,
--trial-id full_vocabulary-a0.45-t0.65-r0.85, --plot-cases 2 and respectively
--cell-id noise_0db-seed13 / --cell-id blur_severe-seed13 with
python -m research.diagnose_run. No encoder or task prediction was rerun.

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

## 2026-09-25: background-only proxy explanation not supported

Saved-feature stratification covers all 28 development cells at frozen A1 settings.
Joint-positive and joint-negative equal-eligible-clip score errors both improve
in 27 cells; known audio unavailability is exactly equal because the two gates
use the same availability fallback. Their per-cell upper pointwise confidence
limits are below zero in those same cells. These are exploratory, correlated
cell diagnostics, not simultaneous evidence or independent replications.

| Condition | Positive-target clips | Positive score-error difference [pointwise 95% CI] | Negative score-error difference [pointwise 95% CI] |
| --- | ---: | --- | --- |
| clean-seed13 | 144 | -0.00051868 [-0.00073451, -0.00031136] | -0.00022687 [-0.00027224, -0.00017984] |
| noise_0db-seed13 | 144 | -0.00072337 [-0.00099396, -0.00046583] | -0.00025999 [-0.00030661, -0.00021311] |
| blur_severe-seed13 | 144 | -0.00111802 [-0.00158461, -0.00063777] | -0.00028894 [-0.00034429, -0.00023195] |

Negative difference favors A1. Positive strata omit clips without joint-positive
targets. Pooled-bin means and equal-eligible-clip means are both saved and are
not confused. All classes enter these raw-score diagnostics before candidate
filtering, thresholding and verification. Scores remain uncalibrated.

This refutes the specific explanation that overall score-error improvement
comes only from background at the expense of event-positive targets. It does
not establish improved task decisions. The observed small score changes and
verifier-ranking examples remain consistent with score-to-decision mismatch;
no claim that the verifier universally causes the aggregate result is made.
No primary metric, model, scalar or held-out analysis changed.

Commands:

    .venv/Scripts/python.exe -m research.audit_reliability_strata --parent-run sweep-components-robust-20260925T052737642474 --trial-id A1-b0.50
    .venv/Scripts/python.exe -m research.plot_reliability_strata --report results/processed/reliability/sweep-components-robust-20260925T052737642474-trial-A1-b0.50-strata.json

The one targeted stratum-arithmetic test passes. The PNG/PDF figure was
visually checked, and the plot manifest hashes its report and outputs.

## 2026-09-25: selected A2 threshold activity

Reconstructed stage-1 decisions from all 28 saved development feature cells at
the selected A2 eta=0.5, Delta=0.1 and matched selected static settings.
No encoder or interval verifier ran; no completed benchmark metric was replaced.
Current semantic hashes match the experiment archive. Each reconstructed
decision is checked against its score/threshold and candidate/availability
support, and all threshold displacements satisfy the declared bound.

| Clean head | Candidate/available bins | Changed bins | Median absolute shift | 95th percentile | Maximum | TP gained/lost | FP added/removed |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| audio | 18400 | 68 | 0.001351 | 0.031144 | 0.084594 | 10/0 | 54/4 |
| video | 18880 | 77 | 0.000466 | 0.043071 | 0.080316 | 3/0 | 74/0 |
| combined | 17600 | 27 | 0.000388 | 0.019613 | 0.077744 | 2/0 | 20/5 |

Quantiles describe pooled admissible/available class bins, including the first
zero-history bin. They are not confidence intervals or independent samples.
The small median activity is compatible with the near-static final decisions,
but the substantial upper tail rules out saying the selected method is exactly
static. Most changed clean stage-1 bins add false positives; occasional gained
true positives also occur. Verification changes the final tradeoff, so these
counts cannot replace saved final F1 comparisons.

For the joint head, the representative clean, 0 dB-noise and severe-blur
conditions have the following descriptive shifts:

| Condition | Median shift magnitude | 95th percentile | Gate median | Static score-margin median |
| --- | ---: | ---: | ---: | ---: |
| clean-seed13 | 0.000388 | 0.019613 | 0.023628 | 0.093828 |
| noise_0db-seed13 | 0.000393 | 0.015751 | 0.023062 | 0.093507 |
| blur_severe-seed13 | 0.000525 | 0.012689 | 0.027818 | 0.093672 |

Marginal quantiles do not assert a per-coordinate causal relationship. The
required one-factor ablations, frozen mechanism replication and held-out task
comparisons remain necessary; this diagnostic does not authorize further tuning.

Command:

    .venv/Scripts/python.exe -m research.audit_threshold_activity --run-id sweep-components-robust-20260925T052737642474 --bounded-trial A2-e0.50-d0.10 --static-trial static-a0.45-t0.65-r0.85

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

## Confirmation: surrogate improvement without established detector benefit

The existing score-stratum diagnostic was applied to all completed confirmation
cells using saved features and the frozen A1 rule. Both joint-positive and
joint-negative strata improve squared-score error in 27 nontrivial cells, with
pointwise intervals below zero; known audio absence is unchanged. Thus a
background-only explanation is insufficient on this population too. Positive
strata condition on eligible clips containing positive targets. These scores
are uncalibrated and omit candidate filtering/verification.

The complete task comparison nevertheless leaves A1's aggregate effect near
zero with an interval including zero. Do not infer detector success from the
surrogate or attribute all held-out errors to the verifier without case-level
evidence. The earlier exact-cache verifier examples remain development cases.
The new confirmation diagnostic and its neutral, population-labeled plot are
under results/processed/reliability and results/figures with the confirmation
run ID. No encoder or final prediction was rerun.

## 28 September: held-out saved-output failures and metric tradeoffs

Completed a 14-stage CPU audit of the full confirmation matrices, followed by
clean A4/A5 count/duration diagnostics. No encoder or new benchmark prediction
ran. The paired-change reports cover all 28 conditions, retaining each
condition separately; stage attribution, verifier mode counts and pooled
diagnostics below are clean-only on 339 clips. These post-hoc analyses
do not introduce a new confirmatory hypothesis or change frozen settings.
The [generated evidence table](../results/tables/confirmation-failure-evidence-20260928.md)
and JSON provide source hashes, full precision, all heads, selected traces and
count consistency checks.

A1 changes only 53 clean joint class-bins in 9 clips; audio and visual outputs
are identical. It gains 10 true-positive bins and loses 2, adds 9 false-positive
bins and removes 32. Across the repeated 28 cells, the joint gain/loss counts
are 192/191. This is consistent with the near-zero primary family-mean effect,
despite a favorable uncalibrated score surrogate. Repeated condition counts
are descriptive and are not independent videos or additional sample size.

For A0's joint head, candidate exclusion accounts for 30 target bins,
stage-1 thresholds for 114, and verification removes 583
additional target bins, yielding 727 final misses among 2695 targets.
Verification also reduces false-positive bins from 14632 to
1456 (removing 13176). This attribution does not establish that
removing verification helps. A privileged candidate-mask oracle is a segment
ceiling only, not a deployable method or event-F1 ceiling.

All saved final outputs were reproduced exactly for 339 clips, five offline
arms and three heads using existing arrays. Joint all-rejected fallback occurs
in 92 clips for A0/A1/A3 and 93 for A2/static. No singleton/empty bypass occurs
in any clean arm/head. Interval hashes were first durably catalogued during
these audits; metadata/path checks and exact saved-output reconstruction do
not retroactively create acquisition-time interval-hash provenance.

### Selected cases include improvements and declines

Cases were selected deterministically as the largest positive and negative
change in original joint segment F1 among clips with joint targets, then clip
ID. They illustrate mechanisms and do not estimate population frequency.
Six comparison figures and the baseline worst-case figure were visually
checked; the saved PNG and PDF versions are retained.

- A1 decline, H74oGbW1sw8_10_20: the unchanged speech [7,10) score 0.767926
  loses the all-rejected fallback to baby cry [8,9) at 0.819377. Two true bins
  are lost; joint per-clip F1 changes by -80 points.
- A1 improvement, -2YWkWhIVtQ_30_40: the motorcycle proposal expands from
  [1,6) to [0,6) and its score falls from 0.801771 to 0.763805. The unchanged
  car [0,10) score 0.792603 becomes the fallback. Ten true bins are recovered;
  joint F1 changes by +100 points.
- A2 decline versus matched static thresholds, CmjceF4lpVg_150_160:
  helicopter [2,10) scores 0.798971 under static thresholds. A2 expands it to
  [0,10), scoring 0.746792; car [7,9) at 0.788545 wins the fallback.
  Eight true bins are lost and two false bins added (-88.889 points).
- A2 improvement, 9jS1INXlQ1w_160_170: acoustic guitar expands from [0,9)
  at 0.838460 to [0,10) at 0.923386, crossing the 0.85 verifier threshold.
  The unchanged singing score 0.838719 had been the static fallback.
  Joint F1 rises 12.531 points. This is an accepted-interval transition,
  so not every difference is an all-rejected fallback effect.

The static-control identity check confirms that it shares A2's fusion,
normalization, anchors, candidates and verifier, differing only in the
threshold update rule. A2 changes 42 clean joint bins in 10 clips: 9 true
bins gained/12 lost and 13 false bins added/8 removed. These exact traces
show proposal/verification sensitivity, not the full wrong-history failure
chain; the frozen mechanism replication and ablations remain required.

### Causal conservative tradeoff

A5 removes many detections relative to A4. On clean clips the audio head loses
448 true bins while removing 1,797 false bins; visual loses 241 while removing
1,246. Neither adds a clean audio/visual positive bin. Joint changes gain
13 true bins, lose 301, add 21 false bins and remove 816. The joint selected
helicopter decline is -48.583 points, while 54Ool76D12Q_70_80 gains two
true car bins and improves 40 points. Both directions are retained.

| Head | A4 pooled segment F1 | A5 pooled segment F1 | A4 pooled event F1 | A5 pooled event F1 |
| --- | ---: | ---: | ---: | ---: |
| audio | 53.5754 | 57.1395 | 35.7208 | 32.0323 |
| video | 54.5574 | 58.8729 | 34.9228 | 28.7093 |
| combined | 60.0189 | 61.4245 | 42.6096 | 36.9284 |

All three pooled segment F1 values improve, while all three original
video-averaged segment F1 values and pooled event F1 values decrease. The
aggregation changes the weighting of classes/videos, so no contradiction
or primary-metric substitution follows. These supplemental values are
descriptive without newly estimated intervals. The frozen primary comparison
still favors A4; A5 may offer a different precision/recall operating point,
but it is not promoted on a post-hoc estimand.

Duration summaries report mean fraction of each target event's bins detected,
not event-detection recall. The 1, 2-4 and 5-10 second bins vary in class/event
composition and do not establish a monotone duration effect. Per-class and
duration CSVs for A0/A1/A2/A3/A4/A5 accompany the source reports.

### Reporting metadata erratum

Two completed offline confirmation report JSONs incorrectly state that
dataset-micro F1 is stored per cell. Actual matrix metrics contain the ten
original LLP video-averaged metrics; dataset-pooled counts/F1 are separate
diagnose_run outputs. The [erratum](../results/processed/reporting-errata-20260928.json)
records the exact affected paths, hashes and field. Completed report bytes and
all numerical results are unchanged. Future report-generator wording is fixed.

## 28 September: confirmation threshold activity

Applied the existing A2 activity diagnostic to all 9,492 saved confirmation
feature records (339 clips x 28 cells). No encoder or interval verification
ran, and no saved final predictions changed. All feature coverage, bounded
displacements, decision identities and matched static-control inputs pass.
The three clean-head net changes also agree with independent stage-count
reports. Frozen eta=0.5 and Delta=0.1 remain unchanged.

| Clean head | Admissible/available bins | Changed bins | Changed clips | Median absolute shift | 95th percentile | Maximum | TP gained/lost | FP added/removed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |
| audio | 36910 | 114 | 94 | 0.001409 | 0.032552 | 0.077726 | 9/1 | 91/13 |
| video | 39440 | 144 | 118 | 0.000463 | 0.041289 | 0.080784 | 12/0 | 130/2 |
| combined | 35560 | 64 | 53 | 0.000387 | 0.019401 | 0.071627 | 3/0 | 46/15 |

Quantiles pool eligible class bins, including the initial zero-history bin;
they are descriptive rather than independent-sample confidence intervals.
Small median displacement does not mean all updates are zero.

| Joint condition | Changed bins | Median absolute shift | 95th percentile | Median gate | TP gained/lost | FP added/removed |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| clean-seed13 | 64 | 0.000387 | 0.019401 | 0.024044 | 3/0 | 46/15 |
| noise_0db-seed13 | 66 | 0.000420 | 0.016823 | 0.024267 | 4/2 | 44/16 |
| blur_severe-seed13 | 65 | 0.000502 | 0.012712 | 0.026973 | 2/2 | 48/13 |

For clean joint predictions, stage 1 gains three true bins and adds a net
31 false bins relative to static thresholds. Final verified predictions have
three fewer true bins and five more false bins. The six-bin increase in
verification-removed targets accounts for the reversal in net true-positive
counts. This arithmetic describes the two complete pipelines; it does not
isolate every changed event's cause or establish history-error propagation.
The frozen mechanism experiment and one-factor ablations remain required.

Command:

    .venv/Scripts/python.exe -m research.audit_threshold_activity --run-id matrix-llp-confirmation-20260928T024627560649 --bounded-trial A2 --static-trial control_static_threshold

The JSON and full-precision CSV share the run ID plus A2-threshold-activity;
the completed log is results/logs/confirmation-threshold-activity-20260928.log.
No parameter revision follows this post-hoc diagnostic.

## 30 September: independent test failure analysis completed

The fixed saved-output protocol covers 947 test clips and all 28
conditions, without encoder inference, new intervals, case-rule changes or
retuning. The source/hash review verifies 336 paired
child files, 48,827 distinct cache files and all
14,205 clean verifier outputs
(947 clips x 5 trials x 3 heads). All seven selected PNGs were
visually inspected; their PDFs and the nineteen logs are preserved.
Evidence: [test-failure-review-20260930.json](../results/processed/test-failure-review-20260930.json).
The original queue records thirteen successful stages. The final shell session
expired before its exit code was retained; the final success-summary log and
complete threshold JSON/CSV passed output/count checks. No stage was rerun.

The following joint-head counts are descriptive. The final column is original
video-averaged joint segment F1 in percentage points, not the primary Type
family-mean contrast.

| Candidate - reference | Changed bins | Changed clips | TP gained/lost | FP added/removed | Joint segment F1 change |
| --- | ---: | ---: | --- | --- | ---: |
| A1 - A0-segment | 173 | 30 | 26/15 | 61/71 | +0.1720 |
| A2 - control_static_threshold | 93 | 20 | 27/10 | 34/22 | +0.1272 |
| A5 - A4 | 3017 | 617 | 23/801 | 58/2135 | -3.1139 |

A1's audio/visual outputs remain identical to A0-segment. For baseline joint
targets, 7,633 bins partition into 33
candidate exclusions, 210 threshold misses,
1,704 true bins removed by verification, and
5,686 detected bins. Verification also reduces
false positives from 40,079 to
4,081. Its recall cost alone does not justify
removing it.

The A2 stage-1 diagnostic reconstructs 26,516
clip/condition records. Clean joint decisions change in 181 bins
across 164 clips: TP gained/lost 3/0,
FP added/removed 135/43.
Absolute threshold displacement among candidate-admissible, physically available
bins has median 0.00039581,
95th percentile 0.01948639 and maximum
0.07926481. These descriptive pooled quantiles are not
confidence intervals. Relative to static thresholds, final joint TP changes by
+17 and FP by +12; stage-1 TP changes by +3 and FP by +92.
The verifier removes 14 fewer true bins under A2. The paired stage counts reconcile exactly. This
illustrates why threshold displacement or stage-1 improvement cannot stand in
for end-to-end accuracy or the still-required history-injection experiment.

Selected traces expose interval-verification effects in both directions.
For BkUdwj5JR0Q_20_30, A1 fragments the blender proposal; the fallback retains
[5,7) instead of [3,7), losing two target bins. For ClDte4kdW6E_0_10, changing
the accordion interval from [2,10) to [1,10) changes its verifier rank, and the
fallback switches from fire alarm to accordion. For B52GT8H-Xh8_70_80, A2
merges speech proposals and the fallback switches to an incorrect fire alarm.
For 4iJQqql5fNo_30_40, A2 merges cello proposals; they no longer pass
verification, and the fallback picks the correct violin event. These examples
follow the predeclared maximum-loss/maximum-gain selection rule and do not
estimate the prevalence of a mechanism. The worst baseline joint-event case,
5zLQNFQ2cFI_220_230, misses most annotated musical-event bins.

Cached A5 again improves pooled segment F1 while lowering the original
video-averaged segment/event scores and pooled event F1. Its selected gain
removes six accordion false positives; its selected loss drops six speech
target bins. Do not replace the primary estimand with the favorable pooled
one. No A1/A2/A3/A5 method is promoted. Primary simultaneous/paired intervals
and the complete independent test assessment remain in the
[dated primary evidence](../results/tables/primary-evidence-test-20260930.md);
this descriptive analysis does not change them.

Full-precision metrics/counts, duration summaries and selected-case links:
[test failure evidence](../results/tables/test-failure-evidence-20260930.md).
Run definitions and all commands:
[test failure protocol](test_failure_protocol_20260930.md).
Next: the declared exclusive raw continuous smoke and latency/recovery block.

## 30 September: frozen raw continuous confirmation and controls

The complete predeclared protocol used 32 source-disjoint synthetic groups
(320 clips), each lasting 100 seconds, with clean forward/reverse runs at seed 13
and staged forward/reverse runs at seeds 13/37/73. The staged sequence was clean
0-30s, noise 0 dB 30-60s, severe blur 60-90s, then clean 90-100s. A4 and A5 share
raw causal observations and continuous state across clip splices; oracle-reset
controls reset candidate/threshold state at known splices while preserving
continuous audio context. These are artificial concatenations, not natural
long-video or new category-name discovery results.

All 256 stream files, 25,600 emissions and 102,400 component timing records pass
the complete-block gate. Seven streams recovered from a Windows checkpoint
replacement failure retain identical emission bytes and timing entries. No
completed stream was re-encoded. The six fixed controls completed eight CPU-only
replays and preserve all 51,200 A4/A5 anchor records and 25,600 prefix inputs.
Global integrity now verifies 103 terminal records and 11,714 child files without
errors; the 66 legacy original-output-hash limitations remain.

The primary contrast is staged A5 minus A4 in original Type@segment F1,
averaged over ten clip slices per stream and then over order/seed replicates.
Paired bootstrap uses 32 stream groups, 2,000 draws and seed 42. Other comparisons
below have pointwise diagnostic intervals.

| Profile | Contrast | Type@segment change (pp) | 95% CI (pp) |
| --- | --- | ---: | --- |
| clean | A5 - A4 | +12.79663 | [+11.61604, +14.20812] |
| clean | A4_oracle_reset - A4 | +16.05239 | [+14.83291, +17.41175] |
| clean | A5_oracle_reset - A5 | +1.17447 | [+0.86358, +1.49023] |
| staged_noise_blur | A5 - A4 | +10.58842 | [+9.43079, +11.96879] |
| staged_noise_blur | A4_oracle_reset - A4 | +13.85155 | [+12.58374, +15.28728] |
| staged_noise_blur | A5_oracle_reset - A5 | +0.86157 | [+0.60005, +1.11521] |

A5 is supported against A4 in this frozen synthetic continuous setting. This
does not reverse its negative isolated-clip results or establish that every
proposed component is useful. Oracle resets substantially improve A4; because
they reset candidate and threshold state together, they do not isolate the
binary-history mechanism by themselves.

The fixed component controls explain much of the gain:

| Staged control contrast | Type@segment change (pp) | Pointwise 95% CI (pp) |
| --- | ---: | --- |
| A4-W16 - A4 | -0.58659 | [-0.89201, -0.26842] |
| A4-W4 - A4 | +0.45878 | [+0.24451, +0.66971] |
| A5-W16 - A5 | -1.43881 | [-1.77403, -1.11065] |
| A5-W4 - A5 | +0.69359 | [+0.45764, +0.93496] |
| A5-fixed-fusion - A5 | -0.18215 | [-0.30280, -0.06034] |
| A5-static-threshold - A5 | -0.06719 | [-0.15156, +0.00002] |

The static-threshold control retains most of A5's gain, and its interval
includes zero; the upper endpoint is positive even though very close to zero.
Do not round this into a resolved deficit, rerun the bootstrap to obtain a
preferred significance label, or interpret it as equivalence/noninferiority.
Dynamic fusion has a small favorable staged diagnostic, not a separately
confirmed general benefit. W4 improves the memory sensitivity; W8 remains the
frozen main setting. No held-out retuning or additional method revision follows.
The simple static-threshold causal comparator should be central to interpretation;
the evidence does not establish that adaptive bounded thresholds are necessary.

Higher F1 does not mean better recall. Among staged joint-event records,
the missed fraction rises from 35.675% under A4
to 39.657% under A5, while negative-bin
false positives fall from 3.987%
to 1.069%.
Conditional nonpreactive onset delays are
1.465 and
1.438 annotation bins,
respectively. Those conditional delays exclude misses and preactive events.
The event counts repeat streams across orders/seeds; they are descriptive,
not independent observations or a new significance test.

All 192 clean/staged pairs have exactly restored final input vectors starting
at zero-based bin 91, leaving nine observed bins. Decision recovery requires at
least three matching remaining bins; threshold recovery additionally requires
every class within 0.001. Joint decisions recover in 150/192 A4 and 192/192 A5
pairs; joint thresholds recover in 0/192 and 189/192. For A5, audio thresholds
recover in 192/192 pairs but visual thresholds in only 60/192. These are finite,
right-censored clean-counterfactual comparisons, not correctness guarantees
or estimates of eventual recovery. No horizon was extended after inspecting
the data.

A further saved-counterfactual audit verifies exact equality of observations,
predictions and saved state for all four frozen models through the first 30 s
in all 192 pairs. Every later suffix changes observed inputs. This supplements
the earlier default-scalar raw suffix tests with the actual frozen stream
population; it remains a finite invariance check, not a proof for every suffix.
Six focused tests cover the audit and existing stream record/report checks.

Observed staged mean encoder-plus-model processing is
23.310ms for A4 and
23.219ms for A5. Median per-stream p95 costs
are 35.091ms and
34.882ms; these are not pooled p95 estimates.
No measured per-emission cost exceeds one second. Preloaded-model first-use
transients are included; initialization/source opening are separate. Add the
one-second observation accumulation. Camera/transport delay was not measured.

Maximum algorithm array payload is 377,896
bytes for A4 and 362,296 for A5. Peak shared
process RSS is 4,824,395,776 bytes; shared GPU allocation
peaks at 1,070,638,592 bytes
(1,199,570,944 reserved). These array bounds exclude
Python/encoder overhead. RSS includes four models, buffers, accumulated records
and prior postprocessing, so it is not isolated per-model memory. Bounded
algorithm state does not imply bounded research logs or total process memory.

The full automatically generated table, with clean controls, transition
censoring and exact recovery counts, is
[streaming evidence](../results/tables/streaming-evidence-20260930.md).
Source identities, gates, output hashes, visual QA and limitations:
[streaming review](../results/processed/streaming-review-20260930.json).
No encoder training, scalar revision, optional experiment or positive-method
publication claim follows this block. AVE transfer, representative LanguageBind,
the frozen mechanism experiment, required offline ablations, historical
baseline reproduction and final reporting/archive remain P0.

## 30 September: saved continuous-stream failure illustrations

The fixed staged-noise/blur, forward-order, seed-13 run supplies two illustrative
clips. Select the largest positive and negative original joint-head segment-F1
changes with nonempty joint targets, breaking ties by clip ID. Selection follows
the complete aggregate review and is descriptive. It does not estimate
prevalence or introduce another confirmatory test. All 32 source-stream files
pass hashes, and all 640 A4/A5 clip-model metric records reconstruct exactly
from saved decisions.

- **Loss:** AV-l8lEdUvI_30_40 in confirmation-003, stream seconds [60,70).
  A4 detects four rooster target bins; A5 detects none, with no false-positive
  change. Original joint F1 changes from 57.14286 to 0. Both candidate masks are
  active at source bins 3?9. A4's rooster threshold is about 0.76415; A5's is
  about 0.8501?0.8503. Saved fused scores cross only the A4 threshold in bins
  6?9. This illustrates a recall cost of retaining a higher threshold.
- **Gain:** 0A-Y2CvbVMs_30_40 in confirmation-004, stream seconds [40,50).
  Both models retain the ten accordion true-positive bins. A5 removes thirteen
  false-positive class-bins: ten dog, one singing and two infant-cry bins.
  Original joint F1 changes from 25 to 100. The dog category remains active
  for both models throughout the clip. A4's threshold has fallen to 0.45215;
  A5 stays about 0.8501?0.8502. Dog scores around 0.51?0.59 therefore produce
  persistent A4 false positives. This is consistent with accumulated-state
  carryover; it does not isolate a wrong-pseudo-label causal intervention.

The full 100-second context plots show labels, immutable decisions, scores,
thresholds and candidate masks. The displayed context category maximizes
changed bins within the selected clip, with label-name tie breaking. Selected
class decisions reconstruct exactly from saved scores/thresholds/masks. Clean
raw input resumes at second 90; the audio buffer can delay equality of encoder
inputs. No settings or predictions were regenerated.

[Source-indexed examples](../results/processed/failures/continuous-evaluation-20260930T055142375113-illustrations.json)
and [integrity/render review](../results/processed/continuous-failure-review-20260930.json)
identify four PNGs and four PDFs. The figures support the aggregate
false-positive/missed-event tradeoff already reported; neither selected example
establishes that bounded adaptation is necessary.

Reproduce these derived illustrations without inference:

    .venv/Scripts/python.exe -m research.illustrate_continuous_failures --continuous-report results/processed/streaming/continuous-60adc240d77fdfeb.json

## AVE canonical decoding: complete transfer review, 30 September

All 39,798 head-level canonical accuracy/segment-F1/event-F1 records reconstruct
from the saved decoded sequences and canonical targets. Clean A1 versus
A0-segment changes 29 bins in ten clips: four gained correct, twelve lost
correct and thirteen wrong-to-wrong. Across noise/blur the corresponding
gain/loss counts are 11/30 and 14/16. Clean A2 versus static changes twelve
bins in six clips: eight gained correct, three lost correct and one
wrong-to-wrong. Noise gives four gains/ten losses; blur gives seven/seven.
These complete counts accompany the selected examples.

The pre-quality descriptive selection yields four clean illustrations:
7DLmBTAGLmI (A1, -40 pp) adds four premature race-car predictions;
ehtav23phEw (A1, +30 pp) recovers three missed church-bell bins;
-JFnkRrPLBM (A2, -10 pp) fills one correctly rejected background gap with
a chainsaw prediction; -5QrBL6MzLg (A2, +70 pp) recovers seven missed
train-horn bins. All are nonempty joint targets. Selection matches the exact
integer gain-minus-loss ordering with clip-ID tie breaks. The large selected
A2 gain does not override its unresolved complete primary comparison.

The combined A3-versus-A1 clean/noise/blur changes are also retained: gained
correct/lost correct = 35/40, 62/27, 26/101. No selected illustration is treated
as prevalence, an intervention, or proof of an internal causal mechanism.
Audio/video heads share AVE's joint targets. Canonical versus historical metric
differences combine annotation and decoding conventions. Source and figure
hashes are indexed in results/processed/ave-review-20260930.json.


## Representative LanguageBind confirmation

With unchanged LLP development scalars, A0-segment and A1 were evaluated on
339 unique confirmation sources under clean inputs, environmental noise at
0 dB and severe Gaussian blur (seed 13). All three conditions completed before
the full review. The recovered clean cell was copied byte-for-byte; it was not
re-encoded. The earlier accidental clean-aggregate exposure and compatibility
repair are disclosed in the recovery and final reviews.

| Condition / equal-family mean | A0-segment Type@segment F1 (%) | A1 (%) |
| --- | ---: | ---: |
| Clean | 51.20395 | 51.20053 |
| Noise at 0 dB | 49.55306 | 49.40961 |
| Severe Gaussian blur | 46.57622 | 46.82416 |
| Equal three-family mean | 49.11108 | 49.14476 |

The declared primary A1-minus-A0 contrast is +0.03369 pp with centered
one-column bootstrap 95% interval [-0.09367,+0.16104] (2,000 paired-source
resamples, seed 42). Clean is -0.00342 pp [-0.02306,+0.01990], pointwise.
This does not establish improvement or equivalence. The favorable blur point
estimate does not replace the primary endpoint. Audio and visual decisions
are identical between arms; only the joint head changes. Thus original
three-head Type F1 also reflects two unchanged heads, as specified in advance.

Joint decisions change in 40 bins / 11 clips for clean, 36 / 10 for noise,
and 80 / 19 for blur. Gained/lost true-positive bins are respectively 1/0,
3/11 and 27/0; added/removed false-positive bins are 21/18, 15/7 and 25/28.
These descriptive counts use a different aggregation from original macro F1.
All 2,034 clean head-output records reconstruct exactly from saved arrays.

The largest eligible clean decline, BXVhuHTAels_100_110, adds two premature
acoustic-guitar false positives (joint original segment F1 -4.7619 pp).
Both longer proposals pass the unchanged verifier. The improvement example,
5JFecNRvbog_150_160, recovers one lawn-mower bin (+8.3333 pp); both methods
use the all-rejected best-score fallback, with different proposal endpoints.
These selected extremes do not estimate prevalence or isolate a causal effect.

The method subset was declared after CLIP+CLAP evidence but before LanguageBind
accuracy; no scalar was selected from this backbone. Sources are the same
confirmation population, not a new independent sample. Three representative
conditions do not establish full-grid robustness, streaming LanguageBind,
new-name discovery or unseen-pretraining generalization. No A1 promotion or
additional A3 ablation follows. Frozen mechanism, offline A2 ablations and
historical test reproduction remain required.

[Primary table](../results/tables/primary-evidence-languagebind-20260930.md),
[full review](../results/processed/languagebind-review-20260930.json) and
[artifact integrity](../results/processed/languagebind-confirmation-integrity-20260930.json)
index the source data. Five PNGs were checked and five PDFs saved. A margin-only
figure correction preserved the original render/source and all numerical rows.


## Frozen confirmation mechanism: state sensitivity and static control

Run mechanism-confirmation-20260930T094714994684 completed 339 unique confirmation clips with frozen A2 scalars
(alpha .45, anchor .65, eta .5, delta .1). Five rules use the same candidates
selected from clean global inputs and no event verifier. This is a controlled
joint threshold diagnostic, not deployment accuracy. Clean arrays are reused.
False-positive history interventions are eligible in all 339 clips; false-negative
interventions in 249, with 90 declared exclusions. The error is injected after
the current emission; only subsequent outputs count. Neither original nor
safeguarded history injection is a label-level no-op in this measured sample.

| Intervention | Original future changed bins / clip | Bounded | Original threshold-displacement sum | Bounded |
| --- | ---: | ---: | ---: | ---: |
| FP history | 0.79056 | 0.00000 | 0.200689 | 0.000000 |
| FN history | 0.55422 | 0.00000 | 0.154368 | 0.000000 |
| Noise burst, 0 dB | 0.39528 | 0.01180 | 0.039290 | 0.003758 |
| Severe blur burst | 0.84366 | 0.02360 | 0.087819 | 0.010927 |

The original rule has persistent history sensitivity: all 339 FP-history and
all 249 FN-history observations remain unrecovered at the observed end under
the declared decision/threshold criterion. Mean subsequent conditional F1 changes
are -0.13477 pp and -0.28396 pp respectively. The matched bounded-minus-original
change intervals exclude zero pointwise for both history interventions.
Bounded and static rules have no adaptive binary-history variable to perturb,
so their zero response is structural; it is not an empirical robustness victory.

Raw noise and blur are active in zero-based bins [2,4). All current and previous
exogenous inputs match clean from bin 6 for noise (339 clips), and bin 5 for
blur (338 clips; one already matches from bin 4). The matched suffix has at
least three observed bins. Recovery then means equality of decisions and
maximum threshold distance <=.001 sustained to the observed end; it need not
contain three post-recovery bins. This differs from the raw continuous recovery
criterion and must not be conflated with it. Recovery is right-censored and
does not imply correct predictions. Noise/blur censor counts are 287/337 for
original, 5/7 for bounded, and 0/0 for static (all denominators 339).

The oracle-clean-history rule replaces counts, confusion sum and sample count
but keeps its own threshold. It removes pure history-injection effects, yet
raw-burst residual drift remains. That is a partial-state oracle by design,
not a failed full-state reset. Safeguarded BBSE reduces displacement, with
less separation in the short-horizon recovery outcome.

| Condition | Static minus bounded suffix F1 (pp) | Pointwise 95% interval |
| --- | ---: | ---: |
| FP history | +0.02203 | [-0.02659, +0.06549] |
| FN history | +0.03628 | [-0.02889, +0.09353] |
| Noise burst, 0 dB | +0.02980 | [-0.01730, +0.07862] |
| Severe blur burst | +0.02417 | [-0.02049, +0.06857] |

Every static-minus-bounded point estimate is positive and every interval includes
zero. Thus useful incremental adaptation is not established; neither is
equivalence to static. On the 339-clip clean conditional comparison, bounded
F1 is 27.83632%, static 27.84937%, and original 24.76086%. Their recalls on
the 285 clips with a target are 95.18870%, 95.04835%, and 96.38659%.
The higher absolute suffix F1 of bounded versus original mostly accompanies
its different clean operating point; raw-burst change-in-F1 contrasts with
original remain unresolved. Do not equate a drift reduction with an identified
full-detector accuracy benefit or a dominant natural failure mechanism.

Intervals use 2,000 paired-video resamples, seed 42, and are pointwise with no
global multiplicity claim. There is one raw realization per clip; the main
three-seed matrix supplies broader realization evidence. The same confirmation
sources appear in other protocols and are not independent replications.

The full gate verified 339 child files and 1,017 original cache identities/
finite payloads, with 339 clean records identical to the parent. All 6,330 effect
rows reconcile with saved trajectories, summary means reconcile, and both PNGs
were visually checked with two PDFs saved. Global integrity passed 109 terminal
records / 12,147 child files, with no errors or unmanifested runs; 66 legacy
output-hash limitations remain. No scientific protocol or scalar changed.

[Full review](../results/processed/frozen-mechanism-review-20260930.json),
[summary and paired results](../results/processed/mechanism/mechanism-confirmation-20260930T094714994684-summary.json),
[state figure](../results/figures/mechanism/mechanism-confirmation-20260930T094714994684-state.png) and
[conditional-accuracy figure](../results/figures/mechanism/mechanism-confirmation-20260930T094714994684-accuracy.png).

The complete-detector negative/unresolved conclusions remain unchanged.
Proceed with the predeclared A2 ablations; no additional A3 experiment or
held-out scalar revision is triggered.

## 30 September: frozen A2 factor ablations complete

Run ablations-a2-20260930T102233573699 evaluates the predeclared seven removals/controls
against A2 on all 339 unique confirmation sources. The five cells are clean
(seed 13), noise at 0 dB (seeds 13/37/73), and severe Gaussian blur (seed 13).
All scalars remain frozen. The anchor, analytically inactive outer-clip removal,
and matched static arm copy existing parent outputs exactly. All 80 trial files,
30 copied-control files, 1,695 original segment identities, 35,921 verifier
interval references and 37,616 distinct caches pass the artifact gate. No
completed inference was rerun. Current interval digests cannot recover missing
original interval-writer hashes.

The report averages noise realizations within each video, then weights these
three diagnostic families equally. It is not the main eight-family robustness
endpoint. Removal/control minus A2, original Type@segment percentage points:

| Removed factor / control | Type difference (pp) | Pointwise 95% interval |
| --- | ---: | --- |
| without_uncertainty | +0.03952 | [-0.30192, +0.39077] |
| without_agreement | -0.00415 | [-0.01036, +0.00029] |
| visual_similarity | -0.00325 | [-0.00885, +0.00000] |
| without_temporal_similarity | +0.10783 | [-0.02958, +0.25091] |
| one_step_evidence | +0.07962 | [-0.05906, +0.22671] |
| without_outer_threshold_clip | +0.00000 | [+0.00000, +0.00000] |
| matched_static_threshold | +0.07628 | [-0.14175, +0.30700] |

All seven intervals include zero. The A2 anchor mean is 46.61772; the static
control is 46.69400. These pointwise paired-video percentile intervals use
2,000 resamples and seed 42. They neither establish equivalence nor support
retaining the complete gate complexity. The confirmation population was already
used by other frozen analyses; this is mechanistic evidence, not another
independent replication. No extra A3 block, scalar change or ablation-winner
promotion follows.

The agreement and combined-similarity factors have very sparse observable
effects after verification: removing agreement changes seven joint bins across
five clip/cell instances, while visual-only similarity changes sixteen bins
across seven instances. All are in the three noise realizations. Both factors
leave every clean/blur joint output and all audio/visual outputs identical.
These are clip/cell counts, not counts of unique source videos, and do not show
that the gates or internal thresholds are universally identical.

Secondary differences cut in different directions. Removing temporal similarity
improves blur Type by +0.28427 pp [0.08783, 0.53103], while removing uncertainty
reduces the reduced-family visual segment F1 by -0.55558 pp
[-1.17451, -0.03062]. These are descriptive pointwise results among many
comparisons; they do not replace the unresolved reduced Type endpoint or the
negative independent-test A2 contrasts. The one-step arm sets eta=1 but still
reads the previous state; it does not use the current update for the current
decision. The outer-clip identity is structural, not empirical evidence of
safety under other settings.

All 135,600 original per-clip metric values and 40,680 per-clip/head error-count
rows reconstruct exactly from saved predictions; both figures were inspected
and two PDFs saved. A missing Path import in the first audit helper caused an
early reader failure; original log/source retained, corrected gate passed,
and no experiment artifact changed.

Evidence: [review](../results/processed/a2-ablation-review-20260930.json),
[complete table](../results/tables/ablations-a2-20260930T102233573699-summary.md),
[Type panels](../results/figures/ablations/ablations-a2-20260930T102233573699-type.png),
[per-head panels](../results/figures/ablations/ablations-a2-20260930T102233573699-heads.png).
Historical A0-release/A0-fixed test reproduction and final synthesis/archive
remain required.
