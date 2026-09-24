# Failure analysis log

## Retained execution failures

The first CLAP checkpoint smoke failed under PyTorch's restricted checkpoint
loader. Inspection identified NumPy scalar/dtype metadata. The subsequent
initializer uses a narrow safe-global context; restricted loading remains on.
The failed run remains in results/manifest.jsonl.

The first LLP batch exposed a Windows subprocess timeout problem: the downloader
parent exited but its FFmpeg child survived and held capture pipes open.
The stalled processes were verified by ownership/age, interrupted, and recorded.
The replacement handles descendants, uses pinned Python 3.13 media tools and
portable Deno, archives previous receipts, and refuses to replace successful
verified media. Private/login-required videos remain missing; no personal
cookies or credentials are used.

Some ranged YouTube downloads contain only audio even when the command reports
success. Acquisition rejects these rather than treating them as valid pairs.

## Scientific diagnostics

The paired two-clip smoke showed substantially more visual false positives with
the matched pipeline than with historical AV2A. Examples include co-active
Dog/Cat/Motorcycle around a rooster clip and extra classes around a vacuum
cleaner clip. Candidate-relative re-normalization recovered part of the gap.
This is evidence to investigate normalization/decoding/frame sampling, not to
change the proposed method or select parameters on two examples.

The A1 smoke predictions did not improve the combined metric on either example.
This is retained without a positive interpretation. A2/A3 changed unimodal
outputs and did not show a useful improvement in that tiny smoke population.
No accuracy hypothesis can be resolved from these clips.

The synthetic propagation experiment deliberately includes score bursts as well
as binary-history interventions. Its generated trajectories show that bounded
state displacement decays in that controlled construction. Safeguarded history
can re-diverge after initially recovering because changed decisions re-enter its
history. Whether these effects matter on actual corrupted videos remains open.

## Required next analyses

Use frozen larger populations; inspect false positives/negatives before and after
verification, by class and event duration. Plot alpha against modality-specific
errors without using ground truth to drive inference. Compare original and
counterfactual clean histories on raw-corruption pairs. Quantify missing-video
class bias, partial-tail sensitivity, availability flags and event-decoder effects.
