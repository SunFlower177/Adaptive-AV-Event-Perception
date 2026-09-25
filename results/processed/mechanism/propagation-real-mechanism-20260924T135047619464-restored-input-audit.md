# Saved-trajectory recovery audit

No encoder or prediction inference. Previous embeddings are included in the restored-input criterion.

| Condition | Rule | Clips | Changed future bins | Threshold displacement AUC | Damaged-suffix conditional F1 |
| --- | --- | ---: | ---: | ---: | ---: |
| blur_severe | bounded | 100 | 0.0400 | 0.010508 | 43.9041 |
| blur_severe | oracle_clean_history | 100 | 0.3800 | 0.119301 | 38.1787 |
| blur_severe | original | 100 | 1.4100 | 0.225333 | 36.6345 |
| blur_severe | safeguarded_bbse | 100 | 1.1800 | 0.187965 | 37.8815 |
| blur_severe | static | 100 | 0.0000 | 0.000000 | 43.9363 |
| noise_0db | bounded | 100 | 0.0000 | 0.005134 | 44.2009 |
| noise_0db | oracle_clean_history | 100 | 0.0500 | 0.012610 | 37.2781 |
| noise_0db | original | 100 | 0.5700 | 0.089160 | 37.0410 |
| noise_0db | safeguarded_bbse | 100 | 0.5300 | 0.084476 | 37.8860 |
| noise_0db | static | 100 | 0.0000 | 0.000000 | 44.1816 |

These are candidate-conditional default-setting diagnostics, not held-out task results. Both old and audited suffix analyses are retained.
