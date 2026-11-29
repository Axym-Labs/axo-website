---
title: Adapt contacts
description: Learn one efficacy per contact through the frozen neuron model, with full backpropagation through time, and capture the update in a CUDA graph.
section: Guides
order: 60
---

`ContactAdaptation` gives every contact of a population a trainable log-efficacy that scales the site row its events add to the target's input. The neuron model stays fixed, so a learned solution is a set of synaptic strengths that can be checked in a detailed simulator of the same cells, and the gradient of a loss on the outputs reaches every efficacy through the full window by backpropagation through time.

## Set up the contacts

A contact is a target neuron and an input channel: its synaptic site, plus 639 when its source is inhibitory. The example gives each of 1,024 neurons 1,000 contacts on random channels; contacts from a [graph](/network/#build-a-graph) would use `graph.target` and `graph.site + 639 * graph.inhibitory[source]`:

```python
import torch
import torch.nn.functional as F
from axosim import ContactAdaptation, load_pretrained

model, saved = load_pretrained("small", device="cuda")
neurons, per_neuron, steps = 1024, 1000, 256
generator = torch.Generator(device="cuda").manual_seed(0)
cells = torch.tensor([saved["cell_index"][name] for name in saved["cells"]], device="cuda")
cell = cells[torch.randint(0, len(cells), (neurons,), device="cuda", generator=generator)]
target = torch.arange(neurons, device="cuda").repeat_interleave(per_neuron)
channel = torch.randint(0, 1278, (len(target),), device="cuda", generator=generator)
adapt = ContactAdaptation(model, cell, target, channel)
print(adapt.log_efficacy.shape)
```

```text
torch.Size([1024000])
```

The constructor puts the model in training mode, which the cuDNN backward of the GRU needs, and turns off the gradients of its parameters, in place. All log-efficacies start at 0, where the outputs equal those of the plain model.

## Fit the efficacies

A window is given as the events that arrive in it, each a contact and a ms, and the forward pass returns the spike logits and voltages of every neuron over the window. Here every contact carries a 5 Hz spike train for 256 ms, and the efficacies learn to make each neuron fire at given target times:

```python
events = int(len(target) * 5 * steps / 1000)                     # 1,280 events per neuron
contact = torch.randint(0, len(target), (events,), device="cuda", generator=generator)
step = torch.randint(0, steps, (events,), device="cuda", generator=generator)
goal = (torch.rand(neurons, steps, device="cuda", generator=generator) < 0.005).float()

optimizer = torch.optim.Adam([adapt.log_efficacy], lr=1e-2)
for update in range(100):
    optimizer.zero_grad()
    spike, voltage = adapt(contact, step, steps)                 # (neurons, steps) each, model units
    loss = F.binary_cross_entropy_with_logits(spike, goal)
    loss.backward()
    optimizer.step()
    if update in (0, 99):
        print(f"update {update + 1}: loss {loss.item():.4f}")
```

```text
update 1: loss 0.0610
update 100: loss 0.0196
```

The neurons are independent given their inputs, so a population that does not fit in memory is processed in chunks of neurons, each with its own `ContactAdaptation`, whose gradients accumulate before one optimizer step over all efficacies.

One complete update (a 256 ms window, 1,000 contacts per neuron with 1,280 input events per neuron, a bfloat16 forward pass, the loss on the spike logits, backpropagation through time to every efficacy, gradient clipping and an Adam step) runs within the 256 ms that the window lasts, that is in real time, for up to about 58,000 neurons on an RTX 5090, processed in chunks of 8,192 neurons.

## Capture the update in a CUDA graph

When the shapes of an update stay fixed, as when the same window is replayed or every window holds the same number of events, `CudaGraphAdaptationStep` captures the forward pass, the loss, the backward pass and the optimizer step once and replays them. The captured module takes one tensor, so a small wrapper passes the events as a `(2, events)` tensor, and the optimizer must be capturable:

```python
from axosim import CudaGraphAdaptationStep

class Window(torch.nn.Module):
    def __init__(self, adapt, steps):
        super().__init__()
        self.adapt, self.steps = adapt, steps

    def forward(self, events):                                   # (2, events): contact and ms
        return self.adapt(events[0], events[1], self.steps)[0]

del spike, voltage, loss                                         # no autograd graph may outlive the capture
optimizer = torch.optim.Adam([adapt.log_efficacy], lr=1e-2, capturable=True)
update = CudaGraphAdaptationStep.capture(Window(adapt, steps), optimizer, torch.stack([contact, step]),
                                         goal, F.binary_cross_entropy_with_logits)
for _ in range(100):
    loss = update(torch.stack([contact, step]), goal)
```

`capture` runs three warm-up updates on a side stream, captures one more and then restores the efficacies and the optimizer state, so the captured step starts from where the eager updates left off. A `gradient_transform`, such as a call to `torch.nn.utils.clip_grad_norm_`, runs between the backward pass and the optimizer step. A call with inputs of another shape or dtype raises `ValueError`.

Each call copies the new inputs and targets into the graph's static buffers, so they may live anywhere on the GPU, but the parameters, the optimizer's state and the parameter groups must stay the objects that were captured; recapture after changing any of them or the shapes. Before relying on replay, compare a few captured updates with eager updates from the same starting state, and debug variable windows or changing losses in eager mode. When timing, report the capture separately from the steady-state update and state what an update includes (forward, loss, backward, clipping, optimizer step, synchronization); a forward-and-backward time alone is a narrower quantity.

## Common errors

<p class="error-callout"><code>AssertionError: the model runs in training mode (cuDNN backward needs it), so without dropout</code></p>

`ContactAdaptation` needs a model with `dropout=0`, as both released models have.

<p class="error-callout"><code>RuntimeError: During CUDA graph capture, autograd node 'torch::autograd::AccumulateGrad' has a stale reference to the default stream</code></p>

A loss or output of an earlier eager update still holds its autograd graph. Delete it before `capture`.
