---
title: Error anatomy
description: Break a prediction's errors down by spike outcome, time from a spike, firing rate, frequency band and neuron.
section: AxoBench metrics
order: 141
---

The metrics state how large an error is; the error anatomy shows where it comes from. `error_anatomy` works on the scored traces of the [iterative evaluator](/axobench/benchmarking/#iterate-on-validation-traces), with its calibrated spike threshold, predicted spike events, action-potential windows and relevance, so every part adds up to the values in its report. Its spike threshold is therefore the evaluator's one threshold for the whole block, fitted by matching supra-threshold steps to spikes, not the per-neuron threshold of the [metric set](/axobench/metrics/); a model whose spike score stays above threshold for several ms per spike, or whose scale differs between neurons, shows fewer predicted spikes here than under the benchmark protocol.

## Spike events

Teacher spikes and predicted spike events are matched one to one. Within `HIT_TOLERANCE_STEPS` (2 ms), a matched teacher spike is a **hit**, an unmatched teacher spike a **miss**, and an unmatched predicted spike a **false** spike. The section also lists the F1 per tolerance and the timing errors, predicted minus teacher step, of the events matched within the widest tolerance: errors spread symmetrically around zero indicate jitter, a shifted distribution a systematic lag.

## Spike-triggered voltage

The mean unclipped teacher voltage and model voltage around isolated events, with no other event of the same train within `STA_LAGS_STEPS` (10 steps before to 40 after). Averaging around hits, misses and false spikes separates three questions: does the model emit an action potential where it predicts a spike, what does it do where it misses one, and what does a false spike look like. A model that marks spikes in its spike output but averages the action potential away in its voltage shows a low model peak at hits.

## Subthreshold error by spike distance

The subthreshold error is broken down by time since the last teacher spike and, separately, until the next one, in bins of 0–5, 5–10, 10–25, 25–50, 50–100 and 100+ ms, and `none` for steps without such a spike. Each bin reports its share of the retained steps, its share of the squared error, its share of the null prediction's squared error (the per-trace mean voltage) and its skill. Error concentrated shortly after spikes points to the after-spike voltage, such as a too-shallow afterhyperpolarization or a missed spike; error spread evenly over time points to offset or gain.

## Skill by firing rate and neuron

Traces are grouped by their teacher firing rate, 0–1, 1–3, 3–6 and 6+ Hz, and by neuron. Each group reports the Voltage SERA skill, the AP-free ceiling, the skill as a fraction of the ceiling, the Dynamics SERA skill, the subthreshold skill and Mean F1, with relevance and references fixed by the whole block; [dataset-relative skill](/axobench/skill/) defines these quantities.

## Subthreshold skill by frequency band

The retained subthreshold error and the teacher's deviation from its per-trace mean are zero-filled outside the retained steps and split into frequency bands by Parseval's theorem: 0–1, 1–5, 5–10, 10–25, 25–50, 50–100 and 100+ Hz. Each band reports its share of the error power, its share of the teacher's variance and its skill. Zero-filling the excluded windows leaks some power between bands, so compare bands within one evaluation rather than reading absolute spectra.

## Run from the command line

`axobench error-anatomy` reads an evaluation cache of the iterative evaluator and the targets of the cached block:

```bash
axobench error-anatomy \
  --cache runs/candidate/axobench-evaluation-cache.npz \
  --targets runs/candidate/block-targets.npz \
  --output runs/candidate/anatomy \
  --formats svg,png
```

The cache is the file written by [`write_model_evaluation_cache`](/axobench/benchmarking/#compare-with-a-baseline), or any NPZ with a `prediction` array. The targets file holds `target` and optionally `raw_soma_mv` and `trace_ids`, in the cache's trace order; without `--targets` they are read from the cache file. The command fails unless the targets match the target hash and trace ids recorded in the cache. `ignore_start` and the calibration fraction come from the cache's protocol, so the anatomy uses the evaluator's split; `--ignore-start` and `--calibration-fraction` override them. The targets of a cached block can be read from the dataset by the cache's trace ids:

```python
import json
from pathlib import Path
import numpy as np
from axobench.data import ShardedNeuronIODataset

with np.load("runs/candidate/axobench-evaluation-cache.npz", allow_pickle=False) as cache:
    trace_ids = json.loads(str(cache["metadata_json"].item()))["trace_ids"]
val = ShardedNeuronIODataset(Path("~/.cache/axobench/v2/minimal/val").expanduser())
index = {sample: row for row, sample in enumerate(val.get_sample_ids(range(len(val))))}
rows = np.array([index[trace] for trace in trace_ids])
_, target = val.get_batch(rows)
np.savez("runs/candidate/block-targets.npz", target=target,
         raw_soma_mv=val.get_optional_array_batch("soma_mv", rows), trace_ids=np.array(trace_ids))
```

The command writes `error-anatomy.json`, the complete result; `error-anatomy.<format>` for each of `--formats`, by default PDF and PNG; and `error-anatomy.tex`, a standalone pgfplots version of the same four panels. It prints the output paths with the overall Voltage SERA skill, ceiling, skill of ceiling, subthreshold skill and Mean F1.

## Use it from Python

`error_anatomy` takes the arrays and settings of `evaluate_predictions`:

```python
from axobench.benchmark import EvaluationConfig, error_anatomy
from axobench.benchmark.plots import plot_error_anatomy

anatomy = error_anatomy(prediction, target, raw_soma_mv=raw_soma_mv, trace_ids=trace_ids, config=EvaluationConfig())
events = anatomy["spike_events"]
print(events["hit"], events["missed"], events["false"], anatomy["overall"]["subthreshold_skill"])
plot_error_anatomy(anatomy, "runs/candidate/anatomy/error-anatomy", formats=("pdf",))
```

Pass the `EvaluationConfig` of the evaluation you want to explain. The result is JSON-serializable, with times in steps or ms and voltages in mV; the [error anatomy reference](/axobench-api/error-anatomy/) lists every field.

## Export for LaTeX

`plot_error_anatomy` writes the figure with Matplotlib in the AxoBench paper style, STIX serif text and the Okabe–Ito palette, and, unless `tikz=False`, a standalone pgfplots document of the same panels and data. The `.tex` file compiles on its own, for example with `tectonic error-anatomy.tex`, and its `groupplot` can be copied into a paper so the figure uses the document's fonts.

## Next steps

Compare models on a common rate distribution with [dataset-relative skill](/axobench/skill/), or return to the [diagnostics](/axobench/diagnostics/).
