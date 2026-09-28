# Saved-output failure evidence: confirmation

Clean population: 339 clips. Descriptive; no new inference or statistical intervals.

Original metrics average per-video class-macro scores. Pooled metrics sum class counts over the dataset.
Changing aggregation changes the estimand; pooled gains do not override the frozen primary outcome.

| Trial | Head | Original segment F1 | Pooled segment F1 | Original event F1 | Pooled event F1 |
| --- | --- | ---: | ---: | ---: | ---: |
| A0-segment | audio | 48.8281 | 59.6354 | 45.5539 | 49.1779 |
| A0-segment | video | 51.0749 | 61.3806 | 48.6644 | 51.5464 |
| A0-segment | combined | 53.1211 | 64.3242 | 45.6244 | 46.6346 |
| A1 | audio | 48.8281 | 59.6354 | 45.5539 | 49.1779 |
| A1 | video | 51.0749 | 61.3806 | 48.6644 | 51.5464 |
| A1 | combined | 53.1647 | 64.7444 | 45.6244 | 46.6346 |
| A2 | audio | 48.9293 | 59.8848 | 45.8292 | 49.4530 |
| A2 | video | 51.5811 | 61.7769 | 49.1069 | 51.9362 |
| A2 | combined | 52.4311 | 64.8037 | 45.8374 | 46.8900 |
| A3 | audio | 48.8425 | 59.9977 | 45.8555 | 49.6741 |
| A3 | video | 51.7364 | 61.8856 | 48.7135 | 51.5323 |
| A3 | combined | 52.6024 | 64.6941 | 45.8210 | 46.6507 |
| A4 | audio | 37.9513 | 53.5754 | 34.5034 | 35.7208 |
| A4 | video | 39.5562 | 54.5574 | 37.0738 | 34.9228 |
| A4 | combined | 50.2800 | 60.0189 | 45.1491 | 42.6096 |
| A5 | audio | 35.7213 | 57.1395 | 30.4390 | 32.0323 |
| A5 | video | 38.1805 | 58.8729 | 33.9753 | 28.7093 |
| A5 | combined | 47.4463 | 61.4245 | 39.5837 | 36.9284 |

## Clean paired changes

| Candidate minus reference | Head | Changed bins | Changed clips | TP gained/lost | FP added/removed | Original segment F1 change (pp) |
| --- | --- | ---: | ---: | --- | --- | ---: |
| A1 minus A0-segment | audio | 0 | 0 | 0/0 | 0/0 | +0.0000 |
| A1 minus A0-segment | video | 0 | 0 | 0/0 | 0/0 | +0.0000 |
| A1 minus A0-segment | combined | 53 | 9 | 10/2 | 9/32 | +0.0436 |
| A2 minus control_static_threshold | audio | 85 | 31 | 4/5 | 44/32 | +0.2123 |
| A2 minus control_static_threshold | video | 55 | 12 | 9/21 | 17/8 | -0.2833 |
| A2 minus control_static_threshold | combined | 42 | 10 | 9/12 | 13/8 | -0.3157 |
| A5 minus A4 | audio | 2245 | 292 | 0/448 | 0/1797 | -2.2300 |
| A5 minus A4 | video | 1487 | 226 | 0/241 | 0/1246 | -1.3757 |
| A5 minus A4 | combined | 1151 | 229 | 13/301 | 21/816 | -2.8337 |

## Selected clean cases

Largest decrease and increase in original joint segment F1 among clips with joint targets; deterministic clip-ID ties.

| Candidate minus reference | Direction | Clip | Joint F1 change (pp) |
| --- | --- | --- | ---: |
| A1 minus A0-segment | decline | H74oGbW1sw8_10_20 | -80.0000 |
| A1 minus A0-segment | improvement | -2YWkWhIVtQ_30_40 | +100.0000 |
| A2 minus control_static_threshold | decline | CmjceF4lpVg_150_160 | -88.8889 |
| A2 minus control_static_threshold | improvement | 9jS1INXlQ1w_160_170 | +12.5313 |
| A5 minus A4 | decline | CmjceF4lpVg_150_160 | -48.5830 |
| A5 minus A4 | improvement | 54Ool76D12Q_70_80 | +40.0000 |

## Limits

- Post-hoc descriptive analysis; no method selection
- Clean pooled metrics supplement and do not replace original video-averaged metrics
- Selected cases show both signs and do not estimate population frequency
- All-cell counts repeat videos across conditions; not independent evidence units
- Duration recall is mean target-event bin recall, not event detection recall
- Interval-cache hashes were first catalogued by the reconstruction audits
- Cached causal diagnostics do not measure live latency or recovery

Full-precision tables, stage counts, duration summaries and exact-case traces are indexed in results/processed/failures/confirmation-failure-evidence-20260928.json.
