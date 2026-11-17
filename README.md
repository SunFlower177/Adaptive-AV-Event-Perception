# Adaptive Audio-Visual Event Perception

**Adaptive Modality Fusion and Bounded Temporal Threshold Updates for Audio-Visual Event Perception**

This project extends an existing training-free audio-visual event perception framework to adapt modality fusion as audio and visual quality change over time, while controlling how historical evidence influences subsequent event decisions. Its two main extensions are **Reliability-Aware Adaptive Fusion** and **Bounded Reliability-Aware Temporal Adaptation**.

The system uses frozen CLIP, CLAP, or LanguageBind encoders without training encoder weights, prompts, or a fusion network. Here, *training-free* refers to these model parameters; selected scalar hyperparameters are tuned on a development set.

## Task and Research Objectives

Given a video with an audio track and a predefined vocabulary of event names, the system predicts event categories, temporal intervals, and modality attributes:

- **Audio-only**: events present only in the audio.
- **Visual-only**: events present only in the video.
- **Audio-Visual**: events present in both modalities.

The project addresses three issues: fixed fusion weights cannot adapt to changing modality quality; historical binary predictions can influence future thresholds; and visual continuity alone may fail to capture changes in sound. The two extensions operate on score fusion and threshold-state updates, respectively, and can also be combined.

## Method Overview

The following diagram shows the offline pipeline with both components enabled:

```mermaid
flowchart LR
    A["Audio / video and event vocabulary"] --> B["Frozen encoders"]
    B --> C["Audio and visual scores"]
    B --> D["Audio and visual temporal continuity"]
    C --> E["Entropy-based reliability estimation"]
    C --> F["Adaptive weighted fusion"]
    E --> F
    E --> G["Bounded evidence state and thresholds"]
    D --> G
    F --> G
    G --> H["Segment-level event decisions"]
    H --> I["Temporal grouping and offline verification"]
```

### Extension 1: Reliability-Aware Adaptive Fusion

Audio and visual reliability are estimated separately for each temporal segment to adjust the audio weight $\alpha_t$:

$$
p_t^{av}(c)=\alpha_t p_t^a(c)+(1-\alpha_t)p_t^v(c).
$$

Reliability is derived from the binary entropy of the scores. For modality $m$, a class-level confidence proxy $u_t^m(c)$ is computed and averaged over the $K$ highest-scoring classes to obtain $r_t^m$:

$$
u_t^m(c)=1-\frac{h(p_t^m(c))}{\log 2},\qquad h(p)=-p\log p-(1-p)\log(1-p).
$$

The implementation uses the following bounded weighting rule:

$$
\alpha_t=\operatorname{clip}_{[0.1,0.9]}\left[\sigma\left(\operatorname{logit}(\alpha_0)+\beta\log\frac{r_t^a+\varepsilon}{r_t^v+\varepsilon}\right)\right].
$$

Higher relative audio reliability increases the audio weight, while higher relative visual reliability increases the visual weight. A single fusion weight is shared across classes within each segment; no class-specific weighting network is trained.

| Parameter | Research presentation setting |
| --- | ---: |
| Base audio weight $\alpha_0$ | 0.45 |
| Adaptation strength $\beta$ | 0.5 |
| Number of classes used for reliability aggregation $K$ | 3 |
| Weight range when both modalities are available | [0.1, 0.9] |
| Numerical stability term $\varepsilon$ (implementation) | 1e-6 |

When one modality is known to be unavailable, fusion uses the available modality. The entropy measure is a proxy for normalized score shape, not a calibrated estimate of correctness, and does not guarantee detection of all noise or incorrect predictions.

Implementation: [reliability / fusion](research/temporal.py). In the current offline A1 variant, only segment-level fusion is adaptive; candidate filtering and interval verification retain the shared fixed weight.

### Extension 2: Bounded Reliability-Aware Temporal Adaptation

A continuous evidence state $m_t(c)$ is maintained for each class. Threshold adaptation combines audio reliability, visual reliability, temporal continuity, audio-visual disagreement, and forgetting. Binary decisions produced by the adaptive threshold are not written directly into the evidence state.

Starting from $m_0(c)=0$, each segment is processed in the following order:

**1. Compute the current threshold from the previous state.**

$$
\tau_t(c)=\operatorname{clip}_{[0.05,0.95]}\left(\tau_0-\Delta k_t m_{t-1}(c)\right).
$$

**2. Make the current decision.**

$$
y_t(c)=\mathbf{1}\left[p_t(c)>\tau_t(c)\right].
$$

Actual outputs are also constrained by candidate eligibility and modality availability.

**3. Extract continuous evidence relative to a fixed anchor threshold.**

$$
e_t(c)=\operatorname{clip}_{[-1,1]}\left(\frac{p_t(c)-\tau_0}{s}\right),\qquad s=0.25.
$$

**4. Decay the historical state and incorporate gated new evidence.**

$$
m_t(c)=(1-\eta)k_t m_{t-1}(c)+\eta g_t(c)e_t(c).
$$

Here, $\tau_0$ is the fixed anchor threshold, $\Delta$ controls the maximum threshold displacement, $\eta$ controls state updates and forgetting, $k_t\in[0,1]$ represents temporal continuity, and $g_t(c)\in[0,1]$ is the reliability gate.

- **Audio and visual continuity**: compute nonnegative cosine similarities between consecutive frozen features for each modality; the joint branch combines them using modality reliability.
- **Uncertainty gating**: reduce the influence of ambiguous scores on new evidence.
- **Audio-visual consistency gating**: combine the confidence proxies of both modalities with normalized Jensen-Shannon disagreement to limit conflicting evidence in the joint branch.
- **Bounded memory and forgetting**: positive evidence can moderately lower the threshold, while negative evidence can raise it. Weaker temporal continuity reduces the influence of past evidence on the current decision.

Under these parameter bounds, the state satisfies $|m_t(c)|\leq1$, and threshold displacement from the anchor is bounded by $\Delta$ when the anchor lies within the safety interval. The updated state is used only for subsequent segments. This property controls the state; it does not guarantee improved prediction accuracy.

Implementation: [BoundedThreshold](research/temporal.py) and [offline inference and gating](research/engine.py).

## Results Reported in the Research Presentation

The following values are transcribed from the project's research presentation (PDF, pp. 7, 9-11). Only its baseline and the proposed methods are included. F1 scores and accuracy are expressed as percentages.

> **Provenance and reproducibility scope:** These tables report presentation results, not new runs performed for this README update. The presentation does not fully specify the corresponding run IDs, data splits, or configurations. Its values differ from the repository's [frozen experimental report](research/final_report.md), and a row-by-row correspondence has not yet been established. The presentation baseline therefore should not be assumed to be the code's `A0-segment`, and differences should not be interpreted as isolated component gains in the current matched experiments. Protocols, statistical intervals, and limitations for the archived repository experiments are documented in the [experiments chapter](research/thesis_experiments.md) and [reproduction guide](research/REPRODUCE_RESULTS.md).

### LLP: Event Detection and Localization

| Metric | Presentation baseline | Adaptive reliability fusion | Bounded temporal adaptation |
| --- | ---: | ---: | ---: |
| Audio segment F1 | 45.4097 | 46.8539 | 46.9847 |
| Visual segment F1 | 48.8274 | 52.5772 | 52.4597 |
| Audio-Visual segment F1 | 53.2037 | 53.3757 | 54.7979 |
| Audio-Visual event F1 | 46.4625 | 46.6913 | 48.3223 |
| Type@segment F1 | 46.9961 | 50.9356 | 50.7474 |

The current matched A1 implementation does not change unimodal outputs. Unimodal score differences in the presentation table require interpretation in the context of its specific baseline and experimental configuration.

### LLP: Ablations of Bounded Temporal Adaptation

| Setting | Audio-Visual event F1 | Type@segment F1 |
| --- | ---: | ---: |
| Presentation baseline | 46.4625 | 46.9961 |
| Bounded temporal adaptation | 48.3223 | 50.7474 |
| Without uncertainty gating | 42.6709 | 46.6572 |
| Without audio-visual consistency gating | 42.3932 | 46.6136 |
| Joint branch with visual temporal similarity only | 42.3932 | 46.6145 |
| Without temporal similarity modulation | 42.4751 | 46.7256 |
| Fixed threshold with the same parameters | 42.6281 | 46.6940 |

### AVE: Accuracy Under Clean and Degraded Conditions

| Condition | Presentation baseline | Adaptive reliability fusion | Bounded temporal adaptation |
| --- | ---: | ---: | ---: |
| Clean data | 67.3532 | 69.1542 | 69.2786 |
| Audio noise at SNR 0 dB | 65.6866 | 67.2139 | 67.7363 |
| Severe image blur | 54.3433 | 56.2935 | 54.6517 |
| Equal-weight average across the three conditions | 62.4610 | 64.2206 | 63.8889 |

## Experimental Variants in the Code

The following names identify the current implementations and configurations. They have not yet been mapped individually to the runs underlying the presentation tables above.

| Variant | Purpose |
| --- | --- |
| `A0-segment` | Offline comparison baseline with shared segment inputs |
| `A1` | Reliability-aware adaptive fusion |
| `A2` | Bounded evidence state and threshold updates |
| `A3` | Combination of both components |
| `A4` | Causal streaming comparison baseline |
| `A5` | Causal streaming combination of both components |

A4/A5 use only observations delivered up to the current time, with rolling candidate activation and no whole-video filtering or retrospective re-encoding. They use a supplied vocabulary and do not discover new class names. See the [streaming implementation](research/streaming.py) and [causal input interface](research/causal_features.py).

Files such as `configs/a1.yaml` and `configs/a2.yaml` are base configurations. Parameters for the frozen experiments are stored in [`configs/frozen/`](configs/frozen/). These are not interchangeable; see the [frozen parameter table](results/tables/frozen-method-settings.md) for exact settings.

## Installation and Usage

### 1. Clone the Repository and Install the Environment

The archived experiments used Python 3.10.18, PyTorch 2.7.1, and CUDA 12.8. The repository provides the following Windows / PowerShell setup:

```powershell
git clone https://github.com/SunFlower177/Adaptive-AV-Event-Perception.git
cd Adaptive-AV-Event-Perception
powershell -ExecutionPolicy Bypass -File scripts/bootstrap.ps1
.bootstrap/Scripts/uv.exe pip install --python .venv/Scripts/python.exe --extra-index-url https://download.pytorch.org/whl/cu128 --index-strategy unsafe-best-match -r configs/environment-windows-cu128.lock.txt
```

Installation requires network access and an available Python installation. This lock file describes the recorded Windows environment; it does not guarantee identical numerical results or latency on other operating systems or hardware. See the [environment and reproduction guide](research/REPRODUCE_RESULTS.md) for details.

### 2. Prepare Data and Model Assets

- Dataset descriptions, acquisition procedures, and available populations are documented in the [dataset guide](research/datasets.md).
- CLIP / CLAP asset locations and hashes are recorded in [`configs/checkpoints.lock.json`](configs/checkpoints.lock.json).
- LanguageBind assets are recorded in [`configs/languagebind-checkpoints.lock.json`](configs/languagebind-checkpoints.lock.json).
- The Git repository excludes raw media, model weights, feature caches, and complete raw run directories. Runners use verified local assets by default and do not automatically download missing models.

Reproducing frozen experiments also requires their associated development-run records and output identity information. Cloning the repository alone is insufficient to reproduce every historical result; required materials and restoration steps are described in the [reproduction guide](research/REPRODUCE_RESULTS.md).

### 3. Inspect the Entry Points and Run Small Checks

Run these commands from the repository root:

```powershell
.venv/Scripts/python.exe -m research.run_segment --help
.venv/Scripts/python.exe -m research.evaluate_matrix --help
.venv/Scripts/python.exe -m pytest tests -q
```

Once data and model assets are available, run two-sample smoke checks for individual methods in a separate experimental copy:

```powershell
.venv/Scripts/python.exe -m research.run_segment --config configs/a1.yaml --population configs/llp_development_annotation_valid.json --condition clean --limit 2 --purpose smoke
.venv/Scripts/python.exe -m research.run_segment --config configs/a2.yaml --population configs/llp_development_annotation_valid.json --condition clean --limit 2 --purpose smoke
```

These commands use the base YAML settings to check the inference pipeline; they do not reproduce the presentation scores above. Commands for frozen evaluation and analysis of saved outputs are provided in the [reproduction guide](research/REPRODUCE_RESULTS.md).

## Repository Structure

```text
Adaptive-AV-Event-Perception/
├── research/              # Methods, experiment runners, analyses, and research documents
│   ├── temporal.py        # Reliability, adaptive fusion, and bounded threshold state
│   ├── engine.py          # Offline event prediction and interval verification
│   ├── streaming.py       # Causal streaming inference
│   ├── causal_features.py # Causal observation and feature interfaces
│   ├── run_segment.py     # Single-method experiment entry point
│   └── evaluate_matrix.py # Frozen method comparison entry point
├── configs/               # Environment, data splits, and method configurations
│   └── frozen/            # Frozen parameters and selection records
├── data/                  # Version-controlled annotation files
├── results/               # Committed experiment indices, analyses, tables, and figures
├── tests/                 # Method and experiment workflow checks
├── scripts/               # Environment setup and supporting tools
└── languagebind/          # Encoder-related implementations
```

Further reading: [Method specification](research/thesis_method.md) · [Experimental protocol](research/thesis_experiments.md) · [Archived experimental report](research/final_report.md) · [Reproduction guide](research/REPRODUCE_RESULTS.md).
