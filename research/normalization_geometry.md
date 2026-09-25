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
