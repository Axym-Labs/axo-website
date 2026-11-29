---
title: Out-of-distribution pairs
description: Test inputs simulated unchanged and after one of five changes at three strengths, for measuring how a surrogate holds up under changed input.
section: AxoBench datasets
order: 133
---

## Conditions

Each pair holds an unchanged test input, a changed version of it, and the response of the biophysical model to both. Five kinds of change alter the overall drive, the balance of excitation and inhibition, the timing of the input and the number of active inputs, each at three strengths:

| Kind | Change of the input | Folders |
| --- | --- | --- |
| `event_dropout` | every event is removed with the given probability | `event_dropout_p10`, `_p35`, `_p70` |
| `exc_dropout` | excitatory events are removed with the given probability | `exc_dropout_p10`, `_p35`, `_p70` |
| `inh_dropout` | inhibitory events are removed with the given probability | `inh_dropout_p10`, `_p35`, `_p70` |
| `site_silence` | all events of the first 10, 25 or 50% of the 639 sites are removed, on both their channels | `site_silence_p10`, `_p25`, `_p50` |
| `temporal_jitter` | every event moves by an integer shift drawn uniformly from -j to +j ms, for j of 1, 2 and 8 | `temporal_jitter_j1`, `_j2`, `_j8` |

Every folder holds 600 pairs, 40 per neuron, so the fifteen folders hold 9,000 pairs. They are the folder `ood/` of both variants (called `interventions/` up to the tags `minimal-v2.0` and `full-v2.0`; AxoBench reads both names). Jittered events that land on the same channel and ms merge into one.

## Shard schema

Each `.npz` shard holds two pairs, with a JSON sidecar that records the condition and its strength (`intervention`, `intervention_dose`):

| Array | Dtype and shape | Content |
| --- | --- | --- |
| `baseline_inputs`, `intervention_inputs` | `int8[pair, 6000, 1278]` | signed events before and after the change |
| `baseline_targets`, `intervention_targets` | `float32[pair, 6000, 2]` | spike indicator and clipped voltage target |
| `baseline_soma_mv`, `intervention_soma_mv` | `float32[pair, 6000]` | somatic voltage in mV, unclipped |
| `baseline_soma_mv_hr`, `intervention_soma_mv_hr` | `float32[pair, 24000]` | somatic voltage in mV at 4 kHz |
| `changed_event_mask` | `bool[pair, 6000, 1278]` | events of the unchanged input that the change removed or moved |
| `sample_ids` | `str[pair]` | `<cell>:intervention:<kind>@<strength>:<shard>:<index>:seed<seed>` |

```python
from pathlib import Path
import numpy as np

folder = Path("~/.cache/axobench/v2/minimal/ood/site_silence_p25").expanduser()
with np.load(sorted(folder.glob("*.npz"))[0], allow_pickle=False) as pair:
    changed = pair["changed_event_mask"]
    response_mv = pair["intervention_soma_mv"] - pair["baseline_soma_mv"]
    sample_ids = pair["sample_ids"]
silenced = np.flatnonzero(changed.any(axis=(0, 1)))
print(response_mv.shape, len(silenced), silenced[[0, 159, 160, -1]])
print(sample_ids[0])
```

```text
(2, 6000) 320 [  0 159 639 798]
neuronio_hay_cell1:intervention:site_silence@0.25:00918:0000:seed241432500
```

## Evaluate on the pairs

`axobench download-data` fetches all fifteen folders by default, or a selection with `--interventions inh_dropout,temporal_jitter_j8`. A model is measured on the changed inputs against the response of the biophysical model to them, with the [metric set](/axobench/metrics/) and with the thresholds of the unchanged data: the spike threshold that the neuron's validation traces fix, and the event thresholds of its unchanged test traces. The unchanged inputs of the same pairs give the reference. A metric that is undefined for a neuron under a condition, because the changed input leaves it without spikes or without event steps, is left out of that condition's mean. [Benchmark a model](/axobench/benchmarking/#score-the-out-of-distribution-pairs) shows the loop.

The changes act differently on the neurons. Removing inhibition makes them fire several times as often and raises the voltage errors of the AxoBench baselines at every strength; removing events or excitation quiets them; silencing sites lowers Mean F1 most; and jitter of up to 8 ms changes the metrics little.

## Next steps

The [iterative evaluator](/axobench/benchmarking/#iterate-on-validation-traces) also reads the pairs and reports Response SERA, the error of the predicted voltage change; the teacher's response per condition is summarized by `axobench benchmark-rows --mode intervention` ([diagnostics](/axobench/diagnostics/#check-the-teacher)).
