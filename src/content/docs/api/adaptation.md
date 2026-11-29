---
title: "Contact adaptation"
description: "ContactAdaptation and CudaGraphAdaptationStep."
section: API reference
apiGroup: Populations
order: 213
---

`ContactAdaptation` learns one efficacy per contact through a frozen model, with full backpropagation through time; `CudaGraphAdaptationStep` captures a fixed-shape update in a CUDA graph. The [adaptation guide](/adaptation/) shows both.

Module `axosim.neuron.adapt`, revision [`98327e0`](https://github.com/Axym-Labs/axosim/tree/98327e0118aa8d424af482639900d11998332a3d).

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

[Source](https://github.com/Axym-Labs/axosim/blob/98327e0118aa8d424af482639900d11998332a3d/src/axosim/neuron/adapt.py#L21-L48)

</div>

Trainable log-efficacies of a population's contacts in front of a frozen model.

Each event adds its site row, scaled by the exponential of its contact's log-efficacy, to the target's input of its ms. With all log-efficacies at 0 and at most one event per channel and ms, the outputs equal those of `Neuron.forward`. The constructor puts the model in training mode (the cuDNN GRU backward needs it) and turns off the gradients of its parameters, in place; the model must have `dropout=0`.

<p class="api-label">Parameters</p>

<dl class="api-parameters">
<dt><code>model</code> <span class="api-type">Neuron</span></dt>
<dd><span class="api-default">required.</span> Trained model.</dd>
<dt><code>cell</code> <span class="api-type">torch.Tensor</span></dt>
<dd><span class="api-default">required.</span> <code>(neurons,)</code> model cell index of each neuron.</dd>
<dt><code>contact_target</code> <span class="api-type">torch.Tensor</span></dt>
<dd><span class="api-default">required.</span> <code>(contacts,)</code> target neuron of each contact.</dd>
<dt><code>contact_channel</code> <span class="api-type">torch.Tensor</span></dt>
<dd><span class="api-default">required.</span> <code>(contacts,)</code> input channel of each contact: its site, plus 639 for an inhibitory source.</dd>
</dl>

<p class="api-label">Attributes</p>

<dl class="api-attributes">
<dt><code>log_efficacy</code></dt>
<dd><code>(contacts,)</code> trainable log-efficacies, initially 0.</dd>
<dt><code>model</code></dt>
<dd>The frozen model.</dd>
</dl>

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

[Source](https://github.com/Axym-Labs/axosim/blob/98327e0118aa8d424af482639900d11998332a3d/src/axosim/neuron/adapt.py#L39-L48)

</div>

Spike logits and voltages of every neuron over a window.

<p class="api-label">Parameters</p>

<dl class="api-parameters">
<dt><code>contact</code> <span class="api-type">torch.Tensor</span></dt>
<dd><span class="api-default">required.</span> <code>(events,)</code> contact of every event in the window.</dd>
<dt><code>step</code> <span class="api-type">torch.Tensor</span></dt>
<dd><span class="api-default">required.</span> <code>(events,)</code> ms of every event, from 0 to <code>steps - 1</code>.</dd>
<dt><code>steps</code> <span class="api-type">int</span></dt>
<dd><span class="api-default">required.</span> Length of the window in ms.</dd>
</dl>

<p class="api-label">Returns</p>

<dl class="api-parameters">
<dt><code>spike, voltage</code> <span class="api-type">tuple[Tensor, Tensor]</span></dt>
<dd>Spike logits and voltages in model units, <code>(neurons, steps)</code> each.</dd>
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

[Source](https://github.com/Axym-Labs/axosim/blob/98327e0118aa8d424af482639900d11998332a3d/src/axosim/adaptation.py#L54-L169)

</div>

A captured forward, loss, backward and optimizer update. Construct it with `capture`.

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

[Source](https://github.com/Axym-Labs/axosim/blob/98327e0118aa8d424af482639900d11998332a3d/src/axosim/adaptation.py#L65-L141)

</div>

Capture one update without applying it.

Runs `warmup_steps` updates on a side stream, captures one more, then restores the module's state dictionary and the optimizer state. The module, inputs, targets and parameters must be on CUDA; `torch.optim.Adam` and `AdamW` need `capturable=True`. Drop every reference to an earlier loss or output of the module before capturing.

<p class="api-label">Parameters</p>

<dl class="api-parameters">
<dt><code>module</code> <span class="api-type">nn.Module</span></dt>
<dd><span class="api-default">required.</span> Module called as <code>module(inputs)</code>.</dd>
<dt><code>optimizer</code> <span class="api-type">torch.optim.Optimizer</span></dt>
<dd><span class="api-default">required.</span> Capturable optimizer of the adapted parameters.</dd>
<dt><code>example_inputs</code> <span class="api-type">torch.Tensor</span></dt>
<dd><span class="api-default">required.</span> Inputs that fix the shape and dtype.</dd>
<dt><code>example_targets</code> <span class="api-type">torch.Tensor</span></dt>
<dd><span class="api-default">required.</span> Targets that fix the shape and dtype.</dd>
<dt><code>loss_function</code> <span class="api-type">TensorLoss</span></dt>
<dd><span class="api-default">required.</span> <code>loss_function(prediction, targets)</code> returning a scalar.</dd>
<dt><code>warmup_steps</code> <span class="api-type">int</span></dt>
<dd><span class="api-default">keyword-only, default <code>3</code>.</span> Updates run before the capture.</dd>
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

[Source](https://github.com/Axym-Labs/axosim/blob/98327e0118aa8d424af482639900d11998332a3d/src/axosim/adaptation.py#L143-L169)

</div>

Copy new inputs and targets into the static buffers and replay the update.

Raises `ValueError` when a shape or dtype differs from the captured one.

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
<dd>Detached copy of the update's loss.</dd>
</dl>

</section>

</section>
