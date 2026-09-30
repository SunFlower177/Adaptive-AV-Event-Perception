# Consolidated research evidence

Generated from complete saved reports. No new inference, confidence interval, tuning or cross-dataset pooling.
Every difference is candidate minus reference in percentage points. Zero-containing intervals do not establish equivalence.

## LLP confirmation: eight-family Type mean, n=339

| Contrast | Family difference | Family 95% interval | Clean difference | Clean pointwise 95% interval |
| --- | --- | --- | --- | --- |
| A1 - A0-segment | +0.00014981 | [-0.07604482, +0.07634444] | +0.01452433 | [-0.23598820, +0.28984390] |
| A2 - A0-segment | -0.17334926 | [-0.55334118, +0.20664265] | -0.02751933 | [-0.74200663, +0.62889777] |
| A2 - Static | -0.03850578 | [-0.26177350, +0.18476194] | -0.12889589 | [-0.47345375, +0.18549030] |
| A2 - Safeguarded BBSE | -0.17659645 | [-0.53569173, +0.18249882] | -0.19809991 | [-0.87401550, +0.44970638] |
| A3 - A1 | -0.12016418 | [-0.54569305, +0.30536468] | +0.03786986 | [-0.65303428, +0.67547823] |

approximate simultaneous 95%; declared offline contrast family.

## LLP test: eight-family Type mean, n=947

| Contrast | Family difference | Family 95% interval | Clean difference | Clean pointwise 95% interval |
| --- | --- | --- | --- | --- |
| A1 - A0-segment | -0.01610369 | [-0.04745993, +0.01525255] | +0.05732686 | [-0.01076740, +0.15217916] |
| A2 - A0-segment | -0.30128207 | [-0.51326413, -0.08930002] | -0.13085781 | [-0.45408189, +0.19073720] |
| A2 - Static | +0.02894741 | [-0.07400740, +0.13190221] | -0.00178121 | [-0.14556311, +0.16235838] |
| A2 - Safeguarded BBSE | -0.30967321 | [-0.49991966, -0.11942675] | -0.20002615 | [-0.48665470, +0.08626389] |
| A3 - A1 | -0.30869966 | [-0.54058805, -0.07681127] | -0.12364822 | [-0.46053016, +0.21536687] |

approximate simultaneous 95%; declared offline contrast family.

## AVE test: three-family joint canonical accuracy, n=402

| Contrast | Family difference | Family 95% interval | Clean difference | Clean pointwise 95% interval |
| --- | --- | --- | --- | --- |
| A1 - A0-segment | -0.24046434 | [-0.69694227, +0.21601358] | -0.19900498 | [-0.57213930, +0.09950249] |
| A2 - A0-segment | -0.57213930 | [-1.33499171, +0.19071310] | -0.07462687 | [-0.89552239, +0.67226368] |
| A2 - Static | -0.00829187 | [-0.29440298, +0.27781923] | +0.12437811 | [-0.12437811, +0.49751244] |
| A2 - Safeguarded BBSE | -0.36484245 | [-1.05651667, +0.32683176] | +0.09950249 | [-0.54788557, +0.72139303] |
| A3 - A1 | -0.37313433 | [-1.07961313, +0.33334447] | -0.12437811 | [-0.89552239, +0.62189055] |

approximate simultaneous 95%; declared offline contrast family.

## LanguageBind: three-family Type mean, n=339

| Contrast | Family difference | Family 95% interval | Clean difference | Clean pointwise 95% interval |
| --- | --- | --- | --- | --- |
| A1 - A0-segment | +0.03368707 | [-0.09366751, +0.16104165] | -0.00342168 | [-0.02305585, +0.01989980] |

approximate simultaneous 95%; one declared LanguageBind transfer contrast.

## Isolated-clip causal prefix replay

| Split | n | Contrast | Family Type difference | Pointwise 95% interval |
| --- | --- | --- | --- | --- |
| confirmation | 339 | A5 - A4 | -2.07652489 | [-2.46642430, -1.70477119] |
| test | 947 | A5 - A4 | -2.13183622 | [-2.39393897, -1.89457606] |

## Raw continuous groups: all declared Type contrasts

| Profile | Role | Contrast | Difference | Pointwise 95% interval |
| --- | --- | --- | --- | --- |
| clean | main/reset | A5 - A4 | +12.79662959 | [+11.61604000, +14.20811798] |
| clean | main/reset | A4_oracle_reset - A4 | +16.05238756 | [+14.83291399, +17.41174930] |
| clean | main/reset | A5_oracle_reset - A5 | +1.17446519 | [+0.86358425, +1.49023026] |
| staged_noise_blur | main/reset | A5 - A4 | +10.58842425 | [+9.43079418, +11.96878824] |
| staged_noise_blur | main/reset | A4_oracle_reset - A4 | +13.85155387 | [+12.58374044, +15.28728060] |
| staged_noise_blur | main/reset | A5_oracle_reset - A5 | +0.86157320 | [+0.60005372, +1.11521311] |
| clean | fixed control | A4-W16 - A4 | -0.76011370 | [-1.11312429, -0.35948257] |
| clean | fixed control | A4-W4 - A4 | +0.24431031 | [-0.02972559, +0.50638368] |
| clean | fixed control | A5-W16 - A5 | -1.74783602 | [-2.15855106, -1.34535868] |
| clean | fixed control | A5-W4 - A5 | +0.89846720 | [+0.61744721, +1.17814066] |
| clean | fixed control | A5-fixed-fusion - A5 | -0.22796460 | [-0.53582360, +0.05418548] |
| clean | fixed control | A5-static-threshold - A5 | -0.05062415 | [-0.15644640, +0.03668563] |
| staged_noise_blur | fixed control | A4-W16 - A4 | -0.58658564 | [-0.89201180, -0.26841986] |
| staged_noise_blur | fixed control | A4-W4 - A4 | +0.45877855 | [+0.24450745, +0.66970723] |
| staged_noise_blur | fixed control | A5-W16 - A5 | -1.43880588 | [-1.77403111, -1.11065111] |
| staged_noise_blur | fixed control | A5-W4 - A5 | +0.69358835 | [+0.45763728, +0.93495746] |
| staged_noise_blur | fixed control | A5-fixed-fusion - A5 | -0.18215493 | [-0.30279528, -0.06033711] |
| staged_noise_blur | fixed control | A5-static-threshold - A5 | -0.06719254 | [-0.15155744, +0.00002227] |

Primary: staged A5 - A4 only; all other continuous rows are secondary fixed controls.
Intervals resample 32 complete groups after averaging orders/seeds. Synthetic 100-second splices are not natural long video.
The cached isolated-clip and raw continuous rows use different populations/state-reset regimes and cannot isolate one causal factor.
Staged static-minus-A5 has a small positive upper endpoint: retain its sign instead of rounding it to a resolved deficit.

## A2 required factors: reduced three-family diagnostic, n=339

| Removal/control - A2 | Difference | Pointwise 95% interval |
| --- | --- | --- |
| without_uncertainty | +0.03952312 | [-0.30191519, +0.39077236] |
| without_agreement | -0.00415250 | [-0.01035856, +0.00028969] |
| visual_similarity | -0.00324911 | [-0.00885393, +0.00000000] |
| without_temporal_similarity | +0.10783425 | [-0.02958124, +0.25090838] |
| one_step_evidence | +0.07961801 | [-0.05906244, +0.22670539] |
| without_outer_threshold_clip | +0.00000000 | [+0.00000000, +0.00000000] |
| matched_static_threshold | +0.07628083 | [-0.14175113, +0.30700031] |

Not the main eight-family endpoint. Repeated confirmation sources; no winner promotion.
Outer clipping is analytically inactive, with exactly copied outputs.

## Historical clean engineering comparison, n=947

| Protocol | F_seg_a | F_seg_v | F_seg_av | avg_type | avg_event | F_event_a | F_event_v | F_event_av | avg_type_event | avg_event_level |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A0-release | 36.24184566 | 48.82737065 | 55.91894109 | 46.99605247 | 38.24361808 | 31.77988971 | 46.30353162 | 49.15522703 | 42.41288279 | 34.25217479 |
| A0-fixed | 45.40964718 | 48.82737065 | 55.91894109 | 50.05198631 | 38.34375384 | 39.03496421 | 46.30353162 | 49.15522703 | 44.83124096 | 33.05128979 |
| A0-segment | 46.85391571 | 52.57719345 | 53.20374379 | 50.87828432 | 43.61933730 | 43.42279714 | 50.01231961 | 46.46251320 | 46.63254331 | 39.40646877 |
| Candidate-relative | 44.38710354 | 54.23440226 | 51.28751062 | 49.96967214 | 44.50856250 | 42.38484940 | 51.77754312 | 45.47694474 | 46.54644575 | 41.22902734 |

## All historical paired engineering contrasts

| Contrast | Metric | Difference | Pointwise 95% interval |
| --- | --- | --- | --- |
| A0-fixed - A0-release | F_event_a | +7.25507450 | [+4.96168456, +9.50983369] |
| A0-fixed - A0-release | F_event_av | +0.00000000 | [+0.00000000, +0.00000000] |
| A0-fixed - A0-release | F_event_v | +0.00000000 | [+0.00000000, +0.00000000] |
| A0-fixed - A0-release | F_seg_a | +9.16780152 | [+6.84743202, +11.38379158] |
| A0-fixed - A0-release | F_seg_av | +0.00000000 | [+0.00000000, +0.00000000] |
| A0-fixed - A0-release | F_seg_v | +0.00000000 | [+0.00000000, +0.00000000] |
| A0-fixed - A0-release | avg_event | +0.10013576 | [-1.27889014, +1.37874314] |
| A0-fixed - A0-release | avg_event_level | -1.20088500 | [-2.52184300, +0.02806628] |
| A0-fixed - A0-release | avg_type | +3.05593384 | [+2.28247734, +3.79459719] |
| A0-fixed - A0-release | avg_type_event | +2.41835817 | [+1.65389485, +3.16994456] |
| A0-segment - A0-fixed | F_event_a | +4.38783292 | [+2.74857738, +6.00108530] |
| A0-segment - A0-fixed | F_event_av | -2.69271383 | [-4.76130764, -0.57176170] |
| A0-segment - A0-fixed | F_event_v | +3.70878799 | [+2.29672650, +5.18130353] |
| A0-segment - A0-fixed | F_seg_a | +1.44426853 | [-0.04201935, +2.82176864] |
| A0-segment - A0-fixed | F_seg_av | -2.71519730 | [-4.67139258, -0.89361646] |
| A0-segment - A0-fixed | F_seg_v | +3.74982280 | [+2.38872678, +5.15919531] |
| A0-segment - A0-fixed | avg_event | +5.27558346 | [+4.01689761, +6.56625293] |
| A0-segment - A0-fixed | avg_event_level | +6.35517898 | [+5.03723447, +7.72058652] |
| A0-segment - A0-fixed | avg_type | +0.82629801 | [-0.16385991, +1.80518972] |
| A0-segment - A0-fixed | avg_type_event | +1.80130236 | [+0.70171399, +2.85367290] |
| Candidate-relative - A0-segment | F_event_a | -1.03794774 | [-2.76907025, +0.53414919] |
| Candidate-relative - A0-segment | F_event_av | -0.98556846 | [-2.52551918, +0.66063886] |
| Candidate-relative - A0-segment | F_event_v | +1.76522351 | [+0.20532676, +3.32756952] |
| Candidate-relative - A0-segment | F_seg_a | -2.46681217 | [-4.06017421, -0.83721570] |
| Candidate-relative - A0-segment | F_seg_av | -1.91623317 | [-3.40644818, -0.41806915] |
| Candidate-relative - A0-segment | F_seg_v | +1.65720882 | [+0.22621785, +3.12556540] |
| Candidate-relative - A0-segment | avg_event | +0.88922520 | [-0.52307208, +2.30676032] |
| Candidate-relative - A0-segment | avg_event_level | +1.82255857 | [+0.38714536, +3.25128623] |
| Candidate-relative - A0-segment | avg_type | -0.90861218 | [-1.87238803, +0.07120000] |
| Candidate-relative - A0-segment | avg_type_event | -0.08609756 | [-1.05742899, +0.89036284] |

Release-to-fixed isolates audio export; fixed-to-segment bundles input/decoder/normalization/scalars.
These available-media results do not reproduce the exact published benchmark population.
Offline primary families control five contrasts separately within each dataset/population; LanguageBind has one contrast.
There is no simultaneous coverage claim across all datasets, settings, factors, conditions or secondary metrics.
LanguageBind reuses confirmation sources; group scope followed CLIP+CLAP review and preceded LanguageBind accuracy.
The accidental exposure of its two clean aggregate rows before the complete gate is disclosed in the full report.
Sources and exact hashes are in the companion JSON.
