---
title: Error anatomy
description: Break a prediction's errors down by spike outcome, time from a spike, firing rate, frequency band and neuron.
section: AxoBench metrics
order: 141
---

The metrics state how large an error is; the error anatomy shows where it comes from. `error_anatomy` works on the scored traces of the [iterative evaluator](/axobench/benchmarking/#iterate-on-validation-traces), with its calibrated spike threshold, predicted spike events, action-potential windows and relevance, so every part adds up to the values in its report. Its spike threshold is therefore the evaluator's one threshold for the whole block, fitted by matching supra-threshold steps to spikes, not the per-neuron threshold of the [metric set](/axobench/metrics/); a model whose spike score stays above threshold for several ms per spike, or whose scale differs between neurons, shows fewer predicted spikes here than under the benchmark protocol.

## Example: AxoSim large

<figure class="figure-card">
  <a href="/figures/error-anatomy-axosim-large.svg" aria-label="Open the error-anatomy figure at full size"><img src="/figures/error-anatomy-axosim-large.svg" width="1958" height="1354" alt="Four panels. A: mean somatic voltage around isolated spikes; the teacher peaks near −32 mV at hits and −36 mV at misses, the model near −45 mV at hits, −59 mV at misses and −40 mV at false spikes. B: share of retained steps and of squared subthreshold error by time since the last teacher spike; the 10 to 25 ms bin holds 2% of the steps and 10% of the error. C: Voltage SERA skill, AP-free ceiling and subthreshold skill by teacher firing rate; the ceiling falls from 0.93 to 0.78 as the rate rises. D: subthreshold skill and teacher variance share by frequency band; skill falls from 0.84 below 1 Hz to 0.23 above 100 Hz." loading="lazy" /></a>
</figure>

<p class="figure-caption">Error anatomy of AxoSim large (<code>load_pretrained("large")</code>) on the confirmation block of the AxoBench v2 <code>val</code> split: <code>validation_sample_start=120</code>, 120 traces balanced over the twelve training neurons, 10 per neuron, of which 24 calibrate the spike threshold (<code>calibration_fraction=0.2</code>, 2 per neuron) and 96 are scored after the first 500 steps. Written by <code>axobench error-anatomy</code> (AxoBench 0.2.2) from the model's evaluation cache; <a href="https://github.com/Axym-Labs/axo-website/tree/main/scripts/error-anatomy">scripts/error-anatomy</a> regenerates it. Select the figure to open it at full size.</p>

The sections below read this example. All values are taken from the command's `error-anatomy.json`. Over the 96 scored traces, whose teacher fires at 1.47 Hz on average, it reports a Voltage SERA skill of 0.780 at an AP-free ceiling of 0.841 (0.927 of the ceiling), a subthreshold skill of 0.590 and a Mean F1 of 0.524; as stated above, this Mean F1 is the evaluator's, not the metric set's.

## Spike events

Teacher spikes and predicted spike events are matched one to one. Within `HIT_TOLERANCE_STEPS` (2 ms), a matched teacher spike is a **hit**, an unmatched teacher spike a **miss**, and an unmatched predicted spike a **false** spike. The section also lists the F1 per tolerance and the timing errors, predicted minus teacher step, of the events matched within the widest tolerance: errors spread symmetrically around zero indicate jitter, a shifted distribution a systematic lag.

| Quantity | Value |
| --- | ---: |
| Teacher spikes | 777 |
| Predicted spikes | 342 |
| Hits, misses, false spikes (2 ms) | 317, 460, 25 |
| F1 at 0 ms and 5 ms | 0.306, 0.584 |
| Matched within 5 ms; offset 0, −1, +1 ms | 327; 171, 46, 75 |

The model predicts fewer than half as many spike events as the teacher has spikes, so misses outnumber false spikes 18 to 1. This is the calibration effect described above: the block's threshold puts as many calibration steps above it as there are spikes, and the spike score of AxoSim large stays above it for more than one step per event on average, so the threshold lies high and the misses include spikes whose score stayed below it. The matched events are mostly exact: of the 327 matched within 5 ms, 171 lie at the teacher's step, 75 one step later and 46 one step earlier, a slight lag.

## Spike-triggered voltage

The mean unclipped teacher voltage and model voltage around isolated events, with no other event of the same train within `STA_LAGS_STEPS` (10 steps before to 40 after). Averaging around hits, misses and false spikes separates three questions: does the model emit an action potential where it predicts a spike, what does it do where it misses one, and what does a false spike look like. A model that marks spikes in its spike output but averages the action potential away in its voltage shows a low model peak at hits.

| Events | Count | Teacher peak | Model peak |
| --- | ---: | ---: | ---: |
| Hit | 200 | −32.3 mV | −44.6 mV |
| Missed | 319 | −36.1 mV | −59.1 mV |
| False | 21 | −55.8 mV | −40.4 mV |

At hits the model's voltage carries an action potential: its mean peaks at −44.6 mV in the same step as the teacher's, which reaches −32.3 mV, and its afterhyperpolarization reaches −73.4 mV 6 ms after the spike against the teacher's −74.3 mV at 5 ms. At misses the mean model voltage rises only to −59.1 mV and falls to −70.4 mV at 7 ms, against the teacher's −75.0 mV at 5 ms: where the spike score stays below the threshold, the voltage on average lacks most of the action potential and of the afterhyperpolarization as well. At false spikes the model voltage peaks at −40.4 mV, so the model emits an action potential there. The teacher's mean voltage around them stays between −72 and −56 mV; its maximum of −55.8 mV lies 4 ms after the event, which suggests that some false spikes are teacher spikes predicted more than 2 ms too early rather than spikes in quiet periods. The timing errors above count these within 5 ms.

## Subthreshold error by spike distance

The subthreshold error is broken down by time since the last teacher spike and, separately, until the next one, in bins of 0–5, 5–10, 10–25, 25–50, 50–100 and 100+ ms, and `none` for steps without such a spike. Each bin reports its share of the retained steps, its share of the squared error, its share of the null prediction's squared error (the per-trace mean voltage) and its skill. Error concentrated shortly after spikes points to the after-spike voltage, such as a too-shallow afterhyperpolarization or a missed spike; error spread evenly over time points to offset or gain.

| Since last teacher spike | Retained steps | Squared error | Skill |
| --- | ---: | ---: | ---: |
| 5–10 ms | 0.3% | 5.4% | 0.22 |
| 10–25 ms | 1.9% | 10.3% | 0.40 |
| 25–50 ms | 2.6% | 10.8% | 0.46 |
| 50–100 ms | 4.0% | 9.8% | 0.53 |
| 100+ ms | 58.2% | 51.2% | 0.62 |
| none | 33.0% | 12.5% | 0.68 |

The 0–5 ms bin after a spike is empty because the action-potential window excludes those steps. The 2.3% of retained steps within 25 ms after a spike carry 15.6% of the squared error, and skill rises with the time since the spike, from 0.22 at 5–10 ms to 0.62 beyond 100 ms. In panel A the afterhyperpolarization after hits matches the teacher's within 1 mV, while after misses it is 4.6 mV too shallow, so the missed spikes are the likelier source of this error. Half of the squared error still lies more than 100 ms after a spike, where the model's skill of 0.62 is close to its overall subthreshold skill. Measured until the next spike, the error is not concentrated: 0.3% of the steps lie within 5 ms before a spike and carry 2.1% of the error, with skill 0.60, so the depolarization before a spike is reproduced about as well as the rest of the trace.

## Skill by firing rate and neuron

Traces are grouped by their teacher firing rate, 0–1, 1–3, 3–6 and 6+ Hz, and by neuron. Each group reports the Voltage SERA skill, the AP-free ceiling, the skill as a fraction of the ceiling, the Dynamics SERA skill, the subthreshold skill and Mean F1, with relevance and references fixed by the whole block; [dataset-relative skill](/axobench/skill/) defines these quantities.

| Teacher rate (traces) | Voltage SERA skill | Ceiling | Skill / ceiling | Subthreshold skill | Mean F1 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0–1 Hz (46) | 0.90 | 0.93 | 0.96 | 0.67 | 0.48 |
| 1–3 Hz (36) | 0.75 | 0.84 | 0.89 | 0.54 | 0.51 |
| 3–6 Hz (11) | 0.76 | 0.80 | 0.96 | 0.62 | 0.60 |
| 6+ Hz (3) | 0.70 | 0.78 | 0.90 | 0.47 | 0.39 |

The ceiling falls with the rate because more of the trace lies in action-potential windows, so raw skill falls even for a model that is equally good relative to what is achievable without action potentials. The fraction of the ceiling separates the two effects: here it stays between 0.89 and 0.96 in every bin, so the fall of the Voltage SERA skill from 0.90 to 0.70 follows the ceiling. Nearly half of the scored traces fire below 1 Hz, and the 6+ Hz bin holds three traces. By neuron the fraction ranges from 0.65 for `specimen_468120757`, whose Mean F1 in this block is 0.13, to 1.41 for `specimen_478586295`, whose ceiling is the lowest at 0.55 and whose Mean F1 is 0.87. A fraction above 1 is possible because a model that does emit action potentials can exceed the AP-free ceiling.

## Subthreshold skill by frequency band

The retained subthreshold error and the teacher's deviation from its per-trace mean are zero-filled outside the retained steps and split into frequency bands by Parseval's theorem: 0–1, 1–5, 5–10, 10–25, 25–50, 50–100 and 100+ Hz. Each band reports its share of the error power, its share of the teacher's variance and its skill.

In the example, skill is 0.84 and 0.80 in the two lowest bands, which hold 45.5% of the teacher variance, and falls to 0.69 at 5–10 Hz, 0.63 and 0.56 at 10–50 Hz, 0.39 at 50–100 Hz and 0.23 above 100 Hz. The two bands above 50 Hz hold 61.5% of the error power but 22.2% of the teacher variance. Slow changes of the voltage are reproduced; most of the remaining error lies in fast fluctuations. Zero-filling the excluded windows leaks some power between bands, so compare bands within one evaluation rather than reading absolute spectra.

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
