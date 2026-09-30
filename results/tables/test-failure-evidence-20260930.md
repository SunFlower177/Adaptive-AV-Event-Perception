# Saved-output failure evidence: test

Clean population: 947 clips. Descriptive; no new inference or statistical intervals.

Original metrics average per-video class-macro scores. Pooled metrics sum class counts over the dataset.
Changing aggregation changes the estimand; pooled gains do not override the frozen primary outcome.

| Trial | Head | Original segment F1 | Pooled segment F1 | Original event F1 | Pooled event F1 |
| --- | --- | ---: | ---: | ---: | ---: |
| A0-segment | audio | 46.8539 | 57.8128 | 43.4228 | 46.1253 |
| A0-segment | video | 52.5772 | 62.5723 | 50.0123 | 52.8662 |
| A0-segment | combined | 53.2037 | 65.3563 | 46.4625 | 48.9498 |
| A1 | audio | 46.8539 | 57.8128 | 43.4228 | 46.1253 |
| A1 | video | 52.5772 | 62.5723 | 50.0123 | 52.8662 |
| A1 | combined | 53.3757 | 65.4790 | 46.6913 | 49.1649 |
| A2 | audio | 46.9847 | 58.2090 | 43.9036 | 46.8790 |
| A2 | video | 52.4597 | 62.5867 | 49.7835 | 52.6941 |
| A2 | combined | 52.7979 | 65.5657 | 46.3223 | 49.0614 |
| A3 | audio | 47.0643 | 58.4642 | 44.1717 | 47.5237 |
| A3 | video | 52.4933 | 62.7322 | 49.7659 | 52.6899 |
| A3 | combined | 52.8783 | 65.7658 | 46.4367 | 49.1901 |
| A4 | audio | 37.1644 | 52.7689 | 34.2716 | 35.5180 |
| A4 | video | 39.2001 | 54.9170 | 36.7146 | 36.1997 |
| A4 | combined | 50.2605 | 61.5832 | 45.4445 | 44.5178 |
| A5 | audio | 34.9003 | 56.6898 | 29.8330 | 31.5182 |
| A5 | video | 37.9114 | 59.7725 | 33.2426 | 29.8750 |
| A5 | combined | 47.1466 | 62.9607 | 39.1247 | 36.7334 |

## Clean paired changes

| Candidate minus reference | Head | Changed bins | Changed clips | TP gained/lost | FP added/removed | Original segment F1 change (pp) |
| --- | --- | ---: | ---: | --- | --- | ---: |
| A1 minus A0-segment | audio | 0 | 0 | 0/0 | 0/0 | +0.0000 |
| A1 minus A0-segment | video | 0 | 0 | 0/0 | 0/0 | +0.0000 |
| A1 minus A0-segment | combined | 173 | 30 | 26/15 | 61/71 | +0.1720 |
| A2 minus control_static_threshold | audio | 234 | 80 | 26/58 | 97/53 | -0.1990 |
| A2 minus control_static_threshold | video | 119 | 22 | 17/6 | 75/21 | +0.0665 |
| A2 minus control_static_threshold | combined | 93 | 20 | 27/10 | 34/22 | +0.1272 |
| A5 minus A4 | audio | 6906 | 832 | 0/1361 | 0/5545 | -2.2641 |
| A5 minus A4 | video | 4591 | 698 | 0/727 | 0/3864 | -1.2886 |
| A5 minus A4 | combined | 3017 | 617 | 23/801 | 58/2135 | -3.1139 |

## Selected clean cases

Largest decrease and increase in original joint segment F1 among clips with joint targets; deterministic clip-ID ties.

| Candidate minus reference | Direction | Clip | Joint F1 change (pp) |
| --- | --- | --- | ---: |
| A1 minus A0-segment | decline | BkUdwj5JR0Q_20_30 | -16.6667 |
| A1 minus A0-segment | improvement | ClDte4kdW6E_0_10 | +94.1176 |
| A2 minus control_static_threshold | decline | B52GT8H-Xh8_70_80 | -50.0000 |
| A2 minus control_static_threshold | improvement | 4iJQqql5fNo_30_40 | +100.0000 |
| A5 minus A4 | decline | 5G6b_QWL3nY_60_70 | -67.5000 |
| A5 minus A4 | improvement | 7OxK7UvZ5S8_150_160 | +75.0000 |

## Limits

- Post-hoc descriptive analysis; no method selection
- Clean pooled metrics supplement and do not replace original video-averaged metrics
- Selected cases show both signs and do not estimate population frequency
- All-cell counts repeat videos across conditions; not independent evidence units
- Duration recall is mean target-event bin recall, not event detection recall
- Interval-cache hashes were first catalogued by the reconstruction audits
- Cached causal diagnostics do not measure live latency or recovery

Full-precision tables, stage counts, duration summaries and exact-case traces are indexed in results/processed/failures/test-failure-evidence-20260930.json.
