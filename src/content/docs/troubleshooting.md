---
title: Troubleshooting
description: The messages of common installation, input, population, adaptation and evaluation errors, with their causes and fixes.
section: Guides
order: 80
---

## Installation and loading

<p class="error-callout"><code>ImportError: load_pretrained needs huggingface_hub: pip install axosim[hub]</code></p>

Install the `hub` extra, or download the checkpoint by other means and use `load_model(path)`.

<p class="error-callout"><code>ValueError: unknown pretrained model 'large'; available: small, medium</code></p>

`load_pretrained` knows the released models only; the high-fidelity model is not released yet.

<p class="error-callout"><code>_pickle.UnpicklingError: Weights only load failed</code></p>

`load_model` reads checkpoints with `weights_only=True`, so a file whose extra entries are objects other than tensors and plain Python containers does not load. Save extra entries as dictionaries, lists, strings and numbers.

<p class="error-callout"><code>ModuleNotFoundError: No module named 'triton'</code></p>

`axosim.neuron.runtime` and `axosim.neuron.compartment` import Triton at module import. Use a Linux CUDA build of PyTorch, which ships Triton, or stay with `Neuron`, `Stepper` and `Network`, which need no Triton.

## Input and models

<p class="error-callout"><code>IndexError: index 15 is out of bounds for dimension 0 with size 15</code></p>

A cell index outside the model's 15 cells. Take indices from `saved["cell_index"]` rather than from a dataset's own cell order.

<p class="error-callout"><code>AssertionError: unsupported configuration</code></p>

`Stepper` supports GRU and LSTM cores without patches, substeps, compartments, branches, spike feedback or input delays. Both released models qualify; a model of another configuration runs as a sequence model only.

A dense input of shape `(batch, steps, 1278)` must hold +1 on excitatory and -1 on inhibitory channels (639 to 1277); positive values on inhibitory channels or several events of one channel in one ms lie outside what the models were trained on and give no error.

## Populations

<p class="error-callout"><code>AssertionError: neurons must be a square number</code></p>

`Population` places the neurons on a square sheet: use `side * side` neurons.

<p class="error-callout"><code>AssertionError</code> at <code>assert c.core == "gru" and c.layers == 1 and c.site_rank ...</code></p>

The runtime executes the small model only; run the medium model in the [reference network](/network/).

<p class="error-callout"><code>AssertionError</code> at <code>assert block in (1, 2, 4)</code></p>

A block holds 1, 2 or 4 ms.

A population that stays silent or fires in bursts usually has thresholds or a drive far from its operating point: start from count-matched thresholds ([set thresholds](/populations/#set-thresholds-and-homeostasis)), enable homeostasis, and check `count` against `capacity`, since spikes beyond the capacity of a block are dropped silently.

## Adaptation and CUDA graphs

<p class="error-callout"><code>AssertionError: the model runs in training mode (cuDNN backward needs it), so without dropout</code></p>

`ContactAdaptation` needs a model with `dropout=0`, as both released models have.

<p class="error-callout"><code>RuntimeError: During CUDA graph capture, autograd node 'torch::autograd::AccumulateGrad' has a stale reference to the default stream</code></p>

A loss or output of an earlier eager update still holds its autograd graph. Delete it before `capture`.

<p class="error-callout"><code>RuntimeError: CUDA Graph adaptation requires CUDA</code></p>

<p class="error-callout"><code>ValueError: example inputs and targets must be on CUDA</code></p>

<p class="error-callout"><code>ValueError: all adaptation parameters must be on CUDA</code></p>

Capture needs a CUDA device for the module, the parameters, the inputs and the targets.

<p class="error-callout"><code>ValueError: inputs must have shape (2, 1310720)</code></p>

A replay received inputs of another shape or dtype than the captured ones; keep the number of events per window fixed, or capture one graph per shape.

## Evaluation

<p class="error-callout"><code>ImportError: cannot import name 'metric_set' from 'axobench.metrics'</code></p>

The installed AxoBench predates the metric set: `python -m pip install -U 'axobench>=0.2.2'`.

<p class="error-callout"><code>FileNotFoundError: [Errno 2] No such file or directory: '.../ood'</code></p>

`pack` packs the `ood` folder by default. Download the pairs, or leave `ood` out of `--parts`.

<p class="error-callout"><code>ValueError: need at least one array to concatenate</code></p>

The evaluation found no validation traces of a cell. Check that `--data` (or `$AXOSIM_DATA`) points at the packed root and that the cell has validation traces, which the three held-out cells do not have.

## Report a problem

Include a minimal script, the shapes and dtypes of the inputs, the versions of AxoSim, PyTorch, Triton and AxoBench, the GPU, the checkpoint (released name and Hub revision, or file hash) and the full message. The [reproducibility notes](/reproducibility/) list what to record with a result.
