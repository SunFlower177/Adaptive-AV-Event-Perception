# Provisional novelty and contribution matrix

Final scientific adjudication (30 September 2026): the studies listed below
are complete within the approved P0 scope. Offline A1 efficacy is unresolved;
specified A2/A3 contrasts are negative. Bounded state is less sensitive in the
controlled intervention, but incremental accuracy over static remains unresolved.
Synthetic continuous A5 gains do not establish that bounded adaptation is needed.
The table's evidence requirements are conditions for stronger contribution
claims, not a request to keep experimenting until a positive result appears.

| Idea | Status | Relevant prior art | What could be task-specific here | Evidence still required |
| --- | --- | --- | --- | --- |
| Input-dependent modality weights | Established | DaWin, CoRiM, EVACap, UDML, CL-DMDF | A minimal frozen-score gate evaluated under AVEP degradation | Beat tuned static and hard-selection controls; diagnose proxy reliability |
| Entropy, disagreement and temporal similarity | Established tools | Uncertainty fusion, AV2A and cross-modal consistency methods | Their constrained role in modality-specific threshold evidence | Component ablations; confident-error cases |
| Bounded leaky state and forgetting | Established control/online-learning principles | DynaPrompt, AVReCAP/AV-CTTA, temporal adaptation and filtering | Replacing AV2A adaptive-binary feedback with fixed-anchor evidence and an explicit displacement bound | Real corruption interventions, useful accuracy tradeoff, safeguarded comparator |
| Cross-modal training-free AV event decisions | Already addressed directly | AV2A, SCoPE, OV-AVEL; Cue2Rule uses a trained policy | Reliability under missing/degraded sensors with causal state | Matched populations, fair preprocessing and current closest-work comparisons |
| Streaming/online multimodal processing | Established task family; granularity varies | PreFM, MiDl, AVReCAP/AV-CTTA, LSA (image streams) | Frozen-encoder causal projection of AV2A with executable raw-prefix tests | Long-stream drift, transitions, bounded memory and end-to-end latency |
| Correct export, stable order, duration checks, metric fixes | Engineering/reproduction | Original repository audit | Reproducible foundation | Regression tests and explicit historical-versus-fixed reports; no novelty claim |
| Robustness and intervention protocol | Potential empirical contribution | AVTrustBench and robustness literature | Label-valid modality-specific event evaluation plus counterfactual threshold history | Representative conditions, paired statistics and retained negative results |

Links and bibliographic details are in literature_review.md. An unlocated paper
is not evidence that an idea is new. No “first” claim is authorized by this audit.

Provisional thesis narrative: study when training-free AV event decisions remain
useful as sensing quality and available temporal context change. Establish a
matched baseline, isolate history-feedback effects, test a minimal bounded state,
and measure what is lost when the same system must emit causal predictions.

A possible paper contribution would be a supported mechanism analysis plus a
small effective replacement and a reproducible causal/robustness protocol.
If A1 fails, remove fusion from the principal method. If A3 does not improve on
the best individually supported component, prefer that component. If neither improves task performance, present the negative result
and reproduction/mechanism findings as the thesis outcome; do not invent an
accuracy or novelty claim.


The 25 September mechanism audit distinguishes persistent algorithm state from
one-step embedding carryover. This strengthens attribution but does not by
itself establish a novel adaptation method. The static-threshold counterexample
remains material: the default bounded rule can suppress drift largely by
behaving almost statically. Online label-shift guarantees in ICML 2018, CVPR
2025 and UAI 2026 provide relevant prior theory with different assumptions;
see the qualified review rather than claiming AV2A uses an inherently invalid
joint-confusion normalization.

## Evidence-conditioned narrative after development selection

The completed development comparisons do not currently justify a new effective
fusion or threshold method: A1 is essentially tied with tuned A0, A2/A3 trail
the original/safeguarded controls, and transferred A5 trails A4. This does not
prove a universal impossibility or replace held-out tests.

A defensible thesis can still ask when apparent confidence, stable threshold
state and actual event quality disagree, and what the full offline pipeline
loses under strict streaming constraints. The identified fallback ranking
mechanism and near-static bounded decisions are empirical explanations to
validate, not stand-alone novelty claims. A possible paper narrative is a
reproducible robustness/causality audit with retained negative results; its
publishability and contribution strength remain provisional. Baseline repairs,
standard forgetting bounds and merely using dynamic weights do not become
algorithmic contributions because an improvement claim failed.

## 28 September: sharper comparison boundaries

The current primary-source review resolves MALO's and LASU's training status
and AVReCAP's revised method/venue. See literature_review.md for exact sources,
versions and inspected sections. Prior online adaptation and bounded-memory
ideas remain established. The target distinction is the task/protocol:
fixed-parameter AVEP decisions with explicit raw-prefix timing and feedback
interventions. This distinction alone is not a contribution claim.

Complete confirmation still does not establish an A1/A2/A3 gain. Preserve
the A5 primary-metric deficit alongside its clean pooled-segment tradeoff.
The provisional narrative therefore remains a reproducible mechanism,
robustness and causality study unless independent evidence supports an
effective replacement. Do not present standard calibration, forgetting,
dynamic fusion, frozen encoders or the absence of a matched prior paper as
novel algorithmic contributions.

## 30 September: additional close prior art and current evidence

The targeted refresh in literature_review.md adds a direct diagnostic precedent
for negative quality-fusion findings, plus training-free AV generation and
spatial-refinement gates. Learned geometric reliability and restoration methods
also reinforce that confidence is not automatically sensor quality.
Do not claim any of these general ideas, or simply obtaining a negative fusion
result, as new. The exact inspected versions and training requirements are
recorded in results/processed/literature-review-20260930.json.

Current evidence is narrower than an effective universal A1/A2/A3 replacement:
independent LLP test does not support the primary A1 gain, and specified A2/A3
contrasts are negative. Raw continuous A5-versus-A4 improves, but a static
threshold retains most of the gain and misses increase. The thesis can analyze
this context dependence and precision/recall tradeoff; bounded state alone is
not established as the necessary cause. Completed mechanism, transfer and A2
factor evidence likewise does not establish incremental adaptation accuracy.
The consolidated final_report.md states the supported scopes. The paper narrative
remains provisional; no novel or universally superior replacement is claimed.
