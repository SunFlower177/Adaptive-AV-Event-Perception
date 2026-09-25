# Research report - IN PROGRESS

Updated 25 September 2026. This is an execution checkpoint, not a completed thesis.

The original implementation remains unchanged on upstream-snapshot. Research
changes are isolated on research/reliability-causal-av2a, with a pinned local
CLIP+CLAP environment. The expanded research regression suite passes 113 tests. The archived
test command, log hash and warning count are in results/processed/resumption/.

Completed evidence:

- A0-release and A0-fixed historical execution and 100-clip development comparison.
- Independently configured A0-segment, A1/A2/A3, A4/A5 and all six required controls.
- Raw-input A4/A5 future-suffix checks at 2, 4 and 8 seconds; earlier outputs are
  bitwise invariant, including changed future availability signals.
- Equality of tested causal/offline segment features; bounded algorithm buffers.
- 100-distinct-clip hardware pilots on both LLP and AVE, with cached/fresh timing
  separated. These did not compute quality metrics.
- Twenty-eight corruption integration runs: A0-segment and A5 on the same two
  clips across fourteen conditions. These are implementation checks only.
- Canonical AVE evaluation and modality-label caveats tested on two clips.
- Thirty-two synthetic propagation sequences and a 100-clip real raw-burst
  diagnostic with 1,476 effect records, paired summaries and generated figures.
- Development population frozen at 166 verified clips from 200 predetermined
  IDs, all 25 weak-label categories represented. The missing 34 are disclosed.
  All 402 canonical AVE test clips are acquired. LLP confirmation is frozen at
  340 of 449 predetermined IDs, with all categories represented; test is now frozen at 950 of 1,200 clips, with 250 acquisition failures
  disclosed without replacement. All 25 weak-label classes are represented.

The main engineering finding is a large default-parameter difference between
full-vocabulary and candidate-relative normalization. A diagnostic pooling-order
mistake was corrected and its old artifacts retained. A fair control search gives
both protocols the same predeclared 27 scalar settings. The full development
clean screen is complete; the family-balanced baseline robustness search is complete; its shared scalars are frozen.
After the equal clean-only grid, the best normalization protocols have nearly
identical scores and select the same scalar setting. This remains development
selection evidence, not a confirmed method gain. No setting has been selected
using confirmation or test performance.

The real-burst diagnostic supports investigating threshold-history effects:
bounded state shows smaller lingering displacement, accompanied by lower clean
candidate-conditional recall. Fixed clean candidates are an oracle diagnostic.
This does not yet establish superior deployment accuracy or robustness.

A1, A2, A3 and A5 performance hypotheses remain UNRESOLVED. Prefix invariance
has passed the implemented checks; continuous-stream quality, deployment timing,
held-out robustness, AVE transfer, required ablations and LanguageBind
task confirmation are still pending. LanguageBind checkpoint loading and finite
CPU inference passed; GPU compatibility and task confirmation remain pending behind the main P0 comparisons.
Novelty remains provisional.

The nine-setting A4 clean development screen also completed on all 166 clips.
The A4 robustness screen is complete; its development winner matches its clean-only winner. A5 transfer settings await offline component selection.
Continuous raw 100-second replay is implemented and has unit tests across splice
boundaries; real-encoder integration runs have not started. The original paused queue remains
unchanged; the new baseline-report/causal-search queue completed. The 73-setting
offline component search is now active, using the frozen shared baseline.

Strict-event/per-class/duration diagnostics and reproducibly selected failure
plots were generated from the earlier 100-clip baseline pilot. They are
descriptive development examples, not evidence of an innovation's superiority.

Evidence is indexed in results/manifest.jsonl. Generate tables and plots using:

    python -m research.report_engineering
    python -m research.report_baseline
    python -m research.report_mechanism --run-id propagation-real-mechanism-20260924T135047619464

The baseline table and paired contrasts are in
results/processed/baseline_pilot_comparison.json. Mechanism outputs are in
results/processed/mechanism/. Do not cite smoke, development selection, synthetic
tests or feature-only timing projections as held-out benchmark results.

The final report must verify every definition-of-done item in goal_objective.md,
retain negative findings, distinguish engineering corrections from contributions,
and state exactly which empirical hypotheses the completed experiments support.

The user's explicit resume instruction on 25 September revoked the pause.
Checkpoint 731625a and tag phase-checkpoint-2026-09-24 remain intact.
The resumed sweep preserves the original 270 trial-cell results and reuses
completed encoder caches. No completed experiment was rerun.

Thesis drafts are in thesis_method.md and thesis_experiments.md. They specify
the implemented equations and frozen protocol without claiming positive method
results. Component-report code rejects undeclared grids, incomplete searches,
smokes and held-out data for selection. Scalar freezes require explicit commands
and refuse silent replacement.

## Static-control challenge to the propagation interpretation (25 September)

A new CPU-only reanalysis derives static decisions from the saved real-burst
scores and reads all existing rule predictions unchanged. It performs no encoder
inference and no rerun of completed rule experiments. Generated evidence:
[static-control table](../results/processed/mechanism/mechanism-static-reanalysis-20260925T021550583952.md).

At default settings the bounded detector behaves nearly like a static detector;
their clean candidate-conditional F1/recall are almost identical. Static state has
zero lingering threshold displacement by construction. The prior reduced-drift
finding therefore does not establish that A2's adaptation is useful. This is
development/default-scalar oracle-candidate evidence, not a final rejection of
every tuned A2 setting. Preserve the negative interpretation and complete the
already-declared tuned static-threshold comparison; do not expand the search.

## Detection-stage attribution (25 September)

A saved-cache audit of the selected clean development A0 partitions 336 missed
joint target bins into 7 excluded by candidates, 35 missed at the segment
threshold, and 294 removed by verification. Verification also removes 6,435
false-positive joint bins. This is a precision-recall tradeoff, not evidence
that removing verification improves F1. Main offline arms keep that verifier;
changes in proposed intervals can still affect its downstream behavior.
See the stage table linked in failure_analysis.md. No encoders were rerun.


The later saved-feature recovery audit corrects one temporal boundary: noise
scores recover at bin 5, but the prior audio embedding still differs then.
Pure persistent-state effects therefore use bins 6-9; blur uses bins 5-9.
The noise comparison still shows lower bounded-state drift, while the matched
static suffix-F1 comparison remains inconclusive. Earlier trajectories and
summaries are preserved; baseline_reproduction.md records both interpretations.


## 2026-09-25: baseline robustness complete and shared scalars frozen

The resumed baseline search completed all 28 cells and 1,512 trial-cell outputs
on 166 development clips. All 270 original trials (540 files) were verified
byte-identical after completion. The 830 originally recovered feature caches
were reused; no completed baseline cell was restarted. The resumed portion
took 3.708 hours.

Both normalization schemes, and their clean-only selections, choose
alpha=0.45, tau1=0.65,
tau2=0.85. Generated robustness scores are
43.92108 for full vocabulary
and 43.37938 for candidate
relative. Candidate minus full is -0.54170 percentage
points, with a paired 95% interval [-2.04181, 0.98694].
The overall normalization comparison is inconclusive. Audio-failure and visual
degradation families trade off; their intervals are exploratory and pointwise.
No global superiority claim follows from this development selection.

The immutable choice is configs/frozen/static_baseline.json. Keep full-vocabulary
coordinates as predeclared and retain the tuned candidate-relative control.
Do not expand the grid despite boundary threshold choices. The complete reports
are results/processed/selection/sweep-static-robust-20260925T013740189165.json and its paired-family report.

The CPU A4 robustness search also completed all 28 cells with nine settings,
copying the nine old clean trials instead of rerunning them. Its best setting is
A4-a0.45-t0.85, with development family mean 33.52373
and clean score 40.14530. A5 settings still await the
offline component freeze; this comparison is not an isolated causal cost.

The two-clip component integration sweep
sweep-components-clean-20260925T052330595024 passed all 70 new configurations;
140 child artifacts were verified, and both segment records were cache hits.
It supplies no efficacy evidence. Next is the 73-configuration, 28-cell
component development comparison: 70 new settings plus three copied controls.
Confirmation/test remain untouched.

## 2026-09-25: frozen mechanism replication ready

The live component run is sweep-components-robust-20260925T052737642474,
with 73 settings and 28 cells. No partial ranking is used for selection.
The baseline and A4 robustness searches are complete, with their original
completed cells reused. Held-out task comparisons remain pending.

The frozen mechanism runner now implements the predeclared confirmation
protocol: all 340 clips, A2-selected scalars, shared clean oracle candidates,
two raw-input bursts, wrong-positive/negative history interventions, five
rules including static, and complete current/previous input restoration before
persistent-state recovery. It copies completed clip artifacts on verified resume.
The report retains candidate-conditional accuracy/recall alongside drift and
pointwise paired intervals. The real experiment has not run; its required
completed confirmation parent does not yet exist.

The full regression suite passes 113 tests with 16 dependency warnings in
12.14 seconds (results/logs/frozen-mechanism-tests-20260925.log). No packages or
active inference semantics changed. Event matching is no longer listed as a
confirmed binary-LLP metric defect; see event_matching_audit.md.
