# Dataset acquisition and evaluation populations

LLP: the provided official annotation files contain 649 validation and 1200 test
clips. Frozen development IDs are in configs/llp_development_split.json. Download
only each annotated ten-second YouTube interval, record failures, and never choose
evaluation clips based on model performance. The official repository supplies
a raw-video downloader; old VGGish/ResNet features cannot replace CLIP/CLAP inputs.

AVE: the provided AV2A test JSON contains 402 unique source IDs, with eight
multi-annotation IDs confirmed in the official Annotations.txt. The official
Google Drive archive is named AVE_Dataset.zip and its page was accessible on
24 September 2026. Canonical labels.h5 and test_order.h5 must be examined before
claiming agreement with the original AVE population/evaluator.

Acquisition commands:

    .venv/Scripts/python.exe -m research.acquire_llp --split development --limit 16
    .venv/Scripts/python.exe -m research.audit

The LLP downloader writes media and per-clip receipts under datasets/LLP, with
source interval, command, format policy, checksums, duration, sampling rate,
failure reason and runtime. Initial cap is 720p; all compared methods receive
the same acquired files. This cap and current YouTube encodings may differ from
the paper's historical media; disclose this during reproduction.

Waveforms retain the source sampling rate. Segment-local resampling must occur
after cropping the permitted observation window in strict causal experiments.
Acquisition does not use labels to repair, extend or time-warp short videos.
A file without a successful receipt is not a validated sample.

LLP code is GPL-3.0; that does not license the source videos. Preserve source
attribution and do not redistribute benchmark media. No account login, new
dataset agreement or paid service is accepted automatically.

Sources:
- https://github.com/YapengTian/AVVP-ECCV20
- https://github.com/YapengTian/AVE-ECCV18
- https://drive.google.com/file/d/1FjKwe79e0u96vdjIVwfRQ1V6SoDHe7kK/view

## Transfer source independence audit, 25 September

The source-ID audit found no AVE overlap with LLP development. Three AVE sources
overlap the declared LLP confirmation set and five overlap the declared LLP
test set. The available canonical AVE population is frozen at 402 clips; a
source-disjoint sensitivity of 394 clips excludes all eight before any AVE
quality evaluation. This checks source identity, not exact crop equivalence.

Use configs/ave_test_available.json for primary transfer and
configs/ave_test_disjoint_llp.json only as a reporting sensitivity from the same
saved outputs. Do not rerun encoders for that subset. Transfer is not a fully
independent replication of LLP evaluation when overlapping sources are retained.
Do not pool the two datasets as independent observations.
