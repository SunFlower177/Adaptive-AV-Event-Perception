# Strong-annotation availability audit

Descriptive comparison within the declared populations. Both sides apply the same strict annotation eligibility.

| Split | Declared eligible | Acquired eligible | Missing eligible |
| --- | ---: | ---: | ---: |
| development | 200 | 166 | 34 |
| confirmation | 448 | 339 | 109 |
| test | 1196 | 947 | 249 |

## Event occupancy and duration

Each pair is declared eligible / acquired eligible. Durations count maximal positive runs within each ten-second clip.

| Split | Head | Clips with an event (%) | Positive class-bins per clip | Mean event duration (bins) |
| --- | --- | ---: | ---: | ---: |
| development | audio | 99.500 / 99.398 | 12.665 / 12.687 | 5.770 / 5.692 |
| development | visual | 90.000 / 90.361 | 9.290 / 9.596 | 6.831 / 6.896 |
| development | joint | 87.000 / 86.747 | 7.970 / 8.102 | 5.970 / 5.951 |
| confirmation | audio | 99.330 / 99.410 | 12.377 / 12.732 | 5.556 / 5.671 |
| confirmation | visual | 88.839 / 88.201 | 9.484 / 9.684 | 7.313 / 7.378 |
| confirmation | joint | 85.045 / 84.366 | 7.759 / 7.950 | 5.774 / 5.859 |
| test | audio | 99.582 / 99.683 | 12.151 / 12.221 | 5.526 / 5.553 |
| test | visual | 89.883 / 89.652 | 9.814 / 9.921 | 7.250 / 7.199 |
| test | joint | 85.535 / 84.900 | 7.993 / 8.060 | 5.931 / 5.945 |

## Largest class-prevalence shifts

Three largest absolute acquired-minus-declared changes per split, selected descriptively across class/head rows.

| Split | Head | Class | Change (percentage points) |
| --- | --- | --- | ---: |
| development | audio | Baby_cry_infant_cry | -2.693 |
| development | joint | Baby_cry_infant_cry | -2.193 |
| development | visual | Baby_cry_infant_cry | -2.193 |
| confirmation | audio | Speech | -2.276 |
| confirmation | audio | Baby_cry_infant_cry | -2.112 |
| confirmation | joint | Baby_cry_infant_cry | -2.104 |
| test | visual | Chicken_rooster | -1.026 |
| test | joint | Chicken_rooster | -0.964 |
| test | audio | Chicken_rooster | -0.960 |

## Limits

- Both populations apply the same strict interval eligibility before comparison
- Durations are maximal positive one-second runs within each clip, not natural source-event lifetimes
- Overlapping category/head rows are not independent observations
- Mean event duration weights events; other listed means weight clips
- Availability effects on unobserved model performance remain unidentified
- No weighting, replacement, parameter choice or new exclusion follows from these label summaries

Source identities and full-precision values: ../processed/populations/strong-annotation-availability.json
