---
title: Benchmark a model
description: Score any model on AxoBench v2 with the metric set, per neuron and out of distribution, and iterate quickly on validation traces.
section: AxoBench metrics
order: 145
---

## Install AxoBench

AxoBench needs Python 3.10 or newer and depends on NumPy, Matplotlib, Requests and `huggingface_hub`; it imports no model framework.

```bash
python -m pip install "axobench>=0.2.2"
```

These pages describe AxoBench 0.2.2, the first release with the metric set (`axobench.metrics.metric_set`). Record the installed version with every result, for example with `importlib.metadata.version("axobench")`.

## Supply a prediction function

AxoBench evaluates predictions, not models: any code that maps the input of a neuron to a spike score and a somatic voltage can be scored. The protocol below calls a function on batches of whole traces:

| | Shape | Content |
| --- | --- | --- |
| Input | `float32[batch, 6000, 1278]` | +1 for excitatory events on channels 0 to 638, -1 for inhibitory events on channels 639 to 1277 |
| Spike score | `[batch, 6000]` | any score that increases with the evidence for a spike in the ms, such as a logit |
| Voltage | `[batch, 6000]` | somatic voltage in mV, unclipped |

For example, with the medium AxoSim model:

```python
import torch
from axosim import load_pretrained
from axosim.neuron.models import VOLTAGE_OFFSET, VOLTAGE_SCALE

model, saved = load_pretrained("medium", device="cuda")
model.eval()

def predict(inputs, cell):
    """Spike logits and voltages in mV for a batch of traces of one neuron."""
    x = torch.from_numpy(inputs).cuda()
    index = torch.full((len(x),), saved["cell_index"][cell], device="cuda")
    with torch.no_grad():
        logit, scaled = model(x, index)
    return logit.cpu().numpy(), (scaled * VOLTAGE_SCALE + VOLTAGE_OFFSET).cpu().numpy()
```

## Score the test split

For every neuron with training data, the spike threshold comes from its validation traces and the metrics from its test traces; the event thresholds are those of the scored test traces themselves. The result is the mean over the neurons:

```python
import numpy as np
from axobench.data import ShardedNeuronIODataset
from axobench.hub import download_dataset
from axobench.metrics import event_count_matched_threshold, metric_set, voltage_event_thresholds

root = download_dataset(splits=("val", "test"), interventions=None)   # ~/.cache/axobench/v2/minimal
val, test = ShardedNeuronIODataset(root / "val"), ShardedNeuronIODataset(root / "test")


def traces_by_neuron(dataset):
    rows = {}
    for index, sample in enumerate(dataset.get_sample_ids(range(len(dataset)))):
        rows.setdefault(sample.split(":", 1)[0], []).append(index)
    return rows


def run(dataset, rows, cell):
    """Spike scores, predicted voltage, true spikes and true voltage of whole traces."""
    parts = [], [], [], []
    for start in range(0, len(rows), 16):
        batch = rows[start : start + 16]
        inputs, targets = dataset.get_batch(batch)
        scores, voltage = predict(inputs, cell)
        for part, value in zip(parts, (scores, voltage, targets[..., 0], dataset.get_optional_array_batch("soma_mv", batch))):
            part.append(value)
    return [np.concatenate(part) for part in parts]


val_rows, test_rows = traces_by_neuron(val), traces_by_neuron(test)
thresholds, events, results = {}, {}, {}
for cell in sorted(val_rows):                                   # the twelve neurons with training data
    scores, _, spikes, _ = run(val, val_rows[cell], cell)
    thresholds[cell] = event_count_matched_threshold(scores[:, 500:], int(spikes[:, 500:].sum()))
    scores, voltage, spikes, true_mv = run(test, test_rows[cell], cell)
    events[cell] = voltage_event_thresholds(true_mv[:, 500:], spikes[:, 500:])   # for the out-of-distribution tests
    results[cell] = metric_set(scores, voltage, spikes, true_mv, spike_threshold=thresholds[cell])
for key in ("mean_f1", "event_error_mv", "subthreshold_error_mv"):
    print(key, round(float(np.mean([result[key] for result in results.values()])), 3))
```

For the medium model this prints a Mean F1 of 0.589, an event error of 10.68 mV and a subthreshold error of 0.908 mV, the values on the [AxoSim model page](/models/#fidelity-on-axobench). All 250 validation traces of a neuron fix its threshold, so the result involves no random choice. `events` keeps the event thresholds of each neuron's unchanged test traces for the [out-of-distribution tests](#score-the-out-of-distribution-pairs). Report the metrics per neuron next to their mean.

## Score the held-out neurons

The three test-only neurons have no validation traces. A model uses the median of its thresholds on the training neurons, and a model trained on one neuron its own threshold:

```python
held_out = sorted(test_rows.keys() - val_rows.keys())
median = float(np.median(list(thresholds.values())))
for cell in held_out:
    scores, voltage, spikes, true_mv = run(test, test_rows[cell], cell)
    results[cell] = metric_set(scores, voltage, spikes, true_mv, spike_threshold=median)
print(held_out)
```

```text
['specimen_354190013', 'specimen_480353286', 'specimen_488683425']
```

A model that takes the neuron as a learned embedding cannot be applied to them.

## Score the out-of-distribution pairs

On the [pairs](/axobench/interventions/), a model is scored on the changed inputs against the biophysical model's response to them, with the neuron's validation threshold and the event thresholds of its unchanged test traces, so that the same voltage counts as an event in every test:

```python
folder = root / "ood" / "inh_dropout_p70"
per_neuron = {}
for shard in sorted(folder.glob("*.npz")):
    with np.load(shard, allow_pickle=False) as pair:
        cell = str(pair["sample_ids"][0]).split(":", 1)[0]
        if cell not in thresholds:
            continue                                            # held-out neurons
        scores, voltage = predict(pair["intervention_inputs"].astype(np.float32), cell)
        per_neuron.setdefault(cell, []).append((scores, voltage, pair["intervention_targets"][..., 0], pair["intervention_soma_mv"]))
ood = {}
for cell, parts in per_neuron.items():
    scores, voltage, spikes, true_mv = (np.concatenate(values) for values in zip(*parts))
    ood[cell] = metric_set(scores, voltage, spikes, true_mv, spike_threshold=thresholds[cell], event_thresholds=events[cell])
print(len(ood), round(float(np.mean([result["subthreshold_error_mv"] for result in ood.values()])), 3))
```


A metric is undefined for a neuron whose changed input leaves it without spikes (Mean F1) or without event steps; leave such values out of the condition's mean. Scoring the unchanged inputs of the same pairs (`baseline_*`) gives the reference for the change.

## Confirm on the hidden test set

The public test split serves model selection across papers, so a final result can be confirmed on the 125 hidden test traces per neuron: open a discussion in the Community tab of the [dataset page](https://huggingface.co/datasets/Axym-Labs/axobench) with a link to the model and the code that runs it. The maintainers run it and return the three metrics per neuron within two weeks, for up to two models per team and month.

## Report a result

State the AxoBench version, the variant and its Hub revision, the split, the neurons, and the three metrics per neuron and as their mean. Report the training data of the model as well; the variants differ fourfold in training traces.

## Iterate on validation traces

For fast iteration on a model, `evaluate_model` runs a bounded evaluation on validation traces and out-of-distribution pairs and returns a fixed report with 24 [attention rows](/axobench/diagnostics/). It downloads the validation split and the pairs of the minimal variant on first use when no `dataset_root` is given:

```python
from axobench.benchmark import EvaluationConfig, evaluate_model, format_evaluation_report

def predict_targets(inputs, *, morphology_ids):
    """(batch, 6000, 1278) -> (batch, 6000, 2): spike score and voltage in the target coordinate (V + 67.7) / 10."""
    x = torch.from_numpy(inputs).cuda()
    index = torch.tensor([saved["cell_index"][cell] for cell in morphology_ids], device="cuda")
    with torch.no_grad():
        logit, scaled = model(x, index)                     # AxoSim's model units are this coordinate
    return torch.stack([logit, scaled], -1).cpu().numpy()

predict_targets.supports_morphology_ids = True
report = evaluate_model(predict_targets, model_id="axosim-medium", multiple_morphologies=True, batch_size=16)
print(format_evaluation_report(report))
```

Its prediction function returns `(batch, time, 2)` with the voltage in the target coordinate, and receives the neuron of each trace as `morphology_ids` when it declares `supports_morphology_ids`. By default it scores 120 validation traces, balanced over the neurons with `multiple_morphologies=True`, and 40 pairs per condition for up to 8 conditions. It differs from the protocol above in its calibration: one spike threshold for all traces, fitted on the first quarter of the selected block so that as many steps lie above it as there are spikes. A model whose spike score stays above threshold for several ms per spike, or whose scale differs between neurons, therefore predicts fewer events under this calibration than under the per-neuron count of events, so its Mean F1 here is not the benchmark's. Its metrics are SERA-based (Voltage SERA, a subthreshold RMSE outside the action-potential windows of teacher and predicted spikes, and Response SERA on the pairs) next to Mean F1; the [SERA metric reference](/axobench-api/metrics/) defines them. Use it to compare versions of one model, and the protocol above for results.

`validation_sample_start` selects the block within the balanced order, so a selection block (start 0) and an untouched confirmation block (start 120) can be evaluated separately. `evaluate_predictions` applies the same procedure to stored arrays, and `format_evaluation_report` and `write_evaluation_report` print and save the report as JSON or CSV.

### Compare with a baseline

Evaluate the baseline once, save its predictions, and compare every candidate against that cache:

```python
from axobench.benchmark import (
    create_model_evaluation_cache,
    evaluate_model_against_cache,
    format_model_comparison,
    write_model_comparison,
    write_model_evaluation_cache,
)

cache = create_model_evaluation_cache(
    baseline_predict,
    dataset_root="~/.cache/axobench/v2/minimal",
    model_id="baseline",
    multiple_morphologies=True,
)
write_model_evaluation_cache(cache, "runs/baseline-cache.npz")

comparison = evaluate_model_against_cache(
    predict,
    baseline_cache="runs/baseline-cache.npz",
    dataset_root="~/.cache/axobench/v2/minimal",
    candidate_id="candidate-17",
    multiple_morphologies=True,
)
print(format_model_comparison(comparison))
write_model_comparison(comparison, "runs/candidate-17-vs-baseline.csv")
```

The cache is a compressed, pickle-free `.npz` with the baseline predictions, intervention predictions and targets, ordered trace ids, a SHA-256 hash of the targets, the baseline report, and the protocol: sample limits, neuron selection, condition names, sample start, and the complete `EvaluationConfig`. The comparison fails unless the candidate's protocol, ordered trace ids, and target hash all match. `compare_predictions` computes the same paired comparison from arrays that you have already aligned.

Each metric row reports the candidate value, the baseline value, their difference, a 95% interval, and an assessment. The interval comes from a paired bootstrap with 250 replicates and seed 20260711 by default:

- Scored traces are resampled with replacement within each neuron, and both models are evaluated on the same resample.
- Each model keeps its calibrated threshold, and the relevance weights and action-potential windows stay at their full-sample values.
- Response SERA resamples pairs within each condition and neuron and pools conditions as summed relevance area per summed teacher spike count.
- The interval spans the 2.5% and 97.5% quantiles of the replicate differences.

A metric is `improved` or `regressed` when the interval excludes zero in the preferred direction, which is lower for SERA and RMSE and higher for F1 and skill, and `uncertain` otherwise. The interval measures trace-sampling uncertainty for fixed predictions. It does not include variation between training runs, so compare several seeds when that is the question. The labels are evidence for a decision, not a promotion rule.

## Next steps

Read the [metric set](/axobench/metrics/), break a model's errors down with the [error anatomy](/axobench/error-anatomy/), inspect the [diagnostics](/axobench/diagnostics/), or look up signatures in the [AxoBench API](/axobench-api/).
