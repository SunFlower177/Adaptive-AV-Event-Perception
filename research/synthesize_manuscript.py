"""Render the current research synthesis from reviewed result rows; no new statistics."""
import json
from research.artifacts import ROOT,sha256,write_json

def read(name):return json.loads((ROOT/name).read_text(encoding="utf-8"))
def one(rows,**where):
    values=[r for r in rows if all(r.get(k)==v for k,v in where.items())]
    if len(values)!=1:raise ValueError("Missing or duplicate synthesis row: "+str(where))
    return values[0]
def interval(r,primary=False):
    keys=("effect_pp","ci95_low_pp","ci95_high_pp") if primary else ("mean_difference","ci95_low","ci95_high")
    return f"{r[keys[0]]:+.5f} [{r[keys[1]]:+.5f}, {r[keys[2]]:+.5f}]"
def table(headers,rows):
    return "| "+" | ".join(headers)+" |\n| "+" | ".join("---" for _ in headers)+" |\n"+"".join("| "+" | ".join(map(str,r))+" |\n" for r in rows)

def main():
    inputs=("results/processed/final-evidence-20260930.json",
            "results/processed/streaming-evidence-20260930.json",
            "results/processed/mechanism/mechanism-confirmation-20260930T094714994684-summary.json",
            "research/archived_draft_thesis_experiments_20260930.md")
    final,stream,mechanism=(read(n) for n in inputs[:3])
    for name,digest in final["source_sha256"].items():
        if sha256(ROOT/name)!=digest:raise ValueError("Reviewed evidence source changed")
    primary=final["held_out_rows"]
    test=[r for r in primary if r["dataset"]=="LLP" and r["backbone"]=="clip_clap" and r["split"]=="test" and r["setting"]=="offline"]
    test_table=table(["Frozen contrast","Eight-family Type difference and 95% interval (pp)"],[
        [r["candidate"]+" - "+r["reference"],interval(r,True)] for r in test])
    transfer=[r for r in primary if r["dataset"]=="AVE"]
    ave_table=table(["Frozen AVE contrast","Three-family accuracy difference and 95% interval (pp)"],[
        [r["candidate"]+" - "+r["reference"],interval(r,True)] for r in transfer])
    lb=one(primary,backbone="language_bind")
    causal=one(primary,setting="cached causal prefix",split="test")
    raw=one(stream["main_type_rows"],profile="staged_noise_blur",reference="A4",candidate="A5")
    static=one(stream["ablation_type_rows"],profile="staged_noise_blur",candidate="A5-static-threshold")
    fusion=one(stream["ablation_type_rows"],profile="staged_noise_blur",candidate="A5-fixed-fusion")
    clean=one(stream["main_type_rows"],profile="clean",reference="A4",candidate="A5")
    transition={r["model"]:r for r in stream["joint_transition_rows"] if r["profile"]=="staged_noise_blur"}
    timing={r["model"]:r for r in stream["timing_rows"] if r["profile"]=="staged_noise_blur"}
    factors=table(["Removal/control minus A2","Reduced three-family Type difference and pointwise 95% interval (pp)"],[
        [r["candidate"],interval(r)] for r in final["a2_factor_rows"]])
    histories=[one(mechanism["summary"],condition=k,rule="original") for k in ("false_positive_history","false_negative_history")]
    static_mechanism=[r for r in mechanism["paired_comparisons"] if r["candidate"]=="static" and r["reference"]=="bounded" and r["metric"]=="suffix_damaged_f1"]
    if len(static_mechanism)!=4 or any(r["ci95_low"]>0 or r["ci95_high"]<0 for r in static_mechanism):
        raise ValueError("Static conditional-accuracy statement needs review")
    historical=final["historical_rows"]
    historical_table=table(["Protocol","Audio segment F1","Visual segment F1","Joint segment F1","Type@segment"],[
        [r["protocol"],*[f"{r[k]:.5f}" for k in ("F_seg_a","F_seg_v","F_seg_av","avg_type")]] for r in historical])
    hp=final["historical_contrasts"]
    export=one(hp,reference="A0-release",candidate="A0-fixed",metric="avg_type")
    matched=one(hp,reference="A0-fixed",candidate="A0-segment",metric="avg_type")
    joint=one(hp,reference="A0-fixed",candidate="A0-segment",metric="F_seg_av")
    norm=one(hp,reference="A0-segment",candidate="Candidate-relative",metric="avg_type")
    results=f"""## Matched offline detection

All 28 cells are complete on 339 confirmation sources and 947 independent test
sources. Methods and comparators were frozen using 166 development clips.
Every one of the five simultaneous confirmation intervals contains zero.
The independent-test primary effects are:

{test_table}
The primary endpoint is original Type@segment F1, averaged equally over eight
families after realization/condition averaging within video. The five intervals
have approximate simultaneous 95% coverage within this comparison family.
Clean and secondary intervals remain pointwise. The complete clean, per-head,
event-level, severity and duration-sensitivity results are retained in the
[source-indexed table](../results/tables/final-evidence-20260930.md) and
[test review](../results/processed/test-review-20260930.json).

A1 does not establish an offline gain; its small zero-containing interval is
not an equivalence result. A2 is lower than original and safeguarded feedback
on the declared primary endpoint, while its static-threshold comparison is
unresolved. A3 is lower than its development-selected individual comparator,
A1. These configuration comparisons do not isolate each scalar because A3 has
different selected state parameters. The predeclared conditional extra A3
factor study is not triggered. The 922-clip strict-duration sensitivity
preserves all five primary effect signs. No frozen predictive setting or primary metric was changed
after reviewing confirmation/test.

![Frozen offline comparisons](../results/figures/final-evidence-20260930-offline.png)

The figure preserves each study's metric, population, family scope and interval
coverage. Its axes do not define one pooled cross-dataset performance scale.

## Transfer confirmation

AVE evaluates all 402 canonical test sources without scalar retuning on three
representative families: clean, 0 dB noise and severe blur. Its primary metric
is joint canonical one-second accuracy, not LLP Type F1.

{ave_table}
All five AVE primary point estimates are negative and their intervals contain
zero. Neither improvement, equivalence nor a resolved primary deficit follows.
The 394-source sensitivity excluding known LLP source overlap leads to the
same qualitative assessment. Modality heads evaluated against AVE joint
targets do not establish audio-only or visual-only localization accuracy.
The historical first-event convention is a separate target/decoder comparison;
it differs on 23 clean clips and cannot isolate one normalization change.
[AVE review](../results/processed/ave-review-20260930.json).

Representative LanguageBind confirmation transfers the frozen A0/A1 settings
to the same 339 LLP confirmation sources and three families. A1 minus A0 is
{interval(lb,True)} pp under the declared one-contrast centered bootstrap
interval. The cross-backbone result does not establish improvement.
The two-arm scope was chosen after CLIP+CLAP evidence and before LanguageBind
accuracy. During a compatibility-failure audit, two clean aggregate rows were
accidentally displayed before all three cells completed. All method/scalar,
condition and failure-selection choices predated that exposure; none changed.
The completed clean cell was reused exactly after a stateless transform-sharing
repair. This deviation and repeated-source scope prevent describing the block
as a fully withheld independent replication.
[LanguageBind review](../results/processed/languagebind-review-20260930.json).

## Strict causal and continuous evaluation

A4/A5 use only delivered observations through the current emission. They
activate names from a supplied vocabulary; they do not discover new label names.
Earlier real-encoder suffix tests and all 192 frozen continuous-prefix pairs
preserve their tested earlier observations, outputs and state when later inputs
change. This finite evidence accompanies the raw push-interface/source audit;
it is not a universal empirical proof for every possible input.
[Prefix audit](../results/processed/streaming/continuous-60adc240d77fdfeb-prefix-audit.json).

Isolated-clip causal replay favors A4: test A5 minus A4 is
{interval(causal,True)} pp for the eight-family Type endpoint. These cached
matrices establish prediction behavior, not measured encoder latency.

Raw continuous confirmation uses 32 disjoint groups of ten complete clips,
with no state reset at splices, forward/reverse orders and three staged
corruption seeds. The staged profile is clean for 30 seconds, noisy for 30,
blurred for 30, and restored for 10. Group-level inference averages the ten
clip slices and order/seed replicates before paired bootstrap resampling.
The primary staged A5-minus-A4 contrast is {interval(raw)} pp;
the clean secondary contrast is {interval(clean)} pp.

The required static control gives {interval(static)} pp for static minus A5.
Its exact upper endpoint is +0.0000222683 pp: zero is included.
Removing dynamic fusion gives {interval(fusion)} pp under a pointwise
diagnostic interval. Thus the large A5-over-A4 gain does not establish that
bounded adaptation is needed: the static-threshold control retains most of it.
The small fusion contrast is setting-specific secondary evidence. Window and
oracle-reset controls are all retained in the
[streaming table](../results/tables/streaming-evidence-20260930.md);
favorable W4 sensitivity is not a new selected setting.

The joint missed-event fraction increases from
{100*transition["A4"]["missed_fraction"]:.4f}% to
{100*transition["A5"]["missed_fraction"]:.4f}%, while the negative-bin false-positive
rate falls from {100*transition["A4"]["negative_bin_false_positive_rate"]:.4f}% to
{100*transition["A5"]["negative_bin_false_positive_rate"]:.4f}%.
These are pooled descriptive repeated-event records, not independent samples.
Conditional onset delay excludes misses and already-active events, so it cannot
by itself establish better detection. Whole-stream strict metrics and original
ten-second metrics answer different questions; neither treats synthetic splices
as naturally continuous physical events.

At the declared tolerance, the joint thresholds recover in 0/192 observed A4
pairs and 189/192 A5 pairs; joint decisions recover in 150/192 and 192/192.
Recovery means agreement with each model's clean counterfactual, not correctness.
The fully restored exogenous-input suffix has only nine bins, beginning at
zero-based bin 91, and requires three matching bins. Unrecovered cases are
right-censored. The selected A5's loose worst-case contraction bound requires
45 restored bins, which this protocol cannot certify.

Staged encoder-plus-model processing averages
{timing["A4"]["mean_component_ms"]:.3f} ms for A4 and
{timing["A5"]["mean_component_ms"]:.3f} ms for A5. Median per-stream p95 values are
{timing["A4"]["median_stream_p95_ms"]:.3f} and
{timing["A5"]["median_stream_p95_ms"]:.3f} ms; these are not pooled p95 estimates.
No measured processing emission exceeds one second. Observation accumulation
adds one second; camera/transport delay is unmeasured. Online array payloads
are {stream["memory"]["A4"]["array_payload_max_bytes"]:,} and
{stream["memory"]["A5"]["array_payload_max_bytes"]:,} bytes.
Peak sampled RSS is {stream["memory"]["process_rss_max_bytes"]:,} bytes for the
shared four-model process with buffers and growing logs, not per-model memory.
GPU allocated/reserved peaks are
{stream["memory"]["gpu_allocated_max_bytes"]:,}/
{stream["memory"]["gpu_reserved_max_bytes"]:,} bytes.
The static-control replay does not profile an optimized static implementation.

The opposite isolated/continuous results concern different populations,
state-reset regimes and protocols. They cannot isolate a single cause by
cross-setting subtraction. Privileged splice resets improve A4 substantially,
supporting the importance of accumulated state within this controlled protocol.
All raw source/timing and six-control records are reviewed in the
[streaming review](../results/processed/streaming-review-20260930.json).

## Feedback interventions and required A2 factors

The frozen mechanism study uses all 339 confirmation sources, five threshold
rules, fixed clean candidates and no interval verifier. False-positive history
interventions are eligible on 339 clips; false-negative interventions on 249,
with 90 declared exclusions. Each forced label differs from the original
history label. Changing one early history entry changes subsequent original-rule
decisions by {histories[0]["future_decision_changes"]:.5f} and
{histories[1]["future_decision_changes"]:.5f} bins per eligible clip, respectively.
Mean original conditional suffix-F1 changes are
{histories[0]["suffix_f1_change"]:+.5f} and
{histories[1]["suffix_f1_change"]:+.5f} percentage points.

The bounded and static rules are structurally immune to this binary-history
injection because they do not consume that input. Real noise/blur bursts
also yield less state displacement under bounded updates. None of the four
static-minus-bounded conditional damaged-suffix F1 intervals excludes zero.
Lower state sensitivity is therefore supported within the diagnostic; useful
incremental accuracy over static is not established. Absolute original-versus-
bounded conditional scores also differ at their clean operating point.
Candidate conditioning and verifier removal prevent substituting these scores
for full-detector efficacy.

Oracle clean-history restores counts/confusion/history length but retains its
own threshold, so residual raw-burst displacement is expected. Mechanism
recovery requires at least three exogenous matched suffix bins for eligibility
and identifies the first point after which agreement holds to the observed end;
that recovered portion can be shorter than three bins. This differs from the
raw-continuous three-stable-bin criterion. All 6,330 saved-trajectory effect rows
reconcile. [Mechanism review](../results/processed/frozen-mechanism-review-20260930.json).

The registered factor experiment uses five cells: clean, 0 dB noise under three
seeds, and severe blur. All 339 unique sources are retained; scalars remain frozen.
Its reduced equal-three-family Type endpoint is a diagnostic rather than the
main eight-family robustness endpoint:

{factors}
All intervals include zero. The inactive outer clipping operation is an
analytical identity and copied exactly from the anchor. Agreement removal
changes only seven final joint bins across five clip/cell instances; visual-only
combined similarity changes sixteen across seven instances, all under noise.
These are not unique-video counts or proof that internal states coincide.

Secondary effects cut in different directions: some removals help blur or audio
scores while uncertainty removal hurts visual segment F1. All head/condition
rows are reported, with pointwise coverage and no ablation-winner promotion.
The eta=1 arm still uses previous-state readout; it removes older retention,
not the update order. The full set of gates is not justified by this endpoint.
[A2 review](../results/processed/a2-ablation-review-20260930.json).

## Historical reproduction and normalization

The original parser and exact audio re-export use the same 947 annotation-valid
test sources and pinned encoders as the matched clean matrix. Original parser
random states and raw modality outputs are retained per clip. The fixed export
performs no encoder inference.

{historical_table}
Correcting audio export changes Type by {interval(export)} pp. Visual and joint
event lists remain exactly unchanged. Identical released audio/visual event
lists need not have identical F1 because their targets differ. The correction
is an engineering effect, not a contribution of A1/A2/A3.

Matched segment minus fixed historical Type is {interval(matched)} pp, while
joint segment F1 changes by {interval(joint)} pp. The matched pipeline is not
uniformly better. Its comparison bundles whole-video/segment inputs, decoding,
normalization and selected thresholds (.75/.75 historically, .65/.85 matched).
The shared alpha is .45. These factors cannot be isolated by this contrast.

Candidate-relative minus full-vocabulary Type is {interval(norm)} pp with all
other selected settings identical. Per-head effects differ in sign. The full
ten metrics and all 30 pointwise engineering contrasts remain in the generated
table. This does not overturn the prior zero-instance audit of the hypothesized
unreachable-threshold failure: every observed nonempty candidate set was large
enough to exceed the tested thresholds.

The historical reporting protocol predates historical inference but follows
matched-test review. One parser seed is preserved; bootstrap intervals do not
measure between-seed variation. Missing media, annotation eligibility and the
modern CUDA port prevent calling this exact published-population reproduction.
All four views' 37,880 per-clip metric values reconstruct.
[Historical review](../results/processed/historical-baseline-review-20260930.json).

"""
    discussion="""## Failure analysis and rejected explanations

Saved-output reconstruction links final errors to candidate exclusion, threshold
decisions and the unchanged interval verifier. The all-rejected fallback can
replace one event when a small boundary change alters interval scores. Selected
examples demonstrate this pathway; they do not measure its prevalence or prove
that deleting verification helps. Independent-test A0 joint targets include
33 candidate exclusions, 210 threshold misses and 1,704 verifier removals;
the verifier also reduces many false positives. The full precision/recall
tradeoff must remain visible.

A1 can improve an uncalibrated squared-score proxy without establishing an event
metric gain. Per-modality decisiveness, semantic agreement and usefulness for a
joint event are different targets. Legitimate audible-only events can favor
audio confidence while being wrong for a joint target. Neither entropy nor
agreement guarantees correctness.

Several initial concerns were rejected or narrowed. Original BBSE already
uses ridge regularization and a linear solve; it is not an unregularized
singular inverse. A joint-confusion normalization is legitimate under BBSE's
assumptions, which do not automatically hold for AV2A's changing multilabel
pseudo-history. At the existing binary-run/IoU convention, changing matching
alone did not improve LLP counts. The outer clipping safeguard is inactive
under every selected bounded configuration. These negative audits are part
of the result, not omitted hypotheses.

The [failure analysis](failure_analysis.md), [normalization audit](normalization_geometry.md)
and [event-matching audit](event_matching_audit.md) retain complete diagnostics,
selected cases, rejected explanations and review sources.

## Hypothesis assessment and recommended scope

| Question | Evidence-based decision |
| --- | --- |
| A1 improves matched offline robustness | Not supported on the declared LLP endpoints or representative transfer. Keep the simple fixed-fusion baseline; no equivalence claim. |
| A2 improves task accuracy through more reliable adaptation | Not supported. Specified independent-test contrasts are negative and the static contrast is unresolved. Boundedness and conditional state contraction are established properties, with reduced diagnostic sensitivity. |
| A3 adds value beyond its best component | Not supported by the frozen A3-minus-A1 test comparison. Do not promote the combination or trigger another favorable-setting search. |
| A4/A5 can emit strictly causal outputs | Supported by the implemented observation interface, source audit and finite suffix tests at their stated scope. Supplied-vocabulary activation and prerecorded timing are explicit restrictions. |
| A5 improves synthetic continuous behavior | Supported versus A4 on the declared staged primary Type endpoint, with more missed joint events. This does not reverse the isolated-clip deficit. |
| Bounded adaptation is needed for the continuous gain | Not established: a static-threshold control retains most of the gain. The modest fusion diagnostic does not establish universal benefit. |
| Dynamic alpha, uncertainty gates or exponential forgetting are new ideas | No. These are established ingredients; task-specific empirical contribution remains provisional. |

For offline deployment, retain the frozen matched A0 as the reference rather than
asserting an improved A1/A2/A3 algorithm. For continuous research, the static
control is the parsimonious explanation and a necessary reference. It is not a
newly tuned, independently validated winner. Preserve the original frozen arms
and controls so others can evaluate their tradeoffs.

The recommended Master's thesis is a reproducible AV2A audit, a controlled
comparison of reliability fusion and feedback-free bounded state, and a strictly
causal evaluation with explicit recovery/accuracy tradeoffs. It does not require
a positive headline improvement. Optional learned calibration, category-dependent
gates, OV-AVEBench, expanded corruption grids and natural long-video studies
remain future work under the approved P0/P1/P2 policy.

## Literature and provisional paper narrative

The primary-source literature audit was refreshed on 30 September 2026.
Training-free AV perception, adaptive weighting, consistency gates, uncertainty
fusion and bounded online adaptation have close precedents. The quality-aware
fusion diagnostic of Moon et al. (Interspeech 2026) also narrows any claim that a
negative fusion finding alone is new. SCoPE, AVReCAP, MAD and the other reviewed
methods have different task/input/training assumptions; those differences do
not establish our superiority. Review depth, versions and unverified venues
are recorded in the [literature review](literature_review.md) and
[novelty matrix](novelty_matrix.md).

A possible paper title is **Stability Is Not Accuracy: Auditing Training-Free
Audio-Visual Event Perception under Degradation and Causal Constraints**.
This is a provisional narrative, not a publication claim. Candidate contributions
are the reproducible matched-input evidence, interventions separating exogenous
feature carryover from history effects, and the raw-prefix evaluation showing
why isolated-clip and continuous-state conclusions differ. Novelty must be
assessed against current closest work; no missing-paper or first-method argument
is made. A paper should report the static controls and negative offline results
centrally, rather than presenting A3 as an established improvement.

## Limits and protocol deviations

Availability-conditioned LLP subsets may differ systematically from unavailable
videos; rare categories have small development support. Four invalid audio
annotations were excluded under the existing strict parser after an evaluation
failure and before inspecting held-out quality. Raw annotations were not repaired.
Duration sensitivities and source-overlap checks do not remove all selection
bias or establish unseen-pretraining-category generalization.

Sensor corruption uses a declared clean-source recovery target. Noise mixtures
are not exhaustively annotated; audio shifts transform audio/joint targets on the
delivered-stream clock. Silencing an event is not silently treated as ordinary
fully observed content. Broader motion/darkness/interfering-event and arbitrary
mismatched-segment claims are outside the approved compact evaluation.

Scalar choices use labeled development data. Training-free means no encoder,
gate, prompt or online-gradient fitting, not label-free parameter selection.
The current recurrence uses uncalibrated score proxies and cannot inherit
label-shift guarantees without their assumptions.

Intervals are paired over videos or complete stream groups, not frames or
corruption realizations. Approximate simultaneous coverage applies to the five
offline primary contrasts within each study; it does not extend across all
datasets, settings and secondary analyses. Repeated confirmation sources are
not independent replications. Zero-containing intervals are not equivalence or
noninferiority evidence. Censored recovery is not eventual recovery or correctness.

All interrupted/failed runs and recovered cells remain preserved. Sixty-six
legacy records lack original output hashes; newer catalogs cannot retroactively
authenticate those outputs or supply missing interval-writer hashes. A fixed-export
bookkeeping wrapper failed after its child completed; that child's exit status is
unknown, but completed outputs, manifest and success log were verified without
rerunning it. LanguageBind clean-row exposure is disclosed above.

The first fresh-environment import checker omitted workspace cache setup and
created auxiliary tokenizer files under an inherited external HF cache. The
corrected offline checker passes with workspace-local paths; the original logs,
source and side effect are disclosed. No experiment package, scientific source,
global driver or CUDA installation was changed by that correction.

## Reproduction and deliverables

The original source snapshot and checkpoint tag are preserved. The original
270 paused trial-cell results and 830 feature caches were reused where equivalent.
The 29 curated final runs retain resolved configurations, populations, seeds,
source archives, environments, checkpoint identities, outputs and runtimes.
The full history also includes five early smoke runs without original source
archives and five interrupted or paused records without recorded runtimes.
Those historical gaps remain explicit; later checks cannot fill them.
The current integrity audit covers
112 terminal records and 13,174 child files without errors or unmanifested runs;
the legacy limitations above remain.

The environment uses Python 3.10.18, PyTorch 2.7.1+cu128 and pinned CLIP/CLAP/
LanguageBind assets. A same-host fresh package reconstruction matches all 101
locked distributions. After exact-byte archive restoration, all 160 tests pass
with 16 dependency warnings. Five frozen configuration checks, nine representative
cache hits with inference forbidden, and the complete artifact audit pass.
The final report reproduces all stored comparison rows, identical Markdown/CSV
tables and identical PNG pixels from the relocated workspace.
These checks use the same host and base Python; they do not establish a
fresh-machine or cross-hardware GPU replication.
The [handoff review](../results/processed/final-handoff-review-20261001.json)
and [reproduction guide](REPRODUCE_RESULTS.md) record the evidence and limits.

The main numerical tables, uncertainty intervals and figures are generated from
saved results. The synthesis script copies their stored rows and computes no new
inference or confidence intervals. Prior chronological drafts are retained as
[report history](archived_draft_final_report_20260930.md) and
[experiment history](archived_draft_thesis_experiments_20260930.md).
The [current status](CURRENT_EXECUTION_STATUS.md), reproduction guide and
completion evidence map are authoritative for the exact-byte archive,
restoration and final requirement audit.
Dataset/media preservation is private/local; code licenses do not grant video
redistribution rights.

"""
    intro="""# Research report: AV2A reliability and causal evaluation

Scientific findings consolidated 30 September 2026. All currently required
inference blocks are complete and reviewed. The reproduction guide and
completion evidence map separately record the archival handoff status.

The frozen evidence does not justify promoting the proposed offline fusion,
bounded thresholding or combined method. Bounded updates reduce sensitivity to
history interventions, but this does not establish an accuracy benefit over
static thresholds. A5 improves the declared synthetic continuous-stream
endpoint over A4 while losing on isolated clips; static controls explain most
of the continuous gain, and event misses increase. These distinctions define
the thesis outcome.

## Study design and artifacts

The main backbone is frozen CLIP ViT-B/32 plus CLAP. A0-release preserves the
historical parser/export, A0-fixed corrects audio export, and A0-segment is the
matched-input reference for A1 reliability fusion, A2 bounded evidence updates
and A3. A4/A5 remove full-video candidates and retrospective verification.
The [Method chapter](thesis_method.md) gives equations, update order, bounds and
causal information access. The [Experiments chapter](thesis_experiments.md)
specifies populations, corruption/label rules, controls and inference units.

| Dataset/split | Acquired clips | Annotation-valid evaluation | Role |
| --- | ---: | ---: | --- |
| LLP development | 166 | 166 | Declared scalar selection |
| LLP confirmation | 340 | 339 | Frozen comparisons and mechanism/stream diagnostics |
| LLP test | 950 | 947 | Independent frozen main evaluation |
| AVE test | 402 | 402 | Representative transfer without tuning |

The compact LLP grid contains 14 conditions/28 cells over eight families.
Stochastic degradations use three fixed realizations. Baseline and component
searches finish before held-out review, and all matched offline A0-segment/A1/A2/A3 arms share the declared
segment inputs and event decoder. The generated
[parameter table](../results/tables/frozen-method-settings.md) records frozen
choices. The [consolidated evidence](../results/tables/final-evidence-20260930.md)
retains all 18 held-out contrasts, 18 continuous contrasts, seven A2 factor
contrasts and 30 historical engineering contrasts.

"""
    (ROOT/"research/final_report.md").write_text((intro+results+discussion).rstrip()+chr(10),encoding="utf-8")
    old=(ROOT/inputs[3]).read_text(encoding="utf-8")
    protocol=old[old.index("## Research questions"):old.index("## Transfer source independence audit")]
    protocol=protocol.replace("The result section will state each hypothesis as supported, unsupported or\ninconclusive using held-out evidence.","The result section states each hypothesis as supported, unsupported or\ninconclusive using held-out evidence.")
    extra="""## Source independence and eligibility

No AVE source overlaps LLP development. Three overlap declared confirmation
and five declared test. The frozen 394-source sensitivity excludes all eight
before AVE quality review. It reuses saved outputs; no encoder is rerun.
The complete primary population has 402 unique sources. This checks source
identity, not foundation-model pretraining or exact crop equivalence.

Annotation exclusions preserve the original grouping: 15/32/88 eligible
development/confirmation/test synthetic groups remain. Continuous confirmation
uses 32 groups (320 clips); no invalid group is repaired by regrouping companions.
The partial-tail sensitivity uses 157/330/922 eligible LLP clips.

"""
    thesis_intro="""# Experiments and findings

Thesis-ready scientific draft, consolidated 30 September 2026. Required inference
and analysis blocks are complete; the archival handoff is assessed separately.
All headline comparison tables below are rendered from reviewed saved rows by
research.synthesize_manuscript. This chapter does not claim every component
improves AVEP. The separate Method chapter specifies the frozen implementations.

"""
    (ROOT/"research/thesis_experiments.md").write_text((thesis_intro+protocol+extra+results+discussion).rstrip()+chr(10),encoding="utf-8")
    output={"inputs_sha256":{n:sha256(ROOT/n) for n in inputs},"generator_sha256":sha256(__file__),
            "outputs_sha256":{n:sha256(ROOT/n) for n in ("research/final_report.md","research/thesis_experiments.md")},
            "new_inference":False,"new_intervals":False,"status":"generated_requires_editorial_and_link_review"}
    write_json(ROOT/"results/processed/manuscript-synthesis-20260930.json",output)
    print(json.dumps(output),flush=True)

if __name__=="__main__":main()
