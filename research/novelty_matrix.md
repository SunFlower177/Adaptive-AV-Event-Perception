# Provisional novelty and contribution matrix

| Idea | Status | Relevant prior art | What could be task-specific here | Evidence still required |
| --- | --- | --- | --- | --- |
| Input-dependent modality weights | Established | DaWin, CoRiM, EVACap, UDML, CL-DMDF | A minimal frozen-score gate evaluated under AVEP degradation | Beat tuned static and hard-selection controls; diagnose proxy reliability |
| Entropy, disagreement and temporal similarity | Established tools | Uncertainty fusion, AV2A and cross-modal consistency methods | Their constrained role in modality-specific threshold evidence | Component ablations; confident-error cases |
| Bounded leaky state and forgetting | Established control/online-learning principles | DynaPrompt, AVReCAP/AV-CTTA, temporal adaptation and filtering | Replacing AV2A adaptive-binary feedback with fixed-anchor evidence and an explicit displacement bound | Real corruption interventions, useful accuracy tradeoff, safeguarded comparator |
| Cross-modal training-free AV event decisions | Already addressed directly | AV2A, SCoPE, OV-AVEL; Cue2Rule uses a trained policy | Reliability under missing/degraded sensors with causal state | Matched populations, fair preprocessing and current closest-work comparisons |
| Streaming AV parsing | Established task | PreFM, MiDl, AVReCAP/AV-CTTA, LSA (image streams) | Frozen-encoder causal projection of AV2A with executable raw-prefix tests | Long-stream drift, transitions, bounded memory and end-to-end latency |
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
A2, prefer A2. If neither improves task performance, present the negative result
and reproduction/mechanism findings as the thesis outcome; do not invent an
accuracy or novelty claim.
