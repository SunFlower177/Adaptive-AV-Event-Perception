# Current limitations

Baseline/component/causal development selection is complete and immutable.
The full frozen LLP confirmation matrices are complete. Offline confirmation
does not establish A1/A2/A3 gains, and cached causal A5 underperforms A4.
Independent LLP test, AVE, representative LanguageBind, continuous latency/recovery,
frozen mechanism, required A2 factors and historical baseline reproduction are
now complete and reviewed. No offline extension is promoted; synthetic continuous
A5 gains are mostly retained by static thresholds. Final synthesis/archive remain.
Preserve negative/unresolved findings without treating zero-containing intervals
as equivalence or noninferiority.

The operational environment is a Blackwell-compatible port, not the original
PyTorch/CUDA environment. Missing and changed YouTube media prevent assuming
identical populations to published results. LLP rounded endpoints require a
declared partial-tail policy and a strict-duration sensitivity analysis.

The matched baseline changes audio windows, frame timing, score normalization
and event decoding. These may materially affect accuracy. They must be separated
from the research claims, and a weak untuned matched baseline is not adequate
evidence for a new method.

Entropy/JS on relative scores are uncalibrated proxies. Confidently wrong
modalities, jointly wrong agreement, rare categories and semantically overlapping
labels can defeat the gate. A bounded state cannot repair a deficient frozen
embedding or resolve every false co-activation.

LLP and AVE use supplied fixed class lists. Training-free use of those labels
does not establish truly unseen-category generalization relative to the
foundation models' pretraining. Without a suitable category-split benchmark,
claims must be about training-free transfer and supplied-vocabulary perception.

The causal push interface uses only delivered observations. It does not establish
camera transport or codec delay, physical sound-arrival synchronization or
reliability on natural long videos. Concatenated clips are controlled synthetic
streams, not natural long-video evidence. Clip boundaries may reset state only
in the isolated-clip protocol; continuous-stream tests must suppress such resets.

DEMAND noise experiments target recovery of clean-source events, not exhaustive
annotation of the corrupted audio mixture. Temporal shifts require transformed
labels and a declared delivered-stream clock.

Synthetic error interventions establish sensitivity, not the prevalence or
harmfulness of the failure chain in real data. Original feedback can also help
correct predictions; measure both beneficial and harmful effects.

Novelty remains provisional. Dynamic fusion, uncertainty gating, forgetting and
streaming memory are established concepts. SCoPE and Cue2Rule materially narrow
the possible task-specific contribution. No publication claim is supported yet.

Training-free here means no fitted encoder, prompt or gating-network weights.
The small declared scalar searches use labeled development evaluation; this
project does not claim label-free hyperparameter selection. Transfer scalars
are frozen before confirmation, test and AVE task results are inspected.

## Frozen-population availability bias

The generated availability audit (results/processed/populations/availability_bias.json
and results/figures/llp-availability-by-class.png) shows substantial category-level
missingness variation. All 25 weak labels being present does not imply adequate
per-class support or representative acquisition. In particular, some development
classes contain only two or three usable clips. Scalar selection and fine-grained
failure rates can be unstable on such support. Do not repair this by replacing
unavailable clips or tuning on confirmation/test. The class rows overlap because
clips are multi-label; they are not independent samples.

The selected A5 recurrence needs 45 restored-input observations for its loose
worst-case threshold-tolerance bound, while the declared stream has ten final
clean seconds. This does not predict empirical failure to recover, but it
limits what a censored short suffix can establish. Recovery horizons, valid
paired groups and censoring must be reported alongside task metrics.

The unchanged offline verifier can magnify proposal changes through its
all-rejected fallback. Selected exact-cache traces establish examples; the
clean development frequency is about 27% for the joint head. Removing the
verifier or changing fallback would change the primary matched pipeline and
has not been shown to improve its precision-recall tradeoff.

## Annotation eligibility amendment before held-out scores

The first confirmation attempt failed on a reversed supplied audio interval
after encoding the clean inputs; no completed cell or inspected held-out score
exists. Enforce the already implemented strict annotation rule uniformly:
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

## 30 September: continuous-stream interpretation limits

The positive A5-versus-A4 contrast is restricted to the declared 32 synthetic
100-second stream groups. It does not reverse negative isolated-clip findings.
A static-threshold A5 control retains almost all of the large streaming gain;
its interval includes zero, which neither proves equivalence nor supports
claiming bounded adaptation is necessary. The small dynamic-fusion diagnostic
and W4 sensitivity are pointwise secondary results, not new parameter selection.
A5's lower false-positive rate comes with more missed annotated joint events.

Clean-counterfactual recovery is not correctness; nine restored-input bins
yield censored horizons. A5 visual threshold recovery remains incomplete in
most pairs despite decision recovery. The 192 frozen prefix comparisons are
finite evidence, not an exhaustive causal guarantee. Prerecorded media and
synthetic corruption preparation do not constitute live camera integration.
Processing includes first-use transients but separates source opening and
model initialization; total process RSS covers all four models and logging.
Bounded array state does not bound growing experiment output files.

See results/tables/streaming-evidence-20260930.md and
results/processed/streaming-review-20260930.json for full provenance and limits.


### LanguageBind audit exposure

During compatibility-failure recovery, a schema-inspection command inadvertently
displayed the two completed clean aggregate rows before the three-condition
quality gate. Both the scalar/method protocol and saved-output diagnostic rules
predated this exposure; they remained unchanged. No corrupted-condition result
or failure case was inspected and no efficacy decision or tuning followed.
The complete-block review must disclose this deviation rather than claim fully
withheld partial quality. The failed clean producer, strict resume and exact
GPU-sharing equivalence checks are recorded in
[the recovery audit](../results/processed/languagebind-sharing-failure-review-20260930.json).
