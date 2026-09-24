Complete the AV2A reliability-and-causal research project by 31 October 2026.

IMPORTANT CONTEXT:

The research Plan immediately above in this SAME THREAD has been reviewed and is accepted as the scientific blueprint.

However, DO NOT execute its original 4–6 month / 24-week schedule literally.

The Goal instructions below OVERRIDE the Plan wherever there is a conflict about:

- schedule
- experiment priority
- optional datasets
- compute budget
- stopping rules
- scope.

Scientific definitions, repository audit findings, mathematical formulations, identified weaknesses, baseline definitions A0–A5, and literature findings from the Plan remain valid unless new experimental evidence shows otherwise.

The HARD DEADLINE is 31 October 2026.

The objective is to finish the strongest defensible Master's-thesis-quality core research by that date, not to execute every optional experiment in the original Plan.

\==================================================
AUTONOMY POLICY
===============

Work autonomously and continuously toward the Goal.

Do NOT stop merely to ask me which reasonable technical option I prefer.

When several implementation choices are scientifically equivalent:

1. Choose the safest reversible option.
2. Prefer the repository's existing conventions.
3. Prefer the option requiring fewer dependencies.
4. Prefer the option that preserves baseline comparability.
5. Prefer deterministic and reproducible behavior.
6. Document the choice in the experiment log.
7. Continue working.

For ordinary safe development decisions, decide yourself.

Examples that do NOT require asking me:

- creating a git repository/branch/worktree inside this project
- creating an isolated Python/Conda/uv environment
- installing ordinary open-source Python packages inside that isolated environment
- fixing compatible dependency versions
- downloading publicly available open-source model weights required by the experiment
- creating caches inside the project workspace
- creating research/, configs/, scripts/, tests/, results/
- choosing filenames
- choosing safe recommended installer defaults
- retrying failed package installation with a compatible version
- selecting the recommended/default non-destructive option in command-line prompts
- running tests
- running experiments
- killing/restarting a failed experiment process
- deleting/replacing GENERATED cache or experiment output produced by this research project
- modifying our research implementation
- reverting our own failed experimental changes
- changing hyperparameters within the predeclared search space
- deciding the next experiment from available evidence.

Prefer non-interactive commands whenever possible.
Do not leave a terminal waiting indefinitely for a yes/no prompt.

If a safe installer asks whether to install an ordinary dependency into the isolated project environment, choose the recommended/default affirmative option.

\==================================================
ASK ME ONLY FOR TRUE BLOCKERS
=============================

Pause and ask me ONLY when one of these is required:

- credentials, passwords, API keys, authentication, or account login
- accepting a new legal license or dataset agreement on my behalf
- purchasing paid compute or any paid service
- downloading an unexpectedly very large dataset outside the agreed budget
- sudo / administrator-level system modification
- changing GPU drivers
- modifying system-wide CUDA installations
- destructive operations outside this research workspace
- deleting personal/user data
- modifying unrelated repositories
- a scientifically important ambiguity where reasonable alternatives would materially change the research conclusion
- a dataset is inaccessible and there is no scientifically valid substitute.

Do not ask me for cosmetic or minor engineering choices.

\==================================================
TIME-BOXED SCIENTIFIC SCOPE
===========================

The priority order is:

P0 — mandatory
P1 — important
P2 — optional

Never delay a P0 task in order to finish a P2 task.

---

## P0: BASELINE

Establish:

A0-release
A0-fixed
A0-segment

The primary research comparison must use A0-segment, where all proposed methods receive identical segment-level audio/visual inputs and preprocessing.

Preserve A0-release only for historical reproduction.

First verify the repository issues identified in the Plan, including:

- whole-video audio scores repeated across segments
- audio export path
- full-video category filtering
- pseudo-prediction feedback
- evaluation quirks
- unstable ordering/random preprocessing
- ten-second assumptions.

Do not count corrections to these issues as our research contribution.

Create a versioned repository before research changes.

\==================================================
P0: MAIN METHOD
===============

Implement and test:

A1:
Reliability-aware dynamic fusion.

A2:
Bounded uncertainty/reliability-aware temporal adaptation without adaptive binary decisions feeding themselves back into history.

A3:
A1 + A2.

Use the mathematical formulation in the accepted Plan as the initial implementation.

Do not make the method unnecessarily complicated.

The primary method should remain training-free:
no encoder training,
no learned multimodal gate,
no task-model fine-tuning,
no test-time gradient optimization.

Scalar validation tuning is allowed and must be documented.

\==================================================
P0: STRICT CAUSAL EXTENSION
===========================

Implement:

A4:
Strict causal projection of AV2A.

A5:
Strict causal AV2A + A1 + A2.

At time t the system may use ONLY observations <= t.

Implement an automated future-suffix invariance test:
changing all observations after t must not change outputs through t.

No future-based smoothing,
whole-video category filtering,
or retrospective candidate re-encoding is allowed in streaming mode.

\==================================================
P0: DATASETS
============

Primary:
LLP.

Transfer confirmation:
AVE.

Do not block the project on OV-AVEBench.

Attempt OV-AVEBench only after all P0 LLP/AVE experiments are complete or if acquisition/integration is trivial.

If OV-AVEBench is not ready by 7 October 2026, move it to P2 automatically.

\==================================================
P0: BACKBONE POLICY
===================

Use CLIP+CLAP as the primary backbone for the complete experiment matrix.

LanguageBind is confirmation only:

- clean evaluation
- selected representative corruption conditions
- final-method confirmation.

If LanguageBind compatibility consumes more than approximately one working day without clear progress, continue the main project with CLIP+CLAP and return to LanguageBind later.

Do NOT allow LanguageBind environment problems to block the main research.

\==================================================
P0: ROBUSTNESS
==============

The long Plan contains an extensive corruption matrix.
For the deadline, use a compact scientifically representative core first.

Required conditions:

Clean

Audio:

- noise 10 dB
- noise 0 dB
- audio dropout 30%
- audio dropout 50%
- complete audio unavailable / silence stress condition

Visual:

- Gaussian blur moderate
- Gaussian blur severe
- occlusion 30%
- occlusion 50%
- dropped frames 30%

Cross-modal:

- AV temporal shift -1 second
- AV temporal shift +1 second

Asymmetric:

- reliable audio + degraded vision
- degraded audio + reliable vision.

Use label-validity rules from the approved Plan.

Never reuse labels after a content-changing corruption unless the evaluation protocol explicitly supports it.

Additional corruption severities are P1/P2.

\==================================================
P0: EXPERIMENT ARMS
===================

At minimum run:

A0-segment
A1
A2
A3
A4
A5

Controls:

best tuned static fusion
static threshold
audio-only
visual-only
hard modality selection
safeguarded BBSE comparator.

Primary full robustness:
CLIP+CLAP + LLP.

AVE:
clean plus representative transfer confirmation.

LanguageBind:
clean plus representative conditions.

\==================================================
P0: ERROR-PROPAGATION EXPERIMENT
================================

Directly test the mechanism motivating A2.

Use fixed score sequences and real corrupted sequences.

Compare:

original pseudo-label history
safeguarded BBSE
bounded proposed state
oracle-clean history where meaningful.

Inject an early wrong positive/negative history event and measure:

future decision changes
threshold displacement
false positives / false negatives
recovery time.

This experiment is central to the thesis.

\==================================================
P0: STATISTICS
==============

Use paired comparisons.

Use video-level bootstrap confidence intervals.

For stochastic corruption, use fixed reproducible realizations.

Do not spend large GPU time repeating deterministic feature extraction unnecessarily.

Cache frozen encoder features whenever scientifically equivalent.

Never tune on AVE test data.

\==================================================
P0: REPRODUCIBILITY
===================

Every experiment must automatically save:

resolved config
command
git revision
environment summary
hardware
checkpoint revisions
dataset population
seed
metrics
prediction file
diagnostics
completion status
runtime.

Create a manifest of all experiments.

Never manually copy headline metric values.

Generate final tables directly from stored results.

\==================================================
DEADLINE / STOP-LOSS RULES
==========================

Time is a hard constraint.

Apply the following rules autonomously.

1. Exact paper reproduction

Attempt faithful reproduction.

If matching the exact published number becomes blocked by unavailable videos, unknown checkpoints, undocumented validation IDs, or environment differences, document the discrepancy.

Do not spend unlimited time chasing exact published numbers.

Once the source of the discrepancy is reasonably characterized, continue using a fixed matched A0-segment baseline.

2. Environment problems

Prefer isolated environment fixes.

Do not modify GPU drivers or global CUDA.

If one backbone blocks progress, continue with the other.

3. Failed ideas

If A1 does not outperform a tuned static fusion baseline:
keep the negative result,
analyze reliability diagnostics,
and do not endlessly tune it.

If A2 is clearly stronger:
promote A2 as the principal method.

If A3 does not improve on its best component:
report the simpler component as the preferred method.

4. Hyperparameter search

Use only the predeclared small search spaces.

No unconstrained benchmark optimization.

5. Optional experiments

Never delay the main thesis result for:

OV-AVEBench
PreFM reproduction
natural long-video benchmark
learned calibration
large learned gating
large-scale hyperparameter search.

\==================================================
EXECUTION SCHEDULE
==================

Treat these as internal deadlines.

By 30 September:

- repository under version control
- environment operational
- dataset manifest
- baseline smoke tests
- 100-clip runtime pilot
- A0 baseline execution understood
- actual compute estimate recorded.

By 7 October:

- A0-segment stable
- A1 implemented
- A2 implemented
- A3 implemented
- unit/regression tests passing
- development hyperparameters frozen or nearly frozen.

By 14 October:

- LLP clean main experiments complete
- compact robustness suite running or complete
- error-propagation experiment complete.

By 21 October:

- A4/A5 strict causal implementation complete
- future-suffix invariance test passes
- streaming experiments complete
- AVE transfer results obtained.

By 27 October:

- ablations complete
- representative LanguageBind confirmation attempted
- failure analysis complete
- confidence intervals/tables/plots generated.

By 31 October:

- final repository frozen
- all final results reproduced from scripts
- final research report complete
- thesis-ready Method and Experiment sections drafted
- paper-oriented figures and tables available
- limitations and negative findings documented.

If behind schedule:
cut P2 first,
then P1,
never sacrifice P0 reproducibility or the matched-control design.

\==================================================
P1 — IF TIME PERMITS
====================

- additional SNR/corruption severities
- 5-minute continuous streams
- more A1 reliability proxies
- category-dependent fusion ablation
- full LanguageBind confirmation
- SCoPE matched baseline if straightforward.

\==================================================
P2 — ONLY AFTER CORE COMPLETION
===============================

- OV-AVEBench
- PreFM reproduction
- optional supervised calibration
- natural long-video benchmark
- 30-minute streams
- additional learned methods.

\==================================================
AUTONOMOUS RESEARCH DECISION POLICY
===================================

At the end of each major experiment block:

1. Read the actual results.
2. Check whether the hypothesis is supported.
3. Decide the next experiment based on scientific information gain.
4. Prefer experiments that distinguish competing explanations.
5. Avoid experiments whose only purpose is to make our metric look better.
6. Record the decision and reasoning in:
   research/decision\_log.md
7. Continue automatically.

If a proposed method fails:
do not hide it.

Identify whether the likely cause is:

implementation
input mismatch
calibration
reliability proxy failure
threshold dynamics
evaluation artifact
or genuine hypothesis failure.

Perform one scientifically motivated revision if justified.

Do not enter an endless modification loop.

\==================================================
RESEARCH ARTIFACTS
==================

Maintain:

research/
baseline\_reproduction.md
literature\_review\.md
novelty\_matrix.md
decision\_log.md
method.md
experiments.md
failure\_analysis.md
limitations.md
reproducibility.md
final\_report.md

configs/
scripts/
tests/

results/
manifest.jsonl
raw/
processed/
tables/
figures/
logs/

Also create:

research/ONE\_MONTH\_EXECUTION\_PLAN.md

summarizing this deadline-specific scope and update it when priorities change.

\==================================================
DEFINITION OF DONE
==================

Do not mark the Goal complete because code compiles.

The Goal is complete only when:

1. A reproducible matched AV2A baseline exists.
2. A1 and A2 work as independent implementations.
3. A3 works.
4. A4 and A5 pass strict causality tests.
5. LLP clean experiments are complete.
6. Core robustness experiments are complete.
7. Error-propagation experiments are complete.
8. AVE transfer has been evaluated.
9. Required controls and ablations exist.
10. Results are generated automatically.
11. Negative results are retained.
12. Failure cases are analyzed.
13. The literature/novelty matrix is current.
14. Final figures and tables exist.
15. Another researcher could rerun the reported experiments.
16. final\_report.md states exactly which hypotheses were supported.
17. No unsupported novelty or publication claim is made.

The scientific standard is:
produce the strongest defensible result by 31 October 2026,
not the largest number of experiments.

Start now.

First:
create the versioned research workspace,
verify machine/environment/disk/GPU facts,
create ONE\_MONTH\_EXECUTION\_PLAN.md,
then proceed immediately to baseline setup and smoke testing.