# AV2A research workspace

This branch preserves the released AV2A source and adds a reproducible comparison
of reliability fusion, bounded threshold state and causal observation processing.
The required studies are complete. Offline A1 efficacy is unresolved; the
specified A2/A3 test contrasts are negative. A5 improves on A4 in the declared
synthetic continuous streams, while a static-threshold control retains most
of that gain. Stability is not evidence of incremental accuracy.
Start with the [final report](final_report.md), [reproduction guide](REPRODUCE_RESULTS.md)
and [completion evidence](completion_evidence.md).
Current LLP scoring populations are 166 development, 339 confirmation and 947
test clips; media availability remains 166/340/950. Use the annotation_valid
population/stream/protocol files described in the latest decision log. The first
confirmation attempt failed on supplied invalid intervals before any completed
cell; its caches and failure record are preserved.

Start with [the approved objective](goal_objective.md),
[the deadline and priorities](ONE_MONTH_EXECUTION_PLAN.md), and
[the decision log](decision_log.md). The September 24
[phase checkpoint](PHASE_CHECKPOINT_2026-09-24.md) is an immutable historical
handoff; later execution is recorded in the plan and decision log.

## Read the science

- [Method and mathematical qualifications](method.md)
- [Experiment protocol and decision criteria](experiments.md)
- [Predeclared ablations](ablation_protocol.md)
- [Literature review](literature_review.md) and [provisional novelty](novelty_matrix.md)
- [Baseline reproduction](baseline_reproduction.md), [datasets](datasets.md),
  [failures](failure_analysis.md), and [limitations](limitations.md)
- [Thesis Method](thesis_method.md), [thesis Experiments](thesis_experiments.md),
  and [final research report](final_report.md)

The protocol is internally predeclared in versioned files, not externally
registered. Development searches select scalar settings; no encoder, prompt
or gate-network weights are fitted. Training-free does not mean label-free
hyperparameter selection.

## Execute and verify

Use the pinned project environment; exact commands and resume procedures are
in [REPRODUCE_RESULTS.md](REPRODUCE_RESULTS.md). The historical
[reproducibility log](reproducibility.md) preserves earlier attempts. Basic checks:

    .venv/Scripts/python.exe -m pytest tests -q
    .venv/Scripts/python.exe -m research.check_integrity

Named YAML variants live in ../configs/; immutable development selections live
in ../configs/frozen/. Main prediction rules are in engine.py, temporal.py and
streaming.py. Feature extraction and the push-only observation interface are in
features.py and causal_features.py. Historical execution uses run_baseline.py;
run_segment.py supports individual research arms. Sweeps, frozen matrices,
continuous replay and mechanism runners each record their exact configuration.

## Interpret the artifacts

../results/manifest.jsonl indexes all112 terminal runs. The29 curated final
runs retain their records, source archives, configs, populations, predictions,
metrics, diagnostics and logs. Historical gaps remain explicit: five early smoke
records lack source archives, five interrupted/paused records lack runtimes, and
66 legacy records lack original output hashes. Multi-cell runs index child outputs and
save durable progress for verified resume. Local media, weights and feature
caches are outside Git; completed outputs must not be regenerated just to
refresh a report.

Generated analyses live in ../results/processed/, tables in ../results/tables/,
and PNG/PDF figures in ../results/figures/. Keep these evidence types separate:
integration smokes, development selection, oracle-candidate mechanism studies,
and frozen confirmation/test evaluation. A completed smoke or a mathematically
bounded state is not evidence of task improvement. Legacy runs without original
output hashes remain explicitly identified by the integrity report.

The exact-byte scientific archive and full restoration are verified. In the
relocated workspace,160 tests and all frozen configuration/cache/report checks
pass in the separately rebuilt101-package environment. This is same-host
verification; no fresh-machine or cross-hardware GPU replication is claimed.
The final guide distinguishes the immutable scientific ZIP, corrected-document
supplement, detached receipts and closure Git bundle.
