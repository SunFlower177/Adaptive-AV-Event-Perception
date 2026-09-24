# Research decisions

## 2026-09-24: begin authorized execution

- The deadline objective supersedes the initial 24-week schedule. P0 LLP/AVE,
  matched controls, error propagation and causality take precedence over P1/P2.
- Preserved all 247 provided files at commit
  f05b9f62c80e813b032e5506d6b9eed47f1f9830 on upstream-snapshot; research
  branch: research/reliability-causal-av2a. This is a local source snapshot,
  not a claim that the upstream Git revision is known.
- The sandbox shell did not see Python/FFmpeg; the approved alternate execution
  path found Miniconda Python 3.13.13 and FFmpeg 8.1.2. Earlier PATH absence did
  not establish machine-wide absence.
- Hardware: RTX 5070 Ti, 16303 MiB, driver 616.92, 16 logical processors,
  66095271936 bytes RAM; D: free 936752967680 bytes at initial audit.
- Keep base Python, system CUDA and GPU drivers unchanged. Use workspace-local
  uv, Python 3.10.18 and a virtual environment. Target PyTorch 2.7.1/cu128 for
  Blackwell support. This is a compatibility port, not the original environment.
- Avoid global Git ownership settings: alternate execution uses per-command
  -c safe.directory=D:/PythonProgram/AV2A-main where needed.
- No media/checkpoints were present initially. No benchmark has run. Public
  dataset access and license conditions remain to be established.
- Approval review initially applied the earlier Plan Mode restriction; the
  latest objective file was reread to establish explicit execution authorization.

## Execution confirmation and environment evidence

The user directly confirmed execution supersedes Plan Mode. Workspace setup proceeded.
Python 3.10.18 and torch 2.7.1+cu128 execute on the RTX 5070 Ti (sm_120).
The CLAP wheel mandates numpy 1.23.5; that pin replaced the rejected draft's
1.26.4 before installation. All nine core files match upstream b0d6db8 exactly.
All four LLP annotation files match the official release. The 200-clip development
and 449-clip confirmation populations are frozen before predictions.
CLAP imports BERT and BART tokenizers as well as RoBERTa: record these auxiliary
assets and prohibit implicit network access in experiment processes.

## First actual runs and acquisition policy

The recorded import, GPU and synthetic encoder smoke tests pass. One model run
failed at PyTorch's restricted checkpoint loader and is retained; the fix
allowlists only inspected NumPy scalar/dtype metadata and keeps restricted loading.
The unchanged parser completed a two-video LLP A0-release smoke test; these are
engineering checks, not evidence about accuracy or novelty.

Official AVE test_order.h5 confirms exactly 402 distinct IDs matching the local
JSON. Four canonical test targets disagree with AV2A's first annotation. Both
historical and canonical evaluations will be reported separately.

Initial LLP duration validation was too strict for rounded YouTube endpoints:
source durations 13.713/13.815 seconds can be presented as 14 seconds by YouTube.
Policy v2 retains unwarped clips only when both modalities cover every nominal
one-second bin midpoint (at least 9.5 seconds for ten bins), records missing tail
duration, and rejects files missing a modality. Test the stricter complete-tail
subset as a population sensitivity analysis. This is acquisition policy, not a
method contribution. The active first acquisition batch still uses policy v1;
new invocations use v2. Failed receipts are retained before any retry.

Subprocess timeouts now terminate only their own descendant processes, covering
Windows virtual-environment launchers and FFmpeg children.


## Matched methods, causality and hardware pilot (24 September)

Implemented A0-segment and independent A1/A2/A3, plus A4/A5 and a push-only
raw-observation interface. Main defaults are unchanged. All six arms completed
the frozen two-clip smoke population; no quality improvement is claimed.
Real CLIP/CLAP suffix tests passed at cutoffs two and four seconds for both
causal arms. Native audio buffering and online model state are bounded;
transport/codec delay remains outside this test.

A 100-distinct-clip AVE runtime pilot completed with fresh features for every
clip. It computed no accuracy and is not a transfer-selection experiment.
The generated engineering summary provides measured throughput/memory and a
qualified feature-only projection. LLP runtime should still be confirmed
once enough development media are available.

The full-vocabulary matched baseline emitted extra visual classes in the smoke
clips. Candidate-relative normalization was tested as a separate engineering
diagnostic and recovered only part of the historical difference. Do not tune
the proposed gate on these examples. Establish a credible tuned control and
separate normalization, timing and decoding effects first.

The static alpha/threshold grid is now declared in experiments.md before any
grid search. The accepted 27-combination innovation grid is retained.
A 32-sequence synthetic propagation block completed with history and score-burst
interventions. This is mechanism evidence only; real corruption pairs remain
mandatory. Tables and figures are generated from stored outputs.

The old acquisition batch was authoritatively stalled by an orphan FFmpeg
process. Its interruption is recorded. The resumed downloader uses project-local
Python 3.13, yt-dlp 2026.8.19/EJS and SHA-verified Deno 2.9.7; the ML environment
is unchanged. Successful receipts are immutable and failed attempts are archived.
Some sources remain private, incomplete or technically inaccessible.

Selected public DEMAND environmental recordings are being acquired within a
375 MiB upper download bound. Preserve author attribution and the dataset
description's CC BY-SA 3.0 notice. Their evaluation is clean-source event
recovery under nuisance noise, not exhaustive labeling of a mixed recording.
