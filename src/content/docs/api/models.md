---
title: "Neuron models"
description: "ModelConfig, Neuron, load_pretrained, load_model and save_model."
section: API reference
apiGroup: Models
order: 201
---

A model maps the input events of a neuron to a spike logit and a somatic voltage for every ms. Both outputs have shape `(batch, steps)`; the voltage is in model units, `(mV - VOLTAGE_OFFSET) / VOLTAGE_SCALE`, and the spike probability is the sigmoid of the logit. The [model guide](/models/) describes the two released models and the [neuron guide](/neurons/) the input format.

Module `axosim.neuron.models`, revision [`98327e0`](https://github.com/Axym-Labs/axosim/tree/98327e0118aa8d424af482639900d11998332a3d).

| Constant | Value | Meaning |
| --- | --- | --- |
| `VOLTAGE_OFFSET` | `-67.7` | Voltage in mV that model unit 0 stands for. |
| `VOLTAGE_SCALE` | `10.0` | mV per model unit. |
| `PRETRAINED_REPO` | `'Axym-Labs/AxoSim'` | Hugging Face Hub repository of the released checkpoints. |
| `PRETRAINED` | `('small', 'medium')` | Names accepted by `load_pretrained`. |

<section class="api-symbol" id="api-load-pretrained">

## load_pretrained

<div class="api-signature">

```python
axosim.neuron.models.load_pretrained(
    name: str = 'small',
    device: str = 'cpu',
    revision: str | None = None,
) -> tuple[nn.Module, dict]
```

[Source](https://github.com/Axym-Labs/axosim/blob/98327e0118aa8d424af482639900d11998332a3d/src/axosim/neuron/models.py#L711-L722)

</div>

Download a released checkpoint from the Hugging Face Hub and load it.

Needs `huggingface_hub` (`pip install 'axosim[hub]'`), which caches the downloaded file.

<p class="api-label">Parameters</p>

<dl class="api-parameters">
<dt><code>name</code> <span class="api-type">str</span></dt>
<dd><span class="api-default">default <code>'small'</code>.</span> <code>"small"</code> or <code>"medium"</code>.</dd>
<dt><code>device</code> <span class="api-type">str</span></dt>
<dd><span class="api-default">default <code>'cpu'</code>.</span> Device of the returned model.</dd>
<dt><code>revision</code> <span class="api-type">str | None</span></dt>
<dd><span class="api-default">default <code>None</code>.</span> Hub branch, tag or commit; <code>None</code> for the latest.</dd>
</dl>

<p class="api-label">Returns</p>

<dl class="api-parameters">
<dt><code>model, saved</code> <span class="api-type">tuple[Neuron, dict]</span></dt>
<dd>The model and the saved dictionary, as from <code>load_model</code>.</dd>
</dl>

</section>

<section class="api-symbol" id="api-load-model">

## load_model

<div class="api-signature">

```python
axosim.neuron.models.load_model(path, device: str = 'cpu') -> tuple[nn.Module, dict]
```

[Source](https://github.com/Axym-Labs/axosim/blob/98327e0118aa8d424af482639900d11998332a3d/src/axosim/neuron/models.py#L698-L704)

</div>

Load a checkpoint written by `save_model`.

The file is read with `torch.load(weights_only=True)`. The saved dictionary holds `config` (the fields of `ModelConfig`), `state` (the state dictionary, including the cell features), and the extra entries given to `save_model`; the released checkpoints add `cells`, the 12 training cells, and `cell_index`, the model's index of each of the 15 AxoBench cells.

<p class="api-label">Parameters</p>

<dl class="api-parameters">
<dt><code>path</code></dt>
<dd><span class="api-default">required.</span> Checkpoint file.</dd>
<dt><code>device</code> <span class="api-type">str</span></dt>
<dd><span class="api-default">default <code>'cpu'</code>.</span> Device of the returned model.</dd>
</dl>

<p class="api-label">Returns</p>

<dl class="api-parameters">
<dt><code>model, saved</code> <span class="api-type">tuple[Neuron, dict]</span></dt>
<dd>The model (in training mode, as constructed; call <code>model.eval()</code> for inference) and the saved dictionary.</dd>
</dl>

</section>

<section class="api-symbol" id="api-save-model">

## save_model

<div class="api-signature">

```python
axosim.neuron.models.save_model(model: nn.Module, path, **extra) -> None
```

[Source](https://github.com/Axym-Labs/axosim/blob/98327e0118aa8d424af482639900d11998332a3d/src/axosim/neuron/models.py#L694-L695)

</div>

Write a model's configuration and state dictionary, with extra entries, to one file.

<p class="api-label">Parameters</p>

<dl class="api-parameters">
<dt><code>model</code> <span class="api-type">nn.Module</span></dt>
<dd><span class="api-default">required.</span> Model with a <code>config</code> attribute.</dd>
<dt><code>path</code></dt>
<dd><span class="api-default">required.</span> Output file.</dd>
<dt><code>**extra</code></dt>
<dd><span class="api-default">optional.</span> Further entries of the saved dictionary, such as <code>cells</code> and <code>cell_index</code>.</dd>
</dl>

</section>

<section class="api-symbol" id="api-modelconfig">

## ModelConfig

<div class="api-signature">

```python
axosim.neuron.models.ModelConfig(
    core: str = 'gru',
    width: int = 128,
    layers: int = 1,
    dropout: float = 0.0,
    cell_embedding: str = 'features',
    synaptic_filters: int = 0,
    filter_width: int = 0,
    tie_segments: bool = False,
    input_mlp: int = 0,
    readout_input: bool = False,
    site_rank: int = 0,
    ...,
)
```

[Source](https://github.com/Axym-Labs/axosim/blob/98327e0118aa8d424af482639900d11998332a3d/src/axosim/neuron/models.py#L30-L76)

</div>

Architecture of a model.

The fields below are those in which the released models differ from the defaults or that `Stepper`, `Population` and `ContactAdaptation` check. The remaining fields select components that both released models leave at their defaults.

<p class="api-label">Parameters</p>

<dl class="api-parameters">
<dt><code>core</code> <span class="api-type">str</span></dt>
<dd><span class="api-default">default <code>'gru'</code>.</span> Sequence core. The released models use <code>"gru"</code>; <code>Stepper</code> accepts <code>"gru"</code> and <code>"lstm"</code>, <code>Population</code> only <code>"gru"</code>.</dd>
<dt><code>width</code> <span class="api-type">int</span></dt>
<dd><span class="api-default">default <code>128</code>.</span> Width of the core (small 32, medium 128).</dd>
<dt><code>layers</code> <span class="api-type">int</span></dt>
<dd><span class="api-default">default <code>1</code>.</span> Number of core blocks (1 in both models; <code>Population</code> needs 1).</dd>
<dt><code>dropout</code> <span class="api-type">float</span></dt>
<dd><span class="api-default">default <code>0.0</code>.</span> Dropout in the core blocks; <code>ContactAdaptation</code> needs 0.</dd>
<dt><code>cell_embedding</code> <span class="api-type">str</span></dt>
<dd><span class="api-default">default <code>'features'</code>.</span> <code>"features"</code>: an affine map of the cell's known features scales and shifts the summed input of every step; <code>"table"</code>: a free embedding per cell; <code>"none"</code>.</dd>
<dt><code>synaptic_filters</code> <span class="api-type">int</span></dt>
<dd><span class="api-default">default <code>0</code>.</span> Banks of leaky integrators on the summed input, with learned time constants starting log-spaced from 2 to 100 ms (4 in both models).</dd>
<dt><code>filter_width</code> <span class="api-type">int</span></dt>
<dd><span class="api-default">default <code>0</code>.</span> Channels per filter bank, mapped linearly to the core width; 0 for the core width without a map (small 16, medium 32).</dd>
<dt><code>tie_segments</code> <span class="api-type">bool</span></dt>
<dd><span class="api-default">default <code>False</code>.</span> Channels whose synapses share a dendritic segment of a cell share one embedding in that cell (true in both models).</dd>
<dt><code>input_mlp</code> <span class="api-type">int</span></dt>
<dd><span class="api-default">default <code>0</code>.</span> Hidden width, as a multiple of <code>width</code>, of a residual MLP on the input of each step; 0 for none (medium 2).</dd>
<dt><code>readout_input</code> <span class="api-type">bool</span></dt>
<dd><span class="api-default">default <code>False</code>.</span> The readout sees the input of the step next to the core state (true in both models).</dd>
<dt><code>site_rank</code> <span class="api-type">int</span></dt>
<dd><span class="api-default">default <code>0</code>.</span> Dimension of the site embeddings, mapped linearly to the core input after summation; 0 for the full width (small 16, medium 0).</dd>
</dl>

</section>

<section class="api-symbol" id="api-neuron">

## Neuron

<div class="api-signature">

```python
axosim.neuron.models.Neuron(config: ModelConfig, cell_features: torch.Tensor)
```

[Source](https://github.com/Axym-Labs/axosim/blob/98327e0118aa8d424af482639900d11998332a3d/src/axosim/neuron/models.py#L351-L576)

</div>

The neuron model: per-event site embeddings, synaptic filter banks, cell embedding, sequence core and readout.

<p class="api-label">Parameters</p>

<dl class="api-parameters">
<dt><code>config</code> <span class="api-type">ModelConfig</span></dt>
<dd><span class="api-default">required.</span> Architecture.</dd>
<dt><code>cell_features</code> <span class="api-type">torch.Tensor</span></dt>
<dd><span class="api-default">required.</span> <code>(cells, features)</code> standardized features of every cell; <code>load_model</code> restores them from the checkpoint.</dd>
</dl>

<p class="api-label">Attributes</p>

<dl class="api-attributes">
<dt><code>config</code></dt>
<dd>The <code>ModelConfig</code>.</dd>
</dl>

<section class="api-method" id="api-neuron-forward">

### Neuron.forward

<div class="api-signature">

```python
Neuron.forward(
    inputs: Batch | torch.Tensor,
    cell: torch.Tensor,
    spikes: torch.Tensor | None = None,
    all_samples: bool = False,
    with_hidden: bool = False,
)
```

[Source](https://github.com/Axym-Labs/axosim/blob/98327e0118aa8d424af482639900d11998332a3d/src/axosim/neuron/models.py#L427-L440)

</div>

Spike logits and voltages for whole input sequences.

The model is causal: the outputs of step `t` depend on the input of steps up to `t`. On CUDA the filter banks use the `fla` kernels (`pip install flash-linear-attention`); on the CPU they are computed by FFT convolution.

<p class="api-label">Parameters</p>

<dl class="api-parameters">
<dt><code>inputs</code> <span class="api-type">Batch | torch.Tensor</span></dt>
<dd><span class="api-default">required.</span> Dense <code>(batch, steps, 1278)</code> input, +1 for an excitatory and -1 for an inhibitory event, or a <code>Batch</code> of packed events.</dd>
<dt><code>cell</code> <span class="api-type">torch.Tensor</span></dt>
<dd><span class="api-default">required.</span> <code>(batch,)</code> model index of each sequence's cell (<code>saved["cell_index"]</code>).</dd>
<dt><code>spikes</code> <span class="api-type">torch.Tensor | None</span></dt>
<dd><span class="api-default">default <code>None</code>.</span> True spikes of earlier steps, read only by models with <code>spike_feedback</code>.</dd>
<dt><code>all_samples</code> <span class="api-type">bool</span></dt>
<dd><span class="api-default">default <code>False</code>.</span> Return every voltage sample of a step, <code>(batch, steps, voltage_samples)</code>; the released models have one.</dd>
<dt><code>with_hidden</code> <span class="api-type">bool</span></dt>
<dd><span class="api-default">default <code>False</code>.</span> Also return the state sequence that the readout sees.</dd>
</dl>

<p class="api-label">Returns</p>

<dl class="api-parameters">
<dt><code>spike, voltage</code> <span class="api-type">tuple[Tensor, Tensor]</span></dt>
<dd>Spike logits and voltages in model units, <code>(batch, steps)</code> each; with <code>with_hidden</code>, the states third.</dd>
</dl>

</section>

<section class="api-method" id="api-neuron-forward-summed">

### Neuron.forward_summed

<div class="api-signature">

```python
Neuron.forward_summed(
    summed: torch.Tensor,
    cell: torch.Tensor,
) -> tuple[torch.Tensor, torch.Tensor]
```

[Source](https://github.com/Axym-Labs/axosim/blob/98327e0118aa8d424af482639900d11998332a3d/src/axosim/neuron/models.py#L442-L446)

</div>

Spike logits and voltages from the summed site rows of each step instead of from events.

`ContactAdaptation` uses it to weight every event by its contact's efficacy before the sum.

<p class="api-label">Parameters</p>

<dl class="api-parameters">
<dt><code>summed</code> <span class="api-type">torch.Tensor</span></dt>
<dd><span class="api-default">required.</span> <code>(batch, steps, rows)</code> sum of the site rows (<code>site_table</code>) of each step's events, signed by channel.</dd>
<dt><code>cell</code> <span class="api-type">torch.Tensor</span></dt>
<dd><span class="api-default">required.</span> <code>(batch,)</code> model cell index.</dd>
</dl>

<p class="api-label">Returns</p>

<dl class="api-parameters">
<dt><code>spike, voltage</code> <span class="api-type">tuple[Tensor, Tensor]</span></dt>
<dd>Spike logits and voltages in model units, <code>(batch, steps)</code> each.</dd>
</dl>

</section>

<section class="api-method" id="api-neuron-site-table">

### Neuron.site_table

<div class="api-signature">

```python
Neuron.site_table() -> torch.Tensor
```

[Source](https://github.com/Axym-Labs/axosim/blob/98327e0118aa8d424af482639900d11998332a3d/src/axosim/neuron/models.py#L507-L512)

</div>

The site embeddings: one row per input channel, per cell when segments are tied.

<p class="api-label">Returns</p>

<dl class="api-parameters">
<dt><code>sites</code> <span class="api-type">Tensor</span></dt>
<dd><code>(1278, rows)</code>, or <code>(cells, 1278, rows)</code> with <code>tie_segments</code>; <code>rows</code> is <code>site_rank</code> when it is set, otherwise the width of the summed input (core width plus filter-bank channels).</dd>
</dl>

</section>

</section>
