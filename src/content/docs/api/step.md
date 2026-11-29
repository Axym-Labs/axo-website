---
title: "Stepper"
description: "Advance a batch of trained neurons one ms at a time."
section: API reference
apiGroup: Models
order: 205
---

`Stepper` carries the state of a batch of neurons (filter traces and core states) and advances it by one ms from that ms's input. Its outputs equal those of `Neuron.forward` on the same sequence up to floating-point rounding (about 1e-4 in the logit and 1e-3 mV in the voltage). The [neuron guide](/neurons/#step-one-ms-at-a-time) shows it in use, and `Network` builds on it.

Module `axosim.neuron.step`, revision [`76b4a8c`](https://github.com/Axym-Labs/axosim/tree/76b4a8ca17d14f21a6b86c417bee2c31430e32af).

<section class="api-symbol" id="api-stepper">

## Stepper

<div class="api-signature">

```python
axosim.neuron.step.Stepper(model: Neuron, cell: torch.Tensor)
```

[Source](https://github.com/Axym-Labs/axosim/blob/76b4a8ca17d14f21a6b86c417bee2c31430e32af/src/axosim/neuron/step.py#L16-L67)

</div>

Millisecond-by-millisecond execution of a `Neuron`.

Accepts a GRU or LSTM core with `patch=1` and `substeps=1`, and no compartment, soma module, branches, spike feedback or input delays; other configurations raise `AssertionError: unsupported configuration`. Both released models qualify. Neurons are grouped by cell, so each step costs one matrix product per cell present.

<p class="api-label">Parameters</p>

<dl class="api-parameters">
<dt><code>model</code> <span class="api-type">Neuron</span></dt>
<dd><span class="api-default">required.</span> Trained model, on the device of <code>cell</code>; call <code>model.eval()</code> first.</dd>
<dt><code>cell</code> <span class="api-type">torch.Tensor</span></dt>
<dd><span class="api-default">required.</span> <code>(batch,)</code> int64 model cell index of each neuron.</dd>
</dl>

<p class="api-label">Attributes</p>

<dl class="api-attributes">
<dt><code>model</code></dt>
<dd>The model.</dd>
<dt><code>cell</code></dt>
<dd>The cell indices.</dd>
<dt><code>traces</code></dt>
<dd><code>(batch, synaptic_filters * filter_width)</code> filter traces.</dd>
<dt><code>core</code></dt>
<dd>Recurrent state of each core block.</dd>
</dl>

<p class="api-label">Example</p>

```python
import torch
from axosim import ModelConfig, Neuron, Stepper

model = Neuron(ModelConfig(width=16), torch.randn(3, 5)).eval()
stepper = Stepper(model, torch.tensor([0, 1, 2]))
spike, voltage_mv = stepper.step(torch.zeros(3, 1278))
print(spike.shape, voltage_mv.dtype)
```

```text
torch.Size([3]) torch.float32
```

<section class="api-method" id="api-stepper-step">

### Stepper.step

<div class="api-signature">

```python
Stepper.step(events: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]
```

[Source](https://github.com/Axym-Labs/axosim/blob/76b4a8ca17d14f21a6b86c417bee2c31430e32af/src/axosim/neuron/step.py#L39-L67)

</div>

Advance one ms, without gradients.

<p class="api-label">Parameters</p>

<dl class="api-parameters">
<dt><code>events</code> <span class="api-type">torch.Tensor</span></dt>
<dd><span class="api-default">required.</span> <code>(batch, 1278)</code> input of the ms: +1 for an excitatory and -1 for an inhibitory event on a channel; any dtype.</dd>
</dl>

<p class="api-label">Returns</p>

<dl class="api-parameters">
<dt><code>spike, voltage</code> <span class="api-type">tuple[Tensor, Tensor]</span></dt>
<dd>Spike logits and voltages in mV, <code>(batch,)</code> float32 each.</dd>
</dl>

</section>

<section class="api-method" id="api-stepper-reset">

### Stepper.reset

<div class="api-signature">

```python
Stepper.reset() -> None
```

[Source](https://github.com/Axym-Labs/axosim/blob/76b4a8ca17d14f21a6b86c417bee2c31430e32af/src/axosim/neuron/step.py#L32-L37)

</div>

Clear the filter traces and core states.

</section>

</section>
