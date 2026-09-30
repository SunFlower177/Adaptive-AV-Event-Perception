# Method specification (historical implementation record)

For the current equations, frozen settings and qualifications use [thesis_method.md](thesis_method.md). This file preserves earlier implementation decisions; its default settings do not supersede the immutable development freezes.

This document describes implemented rules, not an established contribution.
All encoders are frozen. Scalar validation is permitted; no encoder, gate or
prompt parameters are trained. The authoritative implementation is in
temporal.py, engine.py, causal_features.py and streaming.py.

## Inputs and engineering controls

For emission t, use native audio from [max(0,t-2),t] and the latest decoded RGB
frame whose timestamp is at most t-0.5. Crop audio before resampling to 48 kHz.
CLAP repeats/pads short waveforms internally according to its frozen extractor.
Keep CLIP/CLAP prompts and raw dot-product similarities from the released code.
For each modality, apply the released sample-standard-deviation z score followed
by sigmoid over the fixed queried vocabulary. A degenerate vector becomes 0.5.

These values are relative scores, NOT calibrated Bernoulli probabilities.
Entropy and Jensen-Shannon calculations below are score-shape proxies.
Full-vocabulary normalization differs from the release's candidate-relative
normalization. A separate engineering diagnostic tests its effect; it must not
be attributed to A1/A2. Likewise, midpoint frame sampling, segment audio,
correct audio export and contiguous one-second event decoding are baseline
engineering choices, not research contributions.

A0-segment and A1/A2/A3 share inputs, candidate filtering, decoding and interval
verification. The offline candidate filter and verifier use fixed alpha in all
four arms, so A1 changes only the segment fusion. The verifier preserves the
release's single-event shortcut and all-rejected best-event fallback.

## A1: reliability proxy and fusion

For modality m and category c, define

u_m(t,c) = 1 - h(p_m(t,c))/log(2),
h(p) = -p log(p) - (1-p) log(1-p).

Let r_m(t) be the mean u over the three highest scoring categories, with stable
ties and min(3,C) categories. The segment gate is

alpha_t = clip_[0.1,0.9] sigmoid(
  logit(alpha_0) + beta log((r_a(t)+epsilon)/(r_v(t)+epsilon))).

p_av(t,c) = alpha_t p_a(t,c) + (1-alpha_t) p_v(t,c).

Defaults: alpha_0=0.45, beta=1, epsilon=1e-6. Known transport absence selects the
available modality; no oracle corruption severity is supplied to the method.
A naturally silent but delivered waveform is distinct from known absence.

This is segment-level, not category-specific, fusion. Category gates are deferred
to an ablation. Entropy weighting and adaptive fusion are established ideas.
The scientific question is whether this particular proxy improves AVEP over a
properly tuned static gate when modalities degrade independently.

## A2: bounded fixed-anchor temporal evidence

Let k_a and k_v be positive-clamped cosine similarities between the current
and previous frozen embeddings. Use zero at a stream's first step. For the AV
head, k_av = (r_a k_a + r_v k_v)/(r_a+r_v+epsilon).

Let d(t,c) be the normalized Jensen-Shannon divergence between the two Bernoulli
score vectors (p_a,1-p_a) and (p_v,1-p_v). Gates are

g_a=u_a, g_v=u_v, g_av=min(u_a,u_v)(1-d).

Zero a missing modality's gate; use zero AV gate if either modality is missing.
For each head independently, initialize m_0=0 and use

tau_t(c) = clip_[0.05,0.95](tau_0 - Delta k_t m_(t-1)(c)),
y_t(c) = 1[p_t(c) > tau_t(c)],
e_t(c) = clip_[-1,1]((p_t(c)-tau_0)/s),
m_t(c) = (1-eta) k_t m_(t-1)(c) + eta g_t(c) e_t(c).

Defaults: tau_0=0.75, Delta=0.1, eta=0.2, s=0.25.
Adaptive binary decisions y do not enter the state. Negative evidence can raise
thresholds; uncertain updates fade toward the anchor rather than freezing a
possibly corrupted threshold indefinitely.

Since |e|<=1, 0<=g,k<=1 and 0<=eta<=1, induction gives |m|<=1.
Consequently, the unclipped threshold displacement is at most Delta. Conditional
on identical subsequent scores, gates and similarities, the state difference
contracts by at most (1-eta) per step. This is a stability statement, not a
guarantee of correct predictions or finite decision recovery at zero margins.

A3 combines A1 and A2. Unimodal outputs are unchanged by A1.

## Comparators and causal arms

OriginalThreshold reproduces the released ridge-regularized BBSE recurrence
using sufficient statistics. It already has ridge regularization (lambda=1);
adding ridge alone would not be novel. SafeguardedBBSE retains binary history
but adds an eight-step weighted window, nonnegative ridge fitting, bounded
ratios/steps, anchor leakage and threshold bounds. It is a comparator, not an
assertion that the label-shift assumptions hold under sensor corruption.

A4 projects the original recurrence onto streaming segment inputs. A5 uses A1
and A2. Both use fixed-alpha rolling candidate activation over eight observed
bins, no full-video filter, no retrospective re-encoding and immutable segment
outputs. All queried category names are supplied in advance: this is online
activation of a vocabulary, not unrestricted discovery of new class names.

The raw push API accepts only the current one-second native waveform chunk,
one timestamped frame and observation metadata. It keeps two seconds of audio,
previous embeddings and bounded candidate memory. A4 stores O(C^2) sufficient
statistics; A5 stores O(C) temporal state. No storage grows with video length
inside the online model. Experiment logging and offline event summaries are
external to the model and must be reported separately.

The local-file replay adapter indexes native frame timestamps to select inputs;
the deployment push API requires neither a complete file nor future timestamps.
The real-encoder integration test changes all raw observations after several
cutoffs and requires bitwise equality of earlier decisions, gates, candidate
masks and thresholds. Camera/codec transport latency is not covered by this test.

## Alternatives deliberately excluded from the primary method

Learned gates and calibrated classifiers introduce supervised fitting and change
the training-free claim. SNR metadata known only to the corruption generator
would create an oracle method. Unbounded threshold accumulation retains the
suspected failure mechanism. A large reset/forgetting/gating ensemble would
make attribution difficult. Category-specific fusion, additional uncertainty
proxies and reset heuristics remain ablations only if the minimal method works.

## Bounded-state property and recovery limits

For fixed-anchor evidence e_t in [-1,1], update gate g_t in [0,1], and temporal
similarity k_t in [0,1], m_t=(1-eta) k_t m_(t-1)+eta g_t e_t.
Starting at zero and with eta in [0,1], induction gives |m_t|<=1 because
(1-eta)k_t+eta<=1. The threshold clip is nonexpansive, so displacement from
the unbounded fixed anchor is at most Delta before the outer safety clip
(and at most Delta after clipping when the anchor lies within its bounds).

For two trajectories whose future scores, gates and temporal similarities are
identical from time s onward, their state difference satisfies
|d_(s+h)| <= (1-eta)^(h+1)|d_(s-1)|. Threshold differences inherit this
contraction up to Delta and the next similarity factor. This requires shared
subsequent inputs and candidate coordinates; changed normalization or continuing
corruption invalidates that premise. At eta=0 there is no strict contraction.

These elementary boundedness/contraction facts are properties of exponential
forgetting, not novelty claims or guarantees of improved prediction accuracy.
An invariant detector can be inaccurate. The real-burst study therefore reports
clean conditional recall, post-burst FP/FN changes and censored recovery together.

## Reliability proxy limitations

These sigmoid z-scores are not calibrated probabilities. For a positive scalar
a and arbitrary b, z(a*x+b)=z(x) when the numerical variance floor is inactive.
A positive affine compression of raw logits therefore leaves the entropy proxy
unchanged. A model may also be confidently wrong or semantically correct for an
off-screen/audible-only event without being useful for a joint audio-visual
decision. Agreement is not sufficient evidence of correctness; disagreement
can be legitimate. Audit these possibilities using labels only after inference,
and compare task metrics against tuned static fusion before claiming robustness.

The primary alpha is per segment, shared across categories. It uses no
corruption severity, SNR label, or target annotation. Known transport absence is
provided equally to all arms. Category-dependent alpha remains secondary.

Training-free here means no fitted encoder, prompt or gating-network weights.
The small declared scalar searches use labeled development evaluation; this
project does not claim label-free hyperparameter selection. Transfer scalars
are frozen before confirmation, test and AVE task results are inspected.

## Two structural observations about the matched original recurrence

These are elementary consequences of the implemented ridge system, not proposed
novel theorems. They qualify the feedback interpretation.

If a category has never received a positive stored binary decision, its column
of C is zero. The corresponding row/column of C^T C is zero; adding I leaves an
isolated diagonal one and the matching entry of C^T p is zero. Therefore w_c=0
and that category's threshold remains at its initial value until history is
seeded by a positive decision. A forced wrong positive can open this update
path; a wrong negative can prevent or postpone it. This statement assumes the
BBSE recurrence, fixed coordinates and no external history initialization.

For a constant nonnegative score vector p, a fixed admissible set and the
audio recurrence without the cosine factor, let y=1[p>tau_0] initially.
If all previous decisions equal y, then C=p y^T and

    w = (||p||^2 / (1 + ||p||^2 ||y||^2)) y.

Weights are nonnegative on the initially positive support and zero elsewhere.
Thresholds can decrease on that support and stay unchanged elsewhere; the
decisions therefore remain y by induction. The same conclusion holds with a
nonnegative temporal multiplier. It need not hold with changing scores,
changing candidates, negative cosine multipliers or interventions.

Thus the matched original audio recurrence cannot create temporal decision
variation from a repeated whole-clip score vector. Segment-local audio supplies
new information; it is an input change that must be separated from A1/A2 gains.
Regression checks cover unseeded columns, a seeded wrong history entry, and
constant-score decision invariance. This does not show that feedback is always
harmful when real segment scores vary.

## Cumulative-count attenuation in original AV2A

For the implemented ridge-one solution w=(C^T C+I)^(-1) C^T p, the operator
norm is at most 1/2, since each singular-value gain is sigma/(sigma^2+1).
With K candidate coordinates, scores in [0,1], |k|<=1 and gamma>=0, every
original threshold update satisfies

    |tau_t(c)-tau_(t-1)(c)| <= (tau_0/2) sqrt(K) exp(-gamma N_(t-1)(c)).

N is the cumulative number of earlier positive pseudo-labels and never decays.
This is a bound on each update, not proof that the infinite future displacement
is zero: a category count can stop growing while small updates continue.
For frequently positive classes, however, the exponential count term can
make later adaptation extremely small. Early history may thus remain influential
through a nearly stationary threshold even when subsequent update magnitudes
look stable. This is a competing explanation for low long-stream drift, not
evidence that original feedback always amplifies errors.

The argument uses the original ridge regularization already present in AV2A;
it does not assume unregularized inversion or positive weights/cosines. A test
covers correlated history and signed temporal similarities. Continuous logs
now record original positive counts and bounded evidence states after each
emission, outside the predictive state, so this hypothesis can be checked in
the planned real streaming comparison. No large experiment was started.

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

## Frozen-setting recovery qualification

The complete development freeze selects A2 eta=0.5, Delta=0.1 and A5 eta=0.1,
Delta=0.05. At threshold tolerance 0.001, the same sufficient worst-case formula
gives 9 and 45 observed restored-input bins, respectively. These are bounds,
not measured delays. The fixed 100-second staged profile has only ten final
clean seconds, and pure state analysis can start later because the previous
embedding must also recover. Its horizon cannot establish A5's worst-case
guarantee. Keep finite-horizon censoring and measured accuracy; do not extend
the declared protocol after inspecting recovery just to obtain a positive result.
