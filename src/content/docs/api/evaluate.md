---
title: "Evaluation"
description: "Score a model with the AxoBench metric set: Mean F1, event error and subthreshold error."
section: API reference
apiGroup: Data and evaluation
order: 222
---

The evaluation reads packed AxoBench v2 data and applies AxoBench's `metric_set` per cell, with the spike threshold of each cell fitted to its spike count on validation traces. It needs AxoBench with `axobench.metrics.metric_set` (the `main` branch). The [evaluation guide](/evaluation/) defines the metrics and shows the commands.

Module `axosim.neuron.evaluate`, revision [`76b4a8c`](https://github.com/Axym-Labs/axosim/tree/76b4a8ca17d14f21a6b86c417bee2c31430e32af).

| Constant | Value | Meaning |
| --- | --- | --- |
| `IGNORED_STEPS` | `500` | ms at the start of every trace that no metric counts. |
| `METRICS` | `('mean_f1', 'event_error_mv', 'subthreshold_error_mv')` | Keys of the reported metrics. |
| `DEFAULT_DATA` | `'~/.cache/axosim/packed'` | Packed root that the command line reads when `$AXOSIM_DATA` is not set. |
| `OWN_SPIKES` | `{}` | Closed-loop thresholds per model cell index; when set, `predict` runs spike-feedback models on their own spikes. `evaluate(own_spikes=True)` fills it. |

<section class="api-symbol" id="api-evaluate">

## evaluate

<div class="api-signature">

```python
axosim.neuron.evaluate.evaluate(
    model,
    data: Path,
    cell_index: dict[str, int],
    cells: list[str],
    device: str,
    split: str = 'val',
    calibration: int = 50,
    limit: int | None = None,
    own_spikes: bool = False,
) -> dict
```

[Source](https://github.com/Axym-Labs/axosim/blob/76b4a8ca17d14f21a6b86c417bee2c31430e32af/src/axosim/neuron/evaluate.py#L46-L77)

</div>

Score cells on one split.

For each cell, the spike threshold is the one at which the predicted spike count on validation traces equals the true count: the first `calibration` validation traces when the validation or the training split is scored, all of them otherwise. On the validation split the remaining traces are scored. The event thresholds of the voltage metrics come from the scored traces. Every cell needs validation traces, which the three held-out cells of AxoBench v2 do not have.

<p class="api-label">Parameters</p>

<dl class="api-parameters">
<dt><code>model</code></dt>
<dd><span class="api-default">required.</span> Model.</dd>
<dt><code>data</code> <span class="api-type">Path</span></dt>
<dd><span class="api-default">required.</span> Packed dataset root (a <code>Path</code>).</dd>
<dt><code>cell_index</code> <span class="api-type">dict[str, int]</span></dt>
<dd><span class="api-default">required.</span> Model index of each cell name (<code>saved["cell_index"]</code>).</dd>
<dt><code>cells</code> <span class="api-type">list[str]</span></dt>
<dd><span class="api-default">required.</span> Cells to score.</dd>
<dt><code>device</code> <span class="api-type">str</span></dt>
<dd><span class="api-default">required.</span> Device of the model.</dd>
<dt><code>split</code> <span class="api-type">str</span></dt>
<dd><span class="api-default">default <code>'val'</code>.</span> <code>"val"</code>, <code>"test"</code> or <code>"train"</code>.</dd>
<dt><code>calibration</code> <span class="api-type">int</span></dt>
<dd><span class="api-default">default <code>50</code>.</span> Validation traces used for the threshold when the validation or training split is scored.</dd>
<dt><code>limit</code> <span class="api-type">int | None</span></dt>
<dd><span class="api-default">default <code>None</code>.</span> Scored traces per cell; <code>None</code> for all.</dd>
<dt><code>own_spikes</code> <span class="api-type">bool</span></dt>
<dd><span class="api-default">default <code>False</code>.</span> Run a spike-feedback model on its own spikes; the released models have no spike feedback.</dd>
</dl>

<p class="api-label">Returns</p>

<dl class="api-parameters">
<dt><code>result</code> <span class="api-type">dict</span></dt>
<dd><code>{cell: {"mean_f1", "event_error_mv", "subthreshold_error_mv"}}</code> and <code>"mean"</code>, the mean over the cells.</dd>
</dl>

<p class="api-label">Example</p>

```python
from pathlib import Path
from axosim import load_pretrained
from axosim.neuron.evaluate import evaluate, format_row

model, saved = load_pretrained("small", device="cuda")
result = evaluate(model, Path("packed"), saved["cell_index"], ["specimen_485574832"], "cuda", split="val", limit=20)
print(sorted(result))
```

```text
['mean', 'specimen_485574832']
```

</section>

<section class="api-symbol" id="api-evaluate-ood">

## evaluate_ood

<div class="api-signature">

```python
axosim.neuron.evaluate.evaluate_ood(
    model,
    data: Path,
    cell_index: dict[str, int],
    cells: list[str],
    device: str,
) -> dict
```

[Source](https://github.com/Axym-Labs/axosim/blob/76b4a8ca17d14f21a6b86c417bee2c31430e32af/src/axosim/neuron/evaluate.py#L80-L109)

</div>

Score the changed inputs of every out-of-distribution condition.

The spike threshold of a cell comes from all its validation traces and the event thresholds from its unchanged test traces. A metric that is undefined for a cell under a condition (no spikes or no event steps) is left out of that condition's mean.

<p class="api-label">Parameters</p>

<dl class="api-parameters">
<dt><code>model</code></dt>
<dd><span class="api-default">required.</span> Model.</dd>
<dt><code>data</code> <span class="api-type">Path</span></dt>
<dd><span class="api-default">required.</span> Packed dataset root with <code>val</code>, <code>test</code> and <code>ood</code>.</dd>
<dt><code>cell_index</code> <span class="api-type">dict[str, int]</span></dt>
<dd><span class="api-default">required.</span> Model index of each cell name.</dd>
<dt><code>cells</code> <span class="api-type">list[str]</span></dt>
<dd><span class="api-default">required.</span> Cells to score.</dd>
<dt><code>device</code> <span class="api-type">str</span></dt>
<dd><span class="api-default">required.</span> Device of the model.</dd>
</dl>

<p class="api-label">Returns</p>

<dl class="api-parameters">
<dt><code>result</code> <span class="api-type">dict</span></dt>
<dd><code>{condition: {"mean_f1", "event_error_mv", "subthreshold_error_mv"}}</code>, means over the cells.</dd>
</dl>

</section>

<section class="api-symbol" id="api-predict">

## predict

<div class="api-signature">

```python
axosim.neuron.evaluate.predict(
    model,
    traces: Traces,
    rows: np.ndarray,
    cell: int,
    device: str,
    batch_size: int = 125,
)
```

[Source](https://github.com/Axym-Labs/axosim/blob/76b4a8ca17d14f21a6b86c417bee2c31430e32af/src/axosim/neuron/evaluate.py#L25-L43)

</div>

Spike scores and voltages for full traces, in batches, in evaluation mode.

<p class="api-label">Parameters</p>

<dl class="api-parameters">
<dt><code>model</code></dt>
<dd><span class="api-default">required.</span> Model.</dd>
<dt><code>traces</code> <span class="api-type">Traces</span></dt>
<dd><span class="api-default">required.</span> Packed traces.</dd>
<dt><code>rows</code> <span class="api-type">np.ndarray</span></dt>
<dd><span class="api-default">required.</span> Indices of the traces.</dd>
<dt><code>cell</code> <span class="api-type">int</span></dt>
<dd><span class="api-default">required.</span> Model cell index used for every trace.</dd>
<dt><code>device</code> <span class="api-type">str</span></dt>
<dd><span class="api-default">required.</span> Device of the model.</dd>
<dt><code>batch_size</code> <span class="api-type">int</span></dt>
<dd><span class="api-default">default <code>125</code>.</span> Traces per forward pass.</dd>
</dl>

<p class="api-label">Returns</p>

<dl class="api-parameters">
<dt><code>scores, voltage</code> <span class="api-type">tuple[ndarray, ndarray]</span></dt>
<dd>Spike logits and voltages in mV, <code>(traces, 6000)</code> float32 each.</dd>
</dl>

<p class="api-label">Example</p>

```python
from pathlib import Path
import numpy as np
from axosim import load_pretrained
from axosim.neuron.data import Traces
from axosim.neuron.evaluate import predict

model, saved = load_pretrained("small", device="cuda")
val = Traces(Path("packed/val"), ["specimen_485574832"])
scores, voltage_mv = predict(model, val, np.arange(4), saved["cell_index"]["specimen_485574832"], "cuda")
print(scores.shape, voltage_mv.dtype)
```

```text
(4, 6000) float32
```

</section>

<section class="api-symbol" id="api-format-row">

## format_row

<div class="api-signature">

```python
axosim.neuron.evaluate.format_row(metrics: dict) -> str
```

[Source](https://github.com/Axym-Labs/axosim/blob/76b4a8ca17d14f21a6b86c417bee2c31430e32af/src/axosim/neuron/evaluate.py#L112-L113)

</div>

One line with the three metrics of a result entry.

<p class="api-label">Parameters</p>

<dl class="api-parameters">
<dt><code>metrics</code> <span class="api-type">dict</span></dt>
<dd><span class="api-default">required.</span> A result entry, such as <code>result["mean"]</code>.</dd>
</dl>

<p class="api-label">Returns</p>

<dl class="api-parameters">
<dt><code>line</code> <span class="api-type">str</span></dt>
<dd></dd>
</dl>

<p class="api-label">Example</p>

```python
from axosim.neuron.evaluate import format_row

print(format_row({"mean_f1": 0.4758, "event_error_mv": 11.8722, "subthreshold_error_mv": 1.0754}))
```

```text
mean_f1 0.4758  event_error_mv 11.8722  subthreshold_error_mv 1.0754
```

</section>

<section class="api-symbol" id="api-command-line">

## Command line

```bash
python -m axosim.neuron.evaluate --help
```

Evaluate a checkpoint on CUDA and print the result of `evaluate` (or `evaluate_ood` with `--split ood`) as JSON.

<dl class="api-parameters">
<dt><code>checkpoint</code></dt>
<dd><span class="api-default">required.</span> Checkpoint file written by <code>save_model</code>, with <code>cells</code> and <code>cell_index</code> entries.</dd>
<dt><code>--data</code></dt>
<dd><span class="api-default">default <code>$AXOSIM_DATA</code>, else <code>~/.cache/axosim/packed</code>.</span> Packed dataset root.</dd>
<dt><code>--split</code></dt>
<dd><span class="api-default">default <code>'val'</code>.</span> <code>val</code>, <code>test</code> or <code>ood</code>.</dd>
<dt><code>--own-spikes</code></dt>
<dd><span class="api-default">flag.</span> Run a spike-feedback model on its own spikes.</dd>
<dt><code>--limit</code></dt>
<dd><span class="api-default">default <code>None</code>.</span> Scored traces per cell.</dd>
<dt><code>--cells</code></dt>
<dd><span class="api-default">default <code>''</code>.</span> Comma-separated cells; by default the checkpoint's training cells that the split holds. Every cell needs validation traces.</dd>
</dl>

</section>
