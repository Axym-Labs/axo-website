---
title: "Stepper"
description: "Advance a batch of trained neurons one ms at a time."
section: API reference
apiGroup: Models
order: 202
---

`Stepper` carries the state of a batch of neurons (filter traces and core states) and advances it by one ms from that ms's input. Its outputs equal those of `Neuron.forward` on the same sequence. The [neuron guide](/neurons/#step-one-ms-at-a-time) shows it in use.

Module `axosim.neuron.step`, revision [`98327e0`](https://github.com/Axym-Labs/axosim/tree/98327e0118aa8d424af482639900d11998332a3d).

<section class="api-symbol" id="api-stepper">

## Stepper

<div class="api-signature">

```python
axosim.neuron.step.Stepper(model: Neuron, cell: torch.Tensor)
```

[Source](https://github.com/Axym-Labs/axosim/blob/98327e0118aa8d424af482639900d11998332a3d/src/axosim/neuron/step.py#L16-L67)

</div>

Millisecond-by-millisecond execution of a `Neuron`.

Accepts a GRU or LSTM core with `patch=1` and `substeps=1`, and no compartment, soma module, branches, spike feedback or input delays; other configurations raise `AssertionError: unsupported configuration`. Both released models qualify.

<p class="api-label">Parameters</p>

<dl class="api-parameters">
<dt><code>model</code> <span class="api-type">Neuron</span></dt>
<dd><span class="api-default">required.</span> Trained model.</dd>
<dt><code>cell</code> <span class="api-type">torch.Tensor</span></dt>
<dd><span class="api-default">required.</span> <code>(batch,)</code> model cell index of each neuron.</dd>
</dl>

<section class="api-method" id="api-stepper-step">

### Stepper.step

<div class="api-signature">

```python
Stepper.step(events: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]
```

[Source](https://github.com/Axym-Labs/axosim/blob/98327e0118aa8d424af482639900d11998332a3d/src/axosim/neuron/step.py#L39-L67)

</div>

Advance one ms.

<p class="api-label">Parameters</p>

<dl class="api-parameters">
<dt><code>events</code> <span class="api-type">torch.Tensor</span></dt>
<dd><span class="api-default">required.</span> <code>(batch, 1278)</code> input of the ms: +1 for an excitatory and -1 for an inhibitory event on a channel.</dd>
</dl>

<p class="api-label">Returns</p>

<dl class="api-parameters">
<dt><code>spike, voltage</code> <span class="api-type">tuple[Tensor, Tensor]</span></dt>
<dd>Spike logits and voltages in mV, <code>(batch,)</code> each.</dd>
</dl>

</section>

<section class="api-method" id="api-stepper-reset">

### Stepper.reset

<div class="api-signature">

```python
Stepper.reset() -> None
```

[Source](https://github.com/Axym-Labs/axosim/blob/98327e0118aa8d424af482639900d11998332a3d/src/axosim/neuron/step.py#L32-L37)

</div>

Clear the filter traces and core states.

</section>

</section>
