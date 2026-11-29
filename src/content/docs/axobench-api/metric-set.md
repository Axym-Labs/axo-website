---
title: Metric set
description: Signatures, parameters, return values, and source for metric set.
section: AxoBench API
apiGroup: Metrics
order: 302.5
---

## Overview

The AxoBench metric set for the traces of one neuron at 1 ms: Mean F1 over 0 to 5 ms tolerances, the event error and the subthreshold error, in mV against the unclipped voltage. Spike scores, voltages and spikes are (trace, time) arrays. The spike threshold is fitted on validation traces with event_count_matched_threshold and the event thresholds on the neuron's unchanged test traces with voltage_event_thresholds; [the metric set](/axobench/metrics/) gives the definitions and the protocol.

Source revision: `a2be1cbaa9fb`. [Export index](/axobench-api/).

<section class="api-symbol" id="metrics-metric-set">

## metric_set

<div class="api-signature">

```python
axobench.metrics.metric_set(spike_scores: np.ndarray, predicted_mv: np.ndarray, target_spikes: np.ndarray, target_mv: np.ndarray, *, spike_threshold: float, event_thresholds: tuple[float, float, float] | None=None, ignore_start: int=500) -> dict[str, Any]
```

[Source](https://github.com/Axym-Labs/axobench/blob/a2be1cbaa9fb414bc7ae9c3e5bd0c98897d81ae1/src/axobench/metrics.py#L846-L880)

</div>

The AxoBench metric set for the traces of one neuron at 1 ms: Mean F1, event error and subthreshold error. The first ignore_start steps are not evaluated.

<p class="api-label">Parameters</p>

<dl class="api-parameters">
<dt><code>spike_scores</code> <span class="api-type">np.ndarray</span></dt>
<dd><span class="api-default">required.</span> Spike scores, (trace, time).</dd>
<dt><code>predicted_mv</code> <span class="api-type">np.ndarray</span></dt>
<dd><span class="api-default">required.</span> Predicted somatic voltage in mV, (trace, time).</dd>
<dt><code>target_spikes</code> <span class="api-type">np.ndarray</span></dt>
<dd><span class="api-default">required.</span> True spikes, (trace, time); values above 0.5 count.</dd>
<dt><code>target_mv</code> <span class="api-type">np.ndarray</span></dt>
<dd><span class="api-default">required.</span> True unclipped somatic voltage in mV, (trace, time).</dd>
<dt><code>spike_threshold</code> <span class="api-type">float</span></dt>
<dd><span class="api-default">keyword-only, required.</span> Event threshold, fitted on validation traces with event_count_matched_threshold.</dd>
<dt><code>event_thresholds</code> <span class="api-type">tuple[float, float, float] | None</span></dt>
<dd><span class="api-default">keyword-only, default=None.</span> (high, low, change) thresholds of the neuron from its unchanged test traces (voltage_event_thresholds); None computes them from the given traces, which is right only when these are those traces.</dd>
<dt><code>ignore_start</code> <span class="api-type">int</span></dt>
<dd><span class="api-default">keyword-only, default=500.</span> Initial steps excluded from every metric.</dd>
</dl>

<p class="api-label">Returns</p>

<dl class="api-parameters">
<dt><code>result</code> <span class="api-type">dict[str, Any]</span></dt>
<dd>mean_f1, event_error_mv, subthreshold_error_mv, event_share (the share of event steps), event_thresholds, and spike_f1_curve, the F1 rows per tolerance.</dd>
</dl>

</section>

<section class="api-symbol" id="metrics-event-count-matched-threshold">

## event_count_matched_threshold

<div class="api-signature">

```python
axobench.metrics.event_count_matched_threshold(scores: np.ndarray, positive_count: int, *, refractory_steps: int | None=2) -> float
```

[Source](https://github.com/Axym-Labs/axobench/blob/a2be1cbaa9fb414bc7ae9c3e5bd0c98897d81ae1/src/axobench/metrics.py#L111-L121)

</div>

Threshold at which spike_events yields positive_count events.

<p class="api-label">Parameters</p>

<dl class="api-parameters">
<dt><code>scores</code> <span class="api-type">np.ndarray</span></dt>
<dd><span class="api-default">required.</span> Spike scores, (trace, time).</dd>
<dt><code>positive_count</code> <span class="api-type">int</span></dt>
<dd><span class="api-default">required.</span> Target number of events.</dd>
<dt><code>refractory_steps</code> <span class="api-type">int | None</span></dt>
<dd><span class="api-default">keyword-only, default=2.</span> Suppression radius; None matches timesteps instead.</dd>
</dl>

<p class="api-label">Returns</p>

<dl class="api-parameters">
<dt><code>threshold</code> <span class="api-type">float</span></dt>
<dd>The height of the positive_count-th highest score peak.</dd>
</dl>

</section>

<section class="api-symbol" id="metrics-voltage-event-thresholds">

## voltage_event_thresholds

<div class="api-signature">

```python
axobench.metrics.voltage_event_thresholds(voltage_mv: np.ndarray, spikes: np.ndarray, *, quantile: float=EVENT_QUANTILE, window_steps: int=EVENT_WINDOW_STEPS) -> tuple[float, float, float]
```

[Source](https://github.com/Axym-Labs/axobench/blob/a2be1cbaa9fb414bc7ae9c3e5bd0c98897d81ae1/src/axobench/metrics.py#L777-L797)

</div>

(high, low, change) event thresholds of one neuron: the quantile and 1 - quantile quantiles of the true voltage and the quantile quantile of its absolute change from the previous step, over the steps outside the spike windows. Pass the evaluated steps of the unchanged test traces.

<p class="api-label">Parameters</p>

<dl class="api-parameters">
<dt><code>voltage_mv</code> <span class="api-type">np.ndarray</span></dt>
<dd><span class="api-default">required.</span> True voltage in mV, (trace, time).</dd>
<dt><code>spikes</code> <span class="api-type">np.ndarray</span></dt>
<dd><span class="api-default">required.</span> True spikes of the same shape.</dd>
<dt><code>quantile</code> <span class="api-type">float</span></dt>
<dd><span class="api-default">keyword-only, default=EVENT_QUANTILE = 0.995.</span> Upper quantile.</dd>
<dt><code>window_steps</code> <span class="api-type">int</span></dt>
<dd><span class="api-default">keyword-only, default=EVENT_WINDOW_STEPS = 5.</span> Half-width of the spike windows in steps.</dd>
</dl>

<p class="api-label">Returns</p>

<dl class="api-parameters">
<dt><code>thresholds</code> <span class="api-type">tuple[float, float, float]</span></dt>
<dd>High voltage, low voltage and change thresholds in mV and mV per step.</dd>
</dl>

</section>

<section class="api-symbol" id="metrics-voltage-event-steps">

## voltage_event_steps

<div class="api-signature">

```python
axobench.metrics.voltage_event_steps(voltage_mv: np.ndarray, spikes: np.ndarray, thresholds: tuple[float, float, float] | None=None, *, window_steps: int=EVENT_WINDOW_STEPS) -> np.ndarray
```

[Source](https://github.com/Axym-Labs/axobench/blob/a2be1cbaa9fb414bc7ae9c3e5bd0c98897d81ae1/src/axobench/metrics.py#L800-L819)

</div>

Event steps of the true output: within the spike windows, or with voltage at or beyond the high or low threshold, or with absolute change at or above the change threshold. The prediction plays no role.

<p class="api-label">Parameters</p>

<dl class="api-parameters">
<dt><code>voltage_mv</code> <span class="api-type">np.ndarray</span></dt>
<dd><span class="api-default">required.</span> True voltage in mV, (trace, time).</dd>
<dt><code>spikes</code> <span class="api-type">np.ndarray</span></dt>
<dd><span class="api-default">required.</span> True spikes of the same shape.</dd>
<dt><code>thresholds</code> <span class="api-type">tuple[float, float, float] | None</span></dt>
<dd><span class="api-default">default=None.</span> (high, low, change) thresholds; None computes them from the given traces.</dd>
<dt><code>window_steps</code> <span class="api-type">int</span></dt>
<dd><span class="api-default">keyword-only, default=EVENT_WINDOW_STEPS = 5.</span> Half-width of the spike windows in steps.</dd>
</dl>

<p class="api-label">Returns</p>

<dl class="api-parameters">
<dt><code>steps</code> <span class="api-type">np.ndarray</span></dt>
<dd>Boolean (trace, time) mask of the event steps.</dd>
</dl>

</section>

<section class="api-symbol" id="metrics-event-and-subthreshold-error">

## event_and_subthreshold_error

<div class="api-signature">

```python
axobench.metrics.event_and_subthreshold_error(predicted_mv: np.ndarray, target_mv: np.ndarray, event_steps: np.ndarray) -> dict[str, float | None]
```

[Source](https://github.com/Axym-Labs/axobench/blob/a2be1cbaa9fb414bc7ae9c3e5bd0c98897d81ae1/src/axobench/metrics.py#L822-L843)

</div>

Event error and subthreshold error in mV, pooled over all given steps: the RMSE on the event steps and on all other steps, so that rmse^2 = share * event^2 + (1 - share) * subthreshold^2.

<p class="api-label">Parameters</p>

<dl class="api-parameters">
<dt><code>predicted_mv</code> <span class="api-type">np.ndarray</span></dt>
<dd><span class="api-default">required.</span> Predicted voltage in mV, (trace, time).</dd>
<dt><code>target_mv</code> <span class="api-type">np.ndarray</span></dt>
<dd><span class="api-default">required.</span> True unclipped voltage in mV of the same shape.</dd>
<dt><code>event_steps</code> <span class="api-type">np.ndarray</span></dt>
<dd><span class="api-default">required.</span> Boolean event mask of the same shape.</dd>
</dl>

<p class="api-label">Returns</p>

<dl class="api-parameters">
<dt><code>errors</code> <span class="api-type">dict[str, float | None]</span></dt>
<dd>event_error_mv and subthreshold_error_mv (None when the set is empty) and event_share.</dd>
</dl>

</section>

<section class="api-symbol" id="metrics-spike-window-mask">

## spike_window_mask

<div class="api-signature">

```python
axobench.metrics.spike_window_mask(spikes: np.ndarray, window_steps: int=EVENT_WINDOW_STEPS) -> np.ndarray
```

[Source](https://github.com/Axym-Labs/axobench/blob/a2be1cbaa9fb414bc7ae9c3e5bd0c98897d81ae1/src/axobench/metrics.py#L763-L770)

</div>

Steps within window_steps of a true spike, per trace.

<p class="api-label">Parameters</p>

<dl class="api-parameters">
<dt><code>spikes</code> <span class="api-type">np.ndarray</span></dt>
<dd><span class="api-default">required.</span> True spikes, (trace, time) or (time,).</dd>
<dt><code>window_steps</code> <span class="api-type">int</span></dt>
<dd><span class="api-default">default=EVENT_WINDOW_STEPS = 5.</span> Half-width of the windows in steps.</dd>
</dl>

<p class="api-label">Returns</p>

<dl class="api-parameters">
<dt><code>mask</code> <span class="api-type">np.ndarray</span></dt>
<dd>Boolean mask of the input&#x27;s shape, as (trace, time).</dd>
</dl>

</section>

<section class="api-symbol" id="metrics-constants">

## Constants

<dl class="api-attributes">
<dt id="metrics-event-window-steps"><code>EVENT_WINDOW_STEPS = 5</code></dt>
<dd>Half-width in steps of the windows around true spikes that count as event steps. <a href="https://github.com/Axym-Labs/axobench/blob/a2be1cbaa9fb414bc7ae9c3e5bd0c98897d81ae1/src/axobench/metrics.py#L759-L759">Source</a></dd>
<dt id="metrics-event-quantile"><code>EVENT_QUANTILE = 0.995</code></dt>
<dd>Quantile of the voltage and of its absolute change above which a step is an event step (and 1 - quantile for the low voltage). <a href="https://github.com/Axym-Labs/axobench/blob/a2be1cbaa9fb414bc7ae9c3e5bd0c98897d81ae1/src/axobench/metrics.py#L760-L760">Source</a></dd>
</dl>

</section>
