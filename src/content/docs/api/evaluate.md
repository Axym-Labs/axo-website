---
title: "Evaluation"
description: "Score a model with the AxoBench metric set: Mean F1, event error and subthreshold error."
section: API reference
apiGroup: Data and evaluation
order: 222
---

The evaluation reads packed AxoBench v2 data and applies AxoBench's `metric_set` per cell, with the spike threshold of each cell fitted to its spike count on validation traces. It needs AxoBench with `axobench.metrics.metric_set` (the `main` branch). The [evaluation guide](/evaluation/) defines the metrics and shows the commands.

Module `axosim.neuron.evaluate`, revision [`98327e0`](https://github.com/Axym-Labs/axosim/tree/98327e0118aa8d424af482639900d11998332a3d).

| Constant | Value | Meaning |
| --- | --- | --- |
| `IGNORED_STEPS` | `500` | ms at the start of every trace that no metric counts. |
| `METRICS` | `('mean_f1', 'event_error_mv', 'subthreshold_error_mv')` | Keys of the reported metrics. |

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

[Source](https://github.com/Axym-Labs/axosim/blob/98327e0118aa8d424af482639900d11998332a3d/src/axosim/neuron/evaluate.py#L43-L74)

</div>

Score cells on one split.

For each cell, the spike threshold is the one at which the predicted spike count on validation traces equals the true count: the first `calibration` validation traces when the validation or the training split is scored, all of them otherwise. On the validation split the remaining traces are scored. The event thresholds of the voltage metrics come from the scored traces.

<p class="api-label">Parameters</p>

<dl class="api-parameters">
<dt><code>model</code></dt>
<dd><span class="api-default">required.</span> Model.</dd>
<dt><code>data</code> <span class="api-type">Path</span></dt>
<dd><span class="api-default">required.</span> Packed dataset root.</dd>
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

[Source](https://github.com/Axym-Labs/axosim/blob/98327e0118aa8d424af482639900d11998332a3d/src/axosim/neuron/evaluate.py#L77-L106)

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

[Source](https://github.com/Axym-Labs/axosim/blob/98327e0118aa8d424af482639900d11998332a3d/src/axosim/neuron/evaluate.py#L22-L40)

</div>

Spike scores and voltages for full traces.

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
<dd>Spike logits and voltages in mV, <code>(traces, 6000)</code> each.</dd>
</dl>

</section>

<section class="api-symbol" id="api-format-row">

## format_row

<div class="api-signature">

```python
axosim.neuron.evaluate.format_row(metrics: dict) -> str
```

[Source](https://github.com/Axym-Labs/axosim/blob/98327e0118aa8d424af482639900d11998332a3d/src/axosim/neuron/evaluate.py#L109-L110)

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

</section>

<section class="api-symbol" id="api-command-line">

## Command line

```bash
python -m axosim.neuron.evaluate --help
```

Evaluate a checkpoint and print the result of `evaluate` (or `evaluate_ood` with `--split ood`) as JSON.

<dl class="api-parameters">
<dt><code>checkpoint</code></dt>
<dd><span class="api-default">required.</span> Checkpoint file written by <code>save_model</code>.</dd>
<dt><code>--data</code></dt>
<dd><span class="api-default">default <code>~/main/data/axobench/v2/packed</code>.</span> Packed dataset root.</dd>
<dt><code>--split</code></dt>
<dd><span class="api-default">default <code>'val'</code>.</span> <code>val</code>, <code>test</code> or <code>ood</code>.</dd>
<dt><code>--own-spikes</code></dt>
<dd><span class="api-default">flag.</span> Run a spike-feedback model on its own spikes.</dd>
<dt><code>--limit</code></dt>
<dd><span class="api-default">default <code>None</code>.</span> Scored traces per cell.</dd>
<dt><code>--cells</code></dt>
<dd><span class="api-default">default <code>''</code>.</span> Comma-separated cells; by default the checkpoint's training cells that the split holds.</dd>
</dl>

</section>
