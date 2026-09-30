# Method - thesis draft, updated 30 September 2026

**Status.** This section specifies the implemented, predeclared comparison.
It is not a claim that the proposed components improve accuracy. Baseline,
component and causal scalars are frozen after their complete development grids.
The [generated parameter table](../results/tables/frozen-method-settings.md)
reads those immutable freezes directly, including unused-parameter distinctions.
Equations below describe the current code; future changes must be versioned and justified.

## Task and matched inputs

Given audio and video observations and a supplied vocabulary of C event names,
the system emits audio, visual and joint event indicators for each one-second
bin. Joint labels denote an event both audible and visible in that bin. A
high-confidence audio-only event is therefore not sufficient evidence of a
joint event. LLP provides separate modality annotations; AVE supplies joint
annotations and cannot support the same independent modality-ground-truth
claims.

The primary backbone is frozen CLIP ViT-B/32 plus non-fusion CLAP. Let x_t^a
and x_t^v denote encoder features at emission time t. Audio is cropped in its
native sampling rate to [max(0,t-2),t] before resampling; the visual input is
the latest decoded frame with timestamp at most t-0.5. These segment inputs
are shared by all matched offline arms and the streaming feature interface.
The offline arms additionally use whole-clip candidate evidence and interval
verification. Consequently, matched segment inputs alone do not make an
offline arm causal.

For raw text-similarity vector z_t^m, the primary score is

    p_t^m(c) = sigmoid((z_t^m(c) - mean_c z_t^m(c)) / std_sample,c z_t^m(c)).

Degenerate vectors receive score 0.5. These relative scores are not calibrated
posterior probabilities. The vocabulary is fixed within an experiment, so its
composition affects the normalization. The release instead uses a
candidate-relative normalization; we evaluate that engineering difference
with an independent, equally sized scalar search.

A0-release preserves the released execution and output behavior. A0-fixed
corrects the identified audio export error and documented execution guards.
A0-segment introduces the shared segment inputs, deterministic sampling,
fixed-vocabulary score coordinates and contiguous one-second decoding.
A1, A2 and A3 are compared against A0-segment. The engineering changes are
reported separately and are not attributed to the research components.

## Offline candidates and interval verification

For the matched offline arms, candidate scores are computed separately from
segment scores. One whole-clip audio embedding and eight frames, evenly
spaced in decoded frame-index order, provide the candidate evidence. Visual
scores are normalized per frame before averaging. A class is eligible for
a head when its candidate score exceeds 0.5; the joint head uses fixed
alpha_0. Each head's temporal state is instantiated only on its fixed eligible
coordinates. Scores on those coordinates retain full-vocabulary normalization
in the primary arms. A head with no eligible class emits no event.

Contiguous positive bins form class-specific half-open intervals [start,end).
The shared verifier preserves two release behaviors. A head with zero or one
proposed event bypasses verification. With multiple events, each interval is
re-encoded from its audio and eight sampled frames. LLP accepts an interval
only when its class score exceeds tau_2. AVE instead requires its class to be
the highest-scoring eligible category. Joint verification always uses fixed
alpha_0 in A0/A1/A2/A3.

If every interval is rejected, the verifier retains the proposal with the
largest class score, with the first proposal retained on an exact tie.
It does not force an event when stage 1 proposed none. These rules make the
final prediction a function of the whole proposal set: a small segment-level
change can alter interval boundaries, re-encoded scores, and which fallback
event survives. They are held fixed across the matched methods; they are not
contributions of A1 or A2. Stage-1 and final-output diagnostics distinguish
their effects. Implementation: [offline engine](engine.py) and
[feature extraction](features.py).

The [information-access figure](../results/figures/method/information-access.pdf)
summarizes these boundaries and the strict causal counterpart. It depicts
A0-segment and the matched research arms, not the historical A0-release input
pipeline. The fixed supplied vocabulary and retained-state limits are explicit.

![Matched offline and causal information access](../results/figures/method/information-access.png)

## A1: segment reliability fusion

For each score define an entropy-based decisiveness proxy,

    u_t^m(c) = 1 - h(p_t^m(c)) / log 2,
    h(p) = -p log p - (1-p) log(1-p).

Let K_t^m contain the three highest-scoring classes, or all classes if C<3,
with deterministic ties. The modality proxy is

    r_t^m = mean_{c in K_t^m} u_t^m(c).

For prior audio weight alpha_0 and nonnegative sensitivity beta, use

    alpha_t = clip_[0.1,0.9] sigmoid(
                  logit(alpha_0) + beta log((r_t^a+epsilon)/(r_t^v+epsilon))),
    p_t^av(c) = alpha_t p_t^a(c) + (1-alpha_t) p_t^v(c),

with epsilon=10^-6. This is one weight per segment, not a category-specific
gate. Known transport absence selects the available modality and is supplied
equally to every method. Delivered silence is distinct from transport absence.
The method does not receive noise severity, corruption masks or annotations.

The offline candidate filter and interval verifier retain the shared fixed
alpha_0. Thus A1 changes segment fusion without changing those two decisions
through an additional adaptive rule. Unimodal outputs are unchanged by A1.

Entropy weighting, modality gating and log-odds weighting are established
ideas. The empirical question is whether this inexpensive score-shape proxy
helps this AVEP task after the static baseline is properly tuned. The method
does not estimate calibrated correctness: a positive affine transformation
of raw similarities leaves z-normalized scores unchanged in exact arithmetic
while both score vectors remain above the implementation's standard-deviation
floor (10^-6). Crossing that floor instead triggers the declared 0.5 fallback;
finite precision can also break exact equality. Confidently incorrect or
off-screen evidence can receive a high proxy value.

## Original feedback and A2: bounded evidence state

In the matched original recurrence, the history contains prior predictions
made at changing thresholds. In schematic notation, with candidate-masked
score p_i and stored binary decision y_i,

    C_(t-1) = (1/(t-1)) sum_{i<t} p_i y_i^T,
    n_(t-1) = sum_{i<t} y_i,
    w_t = (C_(t-1)^T C_(t-1) + I)^(-1) C_(t-1)^T p_t.

After initialization at tau_1=tau_0, the exact update for t>1 is

    tau_t = tau_(t-1) - tau_0 exp(-gamma n_(t-1)) k_t (w_t * p_t),

where products are elementwise, gamma=1 in the frozen main arms, k_t=1 for
audio, and k_t is the signed adjacent visual cosine for visual and joint heads.
Current predictions are recorded only after this update. The original rule
has no outer threshold clip. The implementation solves the regularized
system; it does not explicitly invert a matrix.
The original already uses ridge regularization of one. A mistaken decision can
alter subsequent counts and the soft confusion matrix, but the existence of
that pathway alone does not show that it harms task accuracy. Neither fitted
weights nor visual cosine are guaranteed nonnegative, so the original
threshold trajectory need not decrease monotonically.

A2 replaces adaptive binary-decision feedback with a bounded signed state.
Define positive-clamped adjacent embedding cosines k_t^a and k_t^v, using
zero on the first observation. For the joint head,

    k_t^av = (r_t^a k_t^a + r_t^v k_t^v)/(r_t^a+r_t^v+epsilon).

Let d_t(c) be the Jensen–Shannon divergence between the Bernoulli vectors
(p_t^a(c),1-p_t^a(c)) and (p_t^v(c),1-p_t^v(c)), divided by log 2. Update gates
are g_t^a=u_t^a, g_t^v=u_t^v, and

    g_t^av(c) = min(u_t^a(c),u_t^v(c)) (1-d_t(c)).

A known absent modality has zero gate, and the joint gate is zero if either
modality is absent. For each head separately, initialize m_0=0 and compute

    tau_t(c) = clip_[0.05,0.95](tau_0 - Delta k_t m_(t-1)(c)),
    y_t(c) = 1[p_t(c) > tau_t(c)],
    e_t(c) = clip_[-1,1]((p_t(c)-tau_0)/s),
    m_t(c) = (1-eta) k_t m_(t-1)(c) + eta g_t(c) e_t(c).

Here s=0.25. The evidence anchor tau_0 is fixed; the adaptive decision y_t is
not fed into the state. Negative evidence can increase a future threshold.
Small gates suppress uncertain input evidence while the retained state decays.
Candidate admissibility and physical observation availability also constrain
emitted decisions. A3 combines this state with A1 fusion.

For 0<=eta<=1, 0<=k,g<=1 and |e|<=1, induction gives |m_t(c)|<=1.
For anchors within the safety interval, threshold displacement from the anchor
is at most Delta. If two trajectories receive identical future scores, gates
and similarities, their state difference contracts by at most (1-eta) per
step. This premise excludes ongoing corruption or changed score coordinates.
At eta=0 it gives no strict contraction. These elementary stability
properties of exponential forgetting are not novelty claims. They guarantee
neither correctness nor finite binary-decision recovery near a decision
boundary. Task accuracy, clean recall, false positives/negatives and censored
recovery must therefore be measured together.

The [update-order figure](../results/figures/method/threshold-update-order.pdf)
shows the original prediction-to-history feedback and the bounded state's
separate readout and update. It depicts one head; the equations above and
causal details below specify the different similarity and admissibility rules.
The presence or removal of a feedback path is an implementation property,
not an empirical accuracy result.

![Original feedback and fixed-anchor score-state update order](../results/figures/method/threshold-update-order.png)

## Controls and causal projection

Controls include tuned fixed fusion, a separately tuned static threshold,
audio-only and visual-only combined-head predictors, hard reliability selection,
and a safeguarded original feedback rule. The last uses a bounded eight-step
confidence-weighted history, nonnegative ridge fitting, limited steps/ratios,
anchor leakage and threshold bounds. It retains binary history, helping test
whether generic safeguards explain a benefit attributed to replacing feedback.
Its safeguards are fixed before evaluation, rather than individually tuned.

A4 uses the original recurrence with strictly causal inputs. A5 uses A1 and A2
with the same causal candidate policy. For each head, candidate activity is
the mean score over at most the eight most recent emission bins exceeding the
shared filter threshold. The current bin is appended before its candidate
decision. Known absence contributes a zero score to that modality's candidate
history; the bin remains in the averaging denominator. The joint candidate
score uses the available modality when only one is present, and zero when both
are absent. Otherwise it uses the shared fixed fusion rule in both arms.
Categories can enter and leave the active set. All category
names are supplied initially: this is online vocabulary activation, not
unrestricted discovery of previously unnamed event categories.

Both streaming states use all C coordinates, because the active set can change.
A4 masks current scores and stored decisions by current candidate admissibility
when updating its original sufficient statistics. Past counts, confusion
statistics and thresholds are retained when a category leaves the active set;
reactivation does not reset them. A5 updates its bounded evidence on all
coordinates, including currently inadmissible classes, and applies candidate
masks to emitted decisions. Availability still gates input evidence as defined
above. Thus equal candidate policies do not imply equal internal history
policies. This is the frozen implementation, not an additional ablation.
Implementation: [causal model](streaming.py) and [temporal rules](temporal.py).

The deployed push interface accepts only the current native one-second audio
chunk, an observed timestamped frame and availability metadata. It retains a
two-second audio buffer, previous embeddings and bounded candidate history.
A4 maintains O(C^2) sufficient statistics; A5 has O(C) temporal state. The
candidate history is O(WC) for fixed W=8. Frozen encoder weights and bounded
feature buffers are additional fixed costs. Output logging and post-hoc event
grouping are external to the online model and are measured separately.

Both causal arms emit immutable decisions at t using observations through t;
they have no whole-video filtering, future smoothing or interval re-encoding.
End-to-end suffix-intervention tests modify future raw audio, frames and
availability signals and require earlier decisions, masks, gates and thresholds
to remain identical. Real-file replay is an experimental adapter, not a claim
that camera transport or decoder delay has been measured. Latency reports must
separate the one-second observation accumulation, processing time, initialization
and external transport.

## Attribution and provisional contribution

Adaptive fusion, uncertainty proxies, forgetting, regularization and causal
state are prior ideas. The possible contribution is a carefully controlled
analysis of training-free AVEP under modality degradation, a minimal
fixed-anchor alternative to feedback history, and a reproducible causal
projection with measured recovery and task tradeoffs. Whether any method
component deserves a positive contribution claim remains unresolved.
See literature_review.md and novelty_matrix.md for the current primary-source
audit, including the close training-free AVEP overlap with SCoPE.

## Structural qualifications for feedback and bounded state

A class with no positive entry in the original pseudo-label history has a zero
confusion-matrix column, hence zero fitted ridge weight and no corresponding
threshold update until that history becomes nonzero. At the other extreme,
the cumulative positive count exponentially attenuates later updates. The
ridge-one operator has norm at most one half, giving the componentwise bound

    |Delta tau_c| <= (tau0/2) sqrt(K) exp(-gamma N_c).

Thus both sparse initial history and frequent positive history can suppress
adaptation, for different reasons. This elementary analysis does not establish
that feedback is uniformly harmful. The continuous logs retain counts and
bounded evidence states so that observed drift can be interpreted alongside
these mechanisms.

For constant bounded-rule inputs, m* = eta g e / [1-(1-eta)k] when the denominator
is nonzero. Temporal attenuation affects stationary gain as well as forgetting,
and uncertainty gating can make the resulting detector nearly static. Default
saved-score diagnostics show precisely that concern. A simpler static rule is
therefore a substantive competing explanation, not a token baseline.


Persistent-history attribution requires equal exogenous inputs, including
previous embeddings used to compute temporal similarity. Equal current scores
alone are insufficient. The real noise-burst pilot illustrates this boundary:
its scores recover one bin before its temporal-similarity inputs. Audited
suffix results exclude that carryover bin and retain a matched static control.
BBSE assumptions also require care: joint-confusion normalization is legitimate
in the original label-shift estimator, and calibration is not universally
required. Its guarantees do not automatically transfer to adaptive multi-label
pseudo-history under changing class-conditional sensor observations.


With matched base scalars, A1 leaves audio and visual decisions unchanged,
including their fixed candidate filter and verifier. Its original Type@segment
F1 difference is therefore exactly one third of its joint-head F1 difference;
the analogous identity holds for Type@event. Report both modality-specific and
Type metrics, retaining the predeclared primary criterion. A2 changes all three
heads, so a Type gain alone need not imply a joint-head improvement. Independently
selected A2/A3 settings also require the declared matched-factorial diagnostic
before attributing differences solely to the fusion component.

## Recovery horizons and candidate memory

Under identical restored scores, gates and temporal factors, an A5 threshold
difference at the h-th subsequent emission is bounded by
2 Delta (1-eta)^h, with h=0 for the first restored-input emission. The safety
clip is nonexpansive. For 0<eta<1 and tolerance epsilon_tau, a sufficient
worst-case number of observed restored bins is

    1 + max(0, ceil(log(epsilon_tau/(2 Delta)) / log(1-eta))).

The formula assumes Delta>0; Delta=0 gives identical fixed thresholds.
For eta=0.2, Delta=0.1 and epsilon_tau=0.001, this bound requires 25 observed
bins. It is a loose worst-case guarantee, not a prediction of empirical
recovery time. The short raw-burst suffixes and final clean part of the
100-second staged stream need not be long enough to establish that guarantee.
Keep censoring explicit; typical measured recovery may be faster.
Threshold closeness also does not guarantee equal decisions near the boundary.

A5 updates its full-vocabulary bounded evidence independently of candidate
admissibility; candidates mask emitted decisions. After W identical current
score/availability observations, the W-bin candidate deques contain identical
entries, regardless of their earlier contents. With W=8 this supplies a separate
finite candidate-memory washout bound. It does not reset threshold history.
A4 and A5 share this candidate rule and fixed candidate-fusion alpha, so their
candidate activity is identical on matched observations/settings. Any A5
transition benefit must come from its decisions, not a claimed faster candidate
activation rule. These are elementary implementation properties, not novelty
claims; joint decision recovery still requires empirical evaluation.

For finite scores in [0,1] and binary history, every entry of the averaged
soft confusion matrix is in [0,1]. Thus ||C||_2 <= ||C||_F <= K and

    condition_2(C^T C + I) <= 1 + K^2.

With at most 25 LLP coordinates this upper bound is 626. The released sequential
call uses one target row, making its implemented ridge coefficient
1/min(n_source,n_target)=1, and already uses numpy.linalg.solve. This finite-input
bound does not handle undefined normalization/NaNs and does not establish
statistical validity of the fitted weights. It does rule out claiming an
unregularized or necessarily singular inverse as the confirmed feedback defect.

## What the frozen bounds and ablations identify

For the selected A2 configuration, the unclipped threshold lies in
[0.55,0.75]; for A3 it lies in [0.60,0.70]; for A5 it lies in [0.80,0.90].
These follow from the fixed anchors/displacements and |k m|<=1, before looking
at test outputs. All three ranges are strictly inside the outer [0.05,0.95]
safety interval. The outer clip therefore cannot explain their measured
behavior. Removing it is an analytic identity under these settings, which the
registered ablation runner handles by copying the unchanged anchor artifacts.

This does not make the entire bounded rule identical to a static threshold.
The displacement scale, fixed-anchor evidence, uncertainty/agreement gates
and temporal retention still affect its state and predictions. Their utility
requires the declared factor and static-control comparisons; an inactive
safety operation supplies no empirical support by itself.

The one-step-evidence ablation sets eta=1. Its state is then m_t=g_t e_t,
but the threshold for emission t still uses the previous state m_(t-1)
and the current temporal factor k_t. It removes retention of older evidence,
not the one-bin update order. The static-threshold control sets displacement
to zero; its frozen-input replay compares accuracy, not a separately profiled
optimized static deployment or encoder latency.

## Frozen-setting recovery qualification

The complete development freeze selects A2 eta=0.5, Delta=0.1 and A5 eta=0.1,
Delta=0.05. At threshold tolerance 0.001, the same sufficient worst-case formula
gives 9 and 45 observed restored-input bins, respectively. These are bounds,
not measured delays. The fixed 100-second staged profile has only ten final
clean seconds, and pure state analysis can start later because the previous
embedding must also recover. Its horizon cannot establish A5's worst-case
guarantee. Keep finite-horizon censoring and measured accuracy; do not extend
the declared protocol after inspecting recovery just to obtain a positive result.
