# Reproducibility status

The repository is under version control. Root AV2A implementation files remain
unchanged. All additions live under research/, configs/, scripts/, tests/ and results/.

Windows setup (workspace-only; no global CUDA or driver changes):

    powershell -ExecutionPolicy Bypass -File scripts/bootstrap.ps1
    .bootstrap/Scripts/uv.exe pip install --python .venv/Scripts/python.exe -r configs/requirements-encoders.txt
    .venv/Scripts/python.exe -m research.audit
    .venv/Scripts/python.exe -m pytest tests -q
    .venv/Scripts/python.exe -m research.assets --prepare
    .venv/Scripts/python.exe -m research.smoke --stage imports
    .venv/Scripts/python.exe -m research.smoke --stage gpu
    .venv/Scripts/python.exe -m research.smoke --stage model

Set UV_CACHE_DIR to the workspace .cache/uv directory before uv commands.
Encoder experiments use local caches and offline mode. Asset preparation is a
separate explicit network operation with revision and checksum records.

The first baseline import command reached the final print but failed because
Windows command-line quoting removed quotes around its string. Retain that log
as a failed invocation. Module-based commands avoid this issue. Imports also
revealed CLAP's implicit BERT/BART tokenizer downloads; those auxiliary tokenizers
must be pinned even though the selected text encoder is RoBERTa.

Expected populations and actual available media are distinct. The initial
manifest has 2251 expected clips and zero available media pairs. No complete
benchmark or 100-clip pilot has run yet.

RunRecord creates immutable run directories with configurations, population,
checkpoint identities, environment/hardware, Git state, predictions, metrics,
diagnostics, runtime and completion status. Exceptions produce failure records.
A runner cannot claim completion without recording all required output files.
Results/manifest.jsonl indexes terminal runs; tables must be computed from these
artifacts, not copied by hand.


## Implemented experiment commands (PowerShell)

Run from the repository root, using the isolated research Python:

    .venv/Scripts/python.exe -m pytest tests -q
    .venv/Scripts/python.exe -m research.run_segment --config configs/a0_segment.yaml --population configs/smoke_population.json --purpose smoke
    .venv/Scripts/python.exe -m research.run_segment --config configs/a5.yaml --population configs/smoke_population.json --purpose smoke
    .venv/Scripts/python.exe -m research.verify_causality
    .venv/Scripts/python.exe -m research.runtime_pilot --dataset AVE --clips 100
    .venv/Scripts/python.exe -m research.error_propagation --sequences 32
    .venv/Scripts/python.exe -m research.report_engineering

Use configs/a1.yaml through a4.yaml to select the other independent arms.
Run IDs are unique; old runs are never overwritten. A second runtime pilot may
hit feature caches: it must not be reported as fresh encoder throughput.
Each new run now includes a source.zip snapshot and file hashes, covering
uncommitted research files in addition to its Git revision and dirty-state log.

The frozen smoke population contains only two videos and cannot support
benchmark claims. Full evaluation and controls remain pending; see experiments.md.
