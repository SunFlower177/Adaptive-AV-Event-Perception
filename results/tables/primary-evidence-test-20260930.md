# Primary comparison evidence from saved reports

Effects are candidate minus reference in percentage points. Interval signs are not support decisions.

## LLP / clip_clap / test / offline

Scope: robust; n=947; metric=avg_type.
Primary interval: approximate simultaneous 95%; declared offline contrast family. Clean intervals are pointwise.

| Candidate minus reference | Family mean effect [95% interval] | Interval sign | Clean effect [95% pointwise interval] |
| --- | ---: | --- | ---: |
| A1 minus A0-segment | -0.0161 [-0.0475, +0.0153] | unresolved | +0.0573 [-0.0108, +0.1522] |
| A2 minus A0-segment | -0.3013 [-0.5133, -0.0893] | negative | -0.1309 [-0.4541, +0.1907] |
| A2 minus control_static_threshold | +0.0289 [-0.0740, +0.1319] | unresolved | -0.0018 [-0.1456, +0.1624] |
| A2 minus control_safeguarded_bbse | -0.3097 [-0.4999, -0.1194] | negative | -0.2000 [-0.4867, +0.0863] |
| A3 minus A1 | -0.3087 [-0.5406, -0.0768] | negative | -0.1236 [-0.4605, +0.2154] |

Source: results/processed/evaluation/matrix-llp-test-20260929T231354821493.json; SHA-256 7ac91ae0f87d94f938f937d7d1427826c90db52410d41dece4e8aebfb3d482de.

[PNG figure](../figures/primary-evidence-matrix-llp-test-20260929T231354821493.png)

[PDF figure](../figures/primary-evidence-matrix-llp-test-20260929T231354821493.pdf)

## LLP / clip_clap / test / cached causal prefix

Scope: robust; n=947; metric=avg_type.
Primary interval: pointwise 95%; separate single causal contrast. Clean intervals are pointwise.

| Candidate minus reference | Family mean effect [95% interval] | Interval sign | Clean effect [95% pointwise interval] |
| --- | ---: | --- | ---: |
| A5 minus A4 | -2.1318 [-2.3939, -1.8946] | negative | -2.2222 [-2.6192, -1.8444] |

Source: results/processed/evaluation/matrix-causal-test-20260930T050419445614.json; SHA-256 3dab30c33b0e7daf77e10f8e1dc04b6f3a1e722f8b2a14cc032bebfc74b88a40.

[PNG figure](../figures/primary-evidence-matrix-causal-test-20260930T050419445614.png)

[PDF figure](../figures/primary-evidence-matrix-causal-test-20260930T050419445614.pdf)

## Interpretation limits

- Development estimates exclude selection uncertainty
- Offline held-out primary intervals are simultaneous only within each declared contrast family
- Clean tradeoff intervals are pointwise; absence of resolved harm is not proof of noninferiority
- Representative conditions do not establish full-matrix robustness
- Cached causal prefix comparisons do not measure live latency
- Support also requires mechanism, static-control, transfer and streaming evidence as applicable
- Missing experiments are absent, not assigned zero or inferred from available runs
