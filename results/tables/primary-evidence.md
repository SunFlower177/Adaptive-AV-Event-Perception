# Primary comparison evidence from saved reports

Effects are candidate minus reference in percentage points. Interval signs are not support decisions.

## LLP / clip_clap / development / offline

Scope: robust; n=166; metric=avg_type.
Primary interval: exploratory pointwise; selection uncertainty excluded. Clean intervals are pointwise.

| Candidate minus reference | Family mean effect [95% interval] | Interval sign | Clean effect [95% pointwise interval] |
| --- | ---: | --- | ---: |
| A1 minus A0-segment | +0.0114 [-0.0468, +0.0703] | unresolved | -0.2137 [-0.5551, -0.0201] |
| A2 minus A0-segment | -0.5317 [-0.8735, -0.2183] | negative | -0.4973 [-1.1664, +0.1258] |
| A2 minus control_static_threshold | +0.0715 [-0.1022, +0.2374] | unresolved | +0.2325 [-0.1036, +0.5978] |
| A2 minus control_safeguarded_bbse | -0.5344 [-0.8209, -0.2685] | negative | -0.5595 [-1.1171, -0.0493] |
| A3 minus A1 | -0.4801 [-0.8714, -0.1231] | negative | -0.2431 [-1.1077, +0.5727] |

Source: results/processed/selection/sweep-components-robust-20260925T052737642474-groups.json; SHA-256 152b48db2ff508053f340c78dd99eb5f9b8df5fdcfef2d8a9177b84113791a0e.

[PNG figure](../figures/primary-evidence-sweep-components-robust-20260925T052737642474.png)

[PDF figure](../figures/primary-evidence-sweep-components-robust-20260925T052737642474.pdf)

## LLP / clip_clap / development / cached causal prefix

Scope: robust; n=166; metric=avg_type.
Primary interval: exploratory pointwise; selection uncertainty excluded. Clean intervals are pointwise.

| Candidate minus reference | Family mean effect [95% interval] | Interval sign | Clean effect [95% pointwise interval] |
| --- | ---: | --- | ---: |
| A5 minus A4 | -2.1773 [-2.7790, -1.5816] | negative | -2.5311 [-3.4906, -1.6206] |

Source: results/processed/evaluation/matrix-causal-development-20260925T065628901706.json; SHA-256 4069bdccdcaeabd15e48372edfcff331196ab6008fa918f1163a37fde23db93e.

[PNG figure](../figures/primary-evidence-matrix-causal-development-20260925T065628901706.png)

[PDF figure](../figures/primary-evidence-matrix-causal-development-20260925T065628901706.pdf)

## Interpretation limits

- Development estimates exclude selection uncertainty
- Offline held-out primary intervals are simultaneous only within each declared contrast family
- Clean tradeoff intervals are pointwise; absence of resolved harm is not proof of noninferiority
- Representative conditions do not establish full-matrix robustness
- Cached causal prefix comparisons do not measure live latency
- Support also requires mechanism, static-control, transfer and streaming evidence as applicable
- Missing experiments are absent, not assigned zero or inferred from available runs
