---
title: Evaluate on AxoBench
description: Download and pack AxoBench v2, score a model with Mean F1, event error and subthreshold error, and test it out of distribution.
section: Guides
order: 70
---

The evaluation scores a model on AxoBench v2 with AxoBench's metric set: Mean F1 for the spikes and the event error and subthreshold error for the voltage, per cell and as a mean over cells. It reads the data in a packed event format that `axosim.neuron.data` writes, and it needs AxoBench 0.2.2 or newer, which the `bench` extra installs ([installation](/installation/)).

## Prepare the data

`axobench download-data` fetches AxoBench v2 from the Hugging Face Hub into `~/.cache/axobench/v2/<variant>`; by default it takes the validation split and all out-of-distribution pairs of the `minimal` variant. Scoring the test split needs the test split as well, and `pack` then rewrites the dataset into flat event arrays in `~/.cache/axosim/packed`, where the evaluation looks for them unless `$AXOSIM_DATA` names another folder:

```bash
axobench download-data --splits val,test
python -m axosim.neuron.data ~/.cache/axobench/v2/minimal ~/.cache/axosim/packed --parts val,test,ood
```

The packed root holds `val/<cell>/`, `test/<cell>/` and `ood/<condition>/{baseline,intervention}/<cell>/`, each a set of flat arrays (the channel of every event in time order, the event count up to each ms, the somatic voltage and the spikes) that `Traces` memory-maps. The validation, test and out-of-distribution folders are the same in the `minimal` and `full` variants, so the scores of the two are comparable. `--parts` accepts `train` too, which [`channel_rates`](/network/#drive-it-with-axobench-statistics) reads.

## Score a model

The command line takes a checkpoint file; the Hub CLI that comes with the `hub` extra resolves a released one:

```bash
python -m axosim.neuron.evaluate "$(hf download Axym-Labs/AxoSim small.pt --quiet)" --split test
```

It prints a JSON object with the three metrics of every cell and their mean under `"mean"`. By default it scores the checkpoint's 12 training cells; `--cells` takes a comma-separated list instead, `--limit` caps the scored traces per cell, and `--data` names another packed root. Every scored cell needs validation traces for its threshold, so the three held-out cells, which have test traces only, are not scored; AxoBench scores a model on them with the median of its thresholds on the training cells. The same evaluation runs from Python:

```python
from pathlib import Path
from axosim import load_pretrained
from axosim.neuron.evaluate import evaluate, format_row

model, saved = load_pretrained("small", device="cuda")
result = evaluate(model, Path("~/.cache/axosim/packed").expanduser(), saved["cell_index"], saved["cells"], "cuda", split="test")
print(format_row(result["mean"]))
```

```text
mean_f1 0.4758  event_error_mv 11.8722  subthreshold_error_mv 1.0754
```

For every cell, the spike threshold is the one at which the predicted spike count on validation traces equals the true count, from all 250 validation traces when the test split is scored. With `split="val"` the first `calibration` validation traces (50) set the threshold and the remaining ones are scored.

## The metrics

AxoBench leaves the first 500 ms of every 6,000 ms trace out of all metrics.

- **Mean F1** is the spike F1 at matching tolerances of 0, 1, 2, 3, 4 and 5 ms, averaged over the tolerances. A predicted spike is a peak of the spike logit at or above the cell's threshold, at most one per 2 ms.
- **Event error** is the RMSE in mV between the predicted and the true voltage on the event steps of the true trace: steps within 5 ms of a spike, steps whose voltage lies at or beyond the 0.995 or the 0.005 quantile of the voltage away from spikes, and steps whose voltage changes from the previous ms by at least the 0.995 quantile of that change.
- **Subthreshold error** is the RMSE on all other steps.

The quantiles are fitted per cell on the true traces that are scored (on the unchanged test traces in the out-of-distribution tests), so the event steps do not depend on the prediction.

## Test out of distribution

The `ood` folders pair test inputs with changed versions of them, for 15 conditions: five interventions (dropout of all, of the excitatory and of the inhibitory events, silenced sites, and temporal jitter) at three doses each. `--split ood` scores the changed inputs of every condition and reports each condition's metrics, averaged over the cells:

```bash
python -m axosim.neuron.evaluate "$(hf download Axym-Labs/AxoSim small.pt --quiet)" --split ood
```

The spike threshold of a cell comes from its validation traces and the event thresholds from its unchanged test traces, as AxoBench prescribes. A metric that is undefined for a cell under a condition, because the changed input leaves it without spikes or event steps, is left out of that condition's mean.

## Common errors

<p class="error-callout"><code>ImportError: cannot import name 'metric_set' from 'axobench.metrics'</code></p>

The installed AxoBench predates the metric set: `python -m pip install -U 'axobench>=0.2.2'`.

<p class="error-callout"><code>FileNotFoundError: [Errno 2] No such file or directory: '.../ood'</code></p>

`pack` packs the `ood` folder by default. Download the pairs, or leave `ood` out of `--parts`.
