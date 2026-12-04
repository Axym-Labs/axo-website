---
title: "Population runtime"
description: "Population: the fused GPU runtime for connected populations of the small model."
section: API reference
apiGroup: Populations
order: 211
---

`Population` advances every neuron of a population in one Triton kernel per block of 1, 2 or 4 ms, with the neuron state in registers, then routes the spikes of the block over procedural contacts in a second kernel. A step needs no host synchronization and can be captured in a CUDA graph. The [population guide](/populations/) describes the contact model and shows a complete run.

Module `axosim.neuron.runtime`, revision [`a04fa41`](https://github.com/Axym-Labs/axosim/tree/a04fa41339f35eeea00326ce1b7dd9edf912bfc6).

| Constant | Value | Meaning |
| --- | --- | --- |
| `SITES` | `639` | Synaptic sites per cell; channels `c` and `c + 639` are the excitatory and inhibitory channel of site `c`. |

## Memory

The runtime holds, per neuron, the pending input of `slots` ms of `site_rank` float32 values (`slots` is `max_delay + 1` rounded up to a power of two, 32 by default), the filter traces (`synaptic_filters * filter_width` float32), the GRU state (`width` float32) and a few scalars: about 2.5 KB per neuron for the small model, 2.6 GB for 1,048,576 neurons. Contacts take no memory.

<section class="api-symbol" id="api-population">

## Population

<div class="api-signature">

```python
axosim.neuron.runtime.Population(
    model,
    cell: torch.Tensor,
    threshold: torch.Tensor,
    inhibitory: torch.Tensor,
    in_degree: int = 1000,
    inhibitory_contacts: float = 0.44,
    sigma: float = 20.0,
    delay_per_cell: float = 0.25,
    max_delay: int = 31,
    seed: int = 0,
    block_rows: int = 64,
    target_rate: float = 0.0,
    homeostasis: float = 0.0,
    rate_tau: float = 500.0,
    block: int = 1,
)
```

[Source](https://github.com/Axym-Labs/axosim/blob/a04fa41339f35eeea00326ce1b7dd9edf912bfc6/src/axosim/neuron/runtime.py#L162-L262)

</div>

A population of one trained small model on a periodic square sheet, one neuron per grid point (neuron `i` at column `i % side`, row `i // side`).

The model needs one GRU block, `site_rank > 0`, synaptic filter banks with `filter_width > 0`, `readout_input=True`, no input MLP and `patch=1`, which is the small model; other configurations raise `AssertionError`. The runtime needs a CUDA GPU and Triton. Weights are cast to float16 for the matrix products; states, traces, inputs and thresholds stay float32.

<p class="api-label">Parameters</p>

<dl class="api-parameters">
<dt><code>model</code></dt>
<dd><span class="api-default">required.</span> Trained small model; its weights are copied at construction.</dd>
<dt><code>cell</code> <span class="api-type">torch.Tensor</span></dt>
<dd><span class="api-default">required.</span> <code>(neurons,)</code> integer model cell index of each neuron. The number of neurons must be a square.</dd>
<dt><code>threshold</code> <span class="api-type">torch.Tensor</span></dt>
<dd><span class="api-default">required.</span> <code>(neurons,)</code> initial spike threshold of each neuron, in logit units.</dd>
<dt><code>inhibitory</code> <span class="api-type">torch.Tensor</span></dt>
<dd><span class="api-default">required.</span> <code>(neurons,)</code> bool, the role of each neuron as a source. Its contacts arrive on the inhibitory channel of their site.</dd>
<dt><code>in_degree</code> <span class="api-type">int</span></dt>
<dd><span class="api-default">default <code>1000</code>.</span> Mean number of contacts each neuron receives.</dd>
<dt><code>inhibitory_contacts</code> <span class="api-type">float</span></dt>
<dd><span class="api-default">default <code>0.44</code>.</span> Share of the received contacts that come from inhibitory neurons (0.44 is the share of inhibitory events in AxoBench's inputs). With <code>share</code> the fraction of inhibitory neurons, <code>k_inh = round(in_degree * inhibitory_contacts / share)</code> and <code>k_exc = round(in_degree * (1 - inhibitory_contacts) / (1 - share))</code>.</dd>
<dt><code>sigma</code> <span class="api-type">float</span></dt>
<dd><span class="api-default">default <code>20.0</code>.</span> Standard deviation, in grid spacings, of the Gaussian offset from a source to each of its targets.</dd>
<dt><code>delay_per_cell</code> <span class="api-type">float</span></dt>
<dd><span class="api-default">default <code>0.25</code>.</span> Delay in ms per grid spacing of distance.</dd>
<dt><code>max_delay</code> <span class="api-type">int</span></dt>
<dd><span class="api-default">default <code>31</code>.</span> Longest delay in ms; sets the ring of pending inputs.</dd>
<dt><code>seed</code> <span class="api-type">int</span></dt>
<dd><span class="api-default">default <code>0</code>.</span> Seed of the contacts and of the in-kernel drive.</dd>
<dt><code>block_rows</code> <span class="api-type">int</span></dt>
<dd><span class="api-default">default <code>64</code>.</span> Neurons per program of the neuron kernel.</dd>
<dt><code>target_rate</code> <span class="api-type">float</span></dt>
<dd><span class="api-default">default <code>0.0</code>.</span> Rate in Hz that the homeostatic thresholds aim for; also the initial rate estimate.</dd>
<dt><code>homeostasis</code> <span class="api-type">float</span></dt>
<dd><span class="api-default">default <code>0.0</code>.</span> Threshold change per ms per Hz of rate error; 0 keeps the thresholds fixed.</dd>
<dt><code>rate_tau</code> <span class="api-type">float</span></dt>
<dd><span class="api-default">default <code>500.0</code>.</span> Time constant in ms of each neuron's rate estimate.</dd>
<dt><code>block</code> <span class="api-type">int</span></dt>
<dd><span class="api-default">default <code>1</code>.</span> ms per neuron-kernel launch: 1, 2 or 4. Every delay is at least <code>block</code> ms.</dd>
</dl>

<p class="api-label">Attributes</p>

<dl class="api-attributes">
<dt><code>n</code></dt>
<dd>Number of neurons.</dd>
<dt><code>side</code></dt>
<dd>Side of the sheet, <code>sqrt(n)</code>.</dd>
<dt><code>k_exc</code></dt>
<dd>Contacts made by each excitatory neuron.</dd>
<dt><code>k_inh</code></dt>
<dd>Contacts made by each inhibitory neuron.</dd>
<dt><code>table</code></dt>
<dd><code>(cells, 1278, site_rank)</code> float32 signed site rows of every cell: what one event on a channel adds to the input of a neuron of that cell.</dd>
<dt><code>threshold</code></dt>
<dd><code>(neurons,)</code> float32 current thresholds, changed by homeostasis.</dd>
<dt><code>rate</code></dt>
<dd><code>(neurons,)</code> float32 rate estimates in Hz.</dd>
<dt><code>spike</code></dt>
<dd><code>(neurons,)</code> int8 spikes of the last ms of the latest block.</dd>
<dt><code>voltage</code></dt>
<dd><code>(neurons,)</code> float32 voltages in model units at the last ms of the latest block.</dd>
<dt><code>fired</code></dt>
<dd><code>(capacity,)</code> int32 spikes of the latest block, <code>4 * neuron + ms</code>.</dd>
<dt><code>count</code></dt>
<dd><code>(1,)</code> int32 number of spikes in the latest block. It may exceed <code>capacity</code>; spikes beyond it are neither stored nor routed.</dd>
<dt><code>capacity</code></dt>
<dd>Spikes stored per block, <code>max(1024, n // 32)</code>.</dd>
<dt><code>t</code></dt>
<dd><code>(1,)</code> int64 simulated time in ms.</dd>
<dt><code>slots</code></dt>
<dd>Length of the ring of pending inputs in ms.</dd>
</dl>

<p class="api-label">Example</p>

```python
import torch
from axosim import Population, load_pretrained

model, saved = load_pretrained("small", device="cuda")
n = 64 * 64
cell = torch.full((n,), saved["cell_index"]["specimen_485574832"])
population = Population(model, cell, torch.full((n,), -1.5), torch.rand(n) < 0.2, in_degree=500, block=4)
extra = torch.zeros(4, n, 16, device="cuda")
extra[:, :100] = 2 * population.table[cell[0], :639].sum(0)        # strong input to 100 neurons
population.step(extra)
print(int(population.t), population.voltage_mv().shape, population.fired.dtype)
```

```text
4 torch.Size([4096]) torch.int32
```

<section class="api-method" id="api-population-step">

### Population.step

<div class="api-signature">

```python
Population.step(extra: torch.Tensor | None = None) -> None
```

[Source](https://github.com/Axym-Labs/axosim/blob/a04fa41339f35eeea00326ce1b7dd9edf912bfc6/src/axosim/neuron/runtime.py#L240-L259)

</div>

Advance `block` ms.

Afterwards `fired[:count]` holds `4 * neuron + ms` (the ms within the block) of every spike of the block. The call launches two kernels and does not synchronize with the host, so it can be captured in a CUDA graph (warm up outside the capture so that Triton compiles first).

<p class="api-label">Parameters</p>

<dl class="api-parameters">
<dt><code>extra</code> <span class="api-type">torch.Tensor | None</span></dt>
<dd><span class="api-default">default <code>None</code>.</span> Optional external input, <code>(block, neurons, site_rank)</code> float32 sums of signed site rows (rows of <code>table</code> for each neuron's cell), added to the input of each ms of the block. Keep the same tensor when capturing.</dd>
</dl>

</section>

<section class="api-method" id="api-population-set-drive">

### Population.set_drive

<div class="api-signature">

```python
Population.set_drive(mean: torch.Tensor, chol: torch.Tensor) -> None
```

[Source](https://github.com/Axym-Labs/axosim/blob/a04fa41339f35eeea00326ce1b7dd9edf912bfc6/src/axosim/neuron/runtime.py#L219-L222)

</div>

Generate external drive inside the neuron kernel.

Every ms, each neuron of cell `k` receives `mean[k] + chol[k] @ z` with standard normal `z`, a Gaussian with the mean and covariance of the site-row input of its cell; the [population guide](/populations/#drive-the-population) derives both from Poisson rates. The random numbers depend on `seed`, the ms and the neuron. Both tensors are indexed by model cell index, so they need a row for every index that `cell` uses.

<p class="api-label">Parameters</p>

<dl class="api-parameters">
<dt><code>mean</code> <span class="api-type">torch.Tensor</span></dt>
<dd><span class="api-default">required.</span> <code>(cells, site_rank)</code> mean site-row input per ms of each model cell.</dd>
<dt><code>chol</code> <span class="api-type">torch.Tensor</span></dt>
<dd><span class="api-default">required.</span> <code>(cells, site_rank, site_rank)</code> lower Cholesky factor of its covariance.</dd>
</dl>

</section>

<section class="api-method" id="api-population-reset">

### Population.reset

<div class="api-signature">

```python
Population.reset() -> None
```

[Source](https://github.com/Axym-Labs/axosim/blob/a04fa41339f35eeea00326ce1b7dd9edf912bfc6/src/axosim/neuron/runtime.py#L224-L238)

</div>

Clear the neuron states, pending contact events and clock, and set the rate estimates to `target_rate`. The current thresholds and the drive are kept.

</section>

<section class="api-method" id="api-population-voltage-mv">

### Population.voltage_mv

<div class="api-signature">

```python
Population.voltage_mv() -> torch.Tensor
```

[Source](https://github.com/Axym-Labs/axosim/blob/a04fa41339f35eeea00326ce1b7dd9edf912bfc6/src/axosim/neuron/runtime.py#L261-L262)

</div>

Voltage in mV at the last ms of the latest block.

<p class="api-label">Returns</p>

<dl class="api-parameters">
<dt><code>voltage</code> <span class="api-type">Tensor</span></dt>
<dd><code>(neurons,)</code> float32.</dd>
</dl>

</section>

</section>
