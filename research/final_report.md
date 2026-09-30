# Research report: AV2A reliability and causal evaluation

Scientific findings consolidated 30 September 2026. All currently required
inference blocks are complete and reviewed. The reproduction guide and
completion evidence map separately record the archival handoff status.

The frozen evidence does not justify promoting the proposed offline fusion,
bounded thresholding or combined method. Bounded updates reduce sensitivity to
history interventions, but this does not establish an accuracy benefit over
static thresholds. A5 improves the declared synthetic continuous-stream
endpoint over A4 while losing on isolated clips; static controls explain most
of the continuous gain, and event misses increase. These distinctions define
the thesis outcome.

## Study design and artifacts

The main backbone is frozen CLIP ViT-B/32 plus CLAP. A0-release preserves the
historical parser/export, A0-fixed corrects audio export, and A0-segment is the
matched-input reference for A1 reliability fusion, A2 bounded evidence updates
and A3. A4/A5 remove full-video candidates and retrospective verification.
The [Method chapter](thesis_method.md) gives equations, update order, bounds and
causal information access. The [Experiments chapter](thesis_experiments.md)
specifies populations, corruption/label rules, controls and inference units.

| Dataset/split | Acquired clips | Annotation-valid evaluation | Role |
| --- | ---: | ---: | --- |
| LLP development | 166 | 166 | Declared scalar selection |
| LLP confirmation | 340 | 339 | Frozen comparisons and mechanism/stream diagnostics |
| LLP test | 950 | 947 | Independent frozen main evaluation |
| AVE test | 402 | 402 | Representative transfer without tuning |

The compact LLP grid contains 14 conditions/28 cells over eight families.
Stochastic degradations use three fixed realizations. Baseline and component
searches finish before held-out review, and all matched offline A0-segment/A1/A2/A3 arms share the declared
segment inputs and event decoder. The generated
[parameter table](../results/tables/frozen-method-settings.md) records frozen
choices. The [consolidated evidence](../results/tables/final-evidence-20260930.md)
retains all 18 held-out contrasts, 18 continuous contrasts, seven A2 factor
contrasts and 30 historical engineering contrasts.

## Matched offline detection

All 28 cells are complete on 339 confirmation sources and 947 independent test
sources. Methods and comparators were frozen using 166 development clips.
Every one of the five simultaneous confirmation intervals contains zero.
The independent-test primary effects are:

| Frozen contrast | Eight-family Type difference and 95% interval (pp) |
| --- | --- |
| A1 - A0-segment | -0.01610 [-0.04746, +0.01525] |
| A2 - A0-segment | -0.30128 [-0.51326, -0.08930] |
| A2 - control_static_threshold | +0.02895 [-0.07401, +0.13190] |
| A2 - control_safeguarded_bbse | -0.30967 [-0.49992, -0.11943] |
| A3 - A1 | -0.30870 [-0.54059, -0.07681] |

The primary endpoint is original Type@segment F1, averaged equally over eight
families after realization/condition averaging within video. The five intervals
have approximate simultaneous 95% coverage within this comparison family.
Clean and secondary intervals remain pointwise. The complete clean, per-head,
event-level, severity and duration-sensitivity results are retained in the
[source-indexed table](../results/tables/final-evidence-20260930.md) and
[test review](../results/processed/test-review-20260930.json).

A1 does not establish an offline gain; its small zero-containing interval is
not an equivalence result. A2 is lower than original and safeguarded feedback
on the declared primary endpoint, while its static-threshold comparison is
unresolved. A3 is lower than its development-selected individual comparator,
A1. These configuration comparisons do not isolate each scalar because A3 has
different selected state parameters. The predeclared conditional extra A3
factor study is not triggered. The 922-clip strict-duration sensitivity
preserves all five primary effect signs. No frozen predictive setting or primary metric was changed
after reviewing confirmation/test.

![Frozen offline comparisons](../results/figures/final-evidence-20260930-offline.png)

The figure preserves each study's metric, population, family scope and interval
coverage. Its axes do not define one pooled cross-dataset performance scale.

## Transfer confirmation

AVE evaluates all 402 canonical test sources without scalar retuning on three
representative families: clean, 0 dB noise and severe blur. Its primary metric
is joint canonical one-second accuracy, not LLP Type F1.

| Frozen AVE contrast | Three-family accuracy difference and 95% interval (pp) |
| --- | --- |
| A1 - A0-segment | -0.24046 [-0.69694, +0.21601] |
| A2 - A0-segment | -0.57214 [-1.33499, +0.19071] |
| A2 - control_static_threshold | -0.00829 [-0.29440, +0.27782] |
| A2 - control_safeguarded_bbse | -0.36484 [-1.05652, +0.32683] |
| A3 - A1 | -0.37313 [-1.07961, +0.33334] |

All five AVE primary point estimates are negative and their intervals contain
zero. Neither improvement, equivalence nor a resolved primary deficit follows.
The 394-source sensitivity excluding known LLP source overlap leads to the
same qualitative assessment. Modality heads evaluated against AVE joint
targets do not establish audio-only or visual-only localization accuracy.
The historical first-event convention is a separate target/decoder comparison;
it differs on 23 clean clips and cannot isolate one normalization change.
[AVE review](../results/processed/ave-review-20260930.json).

Representative LanguageBind confirmation transfers the frozen A0/A1 settings
to the same 339 LLP confirmation sources and three families. A1 minus A0 is
+0.03369 [-0.09367, +0.16104] pp under the declared one-contrast centered bootstrap
interval. The cross-backbone result does not establish improvement.
The two-arm scope was chosen after CLIP+CLAP evidence and before LanguageBind
accuracy. During a compatibility-failure audit, two clean aggregate rows were
accidentally displayed before all three cells completed. All method/scalar,
condition and failure-selection choices predated that exposure; none changed.
The completed clean cell was reused exactly after a stateless transform-sharing
repair. This deviation and repeated-source scope prevent describing the block
as a fully withheld independent replication.
[LanguageBind review](../results/processed/languagebind-review-20260930.json).

## Strict causal and continuous evaluation

A4/A5 use only delivered observations through the current emission. They
activate names from a supplied vocabulary; they do not discover new label names.
Earlier real-encoder suffix tests and all 192 frozen continuous-prefix pairs
preserve their tested earlier observations, outputs and state when later inputs
change. This finite evidence accompanies the raw push-interface/source audit;
it is not a universal empirical proof for every possible input.
[Prefix audit](../results/processed/streaming/continuous-60adc240d77fdfeb-prefix-audit.json).

Isolated-clip causal replay favors A4: test A5 minus A4 is
-2.13184 [-2.39394, -1.89458] pp for the eight-family Type endpoint. These cached
matrices establish prediction behavior, not measured encoder latency.

Raw continuous confirmation uses 32 disjoint groups of ten complete clips,
with no state reset at splices, forward/reverse orders and three staged
corruption seeds. The staged profile is clean for 30 seconds, noisy for 30,
blurred for 30, and restored for 10. Group-level inference averages the ten
clip slices and order/seed replicates before paired bootstrap resampling.
The primary staged A5-minus-A4 contrast is +10.58842 [+9.43079, +11.96879] pp;
the clean secondary contrast is +12.79663 [+11.61604, +14.20812] pp.

The required static control gives -0.06719 [-0.15156, +0.00002] pp for static minus A5.
Its exact upper endpoint is +0.0000222683 pp: zero is included.
Removing dynamic fusion gives -0.18215 [-0.30280, -0.06034] pp under a pointwise
diagnostic interval. Thus the large A5-over-A4 gain does not establish that
bounded adaptation is needed: the static-threshold control retains most of it.
The small fusion contrast is setting-specific secondary evidence. Window and
oracle-reset controls are all retained in the
[streaming table](../results/tables/streaming-evidence-20260930.md);
favorable W4 sensitivity is not a new selected setting.

The joint missed-event fraction increases from
35.6753% to
39.6565%, while the negative-bin false-positive
rate falls from 3.9870% to
1.0688%.
These are pooled descriptive repeated-event records, not independent samples.
Conditional onset delay excludes misses and already-active events, so it cannot
by itself establish better detection. Whole-stream strict metrics and original
ten-second metrics answer different questions; neither treats synthetic splices
as naturally continuous physical events.

At the declared tolerance, the joint thresholds recover in 0/192 observed A4
pairs and 189/192 A5 pairs; joint decisions recover in 150/192 and 192/192.
Recovery means agreement with each model's clean counterfactual, not correctness.
The fully restored exogenous-input suffix has only nine bins, beginning at
zero-based bin 91, and requires three matching bins. Unrecovered cases are
right-censored. The selected A5's loose worst-case contraction bound requires
45 restored bins, which this protocol cannot certify.

Staged encoder-plus-model processing averages
23.310 ms for A4 and
23.219 ms for A5. Median per-stream p95 values are
35.091 and
34.882 ms; these are not pooled p95 estimates.
No measured processing emission exceeds one second. Observation accumulation
adds one second; camera/transport delay is unmeasured. Online array payloads
are 377,896 and
362,296 bytes.
Peak sampled RSS is 4,824,395,776 bytes for the
shared four-model process with buffers and growing logs, not per-model memory.
GPU allocated/reserved peaks are
1,070,638,592/
1,199,570,944 bytes.
The static-control replay does not profile an optimized static implementation.

The opposite isolated/continuous results concern different populations,
state-reset regimes and protocols. They cannot isolate a single cause by
cross-setting subtraction. Privileged splice resets improve A4 substantially,
supporting the importance of accumulated state within this controlled protocol.
All raw source/timing and six-control records are reviewed in the
[streaming review](../results/processed/streaming-review-20260930.json).

## Feedback interventions and required A2 factors

The frozen mechanism study uses all 339 confirmation sources, five threshold
rules, fixed clean candidates and no interval verifier. False-positive history
interventions are eligible on 339 clips; false-negative interventions on 249,
with 90 declared exclusions. Each forced label differs from the original
history label. Changing one early history entry changes subsequent original-rule
decisions by 0.79056 and
0.55422 bins per eligible clip, respectively.
Mean original conditional suffix-F1 changes are
-0.13477 and
-0.28396 percentage points.

The bounded and static rules are structurally immune to this binary-history
injection because they do not consume that input. Real noise/blur bursts
also yield less state displacement under bounded updates. None of the four
static-minus-bounded conditional damaged-suffix F1 intervals excludes zero.
Lower state sensitivity is therefore supported within the diagnostic; useful
incremental accuracy over static is not established. Absolute original-versus-
bounded conditional scores also differ at their clean operating point.
Candidate conditioning and verifier removal prevent substituting these scores
for full-detector efficacy.

Oracle clean-history restores counts/confusion/history length but retains its
own threshold, so residual raw-burst displacement is expected. Mechanism
recovery requires at least three exogenous matched suffix bins for eligibility
and identifies the first point after which agreement holds to the observed end;
that recovered portion can be shorter than three bins. This differs from the
raw-continuous three-stable-bin criterion. All 6,330 saved-trajectory effect rows
reconcile. [Mechanism review](../results/processed/frozen-mechanism-review-20260930.json).

The registered factor experiment uses five cells: clean, 0 dB noise under three
seeds, and severe blur. All 339 unique sources are retained; scalars remain frozen.
Its reduced equal-three-family Type endpoint is a diagnostic rather than the
main eight-family robustness endpoint:

| Removal/control minus A2 | Reduced three-family Type difference and pointwise 95% interval (pp) |
| --- | --- |
| without_uncertainty | +0.03952 [-0.30192, +0.39077] |
| without_agreement | -0.00415 [-0.01036, +0.00029] |
| visual_similarity | -0.00325 [-0.00885, +0.00000] |
| without_temporal_similarity | +0.10783 [-0.02958, +0.25091] |
| one_step_evidence | +0.07962 [-0.05906, +0.22671] |
| without_outer_threshold_clip | +0.00000 [+0.00000, +0.00000] |
| matched_static_threshold | +0.07628 [-0.14175, +0.30700] |

All intervals include zero. The inactive outer clipping operation is an
analytical identity and copied exactly from the anchor. Agreement removal
changes only seven final joint bins across five clip/cell instances; visual-only
combined similarity changes sixteen across seven instances, all under noise.
These are not unique-video counts or proof that internal states coincide.

Secondary effects cut in different directions: some removals help blur or audio
scores while uncertainty removal hurts visual segment F1. All head/condition
rows are reported, with pointwise coverage and no ablation-winner promotion.
The eta=1 arm still uses previous-state readout; it removes older retention,
not the update order. The full set of gates is not justified by this endpoint.
[A2 review](../results/processed/a2-ablation-review-20260930.json).

## Historical reproduction and normalization

The original parser and exact audio re-export use the same 947 annotation-valid
test sources and pinned encoders as the matched clean matrix. Original parser
random states and raw modality outputs are retained per clip. The fixed export
performs no encoder inference.

| Protocol | Audio segment F1 | Visual segment F1 | Joint segment F1 | Type@segment |
| --- | --- | --- | --- | --- |
| A0-release | 36.24185 | 48.82737 | 55.91894 | 46.99605 |
| A0-fixed | 45.40965 | 48.82737 | 55.91894 | 50.05199 |
| A0-segment | 46.85392 | 52.57719 | 53.20374 | 50.87828 |
| Candidate-relative | 44.38710 | 54.23440 | 51.28751 | 49.96967 |

Correcting audio export changes Type by +3.05593 [+2.28248, +3.79460] pp. Visual and joint
event lists remain exactly unchanged. Identical released audio/visual event
lists need not have identical F1 because their targets differ. The correction
is an engineering effect, not a contribution of A1/A2/A3.

Matched segment minus fixed historical Type is +0.82630 [-0.16386, +1.80519] pp, while
joint segment F1 changes by -2.71520 [-4.67139, -0.89362] pp. The matched pipeline is not
uniformly better. Its comparison bundles whole-video/segment inputs, decoding,
normalization and selected thresholds (.75/.75 historically, .65/.85 matched).
The shared alpha is .45. These factors cannot be isolated by this contrast.

Candidate-relative minus full-vocabulary Type is -0.90861 [-1.87239, +0.07120] pp with all
other selected settings identical. Per-head effects differ in sign. The full
ten metrics and all 30 pointwise engineering contrasts remain in the generated
table. This does not overturn the prior zero-instance audit of the hypothesized
unreachable-threshold failure: every observed nonempty candidate set was large
enough to exceed the tested thresholds.

The historical reporting protocol predates historical inference but follows
matched-test review. One parser seed is preserved; bootstrap intervals do not
measure between-seed variation. Missing media, annotation eligibility and the
modern CUDA port prevent calling this exact published-population reproduction.
All four views' 37,880 per-clip metric values reconstruct.
[Historical review](../results/processed/historical-baseline-review-20260930.json).

## Failure analysis and rejected explanations

Saved-output reconstruction links final errors to candidate exclusion, threshold
decisions and the unchanged interval verifier. The all-rejected fallback can
replace one event when a small boundary change alters interval scores. Selected
examples demonstrate this pathway; they do not measure its prevalence or prove
that deleting verification helps. Independent-test A0 joint targets include
33 candidate exclusions, 210 threshold misses and 1,704 verifier removals;
the verifier also reduces many false positives. The full precision/recall
tradeoff must remain visible.

A1 can improve an uncalibrated squared-score proxy without establishing an event
metric gain. Per-modality decisiveness, semantic agreement and usefulness for a
joint event are different targets. Legitimate audible-only events can favor
audio confidence while being wrong for a joint target. Neither entropy nor
agreement guarantees correctness.

Several initial concerns were rejected or narrowed. Original BBSE already
uses ridge regularization and a linear solve; it is not an unregularized
singular inverse. A joint-confusion normalization is legitimate under BBSE's
assumptions, which do not automatically hold for AV2A's changing multilabel
pseudo-history. At the existing binary-run/IoU convention, changing matching
alone did not improve LLP counts. The outer clipping safeguard is inactive
under every selected bounded configuration. These negative audits are part
of the result, not omitted hypotheses.

The [failure analysis](failure_analysis.md), [normalization audit](normalization_geometry.md)
and [event-matching audit](event_matching_audit.md) retain complete diagnostics,
selected cases, rejected explanations and review sources.

## Hypothesis assessment and recommended scope

| Question | Evidence-based decision |
| --- | --- |
| A1 improves matched offline robustness | Not supported on the declared LLP endpoints or representative transfer. Keep the simple fixed-fusion baseline; no equivalence claim. |
| A2 improves task accuracy through more reliable adaptation | Not supported. Specified independent-test contrasts are negative and the static contrast is unresolved. Boundedness and conditional state contraction are established properties, with reduced diagnostic sensitivity. |
| A3 adds value beyond its best component | Not supported by the frozen A3-minus-A1 test comparison. Do not promote the combination or trigger another favorable-setting search. |
| A4/A5 can emit strictly causal outputs | Supported by the implemented observation interface, source audit and finite suffix tests at their stated scope. Supplied-vocabulary activation and prerecorded timing are explicit restrictions. |
| A5 improves synthetic continuous behavior | Supported versus A4 on the declared staged primary Type endpoint, with more missed joint events. This does not reverse the isolated-clip deficit. |
| Bounded adaptation is needed for the continuous gain | Not established: a static-threshold control retains most of the gain. The modest fusion diagnostic does not establish universal benefit. |
| Dynamic alpha, uncertainty gates or exponential forgetting are new ideas | No. These are established ingredients; task-specific empirical contribution remains provisional. |

For offline deployment, retain the frozen matched A0 as the reference rather than
asserting an improved A1/A2/A3 algorithm. For continuous research, the static
control is the parsimonious explanation and a necessary reference. It is not a
newly tuned, independently validated winner. Preserve the original frozen arms
and controls so others can evaluate their tradeoffs.

The recommended Master's thesis is a reproducible AV2A audit, a controlled
comparison of reliability fusion and feedback-free bounded state, and a strictly
causal evaluation with explicit recovery/accuracy tradeoffs. It does not require
a positive headline improvement. Optional learned calibration, category-dependent
gates, OV-AVEBench, expanded corruption grids and natural long-video studies
remain future work under the approved P0/P1/P2 policy.

## Literature and provisional paper narrative

The primary-source literature audit was refreshed on 30 September 2026.
Training-free AV perception, adaptive weighting, consistency gates, uncertainty
fusion and bounded online adaptation have close precedents. The quality-aware
fusion diagnostic of Moon et al. (Interspeech 2026) also narrows any claim that a
negative fusion finding alone is new. SCoPE, AVReCAP, MAD and the other reviewed
methods have different task/input/training assumptions; those differences do
not establish our superiority. Review depth, versions and unverified venues
are recorded in the [literature review](literature_review.md) and
[novelty matrix](novelty_matrix.md).

A possible paper title is **Stability Is Not Accuracy: Auditing Training-Free
Audio-Visual Event Perception under Degradation and Causal Constraints**.
This is a provisional narrative, not a publication claim. Candidate contributions
are the reproducible matched-input evidence, interventions separating exogenous
feature carryover from history effects, and the raw-prefix evaluation showing
why isolated-clip and continuous-state conclusions differ. Novelty must be
assessed against current closest work; no missing-paper or first-method argument
is made. A paper should report the static controls and negative offline results
centrally, rather than presenting A3 as an established improvement.

## Limits and protocol deviations

Availability-conditioned LLP subsets may differ systematically from unavailable
videos; rare categories have small development support. Four invalid audio
annotations were excluded under the existing strict parser after an evaluation
failure and before inspecting held-out quality. Raw annotations were not repaired.
Duration sensitivities and source-overlap checks do not remove all selection
bias or establish unseen-pretraining-category generalization.

Sensor corruption uses a declared clean-source recovery target. Noise mixtures
are not exhaustively annotated; audio shifts transform audio/joint targets on the
delivered-stream clock. Silencing an event is not silently treated as ordinary
fully observed content. Broader motion/darkness/interfering-event and arbitrary
mismatched-segment claims are outside the approved compact evaluation.

Scalar choices use labeled development data. Training-free means no encoder,
gate, prompt or online-gradient fitting, not label-free parameter selection.
The current recurrence uses uncalibrated score proxies and cannot inherit
label-shift guarantees without their assumptions.

Intervals are paired over videos or complete stream groups, not frames or
corruption realizations. Approximate simultaneous coverage applies to the five
offline primary contrasts within each study; it does not extend across all
datasets, settings and secondary analyses. Repeated confirmation sources are
not independent replications. Zero-containing intervals are not equivalence or
noninferiority evidence. Censored recovery is not eventual recovery or correctness.

All interrupted/failed runs and recovered cells remain preserved. Sixty-six
legacy records lack original output hashes; newer catalogs cannot retroactively
authenticate those outputs or supply missing interval-writer hashes. A fixed-export
bookkeeping wrapper failed after its child completed; that child's exit status is
unknown, but completed outputs, manifest and success log were verified without
rerunning it. LanguageBind clean-row exposure is disclosed above.

The first fresh-environment import checker omitted workspace cache setup and
created auxiliary tokenizer files under an inherited external HF cache. The
corrected offline checker passes with workspace-local paths; the original logs,
source and side effect are disclosed. No experiment package, scientific source,
global driver or CUDA installation was changed by that correction.

## Reproduction and deliverables

The original source snapshot and checkpoint tag are preserved. The original
270 paused trial-cell results and 830 feature caches were reused where equivalent.
The 29 curated final runs retain resolved configurations, populations, seeds,
source archives, environments, checkpoint identities, outputs and runtimes.
The full history also includes five early smoke runs without original source
archives and five interrupted or paused records without recorded runtimes.
Those historical gaps remain explicit; later checks cannot fill them.
The current integrity audit covers
112 terminal records and 13,174 child files without errors or unmanifested runs;
the legacy limitations above remain.

The environment uses Python 3.10.18, PyTorch 2.7.1+cu128 and pinned CLIP/CLAP/
LanguageBind assets. A same-host fresh package reconstruction matches all 101
locked distributions. After exact-byte archive restoration, all 160 tests pass
with 16 dependency warnings. Five frozen configuration checks, nine representative
cache hits with inference forbidden, and the complete artifact audit pass.
The final report reproduces all stored comparison rows, identical Markdown/CSV
tables and identical PNG pixels from the relocated workspace.
These checks use the same host and base Python; they do not establish a
fresh-machine or cross-hardware GPU replication.
The [handoff review](../results/processed/final-handoff-review-20261001.json)
and [reproduction guide](REPRODUCE_RESULTS.md) record the evidence and limits.

The main numerical tables, uncertainty intervals and figures are generated from
saved results. The synthesis script copies their stored rows and computes no new
inference or confidence intervals. Prior chronological drafts are retained as
[report history](archived_draft_final_report_20260930.md) and
[experiment history](archived_draft_thesis_experiments_20260930.md).
The [current status](CURRENT_EXECUTION_STATUS.md), reproduction guide and
completion evidence map are authoritative for the exact-byte archive,
restoration and final requirement audit.
Dataset/media preservation is private/local; code licenses do not grant video
redistribution rights.
