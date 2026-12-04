---
title: "Contact adaptation"
description: "ContactAdaptation and CudaGraphAdaptationStep."
section: API reference
apiGroup: Populations
order: 213
---

`ContactAdaptation` learns one efficacy per contact through a frozen model, with full backpropagation through time; `CudaGraphAdaptationStep` captures a fixed-shape update in a CUDA graph. The [adaptation guide](/adaptation/) shows both, with measured update times.

Module `axosim.neuron.adapt`, revision [`a04fa41`](https://github.com/Axym-Labs/axosim/tree/a04fa41339f35eeea00326ce1b7dd9edf912bfc6).

| Constant | Value | Meaning |
| --- | --- | --- |
| `SITES` | `639` | Synaptic sites per cell; a contact's channel is its site plus 639 for an inhibitory source. |

<section class="api-symbol" id="api-contactadaptation">

## ContactAdaptation

<div class="api-signature">

```python
axosim.neuron.adapt.ContactAdaptation(
    model: Neuron,
    cell: torch.Tensor,
    contact_target: torch.Tensor,
    contact_channel: torch.Tensor,
)
```

[Source](https://github.com/Axym-Labs/axosim/blob/a04fa41339f35eeea00326ce1b7dd9edf912bfc6/src/axosim/neuron/adapt.py#L21-L48)

</div>

Trainable log-efficacies of a population's contacts in front of a frozen model.

Each event adds its site row, scaled by the exponential of its contact's log-efficacy, to the target's input of its ms. With all log-efficacies at 0 and at most one event per channel and ms, the outputs equal those of `Neuron.forward`. The constructor puts the model in training mode (the cuDNN GRU backward needs it) and turns off the gradients of its parameters, in place; the model must have `dropout=0`. Memory grows with neurons times steps times the core width; process large populations in chunks of neurons with accumulated gradients.

<p class="api-label">Parameters</p>

<dl class="api-parameters">
<dt><code>model</code> <span class="api-type">Neuron</span></dt>
<dd><span class="api-default">required.</span> Trained model.</dd>
<dt><code>cell</code> <span class="api-type">torch.Tensor</span></dt>
<dd><span class="api-default">required.</span> <code>(neurons,)</code> int64 model cell index of each neuron.</dd>
<dt><code>contact_target</code> <span class="api-type">torch.Tensor</span></dt>
<dd><span class="api-default">required.</span> <code>(contacts,)</code> int64 target neuron of each contact.</dd>
<dt><code>contact_channel</code> <span class="api-type">torch.Tensor</span></dt>
<dd><span class="api-default">required.</span> <code>(contacts,)</code> int64 input channel of each contact: its site, plus 639 for an inhibitory source.</dd>
</dl>

<p class="api-label">Attributes</p>

<dl class="api-attributes">
<dt><code>log_efficacy</code></dt>
<dd><code>(contacts,)</code> trainable log-efficacies, initially 0.</dd>
<dt><code>model</code></dt>
<dd>The frozen model.</dd>
<dt><code>cell</code></dt>
<dd><code>(neurons,)</code> buffer.</dd>
<dt><code>contact_target</code></dt>
<dd><code>(contacts,)</code> buffer.</dd>
<dt><code>table</code></dt>
<dd>Flattened signed site rows of every cell, <code>(cells * 1278, rows)</code>.</dd>
</dl>

<p class="api-label">Example</p>

```python
import torch
from axosim import ContactAdaptation, ModelConfig, Neuron

model = Neuron(ModelConfig(width=16), torch.randn(3, 5))
target = torch.arange(4).repeat_interleave(50)                     # 4 neurons, 50 contacts each
adapt = ContactAdaptation(model, torch.tensor([0, 1, 2, 0]), target, torch.randint(0, 1278, (200,)))
spike, voltage = adapt(torch.randint(0, 200, (500,)), torch.randint(0, 64, (500,)), steps=64)
spike.sum().backward()
print(spike.shape, adapt.log_efficacy.grad.shape)
```

```text
torch.Size([4, 64]) torch.Size([200])
```

<section class="api-method" id="api-contactadaptation-forward">

### ContactAdaptation.forward

<div class="api-signature">

```python
ContactAdaptation.forward(
    contact: torch.Tensor,
    step: torch.Tensor,
    steps: int,
) -> tuple[torch.Tensor, torch.Tensor]
```

[Source](https://github.com/Axym-Labs/axosim/blob/a04fa41339f35eeea00326ce1b7dd9edf912bfc6/src/axosim/neuron/adapt.py#L39-L48)

</div>

Spike logits and voltages of every neuron over a window.

<p class="api-label">Parameters</p>

<dl class="api-parameters">
<dt><code>contact</code> <span class="api-type">torch.Tensor</span></dt>
<dd><span class="api-default">required.</span> <code>(events,)</code> int64 contact of every event in the window.</dd>
<dt><code>step</code> <span class="api-type">torch.Tensor</span></dt>
<dd><span class="api-default">required.</span> <code>(events,)</code> int64 ms of every event, from 0 to <code>steps - 1</code>.</dd>
<dt><code>steps</code> <span class="api-type">int</span></dt>
<dd><span class="api-default">required.</span> Length of the window in ms.</dd>
</dl>

<p class="api-label">Returns</p>

<dl class="api-parameters">
<dt><code>spike, voltage</code> <span class="api-type">tuple[Tensor, Tensor]</span></dt>
<dd>Spike logits and voltages in model units, <code>(neurons, steps)</code> each, differentiable with respect to <code>log_efficacy</code>.</dd>
</dl>

</section>

</section>

<section class="api-symbol" id="api-cudagraphadaptationstep">

## CudaGraphAdaptationStep

<div class="api-signature">

```python
axosim.adaptation.CudaGraphAdaptationStep(
    module: nn.Module,
    optimizer: torch.optim.Optimizer,
    static_inputs: torch.Tensor,
    static_targets: torch.Tensor,
    graph: torch.cuda.CUDAGraph,
    static_loss: torch.Tensor,
)
```

[Source](https://github.com/Axym-Labs/axosim/blob/a04fa41339f35eeea00326ce1b7dd9edf912bfc6/src/axosim/adaptation.py#L54-L169)

</div>

A captured forward, loss, backward and optimizer update. Construct it with `capture`; the fields are retained as attributes.

<p class="api-label">Parameters</p>

<dl class="api-parameters">
<dt><code>module</code> <span class="api-type">nn.Module</span></dt>
<dd><span class="api-default">required.</span> The module whose forward is captured.</dd>
<dt><code>optimizer</code> <span class="api-type">torch.optim.Optimizer</span></dt>
<dd><span class="api-default">required.</span> Its optimizer.</dd>
<dt><code>static_inputs</code> <span class="api-type">torch.Tensor</span></dt>
<dd><span class="api-default">required.</span> Input buffer read by the graph.</dd>
<dt><code>static_targets</code> <span class="api-type">torch.Tensor</span></dt>
<dd><span class="api-default">required.</span> Target buffer read by the graph.</dd>
<dt><code>graph</code> <span class="api-type">torch.cuda.CUDAGraph</span></dt>
<dd><span class="api-default">required.</span> The captured <code>torch.cuda.CUDAGraph</code>.</dd>
<dt><code>static_loss</code> <span class="api-type">torch.Tensor</span></dt>
<dd><span class="api-default">required.</span> Loss tensor written by the graph.</dd>
</dl>

<p class="api-label">Example</p>

```python
import torch
import torch.nn.functional as F
from axosim import CudaGraphAdaptationStep

model = torch.nn.Linear(4, 2).cuda()
optimizer = torch.optim.Adam(model.parameters(), lr=1e-2, capturable=True)
inputs, targets = torch.randn(8, 4, device="cuda"), torch.randn(8, 2, device="cuda")
update = CudaGraphAdaptationStep.capture(model, optimizer, inputs, targets, F.mse_loss)
first = update(inputs, targets, synchronize=True)
for _ in range(50):
    last = update(inputs, targets)
print(bool(last < first))
```

```text
True
```

<section class="api-method" id="api-cudagraphadaptationstep-capture">

### CudaGraphAdaptationStep.capture

<div class="api-signature">

```python
@classmethod
CudaGraphAdaptationStep.capture(
    module: nn.Module,
    optimizer: torch.optim.Optimizer,
    example_inputs: torch.Tensor,
    example_targets: torch.Tensor,
    loss_function: TensorLoss,
    *,
    warmup_steps: int = 3,
    gradient_transform: GradientTransform | None = None,
) -> 'CudaGraphAdaptationStep'
```

[Source](https://github.com/Axym-Labs/axosim/blob/a04fa41339f35eeea00326ce1b7dd9edf912bfc6/src/axosim/adaptation.py#L65-L141)

</div>

Capture one update without applying it.

Runs `warmup_steps` updates on a side stream, captures one more, then restores the module's state dictionary and the optimizer state, so capture consumes no update. The module, inputs, targets and parameters must be on CUDA (otherwise `RuntimeError` or `ValueError`); `torch.optim.Adam` and `AdamW` need `capturable=True`. Drop every reference to an earlier loss or output of the module before capturing. Recapture after changing shapes, dtypes, parameter groups or parameter allocations.

<p class="api-label">Parameters</p>

<dl class="api-parameters">
<dt><code>module</code> <span class="api-type">nn.Module</span></dt>
<dd><span class="api-default">required.</span> Module called as <code>module(inputs)</code>.</dd>
<dt><code>optimizer</code> <span class="api-type">torch.optim.Optimizer</span></dt>
<dd><span class="api-default">required.</span> Capturable optimizer of the adapted parameters.</dd>
<dt><code>example_inputs</code> <span class="api-type">torch.Tensor</span></dt>
<dd><span class="api-default">required.</span> CUDA inputs that fix the shape and dtype.</dd>
<dt><code>example_targets</code> <span class="api-type">torch.Tensor</span></dt>
<dd><span class="api-default">required.</span> CUDA targets that fix the shape and dtype.</dd>
<dt><code>loss_function</code> <span class="api-type">TensorLoss</span></dt>
<dd><span class="api-default">required.</span> <code>loss_function(prediction, targets)</code> returning a scalar.</dd>
<dt><code>warmup_steps</code> <span class="api-type">int</span></dt>
<dd><span class="api-default">keyword-only, default <code>3</code>.</span> Updates run before the capture; must be positive.</dd>
<dt><code>gradient_transform</code> <span class="api-type">GradientTransform | None</span></dt>
<dd><span class="api-default">keyword-only, default <code>None</code>.</span> Zero-argument callable run after the backward pass, for instance gradient clipping.</dd>
</dl>

<p class="api-label">Returns</p>

<dl class="api-parameters">
<dt><code>step</code> <span class="api-type">CudaGraphAdaptationStep</span></dt>
<dd>The captured update.</dd>
</dl>

</section>

<section class="api-method" id="api-cudagraphadaptationstep-call">

### CudaGraphAdaptationStep.__call__

<div class="api-signature">

```python
CudaGraphAdaptationStep.__call__(
    inputs: torch.Tensor,
    targets: torch.Tensor,
    *,
    synchronize: bool = False,
) -> torch.Tensor
```

[Source](https://github.com/Axym-Labs/axosim/blob/a04fa41339f35eeea00326ce1b7dd9edf912bfc6/src/axosim/adaptation.py#L143-L169)

</div>

Copy new inputs and targets into the static buffers and replay the update.

Raises `ValueError` when a shape or dtype differs from the captured one. Without `synchronize`, the call returns while the GPU still runs the update.

<p class="api-label">Parameters</p>

<dl class="api-parameters">
<dt><code>inputs</code> <span class="api-type">torch.Tensor</span></dt>
<dd><span class="api-default">required.</span> Inputs of the captured shape and dtype.</dd>
<dt><code>targets</code> <span class="api-type">torch.Tensor</span></dt>
<dd><span class="api-default">required.</span> Targets of the captured shape and dtype.</dd>
<dt><code>synchronize</code> <span class="api-type">bool</span></dt>
<dd><span class="api-default">keyword-only, default <code>False</code>.</span> Wait for the GPU before returning.</dd>
</dl>

<p class="api-label">Returns</p>

<dl class="api-parameters">
<dt><code>loss</code> <span class="api-type">Tensor</span></dt>
<dd>Detached copy of the update's scalar loss.</dd>
</dl>

</section>

</section>
