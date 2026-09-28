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

## LLP / clip_clap / confirmation / offline

Scope: robust; n=339; metric=avg_type.
Primary interval: approximate simultaneous 95%; declared offline contrast family. Clean intervals are pointwise.

| Candidate minus reference | Family mean effect [95% interval] | Interval sign | Clean effect [95% pointwise interval] |
| --- | ---: | --- | ---: |
| A1 minus A0-segment | +0.0001 [-0.0760, +0.0763] | unresolved | +0.0145 [-0.2360, +0.2898] |
| A2 minus A0-segment | -0.1733 [-0.5533, +0.2066] | unresolved | -0.0275 [-0.7420, +0.6289] |
| A2 minus control_static_threshold | -0.0385 [-0.2618, +0.1848] | unresolved | -0.1289 [-0.4735, +0.1855] |
| A2 minus control_safeguarded_bbse | -0.1766 [-0.5357, +0.1825] | unresolved | -0.1981 [-0.8740, +0.4497] |
| A3 minus A1 | -0.1202 [-0.5457, +0.3054] | unresolved | +0.0379 [-0.6530, +0.6755] |

Source: results/processed/evaluation/matrix-llp-confirmation-20260928T024627560649.json; SHA-256 a05d9d1222d802e65aa5e71081b3b1a10d63a1f1f3583214b6c182011029fc9f.

[PNG figure](../figures/primary-evidence-matrix-llp-confirmation-20260928T024627560649.png)

[PDF figure](../figures/primary-evidence-matrix-llp-confirmation-20260928T024627560649.pdf)

## LLP / clip_clap / confirmation / cached causal prefix

Scope: robust; n=339; metric=avg_type.
Primary interval: pointwise 95%; separate single causal contrast. Clean intervals are pointwise.

| Candidate minus reference | Family mean effect [95% interval] | Interval sign | Clean effect [95% pointwise interval] |
| --- | ---: | --- | ---: |
| A5 minus A4 | -2.0765 [-2.4664, -1.7048] | negative | -2.1465 [-2.7811, -1.5380] |

Source: results/processed/evaluation/matrix-causal-confirmation-20260928T072631160958.json; SHA-256 1ae56927d3f06014c83f5af5253ffd191ed8b4996208821abd0a22872af416ce.

[PNG figure](../figures/primary-evidence-matrix-causal-confirmation-20260928T072631160958.png)

[PDF figure](../figures/primary-evidence-matrix-causal-confirmation-20260928T072631160958.pdf)

## Interpretation limits

- Development estimates exclude selection uncertainty
- Offline held-out primary intervals are simultaneous only within each declared contrast family
- Clean tradeoff intervals are pointwise; absence of resolved harm is not proof of noninferiority
- Representative conditions do not establish full-matrix robustness
- Cached causal prefix comparisons do not measure live latency
- Support also requires mechanism, static-control, transfer and streaming evidence as applicable
- Missing experiments are absent, not assigned zero or inferred from available runs
