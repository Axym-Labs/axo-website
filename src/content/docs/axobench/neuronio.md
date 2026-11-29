---
title: NeuronIO compatibility
description: How AxoBench relates to NeuronIO, what differs in the released NeuronIO files, and how to convert and score them.
section: AxoBench datasets
order: 134
---

## Shared contract

NeuronIO (Beniaguev et al. 2021) is the earlier corpus of one layer-5 pyramidal cell model with 639 excitatory and 639 inhibitory synapse sites. AxoBench adopts its input and its conventions, so a model built for NeuronIO can be trained and scored on AxoBench as it is:

- 1,278 input channels at 1 ms, excitatory sites first with value +1 and inhibitory sites second with value -1, drawn with NeuronIO's sampling procedure and parameters;
- targets shaped `(time, 2)`: a spike indicator and the somatic voltage clipped at -55 mV, shifted by +67.7 mV and divided by 10;
- `.npz` shards with `inputs`, `targets` and `sample_ids`, listed in a `manifest.json`.

AxoBench keeps the NeuronIO cell itself, `neuronio_hay_cell1` with the Hay model, as one of its fifteen neurons, and adds the unclipped voltage at 1 ms and 4 kHz.

## Differences in the released NeuronIO files

The released NeuronIO files deviate from the simulation in two ways, which AxoBench does not share. Their spike times are stored at half precision, whose spacing grows to 4 ms within a trace, so 47% of the released spike labels lie outside the true 1 ms step and a predictor with perfect spike times reaches an F1 of only 0.53 at exact timing against them. And a synapse of the NeuronIO simulation that receives an event at t = 0 stays silent for the rest of the trace, which affects 7.5 of the 1,278 synapses per trace on average, while the input files still list its later events. AxoBench stores its spike labels on the 1 ms grid and delivers every event, so its traces of the NeuronIO cell are not identical to NeuronIO's recordings of the same inputs: AxoBench's simulation reaches a Mean F1 of 0.86, an event error of 9.0 mV and a subthreshold error of 0.38 mV against them.

## Convert raw simulations

The raw NeuronIO release is distributed through Kaggle. Convert a directory of raw simulation files, which follow the upstream `*sim__*` naming:

```bash
axobench convert-neuronio \
  --input data/raw/nmda-test \
  --output data/neuronio-root/val
```

The converter writes shards of 128 simulations named `neuronio_00000.npz`, with sample ids `<raw file stem>:<simulation index>`. `--window-size` and `--window-stride` cut each simulation into windows with ids ending in `@<start>`; with windowing, `--ignore-start` sets the first window start.

## Score NeuronIO data

Converted NeuronIO shards store no unclipped voltage, so the event error and the subthreshold error compare against a voltage whose action potentials are cut at -55 mV; values computed this way are not comparable with values on AxoBench. Label spikes from the recorded 8 kHz voltage rather than from the released spike times when scoring Mean F1. The text before the first `:` of a converted sample id is the raw file stem, so tools that group by neuron group by source file instead.

## Next steps

[Choose a dataset](/datasets/), or [benchmark a model](/axobench/benchmarking/).
