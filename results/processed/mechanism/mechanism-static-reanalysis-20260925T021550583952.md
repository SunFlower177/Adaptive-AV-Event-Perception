# Static control of the saved real-burst mechanism study

Generated from mechanism-static-reanalysis-20260925T021550583952; source run SHA256 11fad58514def2e8c48a5accfcc044ff59e0d645865bbddb39f134894c70ed41.
Command: python -m research.report_static_proximity --run-id mechanism-static-reanalysis-20260925T021550583952
This adds a new static control to saved score trajectories. Existing rule predictions and encoders were not rerun.
The population is the existing 100-clip development diagnostic with fixed clean oracle candidates and default scalars.
These are candidate-conditional results, not full deployment metrics or evidence against every tuned A2 setting.

| Condition | Rule | Clips | Clean F1 (%) | Clean recall (%) | Post-burst F1 (%) | Future decisions changed | Threshold displacement area |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| blur_severe | bounded | 100 | 45.1386 | 88.7712 | 43.9041 | 0.0400 | 0.010508 |
| blur_severe | oracle_clean_history | 100 | 40.0371 | 92.4856 | 38.1787 | 0.3800 | 0.119301 |
| blur_severe | original | 100 | 40.0371 | 92.4856 | 36.6345 | 1.4100 | 0.225333 |
| blur_severe | safeguarded_bbse | 100 | 40.6829 | 91.6523 | 37.8815 | 1.1800 | 0.187965 |
| blur_severe | static | 100 | 45.1227 | 88.7712 | 43.9363 | 0.0000 | 0.000000 |
| noise_0db | bounded | 100 | 45.1386 | 88.7712 | 43.9396 | 0.0000 | 0.007988 |
| noise_0db | oracle_clean_history | 100 | 40.0371 | 92.4856 | 37.7517 | 0.0500 | 0.015763 |
| noise_0db | original | 100 | 40.0371 | 92.4856 | 37.4892 | 0.6800 | 0.107165 |
| noise_0db | safeguarded_bbse | 100 | 40.6829 | 91.6523 | 38.2348 | 0.6300 | 0.102527 |
| noise_0db | static | 100 | 45.1227 | 88.7712 | 43.9363 | 0.0000 | 0.000000 |

| Static minus bounded contrast | Mean difference (pp) | Paired 95% interval | Pairs |
| --- | ---: | --- | ---: |
| blur_severe: suffix_damaged_f1 | 0.0322 | [0.0000, 0.0906] | 100 |
| noise_0db: clean_conditional_f1 | -0.0158 | [-0.0784, 0.0356] | 100 |
| noise_0db: clean_conditional_recall | 0.0000 | [0.0000, 0.0000] | 82 |
| noise_0db: suffix_damaged_f1 | -0.0033 | [-0.0931, 0.0773] | 100 |

Recall excludes videos with no positive target inside the clean candidate set; its paired sample is smaller. Zero empirical variance produces a degenerate bootstrap interval and does not imply population certainty.

Bounded and static clean decisions differ in 6 of 10760 candidate class-bins across 6 clips.
Clean bounded-threshold absolute displacement from the static anchor: median=0.000389, p95=0.006358, max=0.055286.

Interpretation: the default bounded detector behaves nearly statically on these recordings. Reduced drift alone does not establish a useful adaptive mechanism. Static thresholds trivially avoid history drift once scores recover, while remaining potentially inaccurate. The tuned static-threshold task comparator is essential. Preserve this result even if another configuration later improves a metric.

Remaining discriminator: frozen held-out task performance and recovery against the independently tuned static control, with clean recall/false-positive tradeoffs and proposed-state ablations. No grid expansion is justified by this diagnostic.
