# Current limitations

No full LLP/AVE quality evaluation, frozen hyperparameter selection, real-media
corruption matrix, representative LanguageBind comparison or final hypothesis
test is complete. Two-clip smoke results are not estimates of benchmark quality.

The operational environment is a Blackwell-compatible port, not the original
PyTorch/CUDA environment. Missing and changed YouTube media prevent assuming
identical populations to published results. LLP rounded endpoints require a
declared partial-tail policy and a strict-duration sensitivity analysis.

The matched baseline changes audio windows, frame timing, score normalization
and event decoding. These may materially affect accuracy. They must be separated
from the research claims, and a weak untuned matched baseline is not adequate
evidence for a new method.

Entropy/JS on relative scores are uncalibrated proxies. Confidently wrong
modalities, jointly wrong agreement, rare categories and semantically overlapping
labels can defeat the gate. A bounded state cannot repair a deficient frozen
embedding or resolve every false co-activation.

LLP and AVE use supplied fixed class lists. Training-free use of those labels
does not establish truly unseen-category generalization relative to the
foundation models' pretraining. Without a suitable category-split benchmark,
claims must be about training-free transfer and supplied-vocabulary perception.

The causal push interface uses only delivered observations. It does not establish
camera transport or codec delay, physical sound-arrival synchronization or
reliability on natural long videos. Concatenated clips are controlled synthetic
streams, not natural long-video evidence. Clip boundaries may reset state only
in the isolated-clip protocol; continuous-stream tests must suppress such resets.

DEMAND noise experiments target recovery of clean-source events, not exhaustive
annotation of the corrupted audio mixture. Temporal shifts require transformed
labels and a declared delivered-stream clock.

Synthetic error interventions establish sensitivity, not the prevalence or
harmfulness of the failure chain in real data. Original feedback can also help
correct predictions; measure both beneficial and harmful effects.

Novelty remains provisional. Dynamic fusion, uncertainty gating, forgetting and
streaming memory are established concepts. SCoPE and Cue2Rule materially narrow
the possible task-specific contribution. No publication claim is supported yet.
