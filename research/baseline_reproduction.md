# Baseline reproduction record

Status: setup in progress; no benchmark reproduced.

## Source provenance

All nine core files (main, backbones, transforms, dataset, parser, label shift,
evaluation, utilities and environment) are byte-identical to official upstream
commit b0d6db8be35312a53c78592850f746c37c54ac3a, dated 2025-10-21.
The supplied 247-file snapshot is preserved at local commit
f05b9f62c80e813b032e5506d6b9eed47f1f9830 on upstream-snapshot.
Research runs use research/reliability-causal-av2a.

## Confirmed release behavior

- One whole-video audio embedding is repeated across ten segments.
- Audio JSON exports video_candidates, discarding collected audio_candidates.
- Candidate filtering reads the whole video; refinement reencodes completed intervals.
- Threshold history reuses binary decisions from its own changing thresholds.
- Score z-normalization uses category sample standard deviation, no epsilon.
- AVE vocabulary uses set ordering; dataset enumeration is unsorted.
- LanguageBind video preprocessing includes random horizontal flips.
- Duration, event extraction and evaluation assume ten one-second bins.
- Executed original interval methods: singleton [2] disappears; [2,3] becomes
  [2,4); positive bins [0,1,3,4] become [0,5), bridging one negative bin.
- LLP silently omits missing videos. Event matching is not one-to-one.
- AVE accuracy uses only the first ground-truth and first predicted event.
  Eight local multi-annotation source IDs are confirmed in official annotations.
- Local LLP annotation files exactly match official files after newline normalization.

These are baseline/input/evaluation issues, not proposed research contributions.

## Execution path and definitions

main.py -> utils.load_data -> VideoDataset -> VideoParserOptimizer:
whole-clip audio -> global candidate filter -> ten visual frames -> score fusion
and iterative threshold updates -> interval decoder -> optional reencoding ->
JSON -> dataset evaluator.

A0-release retains historical behavior, including export/decoder quirks.
A0-fixed corrects the audio export and documented execution guards only.
A0-segment uses matched real segment inputs, deterministic timestamps and
preprocessing, full-vocabulary score normalization and contiguous event decoding.
Every A1/A2/A3 primary comparison shares these changes. Report their effects
separately from the proposed fusion/threshold mechanisms.

Original CLIP+CLAP command (replace the paths):

    python main.py --video_dir_path VIDEO --audio_dir_path AUDIO --gpu_id 0 --backbone clip_clap --candidates_file_path OUTPUT.json --alpha 0.45 --filter_threshold 0.5 --threshold_stage1 0.75 --threshold_stage2 0.75 --gamma 1 --dataset LLP --method bbse-cosine --fusion early --seed 42

Do not use the literal README placeholder LLP/AVE as an argument.

## Environment evidence

Original: Linux Conda, Python 3.10.14, torch 2.4.0/cu121.
Local compatibility port: Windows, Python 3.10.18, torch 2.7.1/cu128, torchvision
0.22.1, torchaudio 2.7.1. CUDA tensor execution on sm_120 passed. No driver or
system CUDA changes. Explicit legacy torchvision module alias may be needed
for pytorchvideo; test and record it instead of modifying upstream files.

The verified CLAP 1.1.6 wheel SHA256 is
8bfdad75cd13d900b229e9d7a918f1f0aa5f027b6dfdec58b94508a49ce892fc.
Its metadata requires numpy==1.23.5. SciPy 1.14.1 supports that version.
CLAP defaults to HTSAT-tiny, roberta-base and 630k-audioset-best.pt.
use_tensor=True skips waveform quantization. Audio is repeat-padded to 480000
samples; longer inputs use random truncation. The default weight download writes
into the package directory; research execution will specify the verified local
checkpoint explicitly.

Exact published validation IDs/checkpoint revisions are not documented.
Stop chasing exact paper numbers if those or missing media explain discrepancies.
Keep the observed matched population fixed and disclose differences.

Sources:
- https://github.com/eitan159/AV2A/tree/b0d6db8be35312a53c78592850f746c37c54ac3a
- https://pypi.org/pypi/laion-clap/1.1.6/json
- https://github.com/YapengTian/AVVP-ECCV20
- https://github.com/YapengTian/AVE-ECCV18
