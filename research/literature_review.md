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
