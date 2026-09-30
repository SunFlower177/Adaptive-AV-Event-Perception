# Research report - IN PROGRESS

Updated 30 September 2026 after complete independent test review. This is
not a completed thesis or a positive-method claim. A1's primary benefit remains
unresolved; A2/A3 show deficits against their specified comparators, and cached
A5 underperforms A4. The fixed failure analysis is executing. Raw continuous
streams, transfer, mechanism and required ablation studies remain pending.

## Reproduction and evidence status

The original supplied source is preserved on upstream-snapshot. Research changes
are isolated on research/reliability-causal-av2a. Nine audited original core files
match the official implementation; the supplied snapshot is not described as an
exact byte copy of every official repository file. The pinned CLIP/CLAP environment
works on the RTX 5070 Ti. The experiment environment remains pinned. Optional
PDF readers were installed only into .tools/pdf-review for source inspection;
they are absent from the experiment interpreter's normal import path.

The latest full suite passed 128 tests with 16 dependency warnings in 13.26 seconds
(results/logs/annotation-eligibility-tests-20260925.log). Raw A4/A5
future-suffix checks passed at 2, 4 and 8 seconds, including changed future
availability, with earlier outputs bitwise identical. Hardware pilots, corruption
smokes and LanguageBind CPU inference are implementation evidence, not efficacy.

The suffix test used one development clip and the default A4/A5 scalars.
A source review against its verified archive found only subsequent offline
frame-score storage and candidate-relative verification changes; the causal
encoder/state path remains unchanged. This does not turn the finite test into
an exhaustive guarantee or a frozen continuous-stream performance measurement.
Its legacy output hashes were not recorded originally; the current catalog
does not remove that limitation. See
[the causality evidence review](../results/processed/causality-evidence-review-20260928.json).

LLP has 166 development, 340 confirmation and 950 test clips, with 34/109/250
unavailable declared IDs and no replacements. AVE has all 402 canonical test clips.
All 25 LLP weak-label classes are represented, which does not establish
representative availability. Duration and source-disjoint sensitivity populations
were frozen before held-out evaluation.

Checkpoint 731625a and tag phase-checkpoint-2026-09-24 are preserved. The exact
resume procedure retained the old 270 trials (540 files) byte-identically and
reused the original 830 feature caches. The completed baseline sweep contains
1,512 trial-cell results; the component sweep contains 2,044. Global integrity
passes 80 terminal records and 9,816 child files at the completed-confirmation
audit, before the current test began. Sixty-six legacy records lack original
output hashes and retain that provenance limitation. Current test progress is
checked separately without inspecting partial quality values.

## Development comparison

The baseline family-balanced search gives both normalization protocols the same
27 scalar combinations. Both select alpha=0.45, tau1=0.65, tau2=0.85.
Full-vocabulary and candidate-relative scores are 43.92108 and 43.37938;
candidate minus full is -0.54170 pp, paired 95% interval [-2.04181, 0.98694].
There is no resolved overall normalization advantage. Full-vocabulary coordinates
remain primary as predeclared; the tuned candidate-relative control is retained.

The complete component search used 70 new settings plus three copied baseline
controls across 28 cells. All 4,648 segment records were exact cache hits; only
new verifier intervals required encoding. The following values use the settings
selected by the eight-family objective, including clean:

| Method/control | Family mean | Clean | Selected trial |
| --- | ---: | ---: | --- |
| A0-default | 26.89913 | 30.44216 | A0-default |
| A0-segment | 43.92108 | 51.18275 | A0-selected |
| A1 | 43.93247 | 50.96908 | A1-b0.50 |
| A2 | 43.38940 | 50.68543 | A2-e0.50-d0.10 |
| A3 | 43.45238 | 50.72595 | A3-b0.50-e0.10-d0.05 |
| control_audio_only | 39.17099 | 45.75918 | control_audio_only |
| control_hard_selection | 43.41346 | 50.86891 | control_hard_selection |
| control_safeguarded_bbse | 43.92382 | 51.24494 | control_safeguarded_bbse |
| control_static_threshold | 43.31788 | 50.45296 | static-a0.45-t0.65-r0.85 |
| control_visual_only | 40.96225 | 46.88991 | control_visual_only |
| engineering_candidate_normalization | 43.37938 | 51.31936 | A0-candidate |


These are development estimates with selection uncertainty excluded. A1 minus
A0 is +0.01139 pp [-0.04681, 0.07027], while clean changes by -0.21368 pp.
A2 minus A0 is -0.53168 [-0.87346, -0.21830]; versus safeguarded feedback it is
-0.53442 [-0.82094, -0.26854]. A2 minus tuned static thresholds is +0.07152
[-0.10224, 0.23743]. A3 minus its development-selected comparator A1 is
-0.48009 [-0.87144, -0.12310]. Intervals here are exploratory and pointwise.

Freeze A1 beta=0.5; A2 eta=0.5, Delta=0.1; A3 beta=0.5, eta=0.1, Delta=0.05.
No grid expansion or optional method revision follows this negative development
comparison. No held-out result selected a parameter. The frozen settings are in
configs/frozen/components.json; supported_method remains null. A complete table,
contrasts, matched factorial and PNG/PDF figure are in results/processed/selection/,
results/tables/ and results/figures/ under the component run ID.

A4's nine-setting development search selected alpha=0.45, tau1=0.85,
family mean 33.52373 and clean 40.14530. A5 inherits these base scalars and
offline A3's beta/eta/Delta without another search. Frozen cached-prefix A5
replay now gives family mean 31.34645 and clean 37.61415: A5 minus A4 is
-2.17728 pp, paired 95% interval [-2.77902, -1.58161], on development only. The offline/causal difference
also changes candidate/verification policies and must not be called an isolated
cost of future information.

## Mechanism and failure findings

The 100-clip default-scalar oracle-candidate raw-burst diagnostic measures
persistent history effects, but does not establish deployment benefit.
A CPU reanalysis found bounded and static detectors differ on only 6 of 10,760
clean candidate-class bins. Their conditional F1 differs by 0.01583 pp with an
interval crossing zero. Reduced drift alone therefore does not show useful
adaptation. Static thresholds remain a serious competing explanation.

For noise, current scores recover at bin 5 while the previous audio embedding
still differs; persistent-state analysis starts at bin 6. Blur uses bin 5.
Bounded state changes fewer future decisions than original feedback, while its
matched static suffix-accuracy comparison remains inconclusive. Earlier
input-carryover analyses and all original trajectories remain preserved.

A selected-A0 clean detection-stage audit partitions 336 missed joint bins into
7 candidate exclusions, 35 threshold misses and 294 verification removals.
Verification also removes 6,435 false-positive joint bins. This is a
precision-recall tradeoff, not proof that removing verification improves F1.
Clean/noise/blur failure plots reproducibly select worst absolute joint cases;
shared failures are not evidence of the largest corruption-induced decline.

Two proposed implementation explanations were not supported. Maximal binary
events at IoU >= 0.5 force one-to-one matching, so lack of an explicit assignment
solver does not change LLP counts in that representation. Candidate-relative
sample normalization imposes a cardinality-dependent score ceiling, but every
observed nonempty candidate set has at least five classes: neither tested
threshold setting is geometrically unreachable. Zero of 27,888 audited
head/clip/cell/setting rows exhibits that ceiling failure. These negative audits
are in event_matching_audit.md and normalization_geometry.md.

Original BBSE already uses ridge regularization and a linear solve. The concern
is whether changing, self-predicted multilabel history satisfies its statistical
assumptions, not an alleged unregularized inverse. Confidence scores are
uncalibrated decisiveness proxies; own-modality correctness and usefulness for
joint-event prediction are different targets.


A saved-feature stratum audit further rules out a purely background-driven
score-error improvement: A1 improves the equal-eligible-clip squared-score
error on both joint-positive and joint-negative targets in all 27 nontrivial
development cells; known audio absence is identical. This exploratory surrogate
result does not reverse the negative/inconclusive final event-metric findings.
See failure_analysis.md and the generated reliability-strata figure.


The selected-A2 stage-1 audit likewise distinguishes small typical activity
from exact equivalence to static thresholds. The clean joint median absolute
threshold shift is 0.000388, with maximum 0.077744. Its 27 changed
pre-verification joint bins include two gained true positives, twenty added
false positives and five removed false positives. Full saved outputs, not these
intermediate counts, determine the task comparison.

## Remaining P0 work and claims

The 339-clip offline and cached causal confirmation matrices and their reports
are complete; do not rerun them. The 947-clip offline/cached-causal test and
its full report/integrity block and fixed CPU failure review are complete.
Complete raw continuous integration and
the eight-run confirmation protocol, latency/recovery, AVE transfer,
representative LanguageBind, the frozen mechanism study, required ablations,
and historical A0-release/A0-fixed test reproduction. Add those complete sources
to final statistics and failure analyses without replacing the retained
confirmation findings. The [completion evidence map](completion_evidence.md)
tracks every numbered goal criterion and its remaining proof obligations.

Update the final hypothesis audit from complete held-out comparisons; prefer the
simplest supported method, including the existing baseline if the extensions fail.
A1, A2, A3 and A5 are not currently supported research improvements. Streaming
feasibility is unresolved beyond implementation checks. LLP/AVE supplied
vocabularies do not establish unseen-pretraining-category generalization;
synthetic 100-second sequences do not establish natural long-video performance.

The deadline remains 31 October 2026. OV-AVEBench and other P2 additions remain
deferred. Method/Experiments drafts and the provisional novelty audit make no
first-of-kind or publication claim. Final handoff must preserve source/config
bytes, raw run archives, caches and input identities; Git newline conversion
means the commit alone is insufficient for historical byte-identity checks.
See reproducibility.md for commands and goal_objective.md for all completion gates.

## Paired failure trace update

A1's proxy improves descriptive score error but changes only five clean clips'
final joint outputs, with five lost true-positive bins and ten new false-positive
bins. Audio and visual predictions remain identical to A0 across the entire
development grid. A2 stays close to the tuned static detector; no resolved task
benefit over that control follows.

Selected-case reconstruction finds all-rejected-verifier fallback ranking changes.
A1's extra one-second car interval outranks an unchanged true cheering proposal,
removing five true-positive bins. A2's selected vacuum-cleaner loss and helicopter
gain similarly pass through fallback. All cached traces reproduce saved outputs
exactly. Across all 166 clean development clips, joint fallback occurs in 45
clips for A0/A1/A2/static and 44 for A3. This motivates reporting the full pipeline,
not claiming that the verifier should be removed. See failure_analysis.md and
the generated verification-mode table and paired-case figures.

## Annotation eligibility amendment before held-out scores

The first confirmation attempt failed on a reversed supplied audio interval
after encoding the clean inputs; no completed cell or inspected held-out score
existed at that failure. The uniform existing annotation rule was then enforced:
exclude clips containing any interval outside 0 <= onset < offset <= 10.
Keep raw labels and available-media manifests unchanged. No inferred relabeling,
clip replacement, hyperparameter change or metric change is made.

Media availability remains 166/340/950 for LLP; research scoring eligibility is
166/339/947. The excluded confirmation clip is 8DF2PxdT5tE_390_400.
Test exclusions are Baue01N86wE_10_20, CaC2xvdLC34_250_260 and
Gg3pK71kApY_30_40. All four are audio-annotation defects; AVE remains 402.
The released evaluator's empty-slice treatment is disclosed as a historical
convention, not used to invent intended ground truth.

Duration-qualified eligible populations are 157/330/922. Original stream groups
are kept intact only if every member is eligible, leaving 15/32/88 groups
(150/320/880 clips), with no regrouping. Main continuous confirmation therefore
uses 32 groups. Derived mechanism/ablation protocols retain all other rules.
The failed run and its 340 segment/10,258 interval caches are preserved; the
new run reuses compatible arrays. See annotation_eligibility-20260925.json and
the latest decision-log entry for exact identities and commands.

## Generated primary-comparison table

The [primary-evidence table](../results/tables/primary-evidence.md) is generated
directly from complete saved development and confirmation reports by
research/report_primary_evidence.py. It presents the five offline primary
contrasts and separate A5-minus-A4 contrast with clean-performance tradeoffs.
No held-out result is included while its matrix is incomplete. Future complete
reports can be added explicitly without re-running inference. Source/run hashes
and full-precision CSV values accompany the table.

A resolved interval sign is only one part of the research decision. Intervals
containing zero do not prove equivalence or noninferiority. In particular,
structural boundedness, proxy-score improvements or uncertain clean harm alone
cannot establish that an adaptive method is preferable. Mechanism, static
controls, frozen transfer and the required streaming evidence remain necessary.

## Strong-label availability sensitivity

A further annotation-only comparison reports class-specific prevalence shifts
between declared and acquired eligible populations, alongside event occupancy
and duration. See the [generated table](../results/tables/llp-strong-availability.md).
This documents a limitation of accessible-media evaluation, not an estimate of
the missing videos' model performance. It introduces no new exclusion, replacement,
weighting or test-based model choice.

## Generated paired-effect figures

The [primary-evidence table](../results/tables/primary-evidence.md) now links
PNG and vector PDF figures for each complete source report. They show primary
family-mean effects alongside clean tradeoffs, retain the reported interval
types, and label development selection uncertainty. The current exports include
completed development and confirmation reports and were visually checked.
The independent test now has a separate dated evidence table and figures below;
transfer sources remain pending.

## Held-out confirmation completed on 28 September

The frozen offline matrix (matrix-llp-confirmation-20260928T024627560649) completed all 28 cells and
11 groups on 339 annotation-eligible clips. Its 308 trial-cell
results, 616 indexed trial files, final outputs and source archive passed
identity checks before interpreting scores. The dependent cached causal
matrix (matrix-causal-confirmation-20260928T072631160958) also completed all 28 cells on the same population.

The following values are generated from the saved report, in Type@segment F1
percentage points. The five offline intervals have approximate simultaneous
coverage; clean intervals remain pointwise and are available in the
[generated primary evidence table](../results/tables/primary-evidence.md).

| Candidate minus reference | Family mean change (pp) | Simultaneous 95% interval | Clean change (pp) |
| --- | ---: | --- | ---: |
| A1 minus A0-segment | +0.00015 | [-0.07604, 0.07634] | +0.01452 |
| A2 minus A0-segment | -0.17335 | [-0.55334, 0.20664] | -0.02752 |
| A2 minus control_static_threshold | -0.03851 | [-0.26177, 0.18476] | -0.12890 |
| A2 minus control_safeguarded_bbse | -0.17660 | [-0.53569, 0.18250] | -0.19810 |
| A3 minus A1 | -0.12016 | [-0.54569, 0.30536] | +0.03787 |

All five primary offline intervals include zero. These data do not establish
A1/A2/A3 superiority. They also do not establish equivalence or noninferiority.
A1 has a near-zero aggregate estimate; A2 and A3 have negative estimates whose
signs remain unresolved in this confirmation sample. All corresponding clean
pointwise intervals include zero. The 330-clip predeclared duration
sensitivity leaves every primary sign unresolved. Shift-interior average-type
contrasts also have pointwise intervals including zero; do not promote a
selected modality-specific contrast over the declared primary question.

Cached causal A5 minus A4 is -2.07652 pp
[-2.46642, -1.70477] for the family
mean and -2.14646 pp
[-2.78110, -1.53800] on clean clips.
These are paired pointwise 95% intervals for the separate causal comparison.
A4 is currently the supported accuracy choice between these two arms.
Cached-prefix results do not measure live latency or continuous recovery.

The A1 score-stratum audit uses saved features and unchanged settings.
In all 27 nontrivial cells, both joint-positive and joint-negative
equal-eligible-clip squared-score differences favor dynamic fusion with
pointwise intervals below zero. Known unavailable audio gives identical
scores. This rejects a purely background-only account of the surrogate
improvement, but does not demonstrate calibrated probabilities or detector
efficacy. Candidate filtering and verification are absent from this diagnostic.

Decision: no innovation is promoted, no scalar or population is changed, and
the permitted method revision remains unused. The independent frozen test
replication proceeds for all groups irrespective of the confirmation direction.
Transfer, continuous streams, mechanism controls and ablations remain required.

Sources: [offline report](../results/processed/evaluation/matrix-llp-confirmation-20260928T024627560649.json),
[causal report](../results/processed/evaluation/matrix-causal-confirmation-20260928T072631160958.json), and
[score-stratum diagnostic](../results/processed/reliability/matrix-llp-confirmation-20260928T024627560649-trial-A1-strata.json).

## 28 September: completed confirmation failure audit

The [generated saved-output summary](../results/tables/confirmation-failure-evidence-20260928.md)
reports exact paired changes, selected gains/losses, clean stage attribution
and both original and pooled metrics. A1 changes only 9 clean joint-head clips;
A2 versus matched static thresholds changes 10. Exact cached traces demonstrate
that proposal-boundary changes can alter interval scores and fallback choices,
with both improvements and declines. Verification removes many false positives
alongside true positives, so these findings do not justify deleting it.

A5's clean pooled segment F1 improves in all heads, while the original
video-averaged segment metric and pooled event F1 decrease. This is an
aggregation/precision-recall tradeoff; the frozen primary outcome and current
A4 preference remain unchanged. Supplemental metrics have no new intervals.
Selected examples are post-hoc illustrations, not prevalence estimates.
See failure_analysis.md for exact counts, scores, intervals and limitations.

A metadata erratum corrects the claim that pooled F1 was stored inside each
matrix cell. It is stored only by separate count diagnostics. Original report
bytes/hashes and all numbers are preserved:
[erratum](../results/processed/reporting-errata-20260928.json).
No new method revision, held-out tuning or experiment rerun occurred.

## Literature protocol qualification, 28 September

The targeted primary-source review now resolves two outstanding online
label-shift fitting procedures and AVReCAP's revised version/venue.
See literature_review.md for training requirements, data access, temporal
granularity and review limits. These comparisons constrain the provisional
contribution statement; they do not establish a novelty or efficacy claim.
All frozen settings and outstanding P0 experiments remain unchanged.


## Independent frozen test completed on 30 September

The complete 947-clip offline test contains 28 cells, 11 groups and 308
trial-cell results. Matched cached A4/A5 evaluation contains 28 cells and
56 trial-cell results on the same clips. The full 11-stage driver finished
before test quality review. Global integrity passed 84 terminal records and
11,194 indexed child files with no errors or unmanifested runs. All 26,516
causal feature identities match the offline parent; causal replay performed
no encoder inference. These are accuracy results, not live-latency measurements.

The five offline family-mean intervals are the predeclared approximate
simultaneous 95% intervals from 2,000 paired video-bootstrap draws (seed 42).
The separate A5-minus-A4 interval and all clean intervals are pointwise.
The family mean averages the declared eight condition families, including
clean, with the existing seed aggregation. No scalar or comparison was changed.

| Candidate minus reference | Family mean effect [95% interval], pp | Clean effect [95% pointwise interval], pp |
| --- | ---: | ---: |
| A1 minus A0-segment | -0.01610 [-0.04746, +0.01525] | +0.05733 [-0.01077, +0.15218] |
| A2 minus A0-segment | -0.30128 [-0.51326, -0.08930] | -0.13086 [-0.45408, +0.19074] |
| A2 minus control_static_threshold | +0.02895 [-0.07401, +0.13190] | -0.00178 [-0.14556, +0.16236] |
| A2 minus control_safeguarded_bbse | -0.30967 [-0.49992, -0.11943] | -0.20003 [-0.48665, +0.08626] |
| A3 minus A1 | -0.30870 [-0.54059, -0.07681] | -0.12365 [-0.46053, +0.21537] |
| A5 minus A4 | -2.13184 [-2.39394, -1.89458] | -2.22221 [-2.61920, -1.84438] |

A1's primary effect remains unresolved. A2 has a resolved deficit against
A0-segment and safeguarded BBSE, but no resolved difference from matched
static thresholds. A3 has a resolved deficit against its predeclared A1
comparator. Cached A5 again has a resolved deficit against A4, including clean.
There is no supported innovation to promote; intervals containing zero do not
establish equivalence or noninferiority. Keep the frozen settings and A4
accuracy preference, and retain the remaining P0 studies.

The 922-clip duration sensitivity preserves all five primary interval signs.
Shift-interior Type@segment contrasts remain unresolved for A1/A2/A3.
Some secondary shift metrics move in opposite directions: A2's joint segment
score improves while audio and event metrics decline. Those pointwise findings
do not override the primary family comparison.

A1's dynamic-minus-static squared-score proxy is lower in all 27 nontrivial
cells, with pointwise intervals below zero; known audio absence is identical.
These uncalibrated score diagnostics do not establish calibrated uncertainty
or a detection gain. Full head/segment/event results and controls remain in
the source CSVs. Absolute primary scores are:

| Method/control | Family mean Type@segment F1 | Clean Type@segment F1 |
| --- | ---: | ---: |
| A0-default | 27.77555 | 32.31608 |
| A0-segment | 43.96748 | 50.87828 |
| A1 | 43.95138 | 50.93561 |
| A2 | 43.66620 | 50.74743 |
| A3 | 43.64268 | 50.81196 |
| control_audio_only | 39.13480 | 45.43446 |
| control_hard_selection | 43.33548 | 50.34949 |
| control_safeguarded_bbse | 43.97587 | 50.94745 |
| control_static_threshold | 43.63725 | 50.74921 |
| control_visual_only | 41.67209 | 47.94436 |
| engineering_candidate_normalization | 42.70522 | 49.96967 |
| A4 | 35.02410 | 42.20830 |
| A5 | 32.89227 | 39.98609 |

Sources: [test primary table](../results/tables/primary-evidence-test-20260930.md),
[offline all-metric scores](../results/tables/matrix-llp-test-20260929T231354821493-scores.csv),
[causal all-metric scores](../results/tables/matrix-causal-test-20260930T050419445614-scores.csv),
and [hashed test review](../results/processed/test-review-20260930.json).
All four new primary/robustness PNGs were checked; PDFs are retained. The
earlier development/confirmation summary and 33 indexed confirmation artifacts
remain byte-identical. A named-output option prevents overwriting that history.

The fixed saved-output failure protocol subsequently completed; its review is
recorded below.
Raw continuous latency/recovery, AVE, representative LanguageBind, the frozen
mechanism study, required ablations and historical baseline reproduction still
remain. These negative and unresolved results do not shrink those obligations.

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
