---
title: "Neuron models"
description: "load_pretrained, load_model, save_model, build_model, ModelConfig with every field, Neuron and the checkpoint format."
section: API reference
apiGroup: Models
order: 201
---

A model maps the input events of a neuron to a spike logit and a somatic voltage for every ms. The input of a ms has 1,278 channels, +1 for an excitatory and -1 for an inhibitory event on one of 639 synaptic sites (channels 0 to 638 excitatory, 639 to 1277 inhibitory), and the model receives the cell as an index into its cell embedding. Both outputs have shape `(batch, steps)` in float32; the spike probability of a ms is the sigmoid of the logit, and the voltage is in model units, `(mV - VOLTAGE_OFFSET) / VOLTAGE_SCALE`. The [model guide](/models/) describes the two released models and the [neuron guide](/neurons/) shows complete runs.

Module `axosim.neuron.models`, revision [`a04fa41`](https://github.com/Axym-Labs/axosim/tree/a04fa41339f35eeea00326ce1b7dd9edf912bfc6).

| Constant | Value | Meaning |
| --- | --- | --- |
| `VOLTAGE_OFFSET` | `-67.7` | Voltage in mV that model unit 0 stands for: `mV = units * VOLTAGE_SCALE + VOLTAGE_OFFSET`. |
| `VOLTAGE_SCALE` | `10.0` | mV per model unit. |
| `SEGMENT_FEATURES` | `16` | Features per site and cell with `site_features`: seven of the site's dendritic segment, the same seven times the channel's sign, the sign and a constant. |
| `PRETRAINED_REPO` | `'Axym-Labs/AxoSim'` | Hugging Face Hub repository of the released checkpoints. |
| `PRETRAINED` | `('small', 'medium', 'large', 'small-population')` | Names accepted by `load_pretrained`. |

## Checkpoint format

A checkpoint is one file written by `torch.save` and read by `load_model` with `weights_only=True`. It holds a dictionary:

| Key | Type | Content |
| --- | --- | --- |
| `config` | `dict` | The fields of `ModelConfig`, from `dataclasses.asdict`. |
| `state` | `dict[str, Tensor]` | The model's state dictionary, including the buffers `cell.features` (`(cells, features)` standardized cell features; `(15, 57)` in both released models) and, with `tie_segments`, `site_groups` (`(cells, 1278)` int64, the segment group of each channel in each cell). |
| `cells` | `list[str]` | Extra entry of the released checkpoints: the 12 training cells. |
| `cell_index` | `dict[str, int]` | Extra entry of the released checkpoints: the model index of each of the 15 AxoBench cells, the value to pass as `cell`. |

`save_model(model, path, **extra)` writes `config` and `state` and stores every keyword argument as a further entry, which is how `cells` and `cell_index` enter. The weights of the small model are `sites` `(1278, 16)`, `site_map.weight` `(96, 16)`, `filters.log_tau` `(4, 16)`, `from_filters.weight` `(32, 64)`, the cell map `cell.map` `(64, 57)`, one GRU block `blocks.0` of width 32 and the readout `readout.weight` `(2, 64)`; the medium model has `sites` `(1278, 256)`, `filters.log_tau` `(4, 32)`, `from_filters.weight` `(128, 128)`, a cell map `(256, 57)`, an input MLP `input_mlp` (128 to 256 to 128), a GRU block of width 128 and a readout `(2, 256)`; the large model has `sites` `(1278, 768)`, `filters.log_tau` `(8, 64)`, `from_filters.weight` `(256, 512)`, a cell map `(512, 57)`, an input MLP (256 to 512 to 256), a GRU block of width 256 and a readout `(2, 512)`.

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

[Source](https://github.com/Axym-Labs/axosim/blob/a04fa41339f35eeea00326ce1b7dd9edf912bfc6/src/axosim/neuron/models.py#L753-L764)

</div>

Download a released checkpoint from the Hugging Face Hub and load it.

Needs `huggingface_hub` (`pip install 'axosim[hub]'`), which caches the downloaded file under `~/.cache/huggingface`. An unknown name raises `ValueError`; a missing `huggingface_hub` raises `ImportError`.

<p class="api-label">Parameters</p>

<dl class="api-parameters">
<dt><code>name</code> <span class="api-type">str</span></dt>
<dd><span class="api-default">default <code>'small'</code>.</span> <code>"small"</code>, <code>"medium"</code>, <code>"large"</code> or <code>"small-population"</code> (the small model fine-tuned on population contexts).</dd>
<dt><code>device</code> <span class="api-type">str</span></dt>
<dd><span class="api-default">default <code>'cpu'</code>.</span> Device of the returned model, such as <code>"cpu"</code> or <code>"cuda"</code>.</dd>
<dt><code>revision</code> <span class="api-type">str | None</span></dt>
<dd><span class="api-default">default <code>None</code>.</span> Hub branch, tag or commit of <code>Axym-Labs/AxoSim</code>; <code>None</code> for the latest. Pin it to reproduce a result.</dd>
</dl>

<p class="api-label">Returns</p>

<dl class="api-parameters">
<dt><code>model, saved</code> <span class="api-type">tuple[Neuron, dict]</span></dt>
<dd>The model, in training mode as constructed (call <code>model.eval()</code> for inference), and the saved dictionary of the <a href="#checkpoint-format">checkpoint format</a>.</dd>
</dl>

<p class="api-label">Example</p>

```python
from axosim import load_pretrained

model, saved = load_pretrained("small")
print(type(model).__name__, model.config.width, saved["cell_index"]["neuronio_hay_cell1"])
```

```text
Neuron 32 0
```

</section>

<section class="api-symbol" id="api-load-model">

## load_model

<div class="api-signature">

```python
axosim.neuron.models.load_model(path, device: str = 'cpu') -> tuple[nn.Module, dict]
```

[Source](https://github.com/Axym-Labs/axosim/blob/a04fa41339f35eeea00326ce1b7dd9edf912bfc6/src/axosim/neuron/models.py#L740-L746)

</div>

Load a checkpoint written by `save_model`.

Builds the model from `saved["config"]` with `build_model` and loads `saved["state"]`, which restores the cell features as well. The file is read with `torch.load(weights_only=True)`, so it can hold only tensors and plain Python containers.

<p class="api-label">Parameters</p>

<dl class="api-parameters">
<dt><code>path</code></dt>
<dd><span class="api-default">required.</span> Checkpoint file.</dd>
<dt><code>device</code> <span class="api-type">str</span></dt>
<dd><span class="api-default">default <code>'cpu'</code>.</span> Device of the returned model; the file is mapped there while it is read.</dd>
</dl>

<p class="api-label">Returns</p>

<dl class="api-parameters">
<dt><code>model, saved</code> <span class="api-type">tuple[nn.Module, dict]</span></dt>
<dd>The model (a <code>Neuron</code>, or <code>Members</code> or <code>DBNN</code> for those configurations), in training mode as constructed, and the saved dictionary.</dd>
</dl>

<p class="api-label">Example</p>

```python
import torch
from axosim import ModelConfig, Neuron, load_model, save_model

model = Neuron(ModelConfig(width=16), torch.randn(3, 5))
save_model(model, "tiny.pt", cells=["a", "b", "c"], cell_index={"a": 0, "b": 1, "c": 2})
loaded, saved = load_model("tiny.pt")
print(sorted(saved), loaded.config.width)
```

```text
['cell_index', 'cells', 'config', 'state'] 16
```

</section>

<section class="api-symbol" id="api-save-model">

## save_model

<div class="api-signature">

```python
axosim.neuron.models.save_model(model: nn.Module, path, **extra) -> None
```

[Source](https://github.com/Axym-Labs/axosim/blob/a04fa41339f35eeea00326ce1b7dd9edf912bfc6/src/axosim/neuron/models.py#L736-L737)

</div>

Write a model's configuration and state dictionary, with extra entries, to one file.

<p class="api-label">Parameters</p>

<dl class="api-parameters">
<dt><code>model</code> <span class="api-type">nn.Module</span></dt>
<dd><span class="api-default">required.</span> Model with a <code>config</code> attribute (<code>Neuron</code>, <code>Members</code> or <code>DBNN</code>).</dd>
<dt><code>path</code></dt>
<dd><span class="api-default">required.</span> Output file.</dd>
<dt><code>**extra</code></dt>
<dd><span class="api-default">optional.</span> Further entries of the saved dictionary, such as <code>cells</code> and <code>cell_index</code>; they must be tensors or plain Python values for <code>load_model</code> to read them.</dd>
</dl>

<p class="api-label">Example</p>

```python
import torch
from axosim import ModelConfig, Neuron, save_model

save_model(Neuron(ModelConfig(width=16), torch.randn(3, 5)), "tiny.pt", cell_index={"a": 0, "b": 1, "c": 2})
print(sorted(torch.load("tiny.pt", weights_only=True)))
```

```text
['cell_index', 'config', 'state']
```

</section>

<section class="api-symbol" id="api-build-model">

## build_model

<div class="api-signature">

```python
axosim.neuron.models.build_model(
    config: ModelConfig,
    cell_features: torch.Tensor,
) -> nn.Module
```

[Source](https://github.com/Axym-Labs/axosim/blob/a04fa41339f35eeea00326ce1b7dd9edf912bfc6/src/axosim/neuron/models.py#L730-L733)

</div>

The untrained model of a configuration: `Members` when `members > 1`, `DBNN` when `core == "dbnn"`, `Neuron` otherwise.

<p class="api-label">Parameters</p>

<dl class="api-parameters">
<dt><code>config</code> <span class="api-type">ModelConfig</span></dt>
<dd><span class="api-default">required.</span> Architecture.</dd>
<dt><code>cell_features</code> <span class="api-type">torch.Tensor</span></dt>
<dd><span class="api-default">required.</span> <code>(cells, features)</code> float32 standardized features of every cell (the released checkpoints store them as <code>cell.features</code>; see <a href="/models/#how-the-models-work">how the models work</a>).</dd>
</dl>

<p class="api-label">Returns</p>

<dl class="api-parameters">
<dt><code>model</code> <span class="api-type">nn.Module</span></dt>
<dd>The model, with parameters initialized and zero cell maps.</dd>
</dl>

<p class="api-label">Example</p>

```python
import torch
from axosim.neuron.models import ModelConfig, build_model

print(type(build_model(ModelConfig(width=16, members=2), torch.randn(3, 5))).__name__)
```

```text
Members
```

</section>

<section class="api-symbol" id="api-summed-site-embeddings">

## summed_site_embeddings

<div class="api-signature">

```python
axosim.neuron.models.summed_site_embeddings(
    inputs: Batch | torch.Tensor,
    sites: torch.Tensor,
    cell: torch.Tensor | None = None,
) -> torch.Tensor
```

[Source](https://github.com/Axym-Labs/axosim/blob/a04fa41339f35eeea00326ce1b7dd9edf912bfc6/src/axosim/neuron/models.py#L301-L318)

</div>

Sum over the events of each step of the row of the event's channel, added for an excitatory and subtracted for an inhibitory event.

With a `Batch`, one row per event is gathered with `embedding_bag`, which avoids the dense `(batch, steps, 1278)` product.

<p class="api-label">Parameters</p>

<dl class="api-parameters">
<dt><code>inputs</code> <span class="api-type">Batch | torch.Tensor</span></dt>
<dd><span class="api-default">required.</span> A <code>Batch</code> of events or the dense <code>(batch, steps, 1278)</code> input.</dd>
<dt><code>sites</code> <span class="api-type">torch.Tensor</span></dt>
<dd><span class="api-default">required.</span> <code>(1278, rows)</code> shared rows, or <code>(cells, 1278, rows)</code> per cell.</dd>
<dt><code>cell</code> <span class="api-type">torch.Tensor | None</span></dt>
<dd><span class="api-default">default <code>None</code>.</span> <code>(batch,)</code> cell index into per-cell rows.</dd>
</dl>

<p class="api-label">Returns</p>

<dl class="api-parameters">
<dt><code>summed</code> <span class="api-type">Tensor</span></dt>
<dd><code>(batch, steps, rows)</code>.</dd>
</dl>

<p class="api-label">Example</p>

```python
import torch
from axosim.neuron.models import summed_site_embeddings

events = torch.zeros(1, 3, 1278)
events[0, 1, 5], events[0, 2, 639 + 5] = 1, -1                 # site 5: excitatory, then inhibitory
sites = torch.zeros(1278, 2)
sites[5, 0], sites[639 + 5, 1] = 1, 1                           # one row per channel
print(summed_site_embeddings(events, sites)[0])
```

```text
tensor([[ 0.,  0.],
        [ 1.,  0.],
        [ 0., -1.]])
```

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
    spike_feedback: bool = False,
    voltage_samples: int = 1,
    synaptic_filters: int = 0,
    filter_width: int = 0,
    tie_segments: bool = False,
    substeps: int = 1,
    input_mlp: int = 0,
    readout_input: bool = False,
    patch: int = 1,
    site_rank: int = 0,
    ...,
)
```

[Source](https://github.com/Axym-Labs/axosim/blob/a04fa41339f35eeea00326ce1b7dd9edf912bfc6/src/axosim/neuron/models.py#L30-L76)

</div>

Architecture of a model. Both released models use a GRU core of one layer with tied site rows, four synaptic filter banks, the feature-based cell embedding and the input at the readout; they differ in width, site rank, filter width and the input MLP.

The table lists the fields that the released models set or that `Stepper`, `Population` and `ContactAdaptation` check. The other fields of the dataclass (further cores, branches, a conductance-based compartment, auxiliary heads, ensembles) configure experimental components that both released models leave at their defaults; the [source](https://github.com/Axym-Labs/axosim/blob/main/src/axosim/neuron/models.py) comments each. `Stepper` accepts GRU and LSTM cores with `patch=1`, `substeps=1` and no spike feedback; `Population` accepts the small model's configuration only (one GRU layer, `site_rank > 0`, filter banks with `filter_width > 0`, `readout_input=True`, no input MLP).

<p class="api-label">Fields</p>

| Field | Default | Small | Medium | Large | Meaning |
| --- | --- | --- | --- | --- | --- |
| `core` | `'gru'` | `'gru'` | `'gru'` | `'gru'` | Sequence core: `"gru"` or `"lstm"` (cuDNN); further cores serve experiments. |
| `width` | `128` | `32` | `128` | `256` | Width of the core and of its input. |
| `layers` | `1` | `1` | `1` | `1` | Number of core blocks, each a pre-norm residual block. |
| `dropout` | `0.0` | `0.0` | `0.0` | `0.0` | Dropout in the core blocks; `ContactAdaptation` needs 0. |
| `cell_embedding` | `'features'` | `'features'` | `'features'` | `'features'` | `"features"`: an affine map of the cell's features gives a log-gain and a shift of the summed input of every step; `"table"`: a free embedding per cell; `"none"`. |
| `spike_feedback` | `False` | `False` | `False` | `False` | The true spike of the previous step is an input (`forward(spikes=...)`); `closed_loop` runs such a model on its own spikes. |
| `voltage_samples` | `1` | `1` | `1` | `1` | Voltage outputs per step: 1, or 4 for the voltage at t, t + 0.25, t + 0.5 and t + 0.75 ms. |
| `synaptic_filters` | `0` | `4` | `4` | `8` | Banks of leaky integrators on the summed input, with learned time constants initialized log-spaced from 2 to 100 ms; after training they lie between 0.8 and 8.6 ms in the released models. |
| `filter_width` | `0` | `16` | `32` | `64` | Channels per filter bank, mapped linearly to the core width; 0 for the core width without a map. |
| `tie_segments` | `False` | `True` | `True` | `True` | Channels whose synapses share a dendritic segment of a cell share one site row in that cell (the mean of their rows), using the `site_groups` buffer. |
| `substeps` | `1` | `1` | `1` | `1` | State updates per ms; the input enters at the first, and the outputs are read at each (4 kHz with 4). |
| `input_mlp` | `0` | `0` | `2` | `2` | Hidden width, as a multiple of `width`, of a residual MLP on the input of each step after the cell map; 0 for none. |
| `readout_input` | `False` | `True` | `True` | `True` | The readout sees the input of the step next to the core state. |
| `patch` | `1` | `1` | `1` | `1` | ms per core step: the core consumes the inputs of a patch at once, and each ms of the next patch is read from the state after the previous patch plus a learned phase. |
| `site_rank` | `0` | `16` | `0` | `0` | Dimension of the site rows; they are mapped linearly to the full input after summation, so each event adds `site_rank` numbers. 0 for full-width rows. |

<p class="api-label">Example</p>

```python
from axosim import ModelConfig

small = ModelConfig(width=32, synaptic_filters=4, filter_width=16, tie_segments=True,
                    readout_input=True, site_rank=16)
print(small.core, small.layers, small.input_mlp)
```

```text
gru 1 0
```

</section>

<section class="api-symbol" id="api-neuron">

## Neuron

<div class="api-signature">

```python
axosim.neuron.models.Neuron(config: ModelConfig, cell_features: torch.Tensor)
```

[Source](https://github.com/Axym-Labs/axosim/blob/a04fa41339f35eeea00326ce1b7dd9edf912bfc6/src/axosim/neuron/models.py#L393-L618)

</div>

The neuron model: per-event site rows, synaptic filter banks, the cell embedding, a sequence core and a linear readout.

The site row of an event is the same for a channel in every cell, unless segments are tied or site features are used, in which case each cell has its own table. Most configuration fields add a component; the released models use the site rows, the filter banks, the cell map, the input MLP (medium), one GRU block and the readout of the state and the step's input.

<p class="api-label">Parameters</p>

<dl class="api-parameters">
<dt><code>config</code> <span class="api-type">ModelConfig</span></dt>
<dd><span class="api-default">required.</span> Architecture.</dd>
<dt><code>cell_features</code> <span class="api-type">torch.Tensor</span></dt>
<dd><span class="api-default">required.</span> <code>(cells, features)</code> float32 standardized features of every cell; stored as the buffer <code>cell.features</code>. <code>load_model</code> passes zeros and restores the values from the checkpoint.</dd>
</dl>

<p class="api-label">Attributes</p>

<dl class="api-attributes">
<dt><code>config</code></dt>
<dd>The <code>ModelConfig</code>.</dd>
<dt><code>sites</code></dt>
<dd>Site rows, <code>(1278, site_rank)</code> or <code>(1278, rows)</code> parameter.</dd>
<dt><code>blocks</code></dt>
<dd><code>nn.ModuleList</code> of core blocks (<code>Block</code>).</dd>
<dt><code>cell</code></dt>
<dd>The <code>CellEmbedding</code>.</dd>
<dt><code>filters</code></dt>
<dd>The <code>ExponentialFilters</code> of the filter banks, with <code>synaptic_filters</code>.</dd>
<dt><code>readout</code></dt>
<dd>Linear readout to the spike logit and the voltage samples.</dd>
</dl>

<p class="api-label">Example</p>

```python
import torch
from axosim import ModelConfig, Neuron

model = Neuron(ModelConfig(width=16, synaptic_filters=2, filter_width=8, readout_input=True), torch.randn(3, 5))
print(sum(p.numel() for p in model.parameters()), [k for k in model.state_dict()][:3])
```

```text
43154 ['sites', 'filters.log_tau', 'from_filters.weight']
```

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

[Source](https://github.com/Axym-Labs/axosim/blob/a04fa41339f35eeea00326ce1b7dd9edf912bfc6/src/axosim/neuron/models.py#L469-L482)

</div>

Spike logits and voltages for whole input sequences.

The model is causal: the outputs of step `t` depend on the input of steps up to `t`. On CUDA the filter banks use the fused recurrence of `flash-linear-attention` when it is installed, and an FFT convolution otherwise (always on the CPU). Gradients flow to the inputs and the parameters.

<p class="api-label">Parameters</p>

<dl class="api-parameters">
<dt><code>inputs</code> <span class="api-type">Batch | torch.Tensor</span></dt>
<dd><span class="api-default">required.</span> Dense float <code>(batch, steps, 1278)</code> input, +1 for an excitatory and -1 for an inhibitory event, or a <code>Batch</code> of packed events (the faster form for sparse input).</dd>
<dt><code>cell</code> <span class="api-type">torch.Tensor</span></dt>
<dd><span class="api-default">required.</span> <code>(batch,)</code> int64 model index of each sequence's cell (<code>saved["cell_index"]</code>).</dd>
<dt><code>spikes</code> <span class="api-type">torch.Tensor | None</span></dt>
<dd><span class="api-default">default <code>None</code>.</span> <code>(batch, steps)</code> true spikes of earlier steps, read only by models with <code>spike_feedback</code> (not the released ones).</dd>
<dt><code>all_samples</code> <span class="api-type">bool</span></dt>
<dd><span class="api-default">default <code>False</code>.</span> Return every voltage sample of a step, <code>(batch, steps, voltage_samples)</code>; the released models have one.</dd>
<dt><code>with_hidden</code> <span class="api-type">bool</span></dt>
<dd><span class="api-default">default <code>False</code>.</span> Also return the state sequence that the readout sees, <code>(batch, steps, features)</code>.</dd>
</dl>

<p class="api-label">Returns</p>

<dl class="api-parameters">
<dt><code>spike, voltage</code> <span class="api-type">tuple[Tensor, Tensor]</span></dt>
<dd>Spike logits and voltages in model units, <code>(batch, steps)</code> float32 each; with <code>with_hidden</code>, the states third.</dd>
</dl>

<p class="api-label">Example</p>

```python
import torch
from axosim import ModelConfig, Neuron

model = Neuron(ModelConfig(width=16), torch.randn(3, 5)).eval()
events = (torch.rand(3, 200, 1278) < 0.01).float()
events[..., 639:] *= -1
with torch.no_grad():
    spike, voltage, hidden = model(events, torch.tensor([0, 1, 2]), with_hidden=True)
print(spike.shape, voltage.shape, hidden.shape)
```

```text
torch.Size([3, 200]) torch.Size([3, 200]) torch.Size([3, 200, 16])
```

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

[Source](https://github.com/Axym-Labs/axosim/blob/a04fa41339f35eeea00326ce1b7dd9edf912bfc6/src/axosim/neuron/models.py#L484-L488)

</div>

Spike logits and voltages from the summed site rows of each step instead of from events.

`ContactAdaptation` uses it to weight every event by its contact's efficacy before the sum. Passing `summed_site_embeddings(inputs, model.site_table(), cell)` reproduces `forward(inputs, cell)`.

<p class="api-label">Parameters</p>

<dl class="api-parameters">
<dt><code>summed</code> <span class="api-type">torch.Tensor</span></dt>
<dd><span class="api-default">required.</span> <code>(batch, steps, rows)</code> float sum of the signed site rows (<code>site_table</code>) of each step's events.</dd>
<dt><code>cell</code> <span class="api-type">torch.Tensor</span></dt>
<dd><span class="api-default">required.</span> <code>(batch,)</code> int64 model cell index.</dd>
</dl>

<p class="api-label">Returns</p>

<dl class="api-parameters">
<dt><code>spike, voltage</code> <span class="api-type">tuple[Tensor, Tensor]</span></dt>
<dd>Spike logits and voltages in model units, <code>(batch, steps)</code> each.</dd>
</dl>

<p class="api-label">Example</p>

```python
import torch
from axosim import ModelConfig, Neuron
from axosim.neuron.models import summed_site_embeddings

model = Neuron(ModelConfig(width=16), torch.randn(3, 5)).eval()
events = (torch.rand(3, 100, 1278) < 0.01).float()
cell = torch.tensor([0, 1, 2])
with torch.no_grad():
    direct = model(events, cell)[0]
    summed = model.forward_summed(summed_site_embeddings(events, model.site_table(), cell), cell)[0]
print(torch.allclose(direct, summed, atol=1e-5))
```

```text
True
```

</section>

<section class="api-method" id="api-neuron-hidden">

### Neuron.hidden

<div class="api-signature">

```python
Neuron.hidden(
    inputs: Batch | torch.Tensor | None,
    cell: torch.Tensor,
    spikes: torch.Tensor | None = None,
    summed: torch.Tensor | None = None,
) -> torch.Tensor
```

[Source](https://github.com/Axym-Labs/axosim/blob/a04fa41339f35eeea00326ce1b7dd9edf912bfc6/src/axosim/neuron/models.py#L490-L535)

</div>

The state sequence that the readout sees: core output, with the step's input when `readout_input` is set.

<p class="api-label">Parameters</p>

<dl class="api-parameters">
<dt><code>inputs</code> <span class="api-type">Batch | torch.Tensor | None</span></dt>
<dd><span class="api-default">required.</span> Dense input or <code>Batch</code>, as for <code>forward</code>; <code>None</code> when <code>summed</code> is given.</dd>
<dt><code>cell</code> <span class="api-type">torch.Tensor</span></dt>
<dd><span class="api-default">required.</span> <code>(batch,)</code> model cell index.</dd>
<dt><code>spikes</code> <span class="api-type">torch.Tensor | None</span></dt>
<dd><span class="api-default">default <code>None</code>.</span> True spikes, for models with <code>spike_feedback</code>.</dd>
<dt><code>summed</code> <span class="api-type">torch.Tensor | None</span></dt>
<dd><span class="api-default">default <code>None</code>.</span> <code>(batch, steps, rows)</code> summed site rows, used instead of <code>inputs</code>.</dd>
</dl>

<p class="api-label">Returns</p>

<dl class="api-parameters">
<dt><code>states</code> <span class="api-type">Tensor</span></dt>
<dd><code>(batch, steps * substeps, features)</code>; <code>features</code> is <code>width</code> (plus <code>width</code> with <code>readout_input</code>, plus the soma and compartment features).</dd>
</dl>

<p class="api-label">Example</p>

```python
import torch
from axosim import ModelConfig, Neuron

model = Neuron(ModelConfig(width=16, readout_input=True), torch.randn(3, 5))
print(model.hidden(torch.zeros(2, 50, 1278), torch.tensor([0, 1])).shape)
```

```text
torch.Size([2, 50, 32])
```

</section>

<section class="api-method" id="api-neuron-outputs">

### Neuron.outputs

<div class="api-signature">

```python
Neuron.outputs(x: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]
```

[Source](https://github.com/Axym-Labs/axosim/blob/a04fa41339f35eeea00326ce1b7dd9edf912bfc6/src/axosim/neuron/models.py#L577-L585)

</div>

Spike logits and voltage samples from a state sequence (normalization and readout).

<p class="api-label">Parameters</p>

<dl class="api-parameters">
<dt><code>x</code> <span class="api-type">torch.Tensor</span></dt>
<dd><span class="api-default">required.</span> <code>(batch, steps, features)</code> states from <code>hidden</code>.</dd>
</dl>

<p class="api-label">Returns</p>

<dl class="api-parameters">
<dt><code>spike, voltage</code> <span class="api-type">tuple[Tensor, Tensor]</span></dt>
<dd><code>(batch, steps)</code> spike logits and <code>(batch, steps, voltage_samples)</code> voltages in model units.</dd>
</dl>

<p class="api-label">Example</p>

```python
import torch
from axosim import ModelConfig, Neuron

model = Neuron(ModelConfig(width=16), torch.randn(3, 5))
spike, voltage = model.outputs(model.hidden(torch.zeros(2, 50, 1278), torch.tensor([0, 1])))
print(spike.shape, voltage.shape)
```

```text
torch.Size([2, 50]) torch.Size([2, 50, 1])
```

</section>

<section class="api-method" id="api-neuron-site-table">

### Neuron.site_table

<div class="api-signature">

```python
Neuron.site_table() -> torch.Tensor
```

[Source](https://github.com/Axym-Labs/axosim/blob/a04fa41339f35eeea00326ce1b7dd9edf912bfc6/src/axosim/neuron/models.py#L549-L554)

</div>

The site rows: one per input channel, per cell when segments are tied or site features are used.

<p class="api-label">Returns</p>

<dl class="api-parameters">
<dt><code>sites</code> <span class="api-type">Tensor</span></dt>
<dd><code>(1278, rows)</code>, or <code>(cells, 1278, rows)</code> with <code>tie_segments</code> or <code>site_features</code>; <code>rows</code> is <code>site_rank</code> when it is set, otherwise the width of the summed input (core width plus filter-bank channels plus branch channels). The rows are unsigned; an inhibitory event subtracts its row.</dd>
</dl>

<p class="api-label">Example</p>

```python
import torch
from axosim import ModelConfig, Neuron

print(Neuron(ModelConfig(width=16, site_rank=4, tie_segments=True), torch.randn(3, 5)).site_table().shape)
```

```text
torch.Size([3, 1278, 4])
```

</section>

</section>
