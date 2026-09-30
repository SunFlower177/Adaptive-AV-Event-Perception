# Primary comparison evidence from saved reports

Effects are candidate minus reference in percentage points. Interval signs are not support decisions.

## AVE / clip_clap / test / offline

Scope: representative; n=402; metric=combined_canonical_accuracy.
Primary interval: approximate simultaneous 95%; declared offline contrast family. Clean intervals are pointwise.

| Candidate minus reference | Family mean effect [95% interval] | Interval sign | Clean effect [95% pointwise interval] |
| --- | ---: | --- | ---: |
| A1 minus A0-segment | -0.2405 [-0.6969, +0.2160] | unresolved | -0.1990 [-0.5721, +0.0995] |
| A2 minus A0-segment | -0.5721 [-1.3350, +0.1907] | unresolved | -0.0746 [-0.8955, +0.6723] |
| A2 minus control_static_threshold | -0.0083 [-0.2944, +0.2778] | unresolved | +0.1244 [-0.1244, +0.4975] |
| A2 minus control_safeguarded_bbse | -0.3648 [-1.0565, +0.3268] | unresolved | +0.0995 [-0.5479, +0.7214] |
| A3 minus A1 | -0.3731 [-1.0796, +0.3333] | unresolved | -0.1244 [-0.8955, +0.6219] |

Source: results/processed/evaluation/matrix-ave-test-20260930T063934423413.json; SHA-256 06024134890d41159936cda8ca52fc55c9a1dab16734c33352b6047b3ec698ab.

[PNG figure](../figures/primary-evidence-matrix-ave-test-20260930T063934423413.png)

[PDF figure](../figures/primary-evidence-matrix-ave-test-20260930T063934423413.pdf)

## Interpretation limits

- Development estimates exclude selection uncertainty
- Offline held-out primary intervals are simultaneous only within each declared contrast family
- Clean tradeoff intervals are pointwise; absence of resolved harm is not proof of noninferiority
- Representative conditions do not establish full-matrix robustness
- Cached causal prefix comparisons do not measure live latency
- Support also requires mechanism, static-control, transfer and streaming evidence as applicable
- Missing experiments are absent, not assigned zero or inferred from available runs
