# Literature audit (living record)

Last checked: 30 September 2026. Primary proceedings, author papers and official
arXiv versions are preferred. Search results are not evidence of absence. This
execution record carries forward the accepted planning audit; the priority
papers below were revisited during implementation. This is not an exhaustive
systematic review or a novelty certification.

| Paper | Year / venue | Problem and method | Training required? | Overlap and remaining distinction |
| --- | --- | --- | --- | --- |
| [Adapting to the Unknown: Training-Free Audio-Visual Event Perception with Dynamic Thresholds](https://openaccess.thecvf.com/content/CVPR2025/html/Shaar_Adapting_to_the_Unknown_Training-Free_Audio-Visual_Event_Perception_with_Dynamic_CVPR_2025_paper.html) | 2025, CVPR | Frozen audio/visual text matching, score fusion and within-video threshold adaptation | No additional task training | Direct baseline. Released full-video filtering/refinement and binary history motivate this project; corrections are not contributions. |
| [Towards Open-Vocabulary Audio-Visual Event Localization](https://arxiv.org/abs/2411.11278) | 2025, CVPR; preprint began 2024 | OV-AVEBench and training-free/fine-tuned localization baselines | Both variants | Establishes a proper category-generalization evaluation. LLP/AVE alone cannot replace its unseen-category protocol. |
| [SCoPE: Training-Free Audio-Visual Event Perception via Sparse Cross-Modal Prior Exchange](https://arxiv.org/html/2608.07923v1) | 2026, arXiv v1, 8 August; no proceedings venue verified | Nonnegative sparse event competition and reconstruction-weighted cross-modal cost priors | No task training; external centering references and scalar validation | Very close training-free AVEP work. Its Eq. 6 pools over the video, so that formulation is noncausal. It addresses correlated-label co-activation, which our gate/state does not directly solve. Matching its frozen encoders does not establish a matched experimental population. |
| [Compositional Agentic Formulation Search for Open-Vocabulary Audio-Visual Event Localization (Cue2Rule)](https://openreview.net/pdf?id=KsY99GYUcq) | 2026, 2nd Workshop on Compositional Learning at ICML; not main-conference proceedings | Agent-discovered decision formulas and a per-video neural parameter policy | Yes: lightweight policy training, with frozen encoders | Direct overlap in adaptive decision rules above frozen AV encoders. Our primary method excludes that learned policy. This distinction alone is not sufficient novelty. |
| [PreFM: Online Audio-Visual Event Parsing via Predictive Future Modeling](https://arxiv.org/abs/2505.23155) | 2025, NeurIPS, arXiv v2 | Online AV parsing with learned future prediction and robust representations | Yes | Online AV parsing already exists. Predicting future features from the past is not future-observation leakage. Our narrower target is training-free supplied-vocabulary inference with bounded causal state. |
| [DaWin: Training-free Dynamic Weight Interpolation for Robust Adaptation](https://proceedings.iclr.cc/paper_files/paper/2025/hash/1fa1ab11f4bd5f94b2ec20e794dbfa3b-Abstract-Conference.html) | 2025, ICLR | Entropy-driven per-sample interpolation of model parameters | No training of interpolation rule; constituent models may be fine-tuned | Establishes entropy-dependent weighting as prior art. It interpolates models rather than AV event scores, and does not establish this project's threshold or streaming protocol. |
| [AVTrustBench: Assessing and Enhancing Reliability and Robustness in Audio-Visual LLMs](https://openaccess.thecvf.com/content/ICCV2025/html/Chowdhury_AVTrustBench_Assessing_and_Enhancing_Reliability_and_Robustness_in_Audio-Visual_LLMs_ICCV_2025_paper.html) | 2025, ICCV | AVLLM robustness benchmark and calibrated preference optimization | Benchmark evaluation need not train; CAVPref does | Supports modality-dependency and perturbation evaluation. Its QA tasks and trained remedy differ from training-free segment/event parsing. |
| [FluxMem: Adaptive Hierarchical Memory for Streaming Video Understanding](https://arxiv.org/abs/2603.02096) | 2026, CVPR acceptance stated on author arXiv record | Adaptive temporal/spatial visual-token compression | Training-free module | Training-free streaming memory is established. It targets video understanding rather than modality-specific AV event threshold feedback. Do not confuse it with other 2026 papers also named FluxMem. |
| [Heterogeneous Label Shift: Theory and Algorithm](https://proceedings.mlr.press/v267/xu25ab.html) | 2025, ICML | Cross-modal feature heterogeneity and changed label distributions | Yes: trained transformation/classifier/discriminator networks; appendix optimization reviewed | Relevant assumptions and cross-modal shift theory. The abstract does not establish that ordinary label shift holds under noise, blur or missed observations. |

## Access and review limits

Cue2Rule's indexed primary PDF identifies the workshop and policy training;
direct OpenReview access intermittently presents browser verification.
Some CVF 2026 pages return HTTP 403. Do not replace blocked full-text review
with unsupported statements inferred from a title.

The accepted plan additionally identified CoRiM (CVPR 2026), BEM (ICLR 2025),
TTSA (ICML 2025), EVACap (Interspeech 2025), UDML (2026 preprint), CL-DMDF
(AAAI 2026), calibration-aware online label-shift work, and LSA
[arXiv:2606.15169](https://arxiv.org/abs/2606.15169). Reconcile exact versions,
training requirements and assumptions with full primary texts before the final
review. They remain a review queue here, not omitted novelty threats.

## Search coverage to maintain

Repeat targeted 2025–2026 searches for AV event perception/localization,
open-vocabulary AVEL, training-free multimodal adaptation, reliability/
uncertainty fusion, corruption and modality degradation, causal streaming
video, online adaptation and label-shift estimation. Prioritize CVPR, ICCV,
ECCV, NeurIPS, ICML, ICLR, AAAI and relevant ACM Multimedia/ACL proceedings.
Record newly accepted versions and rerun the audit before the October freeze.

## Expanded primary-source review, 24 September 2026

| Paper | Year / venue | Problem and method | Training required? | Overlap and remaining distinction |
| --- | --- | --- | --- | --- |
| [CoRiM: Conflict-driven Risk Minimization for Dynamic Multimodal Fusion](https://openaccess.thecvf.com/content/CVPR2026/papers/Zou_CoRiM_Conflict-driven_Risk_Minimization_for_Dynamic_Multimodal_Fusion_CVPR_2026_paper.pdf) | 2026, CVPR | Per-sample conflict-risk minimization on the modality-weight simplex with Frank-Wolfe; uncertainty and disagreement terms | Yes: Fig. 2 explicitly includes outer cross-entropy model training, although inner weight optimization does not backpropagate | Strong prior art for uncertainty/conflict-dependent weights. It does not establish training-free AV2A threshold stability or this project's causal AVEP protocol. Indexed primary PDF reviewed; direct PDF access intermittently fails. |
| [Multi-Label Test-Time Adaptation with Bound Entropy Minimization](https://proceedings.iclr.cc/paper_files/paper/2025/hash/1e616bde0438cb10cb6adf076ae7d336-Abstract-Conference.html) | 2025, ICLR | Caption-supported top-k entropy objective and joint image/caption prompt adaptation | Yes: test-time prompt optimization | Establishes multi-label entropy adaptation and cautions against single-label confidence objectives. It is image recognition with learned prompts, not frozen-encoder AV segment fusion. |
| [Test-Time Selective Adaptation for Uni-Modal Distribution Shift in Multi-Modal Data](https://proceedings.mlr.press/v267/chen25ch.html) | 2025, ICML | Modality-specific adapters plus a router selecting which modality to adapt under asymmetric shifts | Yes: adaptation modules and parameter updates; exact optimization schedule needs detailed code comparison if reproduced | Direct precedent for selective response to one degraded modality. Its adapter-based setting differs from the proposed arithmetic gate and threshold state. |
| [Mitigating Audiovisual Mismatch in Visual-Guide Audio Captioning (EVACap)](https://www.isca-archive.org/interspeech_2025/xu25j_interspeech.pdf) | 2025, Interspeech | Attention-entropy gated visual input and stochastic modality shuffling | Yes: captioning models are trained; the gate does not need separate reliability labels | Particularly close precedent for entropy-guided AV fusion. The task is caption generation, without AVEP threshold-history or causal supplied-category evaluation. |
| [Unbiased Dynamic Multimodal Fusion](https://arxiv.org/html/2603.19681v1) | 2026, arXiv v1; proceedings venue not verified | Learns noise-aware uncertainty and estimates modality dependence to correct fusion bias | Yes: supervised representation learning followed by noise-aware estimator training | Directly challenges treating confidence as modality quality. Our entropy proxy needs empirical reliability validation; training-free implementation alone does not establish a stronger estimator. |
| [CL-DMDF: Dynamic Multimodal Data Fusion Model Based on Contrastive Learning](https://ojs.aaai.org/index.php/AAAI/article/view/38530) | 2026, AAAI | Feature/modality attention, entity-centroid contrastive objective and adaptive fusion | Yes: trained unified model | Broad adaptive-fusion prior art; no demonstrated frozen-encoder streaming AVEP protocol. The paper's MM-IMDB description is internally inconsistent between sentiment and multi-label classification; do not repeat those dataset claims uncritically. |
| [DynaPrompt: Dynamic Test-Time Prompt Tuning](https://proceedings.iclr.cc/paper_files/paper/2025/hash/8270bf9237b7d2c9a8dfce5488f000a4-Abstract-Conference.html) | 2025, ICLR | Entropy/probability-difference prompt selection, bounded prompt buffer and online tuning | Yes: test-time gradients on prompts | Error accumulation, selective history and buffer management are established concerns. This work changes prompts rather than AV2A decision thresholds. |
| [Test-Time Adaptation for Combating Missing Modalities in Egocentric Videos](https://proceedings.iclr.cc/paper_files/paper/2025/file/cdd0640218a27e9e2c0e52e324e25db0-Paper-Conference.pdf) | 2025, ICLR | MiDl combines mutual information and self-distillation; updates only on complete-modality samples | Yes: online model gradients | Strong prior art for gating updates by availability. It studies a pretrained egocentric classifier, not training-free supplied-vocabulary AV event localization. |
| [Audio-Visual Continual Test-Time Adaptation without Forgetting](https://arxiv.org/html/2602.18528v1) | 2026; [author project lists ECCV 2026](https://sarthaxxxxx.github.io/AVReCAP/index.html), v1 method named AV-CTTA and later project AVReCAP | Retrieves stored fusion-layer parameters using input statistics; adapts and merges buffer entries under a memory budget | Yes: online fusion-layer gradients; modality encoders remain frozen | Close precedent for asymmetric AV corruption, continual drift and bounded memory. Frozen encoders do not make the complete method training-free. Published-version naming and protocol should be reconciled before reproduction. |
| [Label Shift Aware Adaptation for Online Zero-shot Learning with CLIP](https://arxiv.org/html/2606.15169v1) | 2026, arXiv v1; proceedings venue not verified | Online EM-style label-prior estimation and posterior correction with an adaptive prior | No backbone updates; training-free inference adjustment | Close precedent for training-free online classifier correction. Its single-label image setting and label-shift assumptions do not directly validate AVEP multi-label thresholds under sensor corruption. |

The items above supersede their earlier review-queue entries. Search acronyms
with care: TTSA was verified using its complete title in PMLR, not a generic
acronym hit. Heterogeneous Label Shift's optimization protocol is qualified below. No absence-of-prior-work claim follows from this search.

## Online label-shift qualification (25 September 2026)

| Paper | Year / venue | Problem and method | Training required? | Overlap and remaining distinction |
| --- | --- | --- | --- | --- |
| [Calibration-Aware Online Adaptation under Label Shift](https://proceedings.mlr.press/v337/jeong26a.html), Jeong, An, Kim and Shin | 2026, UAI, PMLR 337:2480-2516 | Separates a calibrated auxiliary classifier for online prior estimation from the target predictor; decomposes tracking and calibration error | A calibrated auxiliary predictor is required; exact fitting/optimization details remain unverified because the linked primary PDF failed to open | Direct precedent for calibration-aware online prior tracking. The official abstract does not establish multi-label AVEP guarantees under changing sensor quality. Venue and abstract verified; not a full-text review. |
| [Label Shift Meets Online Learning: Ensuring Consistent Adaptation with Universal Dynamic Regret](https://openaccess.thecvf.com/content/CVPR2025/html/Dai_Label_Shift_Meets_Online_Learning_Ensuring_Consistent_Adaptation_with_Universal_CVPR_2025_paper.html), Dai, Gu, Fan, Xu and Hou | 2025, CVPR, pp.15392-15401 | Convex risk estimation and optimistic online ensemble adaptation under drifting label priors | Uses labeled source data and online optimization; precise updated parameters still require full-text verification | Strong prior art for online adaptation guarantees. Its stated setting preserves class-conditional distributions; it does not directly establish guarantees for sensor-corrupted AVEP. Official indexed abstract/first page reviewed; direct CVF full-text access failed. |

The UAI entry resolves the previously unspecified calibration-aware venue,
but not the outstanding full-text protocol review. Neither title justifies
claiming our uncertainty gate is new.

A necessary older foundation is [Detecting and Correcting for Label Shift with
Black Box Predictors](https://proceedings.mlr.press/v80/lipton18a/lipton18a.pdf)
(Lipton, Wang and Smola, ICML 2018; primary PDF sections 3-4 reviewed).
BBSE uses the **joint** source confusion matrix p(prediction, label), not
necessarily column-normalized conditional confusion. It can use uncalibrated
predictors under label-shift, label-support and invertibility assumptions.
Consequently, dividing a confusion estimate by the number of observations is
not itself a normalization bug, and lack of calibration alone does not refute
BBSE.

Our inference: AV2A's self-predicted multi-label history, changing threshold
policy and corrupted class-conditional observations do not automatically meet
those assumptions. This limits transfer of BBSE guarantees; it does not prove
that AV2A's heuristic fails. The proposed bounded recurrence is a different
decision-state heuristic, not a consistent label-prior estimator. Its usefulness
must be determined by the matched static controls and held-out results.

## Heterogeneous label-shift optimization check, 25 September

The publisher links OpenReview BY3SSEVcjV. The indexed primary
[appendix B.1/B.2 and Algorithm 1](https://openreview.net/pdf?id=BY3SSEVcjV)
explicitly alternate representation/classifier/discriminator optimization and
regularized importance-weight estimation. The networks use SGD with momentum;
the described schedule has 20 warm-up and 50 subsequent training epochs.
This resolves the training-required field. Our inference: it is relevant
shift/regularization theory, not an already training-free AVEP threshold
algorithm. This was an indexed-appendix review; direct PDF retrieval encountered
the same browser challenge, so it is not labeled a complete paper review.
The UAI 2026 calibration paper's detailed fitting protocol remains unverified.

## Primary method/protocol checks, 28 September 2026

This section supersedes the unresolved training fields and AVReCAP version
qualification above. It is a targeted method/experimental-protocol review,
not an independent proof audit or a code reproduction.

| Paper / verified version | Method and data requirements | What the comparison establishes |
| --- | --- | --- |
| [Calibration-Aware Online Adaptation under Label Shift](https://proceedings.mlr.press/v337/jeong26a.html), Jeong et al., UAI 2026, MALO | Stationary target prior; source-labeled histogram calibration; Soft-Bayes prior estimates; online predictor gradients on labeled source batches. **Training required.** PDF pp.4-6,8,36; Algorithm 1 and sections 4.2/4.4/F reviewed. | Calibration and regularity assumptions matter. This is not a training-free method or a guarantee for drifting sensor corruption. The earlier abstract-only description did not establish these restrictions. |
| [Label Shift Meets Online Learning: Ensuring Consistent Adaptation with Universal Dynamic Regret](https://openaccess.thecvf.com/content/CVPR2025/papers/Dai_Label_Shift_Meets_Online_Learning_Ensuring_Consistent_Adaptation_with_Universal_CVPR_2025_paper.pdf), Dai et al., CVPR 2025, LASU | Labeled source training/validation; frozen online feature extractor but updated linear predictors. OSCM-L estimates priors by simplex-constrained likelihood optimization; optimistic mirror-descent learners are ensembled. **Training and online optimization required.** Figure 1, sections 3/5.1 and Algorithm 1 reviewed. | Fixed features do not imply a training-free complete system. Its label-shift and convex-risk setting does not justify guarantees for our multi-label threshold feedback. |
| [Audio-Visual Continual Test-Time Adaptation without Forgetting](https://arxiv.org/html/2602.18528v4), Maharana et al., AVReCAP, arXiv v4 dated 19 July 2026; [official ECCV 2026 listing](https://eccv.ecva.net/Conferences/2026/Videos) | Source-free online adaptation of fusion Q/K/V weights with Adam, batch 32, learning rate 0.0001. Input-statistic retrieval and bounded parameter memory; frozen modality encoders. **Online gradients required.** Sections 3-5, Algorithm 1 and appendix 8 reviewed. | Its benchmark processes clip-level ten-second audio and a sampled frame. Batchwise continual classification is distinct from our per-second raw-prefix constraint and modality-specific AV event localization. Strong prior art for corruption, forgetting and bounded memory remains. |

AVReCAP v4 resolves the earlier AV-CTTA versus AVReCAP naming uncertainty;
the conference listing independently supports ECCV attribution. The exact
proceedings PDF was not retrieved, so the inspected method is explicitly v4.
Do not describe it as violating its own online protocol: the granularity of
its task differs from ours.

Our inference: these distinctions delimit assumptions and computation, not
novelty or superiority. We do not inherit the papers' guarantees, and frozen
encoders alone are insufficient for a training-free claim. Our validation
uses labels to select scalar settings; that selection must remain disclosed
even though inference changes no learned network parameters. No new experiment
arm or hyperparameter revision follows this review.

Primary PDFs are cached locally with hashes in
results/processed/literature-review-20260928.json. UAI pp.5/36 and CVPR
pp.2/4/5 were visually inspected to confirm algorithm/data-flow details.
The publisher-hosted bytes were accessible through a direct HTTP reader when
the web text tool rejected the content type or returned HTTP 403. No access
control, credential or paywall was bypassed.


## Targeted literature refresh, 30 September 2026

Six domain-restricted searches revisited reliability, uncertainty, training-free
AVEP and causal streaming. Follow-up title/version checks used primary sources.
This expands the prior audit; it is not an exhaustive literature search.
The new method comparisons below use versioned arXiv text when the CVF/PMLR
web reader failed. Indexed official proceedings entries support the stated
venues. Local primary HTML and access limits are hashed in
[refresh sources](../results/processed/literature-refresh-sources-20260930.json);
[review record](../results/processed/literature-review-20260930.json) identifies
the inspected sections and search scope.

| Paper | Year / venue | Problem and method | Training required? | Overlap and remaining distinction |
| --- | --- | --- | --- | --- |
| [When Does Quality-Aware Multimodal Fusion Matter? A Leakage-Safe Diagnostic for Decision-Level Dependence](https://arxiv.org/html/2606.26473v1), Moon, Pillai and Campbell | 2026, Interspeech; title also verified in the [official index](https://www.isca-archive.org/interspeech_2026/index.html) | Permutes reliability-to-input alignment with experts fixed; evaluates stress/sentiment and aligned positive controls | Classifiers/router trained; diagnostic itself needs no further fitting | Close precedent for a negative reliability-fusion narrative. Does not evaluate AVEP threshold histories or strict raw-prefix event outputs. |
| [MAD: Modality-Adaptive Decoding for Mitigating Cross-Modal Hallucinations in Multimodal Large Language Models](https://arxiv.org/html/2601.21181v2), Chung et al. | 2026, CVPR; reviewed v2, 11 September | Prompted modality relevance weights contrastive generation branches | No network update; contrastive strength selected using sampled benchmark examples | Training-free AV modality weighting is already established. Generation/QA differs from temporal event thresholds; their scalar-selection protocol must not be described as calibration-free. |
| [Geometry-based Schrödinger Bridges for Trustworthy Multimodal Fusion](https://arxiv.org/html/2605.31193v1), Xiong et al. | 2026, ICML; [publisher record](https://proceedings.mlr.press/v306/xiong26n.html), reviewed arXiv v1 | Latent transport correction scores estimate reliability separately from classifier confidence | Yes: velocity networks and evidential decision branches optimized with separate gradient paths | Direct prior art on confident errors and quality-dependent fusion; no frozen-score AVEP threshold/streaming evaluation. |
| [Generate, Analyze, and Refine: Training-Free Sound Source Localization via MLLM Meta-Reasoning](https://arxiv.org/html/2604.06824v1), Park and Kim | 2026, CVPR; reviewed arXiv v1 | Audio confidence and AV consistency gate box refinement through prompted role/anchor reasoning | No additional network training; threshold choices examined | Close precedent for training-free confidence/consistency gating. Spatial sound-source boxes differ from modality-specific temporal AVEP and state feedback. |
| [Adaptive Modality Reliability Diagnosis and Restoration for Robust Multimodal Intent Recognition](https://arxiv.org/abs/2608.03475), Kumar et al., PRIME | 2026, arXiv, 4 August; venue unverified | Reliability diagnosis, feature restoration and precision-weighted fusion | Yes: corruption-supervised uncertainty and restoration modules | Multiple proposed reliability signals are established ingredients; this trained intent model does not supply a training-free causal AVEP method. Abstract reviewed only. |

Our interpretation: a negligible aggregate permutation gap cannot establish
bitwise prediction invariance, because gains and losses can cancel. Our own
saved-output audits explicitly count changed decisions. We have not run the
permutation diagnostic and do not claim to reproduce it. A native quality
proxy, its relationship to correctness, its effect on decisions and its
effect on event metrics remain separate questions.

SCoPE's [current arXiv record](https://arxiv.org/abs/2608.07923) still lists v1
of 8 August as its sole version and no verified proceedings venue. The prior
full-method comparison remains applicable; its published performance figures
are not a matched-population baseline for this repository.

These papers further restrict possible contribution claims. Neither dynamic
weighting, consistency-gated updates nor a negative quality-fusion finding is
novel by itself. The remaining candidate contribution is the supported AVEP
reproduction, feedback intervention and raw-prefix evaluation evidence, with
its task and data limits. No new experiment arm or setting revision follows.
