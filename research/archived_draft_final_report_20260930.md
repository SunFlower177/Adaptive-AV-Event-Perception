# Research report - IN PROGRESS

Updated 30 September 2026 after independent LLP test, raw streaming,
required stream controls, AVE and representative LanguageBind transfer review. This is not a completed thesis. Offline A1
remains unresolved, A2/A3 show specified deficits, and cached A5 trails A4.
On synthetic continuous streams A5 improves over A4, but fixed thresholds
retain most of that gain and A5 misses more events. The incremental bounded
adaptation benefit is unresolved. The frozen mechanism diagnostic supports
lower state sensitivity but does not establish incremental conditional accuracy
over static thresholds. No universal method promotion follows.
AVE and LanguageBind do not establish a primary transfer improvement. The registered offline A2 ablation is also complete and does not support
retaining every gate. Historical reproduction and final reporting/archive remain pending.

## Reproduction and evidence status

The original supplied source is preserved on upstream-snapshot. Research changes
are isolated on research/reliability-causal-av2a. Nine audited original core files
match the official implementation; the supplied snapshot is not described as an
exact byte copy of every official repository file. The pinned CLIP/CLAP environment
works on the RTX 5070 Ti. The experiment environment remains pinned. Optional
PDF readers were installed only into .tools/pdf-review for source inspection;
they are absent from the experiment interpreter's normal import path.

The latest full suite passed 156 tests with 16 dependency warnings in
20.60 seconds in a freshly rebuilt isolated package environment
(results/logs/environment-rebuild-fresh-tests-20260930.log). All 101 packages,
CLIP VCS/tokenizer and thirteen CPU imports match the original environment.
The first import-helper cache-policy defect and corrected offline checks are
documented in results/processed/environment-rebuild-review-20260930.json.
Same-host package recreation does not substitute for relocated archive testing.
CUDA was hidden in the test child process; compatibility preprocessing tests
stub the neural network. This includes the prefix/reporting and new historical
provenance tests. The separate real-GPU sharing smoke passed before recovery. Raw A4/A5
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
passes 104 terminal records and 11,786 child files after complete AVE transfer. Sixty-six legacy records lack original
output hashes and retain that provenance limitation. The LLP and AVE complete-block quality gates were honored; both reviews
retain unresolved and negative findings.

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

The [thesis evidence-and-scope assessment](thesis_experiments.md#evidence-and-scope-at-this-draft)
separates current task evidence, structural properties, deployment differences
and still-required studies. LanguageBind now contributes complete reviewed evidence;
the earlier partial clean-row audit exposure is explicitly disclosed.


The 339-clip offline/cached-causal confirmation and 947-clip independent test
blocks are complete and preserved. Raw streaming confirmation, its six required
controls, latency/recovery review and frozen-prefix audit are also complete.
AVE transfer and its saved-output failure review are complete. Remaining P0
work is required
offline ablations, historical A0-release/A0-fixed test
reproduction, representative remaining failure cases and final reporting/archive.
The [completion evidence map](completion_evidence.md) tracks all obligations.

No offline extension is promoted by the current primary evidence. A5 improves
over A4 on the declared synthetic continuous streams, while its incremental
bounded-adaptation benefit over static thresholds remains unresolved. Lower
false positives come with more event misses. Preserve these distinctions and
prefer the simplest supported explanation. Supplied LLP/AVE vocabularies do not
establish unseen-pretraining-category generalization; synthetic 100-second
sequences and prerecorded timing do not establish natural long-video or live
camera performance.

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
The independent test and AVE transfer have separate dated evidence tables
and reviewed figures below. The completed LanguageBind extension is reported below.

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
aggregation/precision-recall tradeoff; the frozen primary outcome and isolated-clip
A4 accuracy preference remain unchanged. Supplemental metrics have no new intervals.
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
The separate raw continuous and AVE blocks are complete and reported below.
Representative LanguageBind, the frozen mechanism study, required offline
ablations and historical baseline reproduction remain. The negative and
unresolved test results do not shrink those obligations.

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
The subsequent raw continuous block is reported in the next section; it is a separate deployment setting.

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
At the streaming review, global integrity verified 103 terminal records and 11,714 child files without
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
publication claim follows this block. AVE transfer is complete below.
Representative LanguageBind, the frozen mechanism experiment, required offline
ablations, historical baseline reproduction and final reporting/archive remain P0.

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

## 30 September: literature scope refreshed

The primary-source refresh adds five relevant 2026 papers, including a close
precedent for negative quality-fusion diagnostics. Version, venue, training and
access qualifications are in [literature_review.md](literature_review.md) and
[the source-indexed review](../results/processed/literature-review-20260930.json).
The [novelty matrix](novelty_matrix.md) now limits both algorithmic and negative
finding claims accordingly. An unchanged aggregate score is distinguished from
unchanged decisions. No permutation experiment, method revision, additional
benchmark or superiority claim is introduced by this review.

## 30 September: frozen AVE transfer

The complete 402-clip representative AVE transfer is reviewed. Run
matrix-ave-test-20260930T063934423413 contains eleven groups across clean,
environmental noise at 0 dB and severe Gaussian blur (seed 13), with all LLP
development scalars transferred unchanged. The declared 394-clip source-disjoint
sensitivity uses saved predictions, excluding eight overlapping source IDs.
No AVE outcome selected a setting.

The primary endpoint is canonical joint segment accuracy, equally averaged
over the three condition families within each video. Approximate simultaneous
95% paired-video intervals cover the five declared contrasts (2,000 bootstrap
samples, seed 42). Effects in percentage points are:

| Candidate minus reference | Family mean effect [simultaneous 95% interval] |
| --- | ---: |
| A1 minus A0-segment | -0.2405 [-0.6969, +0.2160] |
| A2 minus A0-segment | -0.5721 [-1.3350, +0.1907] |
| A2 minus static threshold | -0.0083 [-0.2944, +0.2778] |
| A2 minus safeguarded BBSE | -0.3648 [-1.0565, +0.3268] |
| A3 minus A1 | -0.3731 [-1.0796, +0.3333] |

Every point estimate is negative and every interval includes zero. The
394-clip sensitivity preserves those signs and unresolved intervals. This
does not establish improvement, equivalence, or a resolved primary deficit.
The favorable raw continuous A5 contrast concerns a different deployment
setting and does not change this transfer conclusion.

Clean canonical joint accuracy is 69.3532 / 69.1542 / 69.2786 / 69.0299%
for A0-segment / A1 / A2 / A3. Their three-family means are
64.4610 / 64.2206 / 63.8889 / 63.8474%. Complete audio, visual and joint
segment/event metrics are retained in the generated tables. AVE annotates
joint events: its audio/video-head scores are not full unimodal evaluations.
These three conditions do not establish full-matrix robustness or genuinely
unseen-category generalization.

For clean A0-segment, canonical accuracy is 69.3532%, versus 68.7811% under
the historical first-event convention. Twenty-three clips have different
accuracies, with maximum absolute difference 100 pp. This discrepancy combines
target and decoding changes; it is not an isolated normalization or annotation
effect and is not exact published-number reproduction.

[Generated primary evidence](../results/tables/primary-evidence-ave-20260930.md),
[complete review](../results/processed/ave-review-20260930.json) and
[canonical diagnostics](../results/processed/failures/matrix-ave-test-20260930T063934423413-canonical-diagnostics.json)
link the claims to saved reports. All 39,798 head-level metric records reconstruct
exactly; seven PNGs were visually checked and seven corresponding PDFs saved.
No method is promoted and no conditional extra A3 ablation is triggered.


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
