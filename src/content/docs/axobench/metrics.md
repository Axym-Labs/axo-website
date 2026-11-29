---
title: Metric set
description: Mean F1, the event error and the subthreshold error, how they are computed per neuron, and what each one captures.
section: AxoBench metrics
order: 140
---

AxoBench measures a surrogate with three metrics, each for one aspect of the error, computed per neuron on the traces of that neuron at 1 ms and then averaged over neurons. The first 500 ms of every trace are not evaluated.

| Metric | Unit | Better | Captures |
| --- | --- | --- | --- |
| Mean F1 | | higher | spike timing and count |
| Event error | mV | lower | the voltage near spikes and in rare states |
| Subthreshold error | mV | lower | the voltage everywhere else |

## Mean F1

Spike trains are measured as sets of event times. Predicted events are the local maxima of the spike score at or above a threshold, at most one per 2 ms, and they are matched one to one to the true spikes within a tolerance δ. Mean F1 averages the event F1(δ) over δ = 0, 1, 2, 3, 4 and 5 ms. The range brackets the 2 ms of the coincidence factor, and through the average a timing error lowers the metric gradually, whereas the F1 at a single tolerance counts every spike within it as correct and every spike beyond it as wrong.

The threshold is fitted per neuron on its validation traces, so that the model predicts as many events there as the neuron fired (`event_count_matched_threshold`), and never on the scored traces.

## Event error and subthreshold error

The voltage is measured in two parts, as the literature on reduced models does, because the action potential and the subthreshold voltage differ in amplitude by more than an order of magnitude and the events occupy only a few percent of the steps. A step is an **event step** if it lies within 5 ms of a true spike, if its true voltage is in the top or the bottom 0.5% of the neuron's voltages, or if the absolute change of the true voltage from the previous step is in the top 0.5% of the changes. The percentiles are computed once per neuron, on its unchanged test traces outside the 5 ms windows (`voltage_event_thresholds`). The **event error** is the RMSE of the predicted against the true unclipped voltage on the event steps, and the **subthreshold error** the RMSE on all other steps.

The event steps depend on the true output only, so they are the same for every model, and because their thresholds are fixed per neuron, the same voltage counts as an event in every test of that neuron, including the out-of-distribution tests. The percentile rules add the rare states that are not spikes, such as depolarizations that stop short of a spike and deep hyperpolarization. Every step counts in exactly one of the two errors, so with π the share of event steps they recombine to the RMSE of the whole trace, RMSE² = π · Event² + (1 − π) · Subthreshold².

## Read them together

A missing action potential raises only the event error, and a spurious one, which lies outside the windows of the true spikes, raises the subthreshold error. Spike timing is measured by Mean F1, not by the two voltage errors, which are pointwise and count a displaced action potential at both of its positions; the event error alone does not rank an output with action potentials against one without. On graded synthetic errors added to recorded traces, spurious spikes that triple the count lower Mean F1 to 0.50 and delays of 1, 2 and 3 ms to 0.83, 0.67 and 0.50; removing the action potential raises the event error to 10.2 mV and leaves the other two unchanged; a shift of the voltage by 1 mV reads as 1.00 mV in both voltage errors. For reference, a predictor that outputs the clipped target exactly has an event error of about 11.5 mV, and one that outputs the mean of each trace a subthreshold error of about 2.7 mV on NeuronIO's recordings.

## Compute them

`metric_set` computes the three metrics for the traces of one neuron from arrays of shape `(traces, steps)`, voltages in mV:

```python
from axobench.metrics import event_count_matched_threshold, metric_set, voltage_event_thresholds

# spike threshold: as many predicted events as true spikes on the validation traces
threshold = event_count_matched_threshold(val_scores[:, 500:], int(val_spikes[:, 500:].sum()))
# event thresholds: once per neuron, from its unchanged test traces
event_thresholds = voltage_event_thresholds(test_mv[:, 500:], test_spikes[:, 500:])
result = metric_set(scores, predicted_mv, test_spikes, test_mv,
                    spike_threshold=threshold, event_thresholds=event_thresholds)
print(result["mean_f1"], result["event_error_mv"], result["subthreshold_error_mv"])
```

The result also holds `event_share`, the share of event steps, the event thresholds and the F1 curve per tolerance. Leave `event_thresholds` out only when the scored traces are the neuron's unchanged test traces. [Benchmark a model](/axobench/benchmarking/) shows the complete protocol over neurons and the out-of-distribution pairs, and the [metric-set reference](/axobench-api/metric-set/) lists every argument.

## Secondary metrics

The [iterative evaluator](/axobench/benchmarking/#iterate-on-validation-traces) of the package reports further quantities for model iteration: Voltage SERA (the squared error-relevance area of Ribeiro and Moniz, 2020, per teacher spike), a subthreshold RMSE outside the action-potential windows of teacher and predicted spikes, Response SERA on the out-of-distribution pairs, the SERA [skill rows](/axobench/skill/) and 24 [attention rows](/axobench/diagnostics/). Their definitions are in the [SERA metric reference](/axobench-api/metrics/). Results on the benchmark are reported with the three metrics above.
