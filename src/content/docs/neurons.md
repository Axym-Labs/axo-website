---
title: Run a neuron model
description: Build the 1,278-channel input of a neuron, predict its spikes and somatic voltage, and step the model one ms at a time.
section: Guides
order: 30
---

A model predicts, for every ms, the spike logit and the somatic voltage of a neuron from its synaptic input. The input of a ms has 1,278 channels, an excitatory and an inhibitory channel for each of 639 synaptic sites, and it is +1 where an excitatory event arrives, -1 where an inhibitory event arrives and 0 elsewhere. This is the AxoBench format, in which a channel carries at most one event per ms.

## Predict a sequence

The example drives three cells for one second with random input, about one event per channel every 100 ms, and converts the outputs:

```python
import torch
from axosim import load_pretrained
from axosim.neuron.models import VOLTAGE_OFFSET, VOLTAGE_SCALE

torch.manual_seed(0)
model, saved = load_pretrained("small", device="cuda")
model.eval()
names = ["specimen_485574832", "specimen_314822529", "neuronio_hay_cell1"]
cell = torch.tensor([saved["cell_index"][name] for name in names], device="cuda")

events = (torch.rand(3, 1000, 1278, device="cuda") < 0.01).float()
events[..., 639:] *= -1                                    # channels 639-1277 are inhibitory
with torch.no_grad():
    logit, scaled = model(events, cell)                    # (3, 1000) each
probability = torch.sigmoid(logit)
voltage_mv = scaled * VOLTAGE_SCALE + VOLTAGE_OFFSET
print(logit.shape, voltage_mv.shape)
```

```text
torch.Size([3, 1000]) torch.Size([3, 1000])
```

The voltage comes in model units, `(mV - VOLTAGE_OFFSET) / VOLTAGE_SCALE` with an offset of -67.7 mV and a scale of 10 mV. The spike output is a logit for a spike in each ms; a spike train follows from a threshold on it, and the evaluation fits that threshold per cell so that the predicted spike count on validation traces equals the true one ([evaluation](/evaluation/)). Both outputs are causal, so the output of a ms depends only on the input up to that ms.

## Pass sparse events

About 1% of the input channels carry an event in a ms, so a dense input tensor is mostly zeros: one second of one neuron takes 5 MB as float32. A `Batch` stores the events once, as the channel of every event in order of window and ms together with the number of events in each ms, and the model then adds one site row per event instead of multiplying the dense tensor; the evaluation reads the packed AxoBench data this way. A batch can also be built from event lists:

```python
from axosim.neuron.data import Batch

window = torch.tensor([0, 0, 1, 1])                              # events as (window, ms, channel),
ms = torch.tensor([10, 10, 250, 900])                            # sorted by window and ms
channel = torch.tensor([5, 700, 12, 639 + 12])                   # 700 and 651 are inhibitory channels
counts = torch.zeros(2, 1000, dtype=torch.uint8)
counts.index_put_((window, ms), torch.ones(len(ms), dtype=torch.uint8), accumulate=True)
batch = Batch(channels=channel.to(torch.int16), counts=counts, soma_mv=torch.zeros(2, 1000),
              spikes=torch.zeros(2, 1000, dtype=torch.uint8), cell=torch.tensor([0, 0]))
with torch.no_grad():
    sparse_logit, _ = model(batch.to("cuda"), cell[:2])
    dense_logit, _ = model(batch.dense_input().cuda(), cell[:2])
print(float((sparse_logit - dense_logit).abs().max()))
```

```text
0.0
```

The two paths agree up to floating-point rounding. A channel carries at most one event per ms, as in AxoBench. The same event-list form appears in [contact adaptation](/adaptation/), where a window's events are pairs of a contact and a ms, while the [population runtime](/populations/#drive-the-population) takes external input as summed site rows per neuron and ms.

## Step one ms at a time

`Stepper` carries the filter traces and the GRU state of a batch of neurons and advances them by one ms, which is what a simulation needs when the input of the next ms depends on the outputs. Its outputs equal those of the sequence model, and its voltage is already in mV:

```python
from axosim import Stepper

stepper = Stepper(model, cell)
outputs = [stepper.step(events[:, t]) for t in range(1000)]
step_logit = torch.stack([spike for spike, _ in outputs], 1)
step_mv = torch.stack([voltage for _, voltage in outputs], 1)
print(float((step_logit - logit).abs().max()), float((step_mv - voltage_mv).abs().max()))
```

```text
6.389617919921875e-05 0.00092315673828125
```

The differences are floating-point rounding between the fused sequence kernels and the single steps. `stepper.reset()` returns every neuron to its initial state. The [reference network](/network/) builds a connected population from a `Stepper`, and the [population runtime](/populations/) fuses the same computation for the small model into one GPU kernel.

## Common errors

<p class="error-callout"><code>AssertionError: unsupported configuration</code></p>

`Stepper` supports GRU and LSTM cores without patches, substeps, compartments, branches, spike feedback or input delays. Both released models qualify.

<p class="error-callout"><code>ImportError: load_pretrained needs huggingface_hub: pip install axosim[hub]</code></p>

Install the `hub` extra, or download the checkpoint and use `load_model`.
