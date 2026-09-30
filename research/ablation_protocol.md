# Required ablations: fixed protocol before main component results

The executable specification is configs/ablation_protocol.json. No ablation
quality experiment has started. Complete the original component and strong
control comparisons first; do not expand the declared search based on outcomes.

Use the frozen A2 development setting for the threshold ablations on the frozen
confirmation population. Retain all main A1/A2/A3 results regardless of outcome.
If A3 has credible incremental benefit, repeat the mechanism factors with A3;
otherwise A2 is the cleaner threshold attribution study. No factor is retuned.
The reduced condition set is clean, noise 0 dB at seeds 13/37/73, and severe
blur. This diagnoses mechanisms; it does not replace the full robustness matrix.

The factors remove uncertainty, remove agreement, replace joint cross-modal
similarity by visual similarity, remove temporal-similarity attenuation, remove
multi-step state retention (eta=1), and remove the outer threshold safety clip.
Every factor preserves physical availability handling. Agreement removal changes
only the joint update. Visual-similarity substitution changes only the joint
temporal factor. Candidate selection and verification are held fixed.

Delta=0 at exactly the shared alpha/tau1/tau2 supplies a matched static readout.
On development, that fixed-fusion result exists in the 27-trial static-threshold
grid: copy its predictions and metrics. On confirmation/test, reuse it only
if the same configuration was actually evaluated on that same population and
condition; otherwise it is a new matched-static ablation. Development predictions
must never substitute for held-out predictions. The independently tuned static
threshold remains the stronger main comparator. Fixed/dynamic
fusion, hard selection and original/safeguarded/bounded history comparisons
also reuse the core matrix; do not create duplicate experiments for their names.

For anchors and displacements satisfying

    [tau0-Delta, tau0+Delta] contained in [0.05,0.95],

the outer clamp is mathematically inactive because |m|<=1 and 0<=k<=1.
Mark the unclipped-readout ablation identical by proof in these configurations;
do not waste inference on it or attribute a benefit to the clamp. Within the
declared grid, only tau0=0.85 with Delta=0.2 can activate that outer clamp.
Removing fixed-anchor boundedness itself would change the recurrence and is
not represented by merely removing this often-redundant clamp.

For continuous streams, replay the recorded true cross-splice inputs on CPU.
Compare candidate windows 4/16 against the fixed primary window 8 and A5 with
beta=0 or Delta=0 against full A5. These distinguish gating, state adaptation
and candidate persistence at identical observations. They are sensitivities,
not independently tuned causal controls. Repeated isolated-clip caches remain
invalid substitutes for cross-splice audio windows.

Report paired effects on task metrics, positive-bin recall, false positives,
candidate activation, censored recovery and threshold/state displacement.
A removed factor improving performance is evidence against that factor, not a
reason to silently redefine the main method. Any actual method revision is
limited to the one scientifically justified revision allowed by the goal.

A useful analytical diagnostic is the stationary gain for constant scores,
gate g and temporal factor k:

    m* = eta g e / [1-(1-eta)k],
    tau* - tau0 = -Delta k eta g e / [1-(1-eta)k],

before any active outer clamp. For k<1, multiplying the retained state by k
also shrinks its stationary magnitude; small uncertainty gates further suppress
adaptation. This can explain near-static behavior without establishing whether
that suppression helps or hurts task performance. At eta=0,k=1 the expression
is indeterminate; the zero-initialized state stays zero. This elementary
recurrence calculation is not a novelty claim.

Independently tuned A1/A2 are appropriate strong comparators but may differ
from A3 in beta/eta/Delta. Their differences are not automatically one-factor
ablations. The component report now generates a matched-settings factorial table
for all 27 A3 settings from existing development results. Its F1 interaction
(s3-s2-s1+s0) is descriptive on a nonlinear score scale, not proof of causal
synergy. If matching held-out component settings differ from the evaluated
independent selections, compute only the missing frozen configurations in the
later ablation block; do not relabel a mismatched comparison as a pure factor.


The executable fixed-setting workflow (after the complete frozen confirmation
matrix exists) is:

    python -m research.ablation_matrix --parent-run CONFIRMATION_MATRIX --group A2 --check-only
    python -m research.ablation_matrix --parent-run CONFIRMATION_MATRIX --group A2
    python -m research.report_ablations --run-id ABLATION_RUN

The runner requires this protocol to be archived at the parent evaluation's
start. It validates the frozen population, parent outputs, child files and
segment cache hashes, copies completed anchors and mathematically equivalent
controls, and permits --resume-from only for stopped runs with identical
semantics. New verifier intervals can require inference; existing segments
never do. A3 repeat requires --a3-rationale identifying the completed evidence
for that conditional block. Pointwise intervals diagnose factor effects; they
are not a new scalar search or multiplicity-adjusted efficacy claim.


Streaming controls are replayed after each complete frozen confirmation parent:

    python -m research.stream_ablations --parent-run CONTINUOUS_PARENT --check-only
    python -m research.stream_ablations --parent-run CONTINUOUS_PARENT
    python -m research.report_stream_ablations --runs ALL_EIGHT_ABLATION_RUNS

Windows 4/16 are applied to both A4 and A5; beta=0 and Delta=0 apply to A5.
Original A4/A5 emissions are copied from the parent. Their reaggregated metrics
must equal the original metrics exactly. The new predictions use recorded
cross-splice observations with preserved dtypes and timestamps, never isolated
clip features. The collection report requires all eight parent profile/order/
seed runs and averages replicates within stream groups before resampling.
CPU replay does not estimate deployment latency. Completed groups are durable
in progress.json; automatic interrupted-run resume for this small CPU-only
ablation runner is not yet implemented.


### Frozen offline ablation figure export

The existing paired ablation report has a figure exporter:

    python -m research.plot_ablations --report results/processed/ablations/ABLATION_RUN.json

It displays existing Type@segment intervals for clean/noise/blur and their
equal-family mean, plus six original per-head segment/event metric intervals.
No encoder or new statistical comparison is introduced. Positive differences
favor the removed-factor/static control; pointwise intervals are descriptive,
and the analytically inactive outer clip is identified as a copied arm.
The reduced three-family mean is distinct from the main eight-family endpoint.

Import/CLI and declared cell-family checks pass. The ablation experiment,
actual-data export and visual QA remain pending. Source/protocol identities
and exact next command:
results/processed/ablation-figure-readiness-20260930.json.
