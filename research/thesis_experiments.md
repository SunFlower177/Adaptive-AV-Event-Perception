# Experiments and findings

Thesis-ready scientific draft, consolidated 30 September 2026. Required inference
and analysis blocks are complete; the archival handoff is assessed separately.
All headline comparison tables below are rendered from reviewed saved rows by
research.synthesize_manuscript. This chapter does not claim every component
improves AVEP. The separate Method chapter specifies the frozen implementations.

## Research questions

1. Does A1 improve robustness over the tuned fixed-fusion control, and do its
   proxy values distinguish useful from misleading modality evidence?
2. Does A2 improve the clean/robust task tradeoff and post-corruption recovery
   over original feedback, static thresholds and safeguarded feedback?
3. Does A3 add a useful benefit over its best individual component, selected
   on development data before held-out comparison?
4. Can A4/A5 produce strictly causal, bounded-memory decisions with acceptable
   latency and behavior at event transitions and distribution shifts?

A development winner is a candidate for confirmation, not an answer to these
questions. Retain A1/A2/A3 negative results. Prefer the simplest supported method;
do not prefer the combined method merely because it is the proposed full model.

## Data and scope of inference

LLP's 649 validation IDs were divided before inference into 200 declared
development IDs and 449 disjoint confirmation IDs using the recorded seed and
label-coverage procedure. The frozen available sets contain 166 development
and 340 confirmation clips, each covering all 25 weak-label categories.
Acquisition failures and duration exclusions are recorded rather than replaced.
The official 1,200-ID test list is separate. Acquisition is complete, with
950 usable clips and 250 disclosed failures; no failed clip was replaced.
The scoring populations contain 166/339/947 development/confirmation/test clips.
The strict existing annotation parser excludes one confirmation and three test
clips with reversed or zero-length audio intervals. Raw CSVs and media manifests
remain unchanged; no label is guessed and no clip is replaced. These exclusions
were frozen after a scoring failure and before inspecting held-out quality metrics.
The duration-and-annotation sensitivities contain 157/330/922 clips with minimum
probed audio/video duration of 9.85 seconds. All 25 classes have audio, visual and
joint positive labels in each eligible split; this does not imply representative
availability. Per-class counts are generated in
[the annotation-coverage table](../results/tables/llp-annotation-coverage.csv).

All 402 canonical AVE test clips are available. No AVE result may select
hyperparameters. Four local first-annotation targets disagree with canonical
targets; canonical segment evaluation and historical evaluation must be named
separately. AVE's joint labels do not establish full audio-only or visual-only
ground truth. Report modality-head performance against joint targets only with
that qualification.

Every comparison uses identical media hashes and an explicit population
manifest. Report missingness by category and duration, source-ID overlap,
partial-tail exclusions and a strict-duration sensitivity analysis. Dataset
availability does not establish that the evaluation population matches the
published one. LLP/AVE supplied vocabularies also do not establish genuinely
unseen-category generalization relative to foundation-model pretraining.
OV-AVEBench remains optional P2 and cannot delay the core evaluation.

## Baselines and selection

Report A0-release, A0-fixed and A0-segment separately. The original implementation
and its local upstream snapshot are preserved. Because the operational GPU
requires a different PyTorch/CUDA environment, exact paper-number reproduction
is not assumed. Engineering corrections and input changes must be distinguished
from algorithmic gains.

Both full-vocabulary and candidate-relative normalization receive the same
27-point baseline grid: alpha in {0.25,0.45,0.65}, initial threshold in
{0.65,0.75,0.85}, and verification threshold in {0.65,0.75,0.85}.
Keep default-parameter results. The matched primary method uses fixed-vocabulary
coordinates; always retain the independently tuned candidate-relative control,
including when it performs better. Do not expand the grid at boundary optima.

The primary baseline was frozen after the full declared robustness search.
The completed component search evaluated three A1 beta values {0.5,1,2}, nine A2 eta/Delta pairs with eta in
{0.1,0.2,0.5} and Delta in {0.05,0.1,0.2}, and their 27 A3 combinations.
These share the frozen baseline alpha and thresholds. A static-threshold
control receives its own existing 27-point scalar grid. Audio-only, visual-only,
hard selection and safeguarded feedback use the shared scalar settings and
predeclared internal rules. This comprises 70 new configurations; copy three
completed baseline controls without rerunning them.

For each group retain the family-balanced and clean-only selection. Only the
former defines the primary comparison. Select A3's best individual-component
reference on development, then freeze that identity before confirmation/test.
The A4 causal grid has nine existing alpha/initial-threshold pairs; no interval
threshold applies. A5 inherits those two A4 scalars and transfers beta/eta/Delta
from offline component selection. It receives no additional causal component
search.

## Compact robustness protocol

The primary matrix has 14 conditions and 28 cells. Stochastic conditions use
the same three seeds, 13/37/73, across all methods; deterministic conditions
run once.

| Family | Conditions | Cells |
| --- | --- | ---: |
| Clean | Unchanged source | 1 |
| Environmental noise | 10 and 0 dB, three realizations each | 6 |
| Audio dropout | 30% and 50%, three realizations each | 6 |
| Audio failure | Known unavailability; delivered silence | 2 |
| Visual blur | Gaussian sigma 2 and 4 at 224-pixel reference scale | 2 |
| Occlusion | 30% and 50%, three realizations each | 6 |
| Visual dropout | 30%, three realizations | 3 |
| Temporal shift | Audio -1 and +1 second | 2 |

DEMAND environmental recordings supply documented nuisance noise. SNR is set
per bin without future-energy normalization; zero-source-energy handling is
recorded. Added noise, silence, occlusion and dropout use a declared
clean-source recovery target. The resulting labels are not exhaustive
annotations of every event in the observed mixture. Keep this interpretation
explicit, particularly for potentially recognizable environmental noise.

For audio shifts, shift audio ground truth by the same offset and recompute
the audio-visual intersection. Use zero-filled boundaries without wraparound.
AVE shifts are excluded because joint-only labels cannot reconstruct this
transformation. Under causal replay, timestamps refer to the delivered
misaligned stream; advancing prerecorded audio is a desynchronization stress,
not access to future physical events in deployment.

Do not feed corruption severity or hidden corruption masks to a method.
Known transport absence is available to all arms. Single-modality corruptions
provide the one-reliable/one-unreliable comparisons; they are not duplicated
as additional independent evidence. Plot family-specific and severity-specific
results so an aggregate cannot conceal a clean deficit or modality failure.

## Metrics and uncertainty

Report all ten original LLP metrics, modality-specific segment and event
results, and pooled-count metrics with their different aggregation explicitly
identified. At IoU 0.5 maximal binary event runs force one-to-one counts;
changing matching alone therefore does not change this metric. Report per-class failures and duration-dependent recall. AVE uses
canonical one-second accuracy and explicit background handling with its
joint-label limitation.

For each video, first average realization-specific metrics within condition,
then conditions within family, then the eight families equally. Average these
video values for the primary robustness criterion. Bootstrap the paired
video/source units after this within-video aggregation: 2,000 draws, seed 42,
95% percentile intervals for pointwise descriptive contrasts. Frames, seeds and
corruption cells are not independent samples. If multiple clips share a source, use source clustering;
the current implementation rejects duplicates rather than silently treating
them as independent.

Name primary contrasts before held-out analysis: A1 minus tuned static fusion;
A2 minus original, static and safeguarded thresholds; A3 minus its
development-selected best component; A5 minus A4. Report effect sizes, clean
tradeoffs and uncertainty. Development-selected intervals omit selection
uncertainty and remain exploratory. The five offline primary family-mean
contrasts additionally use centered paired-bootstrap maximum-absolute-statistic
intervals with fixed empirical standard errors, 2,000 draws and nominal 95%
simultaneous coverage. This is approximate empirical-bootstrap coverage;
constant observed differences do not establish population certainty. Clean,
family-specific, modality-specific and sensitivity intervals remain pointwise
unless explicitly labeled otherwise. The A5-versus-A4 causal contrast is a
separate declared research question. No confirmatory p-values are reported.

## Mechanism and failure analysis

One-history-entry interventions leave scores fixed and alter a single early
binary feedback entry. These isolate the original feedback path but
structural immunity of A2 is insufficient evidence of usefulness. Real-input
noise/blur bursts and controlled score perturbations complement this test.

Measure threshold displacement, post-burst decision changes, false positives,
false negatives, clean recall and recovery censored at the end of observation.
Oracle clean-history and reset controls are privileged diagnostics, not
deployable competitors. Short clips provide little recovery time; continuous
streams test persistence under a longer horizon. Retain cases where original
feedback helps.

Required mechanism ablations isolate dynamic versus fixed fusion, soft versus
hard selection, static/original/safeguarded/bounded state, temporal similarity,
agreement and uncertainty gates, displacement bounds and memory length.
Use selected development settings and one-factor comparisons; no tuning every
ablation on test. Because the chosen gate and bound can merely make the
detector more conservative, analyze false-positive/false-negative tradeoffs
and score discrimination as well as aggregate F1.

Select failure examples reproducibly from stored predictions. Include
confidently wrong modalities, legitimate audio/visual disagreement, jointly
wrong agreement, short events, recovery failures and beneficial feedback.
Label worst-case selection as such; it is not a prevalence estimate.

## Strict causal and continuous-stream evaluation

Offline-versus-causal results compare complete deployment configurations.
A4 replaces whole-clip candidates by rolling candidates, changes temporal
state from fixed eligible coordinates to an evolving full-vocabulary state,
and removes retrospective interval verification. Its initial threshold is
also selected in the declared causal development grid. Therefore an offline
accuracy gap is not an isolated estimate of the cost of future context.
A4-versus-A5 is the matched causal component comparison; both share inputs,
candidate rules, vocabulary and absence of interval verification. Report
candidate masks and pre-verification diagnostics to qualify cross-setting
differences, without attributing an unmeasured factor to a single mechanism.

A4/A5 must pass future-suffix intervention tests on raw inputs and availability
metadata, including multiple cutoffs. Report isolated-clip performance and
continuous replay separately. For continuous replay, concatenate ten complete,
common-native-rate clips into 100-second groups and preserve encoder context,
candidate history and threshold state through every splice. Report forward
and reverse orders and staged clean/noise/blur/recovery distributions. An oracle
reset-at-splice control retains continuous audio context while resetting model
state; it is explicitly privileged.

Initial development/confirmation/test groupings contained 15/33/91 disjoint
100-second groups under complete-audio-duration, common-native-rate and full-group
requirements. Annotation eligibility retains 15/32/88 complete groups, containing
150/320/880 clips. Entire affected groups are dropped without regrouping or
replacement; nine valid companions of an invalid clip may therefore also be
omitted from the continuous population. Original group IDs, membership and order
are preserved. Synthetic cuts are controlled stress tests, not natural
long-video generalization. An event continuing across a splice in binary labels
is one run for whole-stream scoring; clip-slice metrics retain the original
separate ten-second evaluation. Neither convention creates evidence of a
physically continuous event across unrelated source recordings. Resample independent stream groups after averaging
order/realization replicates. Use variable-length strict metrics for the full
stream and the original LLP metrics only on ten-second summaries.

Measure model initialization separately from warm processing. State one second
of observation accumulation in addition to processing latency; report median,
p95, throughput and real-time deadline misses. Measure GPU peak allocation,
process RSS and online array-state payload separately. Cached feature replay
cannot estimate live encoder latency. Offline verification runtime is also
distinct from basic segment extraction. Logging may grow with stream length
even when online algorithm state is bounded.

## Transfer, reporting and reproducibility

After freezing LLP scalar choices, evaluate canonical AVE without tuning.
Perform representative LanguageBind clean/corruption confirmation using pinned
assets; report inability to transfer or compatibility failures as results.
Full LanguageBind and additional corruption levels are P1; open-vocabulary
benchmark expansion and learned calibration are P2.

Every run records command, resolved config, source snapshot, Git commit/dirty
state, environment, encoder identities, media population, corruption seeds,
predictions, metrics, diagnostics, runtime and terminal status. Derived
tables/figures identify and hash source runs. An incomplete experiment cannot
produce a final ranking. A resumed sweep preserves completed cells, logs and
cache provenance, and labels unrecoverable historical timing as unavailable.

The result section states each hypothesis as supported, unsupported or
inconclusive using held-out evidence. Statistical ambiguity is not success.
A useful thesis may establish a negative result about naive reliability fusion,
characterize feedback tradeoffs, or demonstrate the costs of strict causality
without claiming that every proposed component improves AVEP.

## Source independence and eligibility

No AVE source overlaps LLP development. Three overlap declared confirmation
and five declared test. The frozen 394-source sensitivity excludes all eight
before AVE quality review. It reuses saved outputs; no encoder is rerun.
The complete primary population has 402 unique sources. This checks source
identity, not foundation-model pretraining or exact crop equivalence.

Annotation exclusions preserve the original grouping: 15/32/88 eligible
development/confirmation/test synthetic groups remain. Continuous confirmation
uses 32 groups (320 clips); no invalid group is repaired by regrouping companions.
The partial-tail sensitivity uses 157/330/922 eligible LLP clips.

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
