---
title: Simulate a population
description: Run half a million connected small-model neurons in real time with procedural contacts, external drive and homeostatic thresholds.
section: Guides
order: 40
---

`Population` runs the small model for every neuron of a population on one GPU. One Triton kernel advances all neurons for a block of 1, 2 or 4 ms with their state in registers, and a second kernel routes the spikes of the block: each contact adds the site row of its target's cell into the target's input for the ms at which it arrives. Contacts are procedural, so they cost no memory, and a step needs no host synchronization, so a simulation runs as replays of a captured CUDA graph.

## Build a population

The neurons sit on a periodic square sheet, so their number must be a square. Each neuron has a cell (its model index), a role as a source and an initial spike threshold:

```python
import torch
from axosim import Population, load_pretrained

model, saved = load_pretrained("small", device="cuda")
n = 256 * 256                                                    # a 256 x 256 sheet
generator = torch.Generator(device="cuda").manual_seed(0)
cells = torch.tensor([saved["cell_index"][name] for name in saved["cells"]], device="cuda")
cell = cells[torch.randint(0, len(cells), (n,), device="cuda", generator=generator)]
inhibitory = torch.rand(n, device="cuda", generator=generator) < 0.2
population = Population(model, cell, threshold=torch.full((n,), -1.5), inhibitory=inhibitory,
                        in_degree=1000, target_rate=4.0, homeostasis=0.002, block=4)
print(population.k_exc, population.k_inh, population.capacity)
```

```text
701 2192 2048
```

The population copies the model's weights at construction, so the model can be used elsewhere afterwards.

## How contacts are drawn

Every spike of a source reaches `k_exc` targets for an excitatory source and `k_inh` for an inhibitory one. The two out-degrees follow from `in_degree`, the mean number of contacts a neuron receives, and `inhibitory_contacts`, the share of those contacts that come from inhibitory neurons; the default of 0.44 is the share of inhibitory events in AxoBench's inputs, so with 20% inhibitory neurons an inhibitory neuron makes about three times as many contacts as an excitatory one.

Contact `j` of source `s` is computed from a hash of `(s, j, seed)` whenever `s` fires, so it is the same contact at every spike. Its target lies at a Gaussian offset from the source with standard deviation `sigma` grid spacings (20 by default), wrapped around the sheet, and its site is drawn uniformly from the 639 sites; the event arrives on the site's excitatory or inhibitory channel by the source's role. Its delay grows with distance: `block` ms plus `delay_per_cell` ms per grid spacing plus a uniform jitter of up to 2 ms, rounded down and capped at `max_delay` (31 ms by default). Every delay is therefore at least one block, which is what lets the neuron kernel advance a whole block without routing in between.

## Drive the population

External input enters in one of two ways. `set_drive` generates it inside the neuron kernel: for each cell it takes the mean and a Cholesky factor of the covariance of the site-row input per ms, and every neuron draws a Gaussian sample from them every ms. For Poisson events at `rates` per channel and ms, the mean is the rate-weighted sum of the cell's signed site rows and the covariance the rate-weighted sum of their outer products. The example takes the mean channel rates of AxoBench's training inputs, about 14 events per ms over all channels, from the packed training split ([prepare the data](/evaluation/#prepare-the-data)):

```python
from pathlib import Path
from axosim.neuron.network import channel_rates

rates = channel_rates(Path("~/.cache/axosim/packed").expanduser(), saved["cells"]).cuda()
# without the training split, a uniform rate of the same mean: torch.full((1278,), 0.011, device="cuda")
rows = population.table                                          # (cells, 1278, 16) signed site rows
mean = torch.einsum("c,kcr->kr", rates, rows)
covariance = torch.einsum("c,kcr,kcs->krs", rates, rows, rows) + 1e-6 * torch.eye(16, device="cuda")
population.set_drive(mean, torch.linalg.cholesky(covariance))
```

Alternatively, `step(extra)` adds a precomputed input of shape `(block, neurons, 16)`, the sum of the signed site rows of each neuron's external events in each ms of the block, which suits recorded or structured input. Drawn with PyTorch operations inside the captured graph, the same Gaussian drive passed as `extra` is also the faster path at the [measured sizes](#throughput), by about 10%, because the in-kernel random numbers cost more than the separate operations; `set_drive` needs no buffer and no extra code.

## Set thresholds and homeostasis

A neuron fires when its spike logit crosses its threshold from below, at most once per crossing and not within two ms of its previous spike. The thresholds are in logit units. A threshold that reproduces a cell's firing on AxoBench input is the one the [evaluation](/evaluation/) fits, at which the predicted spike count on validation traces equals the true count; for the small model and the first three training cells (the NeuronIO cell, `specimen_471129934` and `specimen_485574832`) they are -2.10, -1.50 and -1.35:

```python
import numpy as np
from pathlib import Path
from axobench.metrics import event_count_matched_threshold
from axosim.neuron.data import Traces
from axosim.neuron.evaluate import IGNORED_STEPS, predict

val = Traces(Path("~/.cache/axosim/packed/val").expanduser(), ["specimen_485574832"])
rows = np.arange(50)
scores, _ = predict(model, val, rows, saved["cell_index"]["specimen_485574832"], "cuda")
spikes = int(val.batch(rows).spikes[:, IGNORED_STEPS:].sum())
print(round(event_count_matched_threshold(scores[:, IGNORED_STEPS:], spikes), 2))
```

```text
-1.35
```

With `homeostasis` above zero, every neuron keeps an exponential estimate of its rate with time constant `rate_tau` and moves its threshold each ms by `homeostasis` times the difference between that estimate and `target_rate`, which pulls the rate of every neuron towards the target. With `homeostasis=0` the thresholds stay fixed.

## Read spikes and voltages

After a step, `fired[:count]` lists the spikes of the block as `4 * neuron + ms`, where `ms` is the position within the block, for any block size. `spike` and `voltage` hold the spikes and voltages of the block's last ms, and `voltage_mv()` returns the voltage in mV. Reading `count` on the host synchronizes, so a simulation that runs ahead of the host accumulates on the GPU instead; this records every neuron's spike count:

```python
counts = torch.zeros(n, device="cuda")
slots = torch.arange(population.capacity, device="cuda")

def advance():
    population.step()                                            # block ms, no host synchronization
    counts.index_add_(0, population.fired.long() // 4, (slots < population.count).float())
```

`fired` stores at most `capacity = max(1024, neurons // 32)` spikes per block. `count` may exceed it, and spikes beyond the capacity are neither stored nor routed, so keep the mean rate below `capacity / (neurons * block)` spikes per neuron and ms, which is 7.8 Hz for 4 ms blocks and at least 32,768 neurons.

## Capture a CUDA graph

The step launches two kernels with fixed shapes, so a sequence of steps can be captured once and replayed. Warm up on a side stream first, which compiles the kernels:

```python
stream = torch.cuda.Stream()
stream.wait_stream(torch.cuda.current_stream())
with torch.cuda.stream(stream):
    for _ in range(3):
        advance()
torch.cuda.current_stream().wait_stream(stream)

graph = torch.cuda.CUDAGraph()
with torch.cuda.graph(graph):
    for _ in range(25):                                          # 100 ms per replay
        advance()

for second in range(1, 6):
    counts.zero_()
    for _ in range(10):                                          # one second
        graph.replay()
    print(f"second {second}: {counts.mean().item():.2f} Hz, mean threshold {population.threshold.mean().item():.2f}")
```

```text
second 1: 0.69 Hz, mean threshold -5.60
second 2: 5.52 Hz, mean threshold -5.29
second 3: 1.90 Hz, mean threshold -5.03
second 4: 3.85 Hz, mean threshold -6.47
second 5: 3.98 Hz, mean threshold -6.55
```

The rate approaches the 4 Hz target within a few seconds, with a slow oscillation, while homeostasis lowers the thresholds far below the calibrated values: homogeneous Poisson input at AxoBench's mean rates is weaker than AxoBench's own inputs, whose rates are modulated. The numbers vary slightly from run to run, because the router adds contact rows with atomic operations in no fixed order.

`population.reset()` clears the neuron states, pending contact events and clock and sets the rate estimates back to the target rate, while the current thresholds and the drive stay.

## Throughput

| Neurons | Contacts per neuron | Drive as `extra` | Drive from `set_drive` |
| ---: | ---: | ---: | ---: |
| 99,856 | 2,500 | 0.164 (6.1× faster than real time) | 0.179 |
| 524,176 | 2,500 | 0.933 | 1.03 |
| 1,048,576 | 500 | 0.965 | 1.13 |

ms of computation per simulated ms on an RTX 5090 with the small model, 4 ms blocks and homeostatic thresholds, as replays of a captured graph. In the first column, PyTorch operations inside the captured graph draw the drive and pass it to `step` as `extra`; in the second, the neuron kernel draws it from the distributions given to `set_drive`. At these sizes the `extra` path is the faster one, by about 10%.

## Common errors

<p class="error-callout"><code>AssertionError: neurons must be a square number</code></p>

The sheet is square: use a population of `side * side` neurons.

<p class="error-callout"><code>AssertionError</code> at <code>assert c.core == "gru" and c.layers == 1 and c.site_rank ...</code></p>

The runtime executes the small model only; the medium and large models run in the [reference network](/network/).
