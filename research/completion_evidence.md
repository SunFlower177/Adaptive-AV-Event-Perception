# Completion evidence map - updated 30 September 2026

This is an interim map of the exact 17 criteria in
[goal_objective.md](goal_objective.md), not a final completion audit.
The project is active and incomplete. Existing tests, source reviews and
partial populations support only their stated scopes. No row below changes
the objective or turns a task-specific result into a universal improvement. The latest operational state and
next commands remain in [CURRENT_EXECUTION_STATUS.md](CURRENT_EXECUTION_STATUS.md).

| # | Goal criterion | Available evidence | Remaining verification |
| --- | --- | --- | --- |
| 1 | A reproducible matched AV2A baseline exists | Preserved upstream snapshot; pinned environment/checkpoints; complete baseline development search and matched confirmation. [Reproduction record](baseline_reproduction.md), [baseline freeze](../configs/frozen/static_baseline.json). | Complete historical A0-release/A0-fixed test comparison, discrepancy report and final archive/rerun check. Matched performance is not exact published-number reproduction. |
| 2 | A1 and A2 work independently | Separate configurations and frozen development choices; both evaluated across complete confirmation. [Component freeze](../configs/frozen/components.json), [confirmation review](../results/processed/confirmation-review-20260928.json). | Independent test is reviewed; mechanism/AVE/LanguageBind are reviewed; required offline ablations are reviewed; complete final synthesis. Implementation success is not an accuracy-improvement claim. |
| 3 | A3 works | Combined implementation and separate frozen settings; all confirmation cells complete. [Method](thesis_method.md), [primary evidence](../results/tables/primary-evidence.md). | Independent test and fixed attribution review are complete; transfer evidence is reviewed. Conditional extra A3 ablation is not triggered by current incremental evidence; the main A3 test comparison is complete and negative against A1. |
| 4 | A4/A5 pass strict causality tests | Real-encoder suffix tests at 2/4/8 seconds passed for one development clip/default scalars; all 192 frozen raw-stream future-corruption pairs preserve earlier observations, predictions and saved state. [Earlier provenance](../results/processed/causality-evidence-review-20260928.json), [frozen prefix audit](../results/processed/streaming/continuous-60adc240d77fdfeb-prefix-audit.json). | Complete frozen stream records, latency/recovery and controls are reviewed. Finite-test scope and representative saved-output failure illustrations are documented. Finite prefix checks, timestamp consistency, latency and drift are different claims. |
| 5 | LLP clean experiments are complete | Development/confirmation clean results complete; test clean outputs are durably saved and hash-checked. [Test artifact audit](../results/processed/test-progress-integrity-20260928T092039.json). | Complete-matrix clean quality is reviewed; historical baseline test reproduction remains. |
| 6 | Core robustness experiments are complete | Development, 28-cell confirmation and all 28 frozen offline test cells are complete. Test covers 947 clips, 11 groups and 308 trial-cell results; the terminal manifest, eight outputs, 616 trial files, fourteen current-run encoded files and new final-cell caches pass the [complete-matrix audit](../results/processed/test-progress-integrity-20260930-cell28.json). Both interrupted histories and inherited results remain preserved. | Cached causal test/report/integrity and whole-block review are complete: [test review](../results/processed/test-review-20260930.json). Fixed failure analysis is complete; integrate the remaining P0 evidence. |
| 7 | Error-propagation experiments are complete | Synthetic and 100-clip default-scalar raw-burst pilots; corrected restored-input analysis; confirmation and independent test threshold-activity diagnostics. [Failure analysis](failure_analysis.md). | Frozen339-clip study is complete with five controls/rules, all 6,330 effect rows reconciled, two inspected PNGs/PDFs and conditional accuracy/censored recovery. [Review](../results/processed/frozen-mechanism-review-20260930.json). State stability improves, incremental adaptation over static remains unresolved; retain scope limits in final synthesis. |
| 8 | AVE transfer evaluated | Complete 402-clip, three-condition frozen transfer and 394-clip source-disjoint sensitivity reviewed; 33 trial cells, 39,798 metric reconstructions and seven inspected PNGs. [AVE review](../results/processed/ave-review-20260930.json). | Primary effects unresolved with negative point estimates; retain canonical/historical and joint-target qualifications. Integrate with remaining LanguageBind and final synthesis; no AVE rerun or tuning. |
| 9 | Required controls and ablations exist | Static, safeguarded, hard, unimodal and normalization controls completed in development/confirmation; A2 ablation preflight passed; all six fixed streaming controls are complete. [Streaming review](../results/processed/streaming-review-20260930.json), [follow-up readiness](../results/processed/frozen-followup-readiness-20260928.json). | Registered offline A2 ablations are complete: 40 trial results, exact controls, metric/count reconstruction and two inspected figures. [Review](../results/processed/a2-ablation-review-20260930.json). No reduced-Type factor interval excludes zero; retain the conditional A3 rule and pointwise limits. Completed causal controls remain fixed diagnostics, not additional tuning. |
| 10 | Results generated automatically | Source-indexed report scripts generated paired tables, intervals, robustness curves, threshold activity and failure summaries. [Primary evidence](../results/tables/primary-evidence.md). | Apply those generators to all remaining complete runs, check numerical provenance and render final figures. |
| 11 | Negative results retained | Unresolved A1, negative specified A2/A3 test contrasts and negative cached A5 comparisons are reported; original failures and the metadata erratum remain preserved. [Report](final_report.md), [erratum](../results/processed/reporting-errata-20260928.json). | Preserve future outcomes and final adjudication, including negative transfer/ablation findings. Never replace the primary metric with a favorable secondary aggregation. |
| 12 | Failure cases analyzed | Exact saved-output comparisons, stage counts and seven figures each for confirmation and independent test. [Confirmation review](../results/processed/confirmation-failure-review-20260928.json), [test review](../results/processed/test-failure-review-20260930.json). | Continuous and AVE illustrations are complete with exact reconstruction; LanguageBind failures are now reviewed; integrate frozen mechanism/ablation diagnostics and distinguish selection from prevalence. |
| 13 | Literature/novelty matrix current | Primary-source review including 2025/2026 task, adaptation, calibration and streaming work. [Literature](literature_review.md), [novelty matrix](novelty_matrix.md), [latest source review](../results/processed/literature-review-20260930.json). | 30 September targeted refresh complete; recheck versions if manuscript freeze is later. Preserve review-depth qualifications and provisional novelty. No exhaustive-search claim. |
| 14 | Final figures and tables exist | Complete development/confirmation exports and visual QA are available. [Figure/artifact index](../results/processed/confirmation-review-20260928.json). | Complete test/continuous figures and tables are now source-indexed and reviewed. Add remaining transfer, mechanism and offline ablation sources; verify final figures and cross-references. Current exports are not the final thesis set. |
| 15 | Another researcher can rerun reported experiments | Commands, exact configs, source archives, model/media identities and environment locks are recorded. [Current reproduction guide](REPRODUCE_RESULTS.md), [25-run/four-queue index](../results/processed/reproduction-index-20260930.json). Static command/path/hash checks and fresh same-host package reconstruction pass (101 packages, 13 CPU imports, 156 tests). Source relocation/archive restoration remains unverified. | Build and verify the exact-byte archive; reconcile every reported number to commands/artifacts; disclose unavailable videos, legacy hashes and dataset access/licensing limits. A clean Git tree alone is insufficient. |
| 16 | Final report states supported hypotheses | Offline reviews retain unresolved A1, specified A2/A3 deficits and the isolated-clip A5 deficit. Raw streaming supports A5 versus A4, while its incremental threshold benefit remains unresolved and event misses increase. [Research report](final_report.md). | Adjudicate against all completed P0 evidence and state unresolved hypotheses without post-hoc equivalence margins or test tuning. |
| 17 | No unsupported novelty/publication claim | Current Method, literature audit and report qualify reused ideas, supplied vocabularies and synthetic streams. | Review every final claim against its actual evidence; do not infer novelty from a missing paper or publication suitability from a positive metric. |

## Additional named P0 obligations

The numbered checklist does not supersede the rest of the goal file.
Representative LanguageBind confirmation is complete and reviewed:
339 sources, A0-segment/A1, three conditions, frozen scalars, strict clean-cell
reuse, full artifact gate and seven-stage diagnostics. Primary effect +0.03369 pp
[-0.09367,+0.16104] is unresolved; no benefit or equivalence established.
Five PNGs checked, 2,034 clean head outputs exactly reconstructed.
[Review](../results/processed/languagebind-review-20260930.json).
Prior clean-row exposure, post-CLIP group selection, repeated sources and
interval-writer hash limitations remain explicit; no wider LanguageBind task
is required or triggered.

Strict streaming additionally requires the raw development smoke and the fixed
eight-run, 32-group confirmation protocol, including both stream orders,
latency, memory, transitions, reset controls and finite-horizon recovery.
Cached causal clips do not substitute for this experiment. The preserved
100-second splices do not demonstrate naturally occurring long-video behavior.

Final deliverables include thesis Method/Experiments sections, full manifests,
logs, exact configs, metrics, plots, source/environment identities, negative
findings and the final requirement audit. The 31 October deadline and P0/P1/P2
policy remain unchanged. OV-AVEBench, learned calibration, wider grids and
optional longer streams stay deferred while P0 is incomplete.

## Review procedure at final completion

Verify actual terminal runs and indexed artifacts, then confirm that the
relevant analysis uses the correct population, metric, comparison and unit
of resampling. Match each claim's breadth to the experiment's scope.
Inspect rendered outputs as well as numerical files. Missing, indirect or
uncertain evidence stays unresolved. Update this map after substantive
milestones; do not rerun completed experiments simply to obtain newer logs.

The historical suffix-test review catalogues existing outputs at review time.
It does not retroactively supply their missing original hashes. Differences
in two containing files were inspected and found confined to offline outputs
and verification; no completed causality result was proved invalid.
