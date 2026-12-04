---
title: "Packed data"
description: "Pack AxoBench v2 into flat event arrays and read windows of it as batches."
section: API reference
apiGroup: Data and evaluation
order: 221
---

AxoBench v2 stores the input of a trace as a dense `(6000, 1278)` int8 array of which about 1% is nonzero. `pack` rewrites a dataset root into flat arrays per split and cell: the channel of every event in time order, the event count up to each ms, the somatic voltage and the spikes. Events are +1 on the 639 excitatory and -1 on the 639 inhibitory channels, so the channel alone identifies an event. `Traces` memory-maps the packed arrays, so several processes share one copy through the page cache, and cuts windows out of them as a `Batch`. The [evaluation guide](/evaluation/#prepare-the-data) shows the commands in order; the examples here read a packed root in `./packed`.

Module `axosim.neuron.data`, revision [`a04fa41`](https://github.com/Axym-Labs/axosim/tree/a04fa41339f35eeea00326ce1b7dd9edf912bfc6).

| Constant | Value | Meaning |
| --- | --- | --- |
| `STEPS` | `6000` | ms per AxoBench trace. |
| `CHANNELS` | `1278` | Input channels per cell: 639 excitatory, then 639 inhibitory. |
| `EXCITATORY` | `639` | Number of excitatory channels; channels from here on are inhibitory. |
| `SPLITS` | `('train', 'val', 'test')` | Dataset splits that `pack` and `pack_fine_voltage` read. |
| `ARRAYS` | `{'channels': np.uint16, 'offsets': np.uint32, 'soma_mv': np.float32, 'spikes': np.uint8}` | Packed arrays and their dtypes. |
| `SUBSTEPS` | `4` | Samples per ms of the 4 kHz voltage. |

## Packed layout

| File | Dtype | Content |
| --- | --- | --- |
| `channels.bin` | uint16 | Channel of every event, traces concatenated, events in time order. |
| `offsets.bin` | uint32 | `(traces, 6001)` events before each ms within the trace. |
| `soma_mv.bin` | float32 | `(traces, 6000)` somatic voltage in mV. |
| `spikes.bin` | uint8 | `(traces, 6000)` spikes, 0 or 1. |
| `starts.npy` | int64 | `(traces + 1,)` first event of each trace in `channels.bin`. |
| `ids.json` | | AxoBench sample id of every trace. |
| `soma_fine.bin` | float16 | `(traces, 6000, 4)` voltage at 4 kHz, written by `pack_fine_voltage`. |

A packed split of AxoBench v2's minimal variant takes about a tenth of the shards' size. `pack` checks that every bin holds at most one event per channel and fewer than 256 events.

<section class="api-symbol" id="api-pack">

## pack

<div class="api-signature">

```python
axosim.neuron.data.pack(
    root: Path,
    out: Path,
    parts: tuple[str, ...] = (*SPLITS, 'ood'),
    workers: int = 12,
) -> None
```

[Source](https://github.com/Axym-Labs/axosim/blob/a04fa41339f35eeea00326ce1b7dd9edf912bfc6/src/axosim/neuron/data.py#L108-L123)

</div>

Pack the splits and the out-of-distribution folders of a dataset root.

Writes `<out>/<split>/<cell>/` and, for every condition, `<out>/ood/<condition>/baseline/<cell>/` and `.../intervention/<cell>/` in the [packed layout](#packed-layout), and copies `morphologies.json`. Folders that are complete (`ids.json` written) are skipped, so an interrupted run resumes.

<p class="api-label">Parameters</p>

<dl class="api-parameters">
<dt><code>root</code> <span class="api-type">Path</span></dt>
<dd><span class="api-default">required.</span> Dataset root with the folders that <code>parts</code> names (<code>train</code>, <code>val</code>, <code>test</code>, <code>ood</code>).</dd>
<dt><code>out</code> <span class="api-type">Path</span></dt>
<dd><span class="api-default">required.</span> Output root.</dd>
<dt><code>parts</code> <span class="api-type">tuple[str, ...]</span></dt>
<dd><span class="api-default">default <code>(*SPLITS, 'ood')</code>.</span> Splits to pack, and <code>"ood"</code>.</dd>
<dt><code>workers</code> <span class="api-type">int</span></dt>
<dd><span class="api-default">default <code>12</code>.</span> Worker processes.</dd>
</dl>

</section>

<section class="api-symbol" id="api-pack-fine-voltage">

## pack_fine_voltage

<div class="api-signature">

```python
axosim.neuron.data.pack_fine_voltage(
    root: Path,
    out: Path,
    splits: tuple[str, ...] = SPLITS,
    workers: int = 12,
) -> None
```

[Source](https://github.com/Axym-Labs/axosim/blob/a04fa41339f35eeea00326ce1b7dd9edf912bfc6/src/axosim/neuron/data.py#L92-L98)

</div>

Add the 4 kHz somatic voltage to packed splits, as float16 `soma_fine.bin`. Folders that have it are skipped.

<p class="api-label">Parameters</p>

<dl class="api-parameters">
<dt><code>root</code> <span class="api-type">Path</span></dt>
<dd><span class="api-default">required.</span> Dataset root.</dd>
<dt><code>out</code> <span class="api-type">Path</span></dt>
<dd><span class="api-default">required.</span> Packed root.</dd>
<dt><code>splits</code> <span class="api-type">tuple[str, ...]</span></dt>
<dd><span class="api-default">default <code>SPLITS</code>.</span> Splits to extend.</dd>
<dt><code>workers</code> <span class="api-type">int</span></dt>
<dd><span class="api-default">default <code>12</code>.</span> Worker processes.</dd>
</dl>

</section>

<section class="api-symbol" id="api-batch">

## Batch

<div class="api-signature">

```python
axosim.neuron.data.Batch(
    channels: torch.Tensor,
    counts: torch.Tensor,
    soma_mv: torch.Tensor,
    spikes: torch.Tensor,
    cell: torch.Tensor,
    soma_fine: torch.Tensor | None = None,
    states: torch.Tensor | None = None,
)
```

[Source](https://github.com/Axym-Labs/axosim/blob/a04fa41339f35eeea00326ce1b7dd9edf912bfc6/src/axosim/neuron/data.py#L126-L161)

</div>

A batch of windows whose input events are stored once, ordered by window and ms. `Neuron.forward` accepts it directly and sums one site row per event.

<p class="api-label">Parameters</p>

<dl class="api-parameters">
<dt><code>channels</code> <span class="api-type">torch.Tensor</span></dt>
<dd><span class="api-default">required.</span> <code>(events,)</code> int16 channel of every event.</dd>
<dt><code>counts</code> <span class="api-type">torch.Tensor</span></dt>
<dd><span class="api-default">required.</span> <code>(batch, steps)</code> uint8 number of events in each ms.</dd>
<dt><code>soma_mv</code> <span class="api-type">torch.Tensor</span></dt>
<dd><span class="api-default">required.</span> <code>(batch, steps)</code> float32 somatic voltage in mV.</dd>
<dt><code>spikes</code> <span class="api-type">torch.Tensor</span></dt>
<dd><span class="api-default">required.</span> <code>(batch, steps)</code> uint8 spikes, 0 or 1.</dd>
<dt><code>cell</code> <span class="api-type">torch.Tensor</span></dt>
<dd><span class="api-default">required.</span> <code>(batch,)</code> int64 index into <code>Traces.cells</code>.</dd>
<dt><code>soma_fine</code> <span class="api-type">torch.Tensor | None</span></dt>
<dd><span class="api-default">default <code>None</code>.</span> <code>(batch, steps, 4)</code> float16 voltage at t, t + 0.25, t + 0.5 and t + 0.75 ms, when read with <code>fine_voltage</code>.</dd>
<dt><code>states</code> <span class="api-type">torch.Tensor | None</span></dt>
<dd><span class="api-default">default <code>None</code>.</span> <code>(batch, steps, variables)</code> float32 standardized internal states of the detailed model, when read with <code>states</code>.</dd>
</dl>

<p class="api-label">Example</p>

```python
import torch
from axosim.neuron.data import Batch

# one window of 3 ms: channel 5 in ms 0, channels 700 and 9 in ms 2
batch = Batch(channels=torch.tensor([5, 700, 9], dtype=torch.int16), counts=torch.tensor([[1, 0, 2]], dtype=torch.uint8),
              soma_mv=torch.zeros(1, 3), spikes=torch.zeros(1, 3, dtype=torch.uint8), cell=torch.tensor([0]))
dense = batch.dense_input()
print(dense.shape, dense[0, 0, 5].item(), dense[0, 2, 700].item())
```

```text
torch.Size([1, 3, 1278]) 1.0 -1.0
```

<section class="api-method" id="api-batch-to">

### Batch.to

<div class="api-signature">

```python
Batch.to(device: torch.device | str) -> 'Batch'
```

[Source](https://github.com/Axym-Labs/axosim/blob/a04fa41339f35eeea00326ce1b7dd9edf912bfc6/src/axosim/neuron/data.py#L138-L140)

</div>

The batch on another device (non-blocking copies).

<p class="api-label">Parameters</p>

<dl class="api-parameters">
<dt><code>device</code> <span class="api-type">torch.device | str</span></dt>
<dd><span class="api-default">required.</span> Target device.</dd>
</dl>

<p class="api-label">Returns</p>

<dl class="api-parameters">
<dt><code>batch</code> <span class="api-type">Batch</span></dt>
<dd></dd>
</dl>

</section>

<section class="api-method" id="api-batch-cat">

### Batch.cat

<div class="api-signature">

```python
@staticmethod
Batch.cat(first: 'Batch', second: 'Batch') -> 'Batch'
```

[Source](https://github.com/Axym-Labs/axosim/blob/a04fa41339f35eeea00326ce1b7dd9edf912bfc6/src/axosim/neuron/data.py#L142-L153)

</div>

The windows of two batches (a static method).

<p class="api-label">Parameters</p>

<dl class="api-parameters">
<dt><code>first</code> <span class="api-type">'Batch'</span></dt>
<dd><span class="api-default">required.</span> First batch.</dd>
<dt><code>second</code> <span class="api-type">'Batch'</span></dt>
<dd><span class="api-default">required.</span> Second batch.</dd>
</dl>

<p class="api-label">Returns</p>

<dl class="api-parameters">
<dt><code>batch</code> <span class="api-type">Batch</span></dt>
<dd></dd>
</dl>

</section>

<section class="api-method" id="api-batch-dense-input">

### Batch.dense_input

<div class="api-signature">

```python
Batch.dense_input() -> torch.Tensor
```

[Source](https://github.com/Axym-Labs/axosim/blob/a04fa41339f35eeea00326ce1b7dd9edf912bfc6/src/axosim/neuron/data.py#L155-L161)

</div>

The dense input.

<p class="api-label">Returns</p>

<dl class="api-parameters">
<dt><code>inputs</code> <span class="api-type">Tensor</span></dt>
<dd><code>(batch, steps, 1278)</code> float32, +1 for excitatory and -1 for inhibitory events.</dd>
</dl>

</section>

</section>

<section class="api-symbol" id="api-traces">

## Traces

<div class="api-signature">

```python
axosim.neuron.data.Traces(
    folder: Path | list[Path],
    cells: list[str],
    limit_per_cell: int | None = None,
    fine_voltage: bool = False,
    states: bool = False,
)
```

[Source](https://github.com/Axym-Labs/axosim/blob/a04fa41339f35eeea00326ce1b7dd9edf912bfc6/src/axosim/neuron/data.py#L164-L244)

</div>

Packed traces of some cells, concatenated in cell order.

<p class="api-label">Parameters</p>

<dl class="api-parameters">
<dt><code>folder</code> <span class="api-type">Path | list[Path]</span></dt>
<dd><span class="api-default">required.</span> A packed split folder, such as <code>&lt;out&gt;/val</code>, or several whose traces of a cell are joined.</dd>
<dt><code>cells</code> <span class="api-type">list[str]</span></dt>
<dd><span class="api-default">required.</span> Cell names; cells without a folder contribute no traces.</dd>
<dt><code>limit_per_cell</code> <span class="api-type">int | None</span></dt>
<dd><span class="api-default">default <code>None</code>.</span> Read at most this many traces per cell.</dd>
<dt><code>fine_voltage</code> <span class="api-type">bool</span></dt>
<dd><span class="api-default">default <code>False</code>.</span> Also read the 4 kHz voltage.</dd>
<dt><code>states</code> <span class="api-type">bool</span></dt>
<dd><span class="api-default">default <code>False</code>.</span> Also read the internal states recorded next to a folder (<code>states.bin</code>, names in <code>states.json</code>), standardized per cell and variable; NaN for traces without them.</dd>
</dl>

<p class="api-label">Attributes</p>

<dl class="api-attributes">
<dt><code>cells</code></dt>
<dd>Cell names; <code>Batch.cell</code> indexes this list.</dd>
<dt><code>ids</code></dt>
<dd>AxoBench sample id of every trace (a property).</dd>
<dt><code>cell_of</code></dt>
<dd><code>(traces,)</code> cell index of every trace.</dd>
</dl>

<p class="api-label">Example</p>

```python
from pathlib import Path
import numpy as np
from axosim.neuron.data import Traces

val = Traces(Path("packed/val"), ["specimen_485574832"])
batch = val.batch(np.arange(4), first_step=1000, steps=500)
print(len(val), batch.counts.shape, batch.soma_mv.shape)
```

```text
250 torch.Size([4, 500]) torch.Size([4, 500])
```

<section class="api-method" id="api-traces-batch">

### Traces.batch

<div class="api-signature">

```python
Traces.batch(
    traces: np.ndarray,
    first_step: np.ndarray | int = 0,
    steps: int = STEPS,
) -> Batch
```

[Source](https://github.com/Axym-Labs/axosim/blob/a04fa41339f35eeea00326ce1b7dd9edf912bfc6/src/axosim/neuron/data.py#L217-L244)

</div>

Windows `[first_step, first_step + steps)` of the given traces.

<p class="api-label">Parameters</p>

<dl class="api-parameters">
<dt><code>traces</code> <span class="api-type">np.ndarray</span></dt>
<dd><span class="api-default">required.</span> Indices of the traces.</dd>
<dt><code>first_step</code> <span class="api-type">np.ndarray | int</span></dt>
<dd><span class="api-default">default <code>0</code>.</span> First ms of each window, one for all or one per trace.</dd>
<dt><code>steps</code> <span class="api-type">int</span></dt>
<dd><span class="api-default">default <code>STEPS</code>.</span> Length of the windows in ms.</dd>
</dl>

<p class="api-label">Returns</p>

<dl class="api-parameters">
<dt><code>batch</code> <span class="api-type">Batch</span></dt>
<dd>On the CPU.</dd>
</dl>

</section>

<section class="api-method" id="api-traces-len">

### Traces.__len__

<div class="api-signature">

```python
Traces.__len__() -> int
```

[Source](https://github.com/Axym-Labs/axosim/blob/a04fa41339f35eeea00326ce1b7dd9edf912bfc6/src/axosim/neuron/data.py#L210-L211)

</div>

Number of traces.

<p class="api-label">Returns</p>

<dl class="api-parameters">
<dt><code>count</code> <span class="api-type">int</span></dt>
<dd></dd>
</dl>

</section>

</section>

<section class="api-symbol" id="api-command-line">

## Command line

```bash
python -m axosim.neuron.data --help
```

Pack a dataset root (`pack`), or with `--fine-voltage` add the 4 kHz voltage to packed splits (`pack_fine_voltage`).

<dl class="api-parameters">
<dt><code>root</code></dt>
<dd><span class="api-default">required.</span> AxoBench v2 dataset root, such as <code>~/.cache/axobench/v2/minimal</code>.</dd>
<dt><code>out</code></dt>
<dd><span class="api-default">required.</span> Output root.</dd>
<dt><code>--parts</code></dt>
<dd><span class="api-default">default <code>'train,val,test,ood'</code>.</span> Comma-separated splits to pack, and <code>ood</code> for the out-of-distribution pairs.</dd>
<dt><code>--workers</code></dt>
<dd><span class="api-default">default <code>12</code>.</span> Worker processes.</dd>
<dt><code>--fine-voltage</code></dt>
<dd><span class="api-default">flag.</span> Add the 4 kHz voltage (<code>soma_fine.bin</code>) to the packed splits instead of packing.</dd>
</dl>

</section>
