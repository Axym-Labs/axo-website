---
title: "Reference network"
description: "Network, Graph, local_graph, PoissonDrive and channel_rates."
section: API reference
apiGroup: Populations
order: 212
---

A plain PyTorch population at 1 ms with an explicit contact graph. One `Stepper` advances all neurons on the full 1,278-channel input of their cells, so the network accepts any model that `Stepper` accepts and returns each neuron's input of every ms. Its pending events take `(max delay + 1) * neurons * 1278` bytes, 160 MB for 4,000 neurons with delays up to 30 ms. The [network guide](/network/) shows a run.

Module `axosim.neuron.network`, revision [`a04fa41`](https://github.com/Axym-Labs/axosim/tree/a04fa41339f35eeea00326ce1b7dd9edf912bfc6).

| Constant | Value | Meaning |
| --- | --- | --- |
| `SITES` | `CHANNELS // 2` | Synaptic sites per cell. |

<section class="api-symbol" id="api-graph">

## Graph

<div class="api-signature">

```python
axosim.neuron.network.Graph(
    start: torch.Tensor,
    target: torch.Tensor,
    site: torch.Tensor,
    delay: torch.Tensor,
    inhibitory: torch.Tensor,
)
```

[Source](https://github.com/Axym-Labs/axosim/blob/a04fa41339f35eeea00326ce1b7dd9edf912bfc6/src/axosim/neuron/network.py#L25-L37)

</div>

Contacts grouped by source: `start[s]:start[s + 1]` index the `target`, `site` and `delay` of the contacts of neuron `s`.

<p class="api-label">Parameters</p>

<dl class="api-parameters">
<dt><code>start</code> <span class="api-type">torch.Tensor</span></dt>
<dd><span class="api-default">required.</span> <code>(neurons + 1,)</code> int64 offsets of each source's contacts.</dd>
<dt><code>target</code> <span class="api-type">torch.Tensor</span></dt>
<dd><span class="api-default">required.</span> <code>(contacts,)</code> int64 target neuron of each contact.</dd>
<dt><code>site</code> <span class="api-type">torch.Tensor</span></dt>
<dd><span class="api-default">required.</span> <code>(contacts,)</code> int64 synaptic site (0 to 638) of each contact.</dd>
<dt><code>delay</code> <span class="api-type">torch.Tensor</span></dt>
<dd><span class="api-default">required.</span> <code>(contacts,)</code> int64 delay in ms of each contact, at least 1.</dd>
<dt><code>inhibitory</code> <span class="api-type">torch.Tensor</span></dt>
<dd><span class="api-default">required.</span> <code>(neurons,)</code> bool, the role of each neuron as a source.</dd>
</dl>

<p class="api-label">Attributes</p>

<dl class="api-attributes">
<dt><code>neurons</code></dt>
<dd>Number of neurons (a property).</dd>
</dl>

<p class="api-label">Example</p>

```python
import torch
from axosim import Graph

# neuron 0 contacts neuron 1 (site 7, 3 ms) and neuron 2 (site 12, 5 ms); neuron 1 contacts neuron 0
graph = Graph(start=torch.tensor([0, 2, 3, 3]), target=torch.tensor([1, 2, 0]), site=torch.tensor([7, 12, 300]),
              delay=torch.tensor([3, 5, 2]), inhibitory=torch.tensor([False, True, False]))
print(graph.neurons)
```

```text
3
```

</section>

<section class="api-symbol" id="api-local-graph">

## local_graph

<div class="api-signature">

```python
axosim.neuron.network.local_graph(
    neurons: int,
    in_degree: int,
    inhibitory_share: float = 0.2,
    inhibitory_contacts: float = 0.44,
    radius: float = 0.1,
    long_range: float = 0.1,
    min_delay: int = 1,
    delay_per_unit: float = 40.0,
    max_delay: int = 30,
    seed: int = 0,
) -> Graph
```

[Source](https://github.com/Axym-Labs/axosim/blob/a04fa41339f35eeea00326ce1b7dd9edf912bfc6/src/axosim/neuron/network.py#L40-L80)

</div>

A local graph on the unit torus with distance-dependent delays.

Neurons get uniform positions. Each neuron receives `in_degree` contacts: a share `inhibitory_contacts` from inhibitory neurons, a share `1 - long_range` from neurons near a Gaussian offset of standard deviation `radius` around it, the rest from anywhere. Self-contacts are dropped. The delay of a contact is `min_delay + delay_per_unit * distance` plus an exponential jitter of mean 1 ms, rounded and clipped to `[min_delay, max_delay]`; sites are uniform. The graph is built with NumPy on the CPU.

<p class="api-label">Parameters</p>

<dl class="api-parameters">
<dt><code>neurons</code> <span class="api-type">int</span></dt>
<dd><span class="api-default">required.</span> Number of neurons.</dd>
<dt><code>in_degree</code> <span class="api-type">int</span></dt>
<dd><span class="api-default">required.</span> Contacts received by each neuron, before self-contacts are dropped.</dd>
<dt><code>inhibitory_share</code> <span class="api-type">float</span></dt>
<dd><span class="api-default">default <code>0.2</code>.</span> Share of inhibitory neurons.</dd>
<dt><code>inhibitory_contacts</code> <span class="api-type">float</span></dt>
<dd><span class="api-default">default <code>0.44</code>.</span> Share of each neuron's contacts that come from inhibitory neurons.</dd>
<dt><code>radius</code> <span class="api-type">float</span></dt>
<dd><span class="api-default">default <code>0.1</code>.</span> Standard deviation of the local offsets, in units of the torus side.</dd>
<dt><code>long_range</code> <span class="api-type">float</span></dt>
<dd><span class="api-default">default <code>0.1</code>.</span> Share of contacts from uniformly drawn sources.</dd>
<dt><code>min_delay</code> <span class="api-type">int</span></dt>
<dd><span class="api-default">default <code>1</code>.</span> Shortest delay in ms.</dd>
<dt><code>delay_per_unit</code> <span class="api-type">float</span></dt>
<dd><span class="api-default">default <code>40.0</code>.</span> Delay in ms per unit distance.</dd>
<dt><code>max_delay</code> <span class="api-type">int</span></dt>
<dd><span class="api-default">default <code>30</code>.</span> Longest delay in ms.</dd>
<dt><code>seed</code> <span class="api-type">int</span></dt>
<dd><span class="api-default">default <code>0</code>.</span> Seed of the NumPy generator; the same seed gives the same graph.</dd>
</dl>

<p class="api-label">Returns</p>

<dl class="api-parameters">
<dt><code>graph</code> <span class="api-type">Graph</span></dt>
<dd>Contacts on the CPU.</dd>
</dl>

<p class="api-label">Example</p>

```python
from axosim import local_graph

graph = local_graph(1000, in_degree=100, seed=0)
print(graph.neurons, len(graph.target), int(graph.delay.min()), int(graph.delay.max()))
```

```text
1000 98887 1 30
```

</section>

<section class="api-symbol" id="api-network">

## Network

<div class="api-signature">

```python
axosim.neuron.network.Network(
    model,
    graph: Graph,
    cell: torch.Tensor,
    threshold: torch.Tensor,
    device: str = 'cuda',
    target_rate: float = 0.0,
    homeostasis: float = 0.0,
    rate_tau: float = 500.0,
)
```

[Source](https://github.com/Axym-Labs/axosim/blob/a04fa41339f35eeea00326ce1b7dd9edf912bfc6/src/axosim/neuron/network.py#L83-L129)

</div>

A connected population of `Stepper` neurons with explicit contacts.

A neuron fires when its spike logit crosses its threshold from below, at most once per crossing and not within two ms of its last spike. Each spike puts an event on the target's channel of every contact (the site's excitatory or inhibitory channel by the source's role) after the contact's delay; events that reach one channel in the same ms count once, as in AxoBench.

<p class="api-label">Parameters</p>

<dl class="api-parameters">
<dt><code>model</code></dt>
<dd><span class="api-default">required.</span> Trained model; it is moved to <code>device</code> and put in evaluation mode, in place.</dd>
<dt><code>graph</code> <span class="api-type">Graph</span></dt>
<dd><span class="api-default">required.</span> Contacts.</dd>
<dt><code>cell</code> <span class="api-type">torch.Tensor</span></dt>
<dd><span class="api-default">required.</span> <code>(neurons,)</code> int64 model cell index of each neuron.</dd>
<dt><code>threshold</code> <span class="api-type">torch.Tensor</span></dt>
<dd><span class="api-default">required.</span> <code>(neurons,)</code> float32 initial spike thresholds in logit units.</dd>
<dt><code>device</code> <span class="api-type">str</span></dt>
<dd><span class="api-default">default <code>'cuda'</code>.</span> Device of the network.</dd>
<dt><code>target_rate</code> <span class="api-type">float</span></dt>
<dd><span class="api-default">default <code>0.0</code>.</span> Rate in Hz that the homeostatic thresholds aim for; also the initial rate estimate.</dd>
<dt><code>homeostasis</code> <span class="api-type">float</span></dt>
<dd><span class="api-default">default <code>0.0</code>.</span> Threshold change per ms per Hz of rate error; 0 keeps the thresholds fixed.</dd>
<dt><code>rate_tau</code> <span class="api-type">float</span></dt>
<dd><span class="api-default">default <code>500.0</code>.</span> Time constant in ms of each neuron's rate estimate.</dd>
</dl>

<p class="api-label">Attributes</p>

<dl class="api-attributes">
<dt><code>threshold</code></dt>
<dd><code>(neurons,)</code> current thresholds.</dd>
<dt><code>rate</code></dt>
<dd><code>(neurons,)</code> rate estimates in Hz.</dd>
<dt><code>t</code></dt>
<dd>Simulated time in ms (a Python int).</dd>
<dt><code>graph</code></dt>
<dd>The contacts on <code>device</code>.</dd>
<dt><code>stepper</code></dt>
<dd>The <code>Stepper</code>.</dd>
</dl>

<p class="api-label">Example</p>

```python
import torch
from axosim import ModelConfig, Network, Neuron, local_graph

model = Neuron(ModelConfig(width=16), torch.randn(3, 5))
network = Network(model, local_graph(100, 20, seed=0), torch.randint(0, 3, (100,)), torch.zeros(100), device="cpu")
events, spikes, voltage = network.step()
print(events.shape, spikes.dtype, voltage.shape)
```

```text
torch.Size([100, 1278]) torch.bool torch.Size([100])
```

<section class="api-method" id="api-network-step">

### Network.step

<div class="api-signature">

```python
Network.step(
    external: torch.Tensor | None = None,
) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]
```

[Source](https://github.com/Axym-Labs/axosim/blob/a04fa41339f35eeea00326ce1b7dd9edf912bfc6/src/axosim/neuron/network.py#L104-L129)

</div>

Advance one ms, without gradients.

<p class="api-label">Parameters</p>

<dl class="api-parameters">
<dt><code>external</code> <span class="api-type">torch.Tensor | None</span></dt>
<dd><span class="api-default">default <code>None</code>.</span> Optional <code>(neurons, 1278)</code> int8 external events (+1, -1 or 0); they fill the channels that carry no recurrent event in this ms.</dd>
</dl>

<p class="api-label">Returns</p>

<dl class="api-parameters">
<dt><code>events, spikes, voltage</code> <span class="api-type">tuple[Tensor, Tensor, Tensor]</span></dt>
<dd>The <code>(neurons, 1278)</code> int8 input of the ms, the <code>(neurons,)</code> bool spikes and the <code>(neurons,)</code> float32 voltages in mV.</dd>
</dl>

</section>

</section>

<section class="api-symbol" id="api-poissondrive">

## PoissonDrive

<div class="api-signature">

```python
axosim.neuron.network.PoissonDrive(
    rates: torch.Tensor,
    neurons: int,
    scale: float,
    spread: float = 0.5,
    tau: float = 200.0,
    device: str = 'cuda',
    seed: int = 0,
)
```

[Source](https://github.com/Axym-Labs/axosim/blob/a04fa41339f35eeea00326ce1b7dd9edf912bfc6/src/axosim/neuron/network.py#L132-L149)

</div>

External events: Poisson on every channel, modulated per neuron by a slow log-normal gain.

The log gain of each neuron follows an Ornstein-Uhlenbeck process with time constant `tau` and stationary standard deviation `spread`; a channel fires in a ms with probability `rate * scale * exp(log_gain)`.

<p class="api-label">Parameters</p>

<dl class="api-parameters">
<dt><code>rates</code> <span class="api-type">torch.Tensor</span></dt>
<dd><span class="api-default">required.</span> <code>(1278,)</code> events per ms of each channel, for instance from <code>channel_rates</code>.</dd>
<dt><code>neurons</code> <span class="api-type">int</span></dt>
<dd><span class="api-default">required.</span> Number of neurons.</dd>
<dt><code>scale</code> <span class="api-type">float</span></dt>
<dd><span class="api-default">required.</span> Factor on all rates.</dd>
<dt><code>spread</code> <span class="api-type">float</span></dt>
<dd><span class="api-default">default <code>0.5</code>.</span> Standard deviation of the log gain.</dd>
<dt><code>tau</code> <span class="api-type">float</span></dt>
<dd><span class="api-default">default <code>200.0</code>.</span> Time constant of the log gain in ms.</dd>
<dt><code>device</code> <span class="api-type">str</span></dt>
<dd><span class="api-default">default <code>'cuda'</code>.</span> Device of the generated events.</dd>
<dt><code>seed</code> <span class="api-type">int</span></dt>
<dd><span class="api-default">default <code>0</code>.</span> Seed of the generator.</dd>
</dl>

<p class="api-label">Example</p>

```python
import torch
from axosim import PoissonDrive

drive = PoissonDrive(torch.full((1278,), 0.01), neurons=100, scale=1.0, device="cpu")
events = drive.step()
print(events.shape, events.dtype, int(events.min()), int(events.max()))
```

```text
torch.Size([100, 1278]) torch.int8 -1 1
```

<section class="api-method" id="api-poissondrive-step">

### PoissonDrive.step

<div class="api-signature">

```python
PoissonDrive.step() -> torch.Tensor
```

[Source](https://github.com/Axym-Labs/axosim/blob/a04fa41339f35eeea00326ce1b7dd9edf912bfc6/src/axosim/neuron/network.py#L145-L149)

</div>

Events of one ms.

<p class="api-label">Returns</p>

<dl class="api-parameters">
<dt><code>events</code> <span class="api-type">Tensor</span></dt>
<dd><code>(neurons, 1278)</code> int8, +1 on excitatory and -1 on inhibitory channels.</dd>
</dl>

</section>

</section>

<section class="api-symbol" id="api-channel-rates">

## channel_rates

<div class="api-signature">

```python
axosim.neuron.network.channel_rates(
    data,
    cells: list[str],
    traces_per_cell: int = 200,
) -> torch.Tensor
```

[Source](https://github.com/Axym-Labs/axosim/blob/a04fa41339f35eeea00326ce1b7dd9edf912bfc6/src/axosim/neuron/network.py#L152-L159)

</div>

Mean events per ms of every channel over packed AxoBench training traces.

<p class="api-label">Parameters</p>

<dl class="api-parameters">
<dt><code>data</code></dt>
<dd><span class="api-default">required.</span> Packed dataset root (a <code>Path</code>); its <code>train</code> split is read.</dd>
<dt><code>cells</code> <span class="api-type">list[str]</span></dt>
<dd><span class="api-default">required.</span> Cells whose traces are averaged.</dd>
<dt><code>traces_per_cell</code> <span class="api-type">int</span></dt>
<dd><span class="api-default">default <code>200</code>.</span> Traces read per cell.</dd>
</dl>

<p class="api-label">Returns</p>

<dl class="api-parameters">
<dt><code>rates</code> <span class="api-type">Tensor</span></dt>
<dd><code>(1278,)</code> float32 events per ms; about 14 per ms in total over AxoBench's training cells.</dd>
</dl>

</section>
