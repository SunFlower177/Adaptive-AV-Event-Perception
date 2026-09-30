# Representative LanguageBind confirmation protocol, 30 September 2026

This scope is recorded before LanguageBind accuracy is observed. It implements
the existing narrow baseline/final-candidate policy after the CLIP+CLAP
confirmation and independent test review. No successful offline final method
has been established.

Compare **A0-segment against A1** on the existing 339 annotation-valid,
unique-source LLP confirmation clips. A1 is the simplest remaining offline
candidate: its primary effect is unresolved; the specified A2/A3 test contrasts
are negative. That rationale selects a bounded transfer attempt, not a positive
result or efficacy promotion. The favorable raw continuous A5-versus-A4 result
has a different causal setting and does not justify expanding this offline
LanguageBind experiment.

Use clean, environmental noise at 0 dB, and severe Gaussian blur, seed 13:
three cells and six trial-cell results. Transfer every scalar from the frozen
CLIP+CLAP development choices without tuning. Pinned local LanguageBind image,
audio and video branches use the already reviewed adapter. No model or package
download is needed.

The machine-readable protocol records exact resolved trials, corruption
definitions, commands and input hashes:
[protocol](../configs/languagebind_confirmation_protocol_20260930.json).

After the complete AVE integrity and quality review, run the GPU compatibility
smoke, inspect finite outputs and exact checkpoint loading, then execute:

    .venv/Scripts/python.exe -m research.evaluate_matrix --component-freeze configs/frozen/components.json --dataset LLP --split confirmation --population configs/llp_confirmation_annotation_valid.json --condition-scope representative --backbone language_bind --groups A0-segment A1

Do not overlap encoder workloads. Review accuracy only after all three cells
finish and terminal, source, output and cache identities pass. Reuse equivalent
LanguageBind caches; CLIP+CLAP arrays cannot substitute for a different encoder.
Preserve failures and resume completed cells through the manifest. Retain the
approximately one-working-day compatibility timebox without clear progress.

Primary endpoint: A1 minus A0-segment original Type@segment F1, with equal
weight for the three condition families within each video and then videos.
Use the existing report_matrix primary interval (centered paired bootstrap,
one-column contrast family, 2,000 samples, seed 42). Retain its pointwise
percentile intervals and per-head/event/condition results as secondary,
without selecting the more favorable interval. All 339 sources are paired;
condition cells are not independent replicates. Generate the report from
the completed run with research.report_matrix --run-id <completed-run-id>.

This is cross-backbone confirmation on previously used confirmation videos,
not a new independent data sample. Selection already used CLIP+CLAP outcomes;
declare this fact. A gain would support only this fixed transfer contrast.
A null or negative effect is retained. No equivalence, universal robustness,
backbone-optimality, causal LanguageBind or novel-category claim follows.
Neither AVE nor LanguageBind may change the frozen main settings.
