# AV2A research execution plan: deadline 31 October 2026

Status: execution started 24 September 2026; no benchmark result yet.

The accepted thread plan defines the science. `goal_objective.md` is the
deadline-specific scope and takes precedence on priorities, budget and stopping
rules. The project does not count baseline corrections as research contributions.

## Milestones and evidence

| Due | Required outcome | Completion evidence | Current status |
| --- | --- | --- | --- |
| 30 Sep | Versioned source, isolated environment, dataset manifest, smoke tests, 100-clip pilot | Commit, environment lock, manifests, test/pilot logs and measured compute estimate | Versioned source/environment/manifests and smokes complete; 100-clip AVE and LLP hardware pilots complete; development frozen at 166/200; confirmation acquisition ongoing |
| 7 Oct | Matched A0-segment and independent A1/A2/A3, regression tests, small validation search | Configs, predictions, tests, frozen development settings | A1/A2/A3 and controls smoke-tested; 54-trial clean baseline screen complete; robust selection next |
| 14 Oct | LLP clean/core robustness and error-propagation experiment | Completed run artifacts and paired comparisons | 100-clip real-burst mechanism completed; full held-out matrix pending |
| 21 Oct | Strict A4/A5, suffix invariance, streaming and AVE transfer | Raw-observation causality tests, latency/memory logs, transfer results | Raw A4/A5 suffix checks pass; transfer quality and continuous streams pending |
| 27 Oct | Required controls/ablations, LanguageBind confirmation attempt, failure analysis | Tables with video bootstrap CIs; retained failures | Pending |
| 31 Oct | Frozen reproducible repository, final report, thesis sections, figures/tables | Requirement-by-requirement completion audit and rerun commands | Pending |

## P0 scientific core

- Preserve A0-release; expose A0-fixed separately. A0-segment is the primary
  matched-input control. All A1/A2/A3 comparisons share its segment inputs,
  score normalization, candidate processing and event decoder.
- CLIP ViT-B/32 + non-fusion CLAP is primary. LLP is the development and main
  evaluation dataset. Never tune on AVE test data.
- A1: entropy decisiveness proxy and bounded segment-level reliability fusion.
- A2: fixed-anchor signed evidence, gated bounded temporal state, no feedback
  of adaptive binary decisions. A3 combines A1 and A2.
- A4/A5: observation-prefix-only inputs, rolling candidates, no retrospective
  encoding or future smoothing; test future-suffix invariance end to end.
- Controls: tuned static fusion, static threshold, audio-only, visual-only,
  hard selection and safeguarded BBSE. Include original pseudo-label history
  and meaningful oracle-clean-history diagnostics in the propagation study.
- Compact robustness: clean; noise 10/0 dB; dropout 30/50%; unavailable audio
  and silence stress; moderate/severe Gaussian blur; occlusion 30/50%; dropped
  frames 30%; shifts -1/+1 second; both asymmetric reliability cases.
- Distinguish clean-reference sensor-failure stress from content-changing
  protocols. Transform or reannotate labels where required; do not conflate them.
- Paired, video-level bootstrap confidence intervals; fixed corruption seeds;
  cached frozen features only when input/encoder equivalence is established.

## Scope and stopping rules

LanguageBind: clean and representative confirmation only. Stop compatibility
work after approximately one working day without clear progress. Missing videos,
undocumented checkpoints or validation IDs may prevent exact paper numbers;
characterize discrepancies and continue with a fixed matched population.

Small predeclared search: fusion beta {0.5,1,2}, state eta {0.1,0.2,0.5},
threshold displacement Delta {0.05,0.1,0.2}. Defaults: 1, 0.2, 0.1. Use only
LLP development data. Static controls receive a documented comparable budget.
Preserve negative findings; permit at most one scientifically motivated method
revision. Prefer A2 alone if A1 fails, and the best individual component if A3
adds no benefit.

P1: additional severity levels, five-minute streams, alternate reliability
proxies, category fusion, wider LanguageBind, straightforward matched SCoPE.
P2: OV-AVEBench, PreFM reproduction, supervised calibration, natural long video,
30-minute streams, learned gates. OV-AVEBench moves to P2 automatically if not
ready by 7 October; never delay the LLP/AVE core for it.

## Reproducibility and decision policy

Every experiment records resolved config, command, Git revision and dirty state,
environment/hardware, checkpoint identities, dataset population, seeds,
predictions, metrics, diagnostics, runtime and terminal status. Generate tables
from saved results. Record failures and decisions in `decision_log.md`.

The goal is complete only after every definition-of-done item in
`goal_objective.md` is verified. Compilation, synthetic tests and plausible
results are insufficient evidence of successful benchmark reproduction.

## Latest execution checkpoint, 24 September

- Confirmation media frozen at 340/449 with all categories; 1,200-ID test
  acquisition continues without replacements.
- Primary 54-trial, 28-cell robustness sweep active on the single GPU.
- Nine-trial A4 clean screen completed; robust causal selection queued.
- Continuous raw replay implemented with cross-splice context tests; clean and
  staged 100-second real-encoder smokes queued.
- LanguageBind pinned assets and CPU compatibility complete; GPU smoke queued.
- Failure diagnostics and selected baseline plots generated from saved outputs.
- No confirmation/test-based tuning or final method efficacy claim.
