# Detection-stage attribution: saved clean development selection

Source: sweep-static-clean-20260924T140255421225, full_vocabulary-a0.45-t0.65-r0.85, clean-seed13.
Reconstructed only stage-1 decisions from cached arrays; final predictions are read unchanged.

| Head | Target bins | Final TP | Candidate excluded | Stage-1 missed | Verification removed TP | Stage-1 FP | Final FP |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| audio | 2106 | 1198 | 83 | 148 | 677 | 6981 | 970 |
| combined | 1345 | 1009 | 7 | 35 | 294 | 7115 | 680 |
| video | 1593 | 1070 | 30 | 94 | 399 | 8776 | 887 |

These pooled bin counts are not the original per-video/class-macro headline metric.
Verification removes both substantial false positives and true positives; removing it is not shown to improve F1.
The candidate oracle is a ground-truth-assisted segment ceiling, not a deployable or event-metric result.
This clean-selected development diagnostic is not final robust selection or held-out evidence.
