# Adaptive Audio-Visual Event Perception

**面向音视频事件感知的自适应模态融合与有界时序阈值更新**

本项目在现有免训练音视频事件感知框架上，研究如何在音频与视觉质量随时间变化时，自适应地融合两种模态，并控制历史证据对后续事件判定的影响。核心改进包括 **动态可靠性融合**（Reliability-Aware Adaptive Fusion）和 **有界可靠性感知时序适应**（Bounded Reliability-Aware Temporal Adaptation）。

模型使用冻结的 CLIP、CLAP 或 LanguageBind 编码器，无需训练编码器、提示词或融合网络。这里的 *training-free* 指不拟合这些模型权重；部分标量超参数通过开发集选择。

## 任务与研究目标

给定带有音轨的视频和预先提供的事件类别名称，系统预测事件类别、发生时间区间及其模态属性：

- **Audio-only**：仅在音频中出现的事件。
- **Visual-only**：仅在视觉中出现的事件。
- **Audio-Visual**：在音频和视觉中共同出现的事件。

本项目关注三个问题：模态质量变化时固定融合权重难以适应；历史二值预测可能影响后续阈值；仅依赖视觉连续性难以感知声音变化。两项改进分别作用于分数融合与阈值状态更新，也可组合使用。

## 方法概览

下面展示两项模块组合后的离线处理流程：

```mermaid
flowchart LR
    A["音频 / 视频与事件类别"] --> B["冻结编码器"]
    B --> C["音频与视觉分数"]
    B --> D["音频与视觉时序连续性"]
    C --> E["熵可靠性估计"]
    C --> F["动态权重融合"]
    E --> F
    E --> G["有界证据状态与阈值"]
    D --> G
    F --> G
    G --> H["逐片段事件判定"]
    H --> I["时间区间合并与离线验证"]
```

### 创新一：动态可靠性融合

每个时间片段分别估计音频与视觉的可靠性，再调整音频权重 $\alpha_t$：

$$
p_t^{av}(c)=\alpha_t p_t^a(c)+(1-\alpha_t)p_t^v(c).
$$

可靠性由分数的二元熵构造。对模态 $m$，先计算类别级置信代理 $u_t^m(c)$，再对得分最高的 $K$ 个类别取均值，得到 $r_t^m$：

$$
u_t^m(c)=1-\frac{h(p_t^m(c))}{\log 2},\qquad h(p)=-p\log p-(1-p)\log(1-p).
$$

当前实现使用以下有界权重规则：

$$
\alpha_t=\operatorname{clip}_{[0.1,0.9]}\left[\sigma\left(\operatorname{logit}(\alpha_0)+\beta\log\frac{r_t^a+\varepsilon}{r_t^v+\varepsilon}\right)\right].
$$

当音频的相对可靠性较高时，音频权重增大；当视觉的相对可靠性较高时，视觉权重增大。每个片段共享一个融合权重，而非为每个类别单独学习权重。

| 参数 | 研究汇报设置 |
| --- | ---: |
| 基础音频权重 $\alpha_0$ | 0.45 |
| 动态调节强度 $\beta$ | 0.5 |
| 可靠性聚合类别数 $K$ | 3 |
| 两种模态均可用时的权重范围 | [0.1, 0.9] |
| 数值稳定项 $\varepsilon$（代码实现） | 1e-6 |

已知某一模态缺失时，融合退化为使用可用模态。上述熵量是归一化分数形状的代理，不是经过校准的正确率，也不保证能识别所有噪声或错误预测。

实现入口：[reliability / fusion](research/temporal.py)。当前离线 A1 仅修改片段级融合，候选筛选与区间验证仍使用共同的固定权重。

### 创新二：有界可靠性感知时序适应

为每个类别维护连续值证据状态 $m_t(c)$。阈值更新结合音频可靠性、视觉可靠性、时序连续性、音视频分歧和遗忘机制；当前自适应阈值产生的二值判定不直接写入证据状态。

初始化 $m_0(c)=0$，每个片段按以下顺序处理：

**1. 用历史状态生成当前阈值。**

$$
\tau_t(c)=\operatorname{clip}_{[0.05,0.95]}\left(\tau_0-\Delta k_t m_{t-1}(c)\right).
$$

**2. 生成当前判定。**

$$
y_t(c)=\mathbf{1}\left[p_t(c)>\tau_t(c)\right].
$$

实际输出还受到候选类别和模态可用性的约束。

**3. 相对固定基准阈值提取连续证据。**

$$
e_t(c)=\operatorname{clip}_{[-1,1]}\left(\frac{p_t(c)-\tau_0}{s}\right),\qquad s=0.25.
$$

**4. 衰减历史记忆，写入受门控的新证据。**

$$
m_t(c)=(1-\eta)k_t m_{t-1}(c)+\eta g_t(c)e_t(c).
$$

其中，$\tau_0$ 是固定基准阈值，$\Delta$ 控制阈值最大偏移，$\eta$ 控制状态更新与遗忘，$k_t\in[0,1]$ 表示时间连续性，$g_t(c)\in[0,1]$ 表示可靠性门控。

- **音频与视觉连续性**：分别计算相邻冻结特征的非负余弦相似度；联合分支通过模态可靠性加权组合两者。
- **不确定性门控**：降低模糊分数对新证据的影响。
- **音视频一致性门控**：联合分支结合两种模态的置信代理与归一化 Jensen-Shannon 分歧，减少相互冲突的证据写入。
- **有界记忆与遗忘**：正证据可适度降低阈值，负证据可提高阈值；连续性减弱时，历史状态对当前判定的影响随之减弱。

在上述取值范围内，状态满足 $|m_t(c)|\leq1$，阈值相对基准的偏移受到 $\Delta$ 约束（基准位于安全区间内）。更新后的状态只用于后续片段。这个性质说明状态受到控制，不等同于预测准确率必然提升。

实现入口：[BoundedThreshold](research/temporal.py)、[离线推理与门控](research/engine.py)。

## 研究汇报中的实验结果

以下数值转录自项目研究汇报《研究.pdf》第 7、9–11 页，仅列出汇报中的 Baseline 和本项目方法。F1 与准确率均按百分数表示。

> **结果来源与复现范围：** 这些表格是研究汇报中的结果，并非本次重新运行代码所得。汇报未完整列出对应运行 ID、数据划分和全部配置，其数值与仓库已有的[冻结实验报告](research/final_report.md)不一致，暂未建立逐项对应关系。因此，表中的 Baseline 不自动等同于代码里的 `A0-segment`，差值也不应直接解释为当前匹配实验中单个模块的净收益。仓库已有实验的协议、统计区间与限制见[实验章节](research/thesis_experiments.md)和[复现指南](research/REPRODUCE_RESULTS.md)。

### LLP：事件检测与定位

| 指标 | 汇报 Baseline | 动态可靠性融合 | 有界时序适应 |
| --- | ---: | ---: | ---: |
| Audio segment F1 | 45.4097 | 46.8539 | 46.9847 |
| Visual segment F1 | 48.8274 | 52.5772 | 52.4597 |
| Audio-Visual segment F1 | 53.2037 | 53.3757 | 54.7979 |
| Audio-Visual event F1 | 46.4625 | 46.6913 | 48.3223 |
| Type@segment F1 | 46.9961 | 50.9356 | 50.7474 |

当前代码的匹配 A1 实验不会改变单模态输出；汇报表中单模态分数的变化需要结合其具体基线和实验配置解释。

### LLP：有界时序适应消融

| 设置 | Audio-Visual event F1 | Type@segment F1 |
| --- | ---: | ---: |
| 汇报 Baseline | 46.4625 | 46.9961 |
| 有界时序适应 | 48.3223 | 50.7474 |
| 去除不确定性门控 | 42.6709 | 46.6572 |
| 去除音视频一致性门控 | 42.3932 | 46.6136 |
| 联合分支仅使用视觉时序相似度 | 42.3932 | 46.6145 |
| 去除时序相似度调制 | 42.4751 | 46.7256 |
| 同参数固定阈值 | 42.6281 | 46.6940 |

### AVE：干净与退化条件下的准确率

| 条件 | 汇报 Baseline | 动态可靠性融合 | 有界时序适应 |
| --- | ---: | ---: | ---: |
| 干净数据 | 67.3532 | 69.1542 | 69.2786 |
| SNR 0 dB 音频噪声 | 65.6866 | 67.2139 | 67.7363 |
| 强图像模糊 | 54.3433 | 56.2935 | 54.6517 |
| 三种条件等权平均 | 62.4610 | 64.2206 | 63.8889 |

## 代码中的实验变体

以下名称用于定位当前代码和配置，与上面汇报表格的运行记录尚未逐项对齐。

| 变体 | 用途 |
| --- | --- |
| `A0-segment` | 采用共同片段输入的离线比较基线 |
| `A1` | 动态可靠性融合 |
| `A2` | 有界证据状态与阈值更新 |
| `A3` | 两项模块组合 |
| `A4` | 因果流式比较基线 |
| `A5` | 两项模块的因果流式组合 |

A4/A5 只使用截至当前时刻的观测，采用滚动候选激活，不进行整段视频筛选或事后重新编码。它们使用预先给定的类别词表，并不自动发现新的类别名称。详见[流式实现](research/streaming.py)和[因果输入接口](research/causal_features.py)。

`configs/a1.yaml`、`configs/a2.yaml` 等文件是基础配置；正式冻结实验的参数保存在 [`configs/frozen/`](configs/frozen/)。两者不能互换，具体取值见[冻结参数表](results/tables/frozen-method-settings.md)。

## 安装与运行

### 1. 获取代码并安装环境

已有实验使用 Python 3.10.18、PyTorch 2.7.1 和 CUDA 12.8。下面是仓库维护的 Windows / PowerShell 环境安装流程，在项目根目录执行：

```powershell
git clone https://github.com/SunFlower177/Adaptive-AV-Event-Perception.git
cd Adaptive-AV-Event-Perception
powershell -ExecutionPolicy Bypass -File scripts/bootstrap.ps1
.bootstrap/Scripts/uv.exe pip install --python .venv/Scripts/python.exe --extra-index-url https://download.pytorch.org/whl/cu128 --index-strategy unsafe-best-match -r configs/environment-windows-cu128.lock.txt
```

安装需要网络连接和可用的 Python。该锁定环境对应已记录的 Windows 实验环境，不能据此保证其他系统或硬件上的数值与延迟相同。完整说明见[环境与复现指南](research/REPRODUCE_RESULTS.md)。

### 2. 准备数据和模型资产

- 数据集说明、获取方式和可用样本范围见[数据文档](research/datasets.md)。
- CLIP / CLAP 资产与哈希记录见 [`configs/checkpoints.lock.json`](configs/checkpoints.lock.json)。
- LanguageBind 资产记录见 [`configs/languagebind-checkpoints.lock.json`](configs/languagebind-checkpoints.lock.json)。
- Git 仓库不包含原始媒体、模型权重、特征缓存和完整原始运行目录；运行器默认使用本地已校验资产，不会自动补齐缺失模型。

复现已冻结实验还需要其关联的开发运行记录和输出身份信息。仅克隆代码不能直接重现全部历史结果；所需材料和恢复步骤见[复现指南](research/REPRODUCE_RESULTS.md)。

### 3. 查看入口并运行小规模检查

```powershell
.venv/Scripts/python.exe -m research.run_segment --help
.venv/Scripts/python.exe -m research.evaluate_matrix --help
.venv/Scripts/python.exe -m pytest tests -q
```

数据与模型资产准备完成后，可在独立实验副本中运行单个方法的两样本 smoke 检查：

```powershell
.venv/Scripts/python.exe -m research.run_segment --config configs/a1.yaml --population configs/llp_development_annotation_valid.json --condition clean --limit 2 --purpose smoke
.venv/Scripts/python.exe -m research.run_segment --config configs/a2.yaml --population configs/llp_development_annotation_valid.json --condition clean --limit 2 --purpose smoke
```

这些命令使用基础 YAML 参数，用于检查推理流程，不用于复现上面的汇报分数。正式冻结评估与已保存输出的分析命令见[复现指南](research/REPRODUCE_RESULTS.md)。

## 项目结构

```text
Adaptive-AV-Event-Perception/
├── research/             # 方法实现、实验运行器、分析与研究文档
│   ├── temporal.py       # 可靠性、动态融合和有界阈值状态
│   ├── engine.py         # 离线事件预测与区间验证
│   ├── streaming.py      # 因果流式推理
│   ├── causal_features.py # 因果观测与特征接口
│   ├── run_segment.py    # 单方法实验入口
│   └── evaluate_matrix.py # 冻结方法对比入口
├── configs/              # 环境、数据划分和方法配置
│   └── frozen/           # 冻结参数与选择记录
├── data/                 # 受版本管理的标注文件
├── results/              # 已提交的实验索引、分析、表格与图
├── tests/                # 方法与实验流程检查
├── scripts/              # 环境和辅助工具
└── languagebind/         # 编码器相关实现
```

进一步阅读：[方法说明](research/thesis_method.md) · [实验协议](research/thesis_experiments.md) · [现有实验报告](research/final_report.md) · [复现指南](research/REPRODUCE_RESULTS.md)。
