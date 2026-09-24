# Literature audit (living record)

Last checked: 24 September 2026. Primary proceedings, author papers and official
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
| [Heterogeneous Label Shift: Theory and Algorithm](https://proceedings.mlr.press/v267/xu25ab.html) | 2025, ICML | Cross-modal feature heterogeneity and changed label distributions | Full training protocol still to be reviewed here | Relevant assumptions and cross-modal shift theory. The abstract does not establish that ordinary label shift holds under noise, blur or missed observations. |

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
acronym hit. Heterogeneous Label Shift still needs full optimization-protocol
review. No absence-of-prior-work claim follows from this search.
