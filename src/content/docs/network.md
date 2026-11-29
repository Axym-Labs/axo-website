---
title: Reference network
description: A plain PyTorch population with an explicit contact graph that runs any steppable model and records every neuron's input.
section: Guides
order: 50
---

`Network` is the plain PyTorch counterpart of the population runtime. One [`Stepper`](/neurons/#step-one-ms-at-a-time) advances all neurons on the full 1,278-channel input of their cells, and the contacts form an explicit graph, so the network accepts the medium model as well as the small one, any graph you construct, and returns the input of every neuron in every ms. It is the tool for recording the input histories that a neuron receives inside a population; for large populations of the small model, use [`Population`](/populations/).

## Build a graph

`local_graph` places neurons uniformly on a unit torus and gives each `in_degree` contacts, mostly from neighbours within a Gaussian `radius` and a share `long_range` from anywhere, with delays that grow with distance:

```python
import torch
from axosim import Network, PoissonDrive, load_pretrained, local_graph

model, saved = load_pretrained("small", device="cuda")
n = 2000
graph = local_graph(n, in_degree=300, seed=0)
print(graph.neurons, len(graph.target), int(graph.delay.min()), int(graph.delay.max()))
```

```text
2000 596275 1 30
```

The graph stores the contacts grouped by source: `graph.start[s]:graph.start[s + 1]` index the `target`, `site` and `delay` of the contacts of neuron `s`, and `graph.inhibitory` holds each neuron's role. A share `inhibitory_share` of the neurons (20% by default) is inhibitory, and a share `inhibitory_contacts` of every neuron's contacts (44%) comes from them. Self-contacts are dropped, which is why the graph has slightly fewer than `n * in_degree` contacts. Any other connectivity enters as a `Graph` built from the same five tensors.

## Run the network

`Network.step` advances one ms and returns the neuron inputs, the spikes and the voltages in mV. A spike puts an event on the target's channel of every contact of its source after the contact's delay; external events fill the channels that carry no recurrent event in that ms:

```python
cells = torch.tensor([saved["cell_index"][name] for name in saved["cells"]])
cell = cells[torch.randint(0, len(cells), (n,))]
network = Network(model, graph, cell, threshold=torch.full((n,), -1.5), target_rate=4.0, homeostasis=0.002)
drive = PoissonDrive(torch.full((1278,), 0.01), n, scale=1.0)

recorded = []
for t in range(1000):
    events, spikes, voltage = network.step(drive.step())
    recorded.append(events[:10].to_sparse())                     # the input of the first ten neurons
print(events.shape, events.dtype, spikes.shape, voltage.shape)
```

```text
torch.Size([2000, 1278]) torch.int8 torch.Size([2000]) torch.Size([2000])
```

The spike rule, the refractoriness and the homeostatic thresholds are those of the population runtime. Events that reach one channel in the same ms count once, as AxoBench allows one event per channel and ms, so the recorded inputs are valid AxoBench inputs and can be replayed through a detailed simulator of the same cells.

## Drive it with AxoBench statistics

`PoissonDrive` draws Poisson events on every channel at `rates` times `scale`, with a slow log-normal gain per neuron (an Ornstein-Uhlenbeck process in log space with time constant `tau` and standard deviation `spread`), so neurons differ in their drive and the drive varies over hundreds of ms. `channel_rates` returns the mean events per ms of every channel over packed AxoBench training traces, about 14 events per ms over all 1,278 channels:

```python
from pathlib import Path
from axosim.neuron.network import channel_rates

rates = channel_rates(Path("~/.cache/axosim/packed").expanduser(), saved["cells"])  # (1278,) events per ms
drive = PoissonDrive(rates, n, scale=1.5)
```

The packed root comes from [`axosim.neuron.data`](/evaluation/#prepare-the-data) and must include the training split. Homogeneous Poisson input at AxoBench's mean rates is weaker than AxoBench's own inputs, whose rates are modulated, so a scale above 1 brings the network into the range where its neurons fire.
