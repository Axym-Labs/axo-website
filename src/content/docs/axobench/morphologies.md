---
title: Cells
description: The fifteen AxoBench v2 neurons, their models, excitatory gains and splits, and how a neuron is identified in the data.
section: AxoBench datasets
order: 135
---

## The fifteen neurons

Of the 107 all-active models in the Allen Cell Types Database, fifteen belong to layer-5 spiny neurons of the mouse, and fourteen of these have an apical dendrite that the database marks as intact: three Rbp4-Cre, eight Rorb-IRES2-Cre and three Scnn1a-Cre neurons, all from the primary visual cortex. AxoBench uses these fourteen with their fitted models, and the thick-tufted layer-5b cell of NeuronIO with the Hay model as the link to earlier work. The neurons cover apical dendritic lengths of 0.8 to 7.4 mm and model input resistances of 31 to 298 MΩ.

| Cell | Cre line | Apical length (mm) | R<sub>in</sub> model / recorded (MΩ) | Excitatory gain | Split |
| --- | --- | ---: | ---: | ---: | --- |
| `neuronio_hay_cell1` (Hay, rat) | | 7.44 | 44 / | 1 | train |
| `specimen_471129934` | Rbp4 | 2.06 | 36 / 133 | 1.68 | train |
| `specimen_485574832` | Rbp4 | 2.78 | 92 / 97 | 0.62 | train |
| `specimen_488683425` | Rbp4 | 3.61 | 93 / 103 | 0.42 | test only |
| `specimen_314822529` | Rorb | 2.21 | 80 / 114 | 0.86 | train |
| `specimen_473601979` | Rorb | 0.82 | 298 / 297 | 0.26 | train |
| `specimen_476048909` | Rorb | 2.15 | 31 / 99 | 0.81 | train |
| `specimen_478586295` | Rorb | 1.76 | 34 / 282 | 0.30 | train |
| `specimen_480169178` | Rorb | 2.19 | 76 / 150 | 0.50 | train |
| `specimen_480351780` | Rorb | 2.48 | 60 / 141 | 0.44 | train |
| `specimen_480353286` | Rorb | 2.28 | 41 / 100 | 0.41 | test only |
| `specimen_484559000` | Rorb | 1.17 | 103 / 113 | 0.74 | train |
| `specimen_314831019` | Scnn1a | 1.67 | 137 / 170 | 0.27 | train |
| `specimen_354190013` | Scnn1a | 2.93 | 72 / 116 | 0.39 | test only |
| `specimen_468120757` | Scnn1a | 2.00 | 49 / 237 | 0.59 | train |

The excitatory gain multiplies the neuron's excitatory conductances so that it fires at the rate of the NeuronIO cell ([input](/axobench/single-neuron/#input)). The all-active models match the recorded rheobase within 20% for 10 of the 14 neurons and preserve its order across neurons, but not the recorded input resistance (a median of 0.56 of it), and their dendrites carry no calcium channels, so the NeuronIO cell is the only neuron of the set with dendritic calcium spikes.

## Identify a neuron in the data

The text before the first `:` of a sample id names the neuron, and every shard holds traces of one neuron in the folder `<split>/<cell>/`. `morphologies.json` lists every neuron with its model, its held-out flag and its excitatory gain (`exc_gmax_scale`), and `morphologies/` holds the Allen reconstructions as SWC files.

## Held-out neurons

The three test-only neurons, one per Cre line, measure transfer to a neuron without training data. A model that takes the neuron's identity as a learned embedding cannot be applied to them; a model that embeds neurons by their known features, or one that ignores the neuron, can. They have no validation traces, so AxoBench fits no spike threshold on them: a model uses the median of its spike thresholds on its training neurons, and a model trained on one neuron its own threshold.

## Compare neurons

The neurons differ widely in how well a surrogate fits them: a Branch-ELM trained on each neuron alone reaches a Mean F1 of 0.18 to 0.45, an event error of 11.4 to 16.5 mV and a subthreshold error of 0.41 to 2.28 mV across the twelve. Report the metrics per neuron next to their mean, and compare models on the same neurons.

## Next steps

Read how the [single-neuron traces](/axobench/single-neuron/) are simulated, or [benchmark a model](/axobench/benchmarking/).
