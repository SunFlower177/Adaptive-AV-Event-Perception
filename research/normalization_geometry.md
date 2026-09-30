# Candidate-normalization geometry audit

For K>=2 scores standardized by the **sample** standard deviation, the
standardized coordinates satisfy sum(z)=0 and sum(z^2)=K-1. For one coordinate
x, the other K-1 coordinates sum to -x, and Cauchy-Schwarz gives their squared
sum at least x^2/(K-1). Consequently

    z_max <= (K-1)/sqrt(K),
    sigmoid(z_max) <= sigmoid((K-1)/sqrt(K)).

The ceiling is attained when the other coordinates are equal. For K=2,3,4,5
the corresponding score ceilings are 0.669762, 0.760368, 0.817574 and 0.856787.
The research single-class guard returns 0.5; the released raw sample standard
deviation is undefined for a single class. Convex modality fusion and averaging
per-frame normalized scores preserve the ceiling for the same eligible set.

If every score is below the initial threshold, the original recurrence cannot
seed positive history: its soft confusion matrix remains zero, the ridge
weights are zero, and thresholds remain at their anchor. If a verifier
threshold exceeds the ceiling, multiple proposed events all fail verification;
the preserved all-rejected fallback then retains one event. These are possible
structural effects, not evidence that they occurred in this dataset.

## Observed result: the hard ceiling was not binding

The audit reconstructs stage-1 traces from saved features and reads final
predictions unchanged for the selected candidate-relative setting
(alpha=0.45, tau1=0.65, tau2=0.85) and the default-threshold setting
(alpha=0.45, tau1=tau2=0.75), on all 166 development clips and 28 cells.

Across 27,888 head/clip/cell/setting rows, the minimum nonempty candidate set
has five classes. There are zero cases where the ceiling prevents stage-1
activation, zero cases where it prevents verifier acceptance, and zero
fallbacks forced by this geometric bound. The 332 empty sets correspond to
unavailable-audio heads across the two settings. These rows are repeated
measurements of the same clips, not independent statistical observations.

The clean mean candidate counts are 11.08 audio, 11.37 visual and 10.60 joint.
This rules out the particular impossible-threshold explanation on the audited
population. It does not show that normalization, score distribution or actual
verifier fallback is irrelevant. The fair scalar search and its inconclusive
overall normalization contrast remain the relevant empirical comparison.

This elementary property does not justify a new cardinality correction in the
primary method. Preserve it as a negative explanatory audit.

    python -m research.audit_normalization_geometry --run-id sweep-static-robust-20260925T013740189165 --trials candidate_subset-a0.45-t0.65-r0.85 candidate_subset-a0.45-t0.75-r0.75

Generated JSON and CSV files have the stem
sweep-static-robust-20260925T013740189165-normalization-geometry.
All feature metadata and available previously recorded hashes were checked;
3,818 cache hashes were first recorded by this audit and have that explicit
provenance limitation. No encoder or full task experiment was rerun.

## 30 September: historical947 baseline reproduction complete

The original whole-video parser completed 947 annotation-valid LLP test clips in
a0-release-evaluation-20260930T104126931727; all source/output identities,
947 clip checkpoints, raw modality outputs, timings and random states reconcile.
The same media/source IDs and encoder checkpoints are used by the matched matrix.
A0-fixed is a0-fixed-reexport-20260930T105259579571, derived from preserved
parser audio with no encoder rerun. All four views' saved metric vectors
reconstruct exactly (37,880 metric values / 11,364 head records).

| Protocol | Audio segment | Visual segment | Joint segment | Original Type@segment |
| --- | ---: | ---: | ---: | ---: |
| A0-release | 36.24185 | 48.82737 | 55.91894 | 46.99605 |
| A0-fixed | 45.40965 | 48.82737 | 55.91894 | 50.05199 |
| A0-segment | 46.85392 | 52.57719 | 53.20374 | 50.87828 |
| Candidate-relative | 44.38710 | 54.23440 | 51.28751 | 49.96967 |

Correcting the audio export increases audio segment F1 by +9.16780 pp
[6.84743,11.38379], audio event F1 by +7.25507 [4.96168,9.50983],
and Type@segment by +3.05593 [2.28248,3.79460]. Visual and joint event lists
are exactly unchanged; their zero effects are a construction identity.
The released audio and visual event lists are identical but evaluated against
different modality targets, so their F1 values need not be identical. This
correction is engineering work and is never attributed to A1/A2/A3.

A0-segment minus A0-fixed is +0.82630 pp [-0.16386,1.80519] for Type,
-2.71520 [-4.67139,-0.89362] for joint segment F1 and
-2.69271 [-4.76131,-0.57176] for joint event F1. The matched segment pipeline
is not uniformly better. This contrast bundles input/decoder/normalization and
scalar differences: historical stage thresholds are .75/.75, whereas the frozen
matched pair is .65/.85; alpha=.45 is shared. It cannot isolate an individual
design change. Matched inputs still supply the appropriate control for A1-A3.

With all other selected scalars matched, candidate-relative minus full-vocabulary
normalization is -0.90861 pp [-1.87239,0.07120] in Type. Its audio and joint
segment effects are -2.46681 and -1.91623 pp, while visual segment improves by
+1.65721; the complete ten-metric table and all30 engineering contrasts are
retained. This does not overturn the earlier negative audit of the proposed
unreachable-threshold mechanism. No normalization choice is selected on test.

All intervals here are descriptive pointwise paired-video percentiles,
2,000 samples/seed42. The reporting protocol predates historical inference but
was written after matched-test review. One parser seed was preserved; these
intervals do not estimate between-seed variation. Missing media and the
annotation-valid restriction prevent exact published-population reproduction.

The original mean parser compute time is .603864s/clip, mean end-to-end .619890s,
and peak allocated GPU memory1,101,756,928bytes; initialization is excluded.
Lightweight CPU artifact work occurred concurrently. These figures are not a
controlled comparison with streaming latency or cache throughput.

A bookkeeping wrapper failed after the fixed export returned; its child exit
code was not durably saved and remains unknown. The completed manifest, outputs
and success log passed, so the export was not repeated. The continuation's
historical report and consolidated-evidence stages both exited0. All failures
and logs remain preserved. Global integrity:112 terminal records/13,174 child
files, no errors/unmanifested runs;66 legacy hash limitations remain.

The historical PNG and consolidated four-panel PNG were inspected; both PDFs
are saved. Evidence:
[historical review](../results/processed/historical-baseline-review-20260930.json),
[historical figure](../results/figures/a0-release-evaluation-20260930T104126931727-comparison.png),
[consolidated table](../results/tables/final-evidence-20260930.md),
[held-out overview](../results/figures/final-evidence-20260930-offline.png).
No further encoder experiment is required by the current P0 evidence.
Final synthesis, source index and archival/restoration verification remain.
