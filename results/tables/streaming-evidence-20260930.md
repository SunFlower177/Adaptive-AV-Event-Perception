# Streaming evidence

Generated from complete stored reports; no new inference, tuning or intervals.

## Original clip Type@segment

| Profile | Contrast | Reference Type F1 | Candidate Type F1 | Difference (pp) | 95% CI (pp) |
| --- | --- | --- | --- | --- | --- |
| clean | A5 - A4 | 25.39840 | 38.19502 | +12.79663 | [+11.61604, +14.20812] |
| clean | A4_oracle_reset - A4 | 25.39840 | 41.45078 | +16.05239 | [+14.83291, +17.41175] |
| clean | A5_oracle_reset - A5 | 38.19502 | 39.36949 | +1.17447 | [+0.86358, +1.49023] |
| staged_noise_blur | A5 - A4 | 22.81990 | 33.40833 | +10.58842 | [+9.43079, +11.96879] |
| staged_noise_blur | A4_oracle_reset - A4 | 22.81990 | 36.67146 | +13.85155 | [+12.58374, +15.28728] |
| staged_noise_blur | A5_oracle_reset - A5 | 33.40833 | 34.26990 | +0.86157 | [+0.60005, +1.11521] |

Primary: staged A5 minus A4. Paired bootstrap uses 32 complete stream groups,
averaging order/seed replicates before resampling. Other rows are secondary.

## Fixed component controls

| Profile | Contrast | Reference Type F1 | Candidate Type F1 | Difference (pp) | 95% CI (pp) |
| --- | --- | --- | --- | --- | --- |
| clean | A4-W16 - A4 | 25.39840 | 24.63828 | -0.76011 | [-1.11312, -0.35948] |
| clean | A4-W4 - A4 | 25.39840 | 25.64271 | +0.24431 | [-0.02973, +0.50638] |
| clean | A5-W16 - A5 | 38.19502 | 36.44719 | -1.74784 | [-2.15855, -1.34536] |
| clean | A5-W4 - A5 | 38.19502 | 39.09349 | +0.89847 | [+0.61745, +1.17814] |
| clean | A5-fixed-fusion - A5 | 38.19502 | 37.96706 | -0.22796 | [-0.53582, +0.05419] |
| clean | A5-static-threshold - A5 | 38.19502 | 38.14440 | -0.05062 | [-0.15645, +0.03669] |
| staged_noise_blur | A4-W16 - A4 | 22.81990 | 22.23332 | -0.58659 | [-0.89201, -0.26842] |
| staged_noise_blur | A4-W4 - A4 | 22.81990 | 23.27868 | +0.45878 | [+0.24451, +0.66971] |
| staged_noise_blur | A5-W16 - A5 | 33.40833 | 31.96952 | -1.43881 | [-1.77403, -1.11065] |
| staged_noise_blur | A5-W4 - A5 | 33.40833 | 34.10192 | +0.69359 | [+0.45764, +0.93496] |
| staged_noise_blur | A5-fixed-fusion - A5 | 33.40833 | 33.22617 | -0.18215 | [-0.30280, -0.06034] |
| staged_noise_blur | A5-static-threshold - A5 | 33.40833 | 33.34114 | -0.06719 | [-0.15156, +0.00002] |

Controls have pointwise intervals. These are fixed-setting diagnostics, not selection.
Retain near-zero interval endpoints when assessing whether zero is included.
An interval containing zero does not establish equivalence or noninferiority.

## Observed processing

| Profile | Model | Stream replicates | Mean ms | Median stream p95 ms | Largest stream p95 ms | Fraction >1s |
| --- | --- | --- | --- | --- | --- | --- |
| clean | A4 | 64 | 22.956 | 34.961 | 44.920 | 0.0 |
| clean | A5 | 64 | 22.864 | 34.804 | 44.727 | 0.0 |
| clean | four_model_replay | 64 | 24.905 | 37.054 | 46.875 | 0.0 |
| staged_noise_blur | A4 | 192 | 23.310 | 35.091 | 47.260 | 0.0 |
| staged_noise_blur | A5 | 192 | 23.219 | 34.882 | 47.130 | 0.0 |
| staged_noise_blur | four_model_replay | 192 | 25.256 | 37.257 | 49.208 | 0.0 |

A4/A5 costs include shared encoding and that model. Four-model replay also includes
all model steps and serialization/logging. Median stream p95 is not a pooled p95.
Add one-second observation accumulation; no camera/transport latency was measured.

## Joint event transitions

| Profile | Model | Event records | Missed % | Preactive % of all events | Conditional onset bins | Negative-bin FP % | Offset censored/eligible |
| --- | --- | --- | --- | --- | --- | --- | --- |
| clean | A4 | 854 | 27.635 | 21.311 | 1.240 | 3.911 | 82/525 |
| clean | A5 | 854 | 29.977 | 14.286 | 1.185 | 1.114 | 45/446 |
| staged_noise_blur | A4 | 2562 | 35.675 | 18.735 | 1.465 | 3.987 | 215/1367 |
| staged_noise_blur | A5 | 2562 | 39.657 | 11.983 | 1.438 | 1.069 | 112/1103 |

Pooled descriptive event records repeat streams across orders/seeds. Conditional delay
excludes misses and preactive events; lower delay alone does not establish better detection.

## Observed clean-counterfactual recovery

| Model | Head | Sequences | Decision recovered | Threshold recovered |
| --- | --- | --- | --- | --- |
| A4 | audio | 192 | 139 | 0 |
| A4 | video | 192 | 168 | 0 |
| A4 | combined | 192 | 150 | 0 |
| A5 | audio | 192 | 192 | 192 |
| A5 | video | 192 | 192 | 60 |
| A5 | combined | 192 | 192 | 189 |

192 eligible pairs; observed (zero-based restored start, suffix length)=[(91, 9)].
Minimum matching suffix bins=[3]; threshold tolerance=[0.001].
Non-recovery is right-censored, not an estimate of eventual recovery.
Return to clean behavior does not establish correctness.

Memory payload bytes: A4=377896; A5=362296.
Peak sampled shared process RSS=4824395776 bytes; GPU allocated=1070638592, reserved=1199570944 bytes.
Array payload excludes Python/encoder overhead; process RSS includes four models,
buffers, accumulated records and previous postprocessing. It is not per-model RSS.
