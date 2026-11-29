---
title: Single-neuron traces
description: How the AxoBench v2 traces are simulated, how the input is drawn and calibrated, and the splits, layout and shard schema.
section: AxoBench datasets
order: 131
---

## Simulation

Every neuron is simulated in NEURON with the biophysical model that was fitted to it: the fourteen mouse neurons with their Allen all-active models (Gouwens et al. 2018), each optimized against the somatic recordings of its own neuron, and the NeuronIO cell with the Hay model (Hay et al. 2011). The somatic voltage is stored at 1 ms and at 4 kHz, which resolves the action potential; a spike is a local maximum above -25 mV of the voltage sampled at 8 kHz, labelled with its 1 ms step. Every synaptic event is delivered, so the traces of the NeuronIO cell differ from NeuronIO's own recordings of the same inputs ([NeuronIO compatibility](/axobench/neuronio/)).

## Input

The input of a trace is 6 s of spike trains on 639 excitatory and 639 inhibitory synaptic sites, drawn with NeuronIO's procedure and parameters: for the basal and the apical tree separately, the total excitatory rate is drawn anew every 25 to 450 ms, the inhibitory rate follows it, the rates are shared among the sites in proportion to the length of their dendritic segment, perturbed per site and smoothed in time, and events are drawn per site and ms. On the morphology of each neuron a site keeps its type (basal or apical) and its relative position along the dendritic length of that type, so a channel arrives at a comparable location on every neuron. Excitatory sites drive AMPA/NMDA synapses and inhibitory sites GABA<sub>A</sub> synapses with NeuronIO's kinetics and conductances.

NeuronIO's input was designed for a rat neuron with 12.6 mm of dendrite and is two to six times as dense on the mouse neurons. The excitatory conductances of each mouse neuron are therefore multiplied by one factor (0.26 to 1.68, listed under [cells](/axobench/morphologies/)), chosen so that the neuron fires at the rate of the NeuronIO cell on 24 calibration traces, while inhibition and the model of the neuron stay unchanged. All neurons fire at 1.2 to 1.7 Hz on the test set.

## Splits

| Folder | Traces | Shards |
| --- | --- | ---: |
| `train/<cell>/` | minimal: 2,000 per training neuron, 24,000 in total; full: 8,000 per neuron, 96,000 in total | 6,000 or 24,000 |
| `val/<cell>/` | 250 per training neuron, 3,000 in total | 756 |
| `test/<cell>/` | 250 per neuron, 3,750 in total | 945 |
| `ood/<condition>_<dose>/` | 15 folders of [out-of-distribution pairs](/axobench/interventions/), 600 pairs each | |

Twelve neurons have training, validation and test traces; the three held-out neurons have test traces only. A further 125 test traces per neuron form the hidden test set, which is not published. The full variant contains every shard of the minimal one, and the extra training shards come from the same simulator, gains and input statistics with new seeds, so the `val`, `test` and `ood` folders are the same files in both variants. Each variant also holds `morphologies.json` and `morphologies/` (the cell index and the Allen reconstructions), `dataset_package_manifest.json` (counts per split, neuron and condition, the generator settings and the gains) and `checksums.sha256`.

## Shard schema

Each folder has a `manifest.json` that lists its shards and sample ids, and each `.npz` shard of up to four traces has a JSON sidecar with the generator settings.

| Array | Dtype and shape | Content |
| --- | --- | --- |
| `inputs` | `int8[trace, 6000, 1278]` | +1 for an excitatory event on channels 0 to 638, -1 for an inhibitory event on channels 639 to 1277, otherwise 0 |
| `targets` | `float32[trace, 6000, 2]` | spike indicator (0 or 1) and the NeuronIO-style voltage target `(min(V, -55 mV) + 67.7 mV) / 10` |
| `soma_mv` | `float32[trace, 6000]` | somatic voltage in mV at 1 ms, unclipped |
| `soma_mv_hr` | `float32[trace, 24000]` | somatic voltage in mV at 4 kHz |
| `sample_ids` | `str[trace]` | `<cell>:split:<split>:<shard>:<index>:seed<seed>` |

The clipped target exists for models built for NeuronIO; the [metric set](/axobench/metrics/) scores the unclipped `soma_mv`, so the action potential counts. The text before the first `:` of a sample id names the neuron.

## Download

```bash
axobench download-data --splits val,test
```

`ShardedNeuronIODataset` reads a split folder, across its neuron subfolders:

```python
from pathlib import Path
from axobench.data import ShardedNeuronIODataset

val = ShardedNeuronIODataset(Path("~/.cache/axobench/v2/minimal/val").expanduser(), cache_shards=1)
inputs, targets = val.get_batch(range(4))
soma_mv = val.get_optional_array_batch("soma_mv", range(4))
print(len(val), inputs.dtype, inputs.shape, targets.shape, soma_mv.shape)
print(val.get_sample_ids([0])[0])
```

```text
3000 float32 (4, 6000, 1278) (4, 6000, 2) (4, 6000)
neuronio_hay_cell1:split:val:00500:0000:seed395519959
```

`get_batch` converts the inputs to float32; `get_optional_array_batch("soma_mv_hr", rows)` returns the 4 kHz voltage. Reading a trace decompresses its whole shard, so request indices grouped by shard. Models that read the events sparsely can pack the data first, as AxoSim does with [`axosim.neuron.data`](/api/data/).

## Use the splits

Train on `train`, choose the architecture, checkpoint and spike threshold of each neuron on `val`, and evaluate once on `test` with the [protocol of the metric set](/axobench/benchmarking/). The three held-out neurons measure transfer to a neuron without training data.

## Next steps

Look up the [cells](/axobench/morphologies/), add the [out-of-distribution pairs](/axobench/interventions/), or [benchmark a model](/axobench/benchmarking/).
