---
title: Population contexts
description: Inputs that neurons receive inside connected networks of surrogates, replayed through the biophysical models of the eleven Allen training neurons.
section: AxoBench datasets
order: 132
---

## Contents

Surrogates that run in connected networks receive input that AxoBench's independent Poisson trains do not cover: correlated, bursty and dense. The population-context dataset of AxoSim, [`Axym-Labs/axobench-population`](https://huggingface.co/datasets/Axym-Labs/axobench-population), holds 28,800 traces of 6 s in AxoBench's [shard format](/axobench/single-neuron/#shard-schema): the input of neurons inside 4,000-neuron networks of AxoSim surrogates with 300 to 2,500 contacts per neuron, replayed through the biophysical models of the eleven Allen training neurons. The dataset is private for now.

## Splits

The train and validation splits are separated by network, so no network contributes to both. Split any further selection by network as well: traces of one network share its input statistics, and a random split of traces would leak them between training and evaluation.

## Download

With access to the repository:

```bash
axobench download-data --population
```

The traces land in `$AXOBENCH_DATA_DIR/population` (by default `~/.cache/axobench/population`), one folder per split.

## Trace fidelity is not network validity

A surrogate that fits these traces predicts the neuron's response to network-like input, but a network of such surrogates can still drift into a regime that a network of the biophysical models would not reach, because errors feed back through the connections. Measure the statistics of the network itself, such as rates, irregularity and correlations, against a reference to judge a surrogate for network use.

## Next steps

Simulate a network with the [AxoSim population runtime](/populations/), or [benchmark a model](/axobench/benchmarking/) on the single-neuron test split.
