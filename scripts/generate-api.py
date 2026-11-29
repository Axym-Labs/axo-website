#!/usr/bin/env python3
"""Generate the AxoSim API pages from a pinned revision of the source, without importing it.

Signatures, defaults, constants and command-line options are read with AST parsing from
``git show <revision>:<path>``; the descriptions below are written by hand. The generator fails
when a documented parameter, method, attribute, constant or option does not exist at the
revision, and when an existing parameter or option has no description.

    python scripts/generate-api.py --source ../AxoSim --revision 98327e0
"""
from __future__ import annotations

import argparse
import ast
import json
import subprocess
from pathlib import Path

REPOSITORY = "https://github.com/Axym-Labs/axosim"
OUT = Path(__file__).resolve().parent.parent / "src/content/docs/api"


# ---------------------------------------------------------------------------------------------
# Hand-written descriptions. Keys of "params", "methods", "attributes" and "options" are checked
# against the source. "subset": True documents a chosen subset of a dataclass's fields.

PAGES = [
    {
        "slug": "models",
        "title": "Neuron models",
        "description": "ModelConfig, Neuron, load_pretrained, load_model and save_model.",
        "group": "Models",
        "order": 201,
        "path": "src/axosim/neuron/models.py",
        "module": "axosim.neuron.models",
        "intro": (
            "A model maps the input events of a neuron to a spike logit and a somatic voltage for every ms. "
            "Both outputs have shape `(batch, steps)`; the voltage is in model units, "
            "`(mV - VOLTAGE_OFFSET) / VOLTAGE_SCALE`, and the spike probability is the sigmoid of the logit. "
            "The [model guide](/models/) describes the two released models and the [neuron guide](/neurons/) "
            "the input format."
        ),
        "constants": {
            "VOLTAGE_OFFSET": "Voltage in mV that model unit 0 stands for.",
            "VOLTAGE_SCALE": "mV per model unit.",
            "PRETRAINED_REPO": "Hugging Face Hub repository of the released checkpoints.",
            "PRETRAINED": "Names accepted by `load_pretrained`.",
        },
        "symbols": [
            {
                "name": "load_pretrained",
                "summary": "Download a released checkpoint from the Hugging Face Hub and load it.",
                "body": "Needs `huggingface_hub` (`pip install 'axosim[hub]'`), which caches the downloaded file.",
                "params": {
                    "name": "`\"small\"` or `\"medium\"`.",
                    "device": "Device of the returned model.",
                    "revision": "Hub branch, tag or commit; `None` for the latest.",
                },
                "returns": [("model, saved", "tuple[Neuron, dict]", "The model and the saved dictionary, as from `load_model`.")],
            },
            {
                "name": "load_model",
                "summary": "Load a checkpoint written by `save_model`.",
                "body": (
                    "The file is read with `torch.load(weights_only=True)`. The saved dictionary holds `config` (the "
                    "fields of `ModelConfig`), `state` (the state dictionary, including the cell features), and the "
                    "extra entries given to `save_model`; the released checkpoints add `cells`, the 12 training cells, "
                    "and `cell_index`, the model's index of each of the 15 AxoBench cells."
                ),
                "params": {
                    "path": "Checkpoint file.",
                    "device": "Device of the returned model.",
                },
                "returns": [("model, saved", "tuple[Neuron, dict]", "The model (in training mode, as constructed; call `model.eval()` for inference) and the saved dictionary.")],
            },
            {
                "name": "save_model",
                "summary": "Write a model's configuration and state dictionary, with extra entries, to one file.",
                "params": {
                    "model": "Model with a `config` attribute.",
                    "path": "Output file.",
                    "extra": "Further entries of the saved dictionary, such as `cells` and `cell_index`.",
                },
            },
            {
                "name": "ModelConfig",
                "kind": "dataclass",
                "subset": True,
                "summary": "Architecture of a model.",
                "body": (
                    "The fields below are those in which the released models differ from the defaults or that "
                    "`Stepper`, `Population` and `ContactAdaptation` check. The remaining fields select "
                    "components that both released models leave at their defaults."
                ),
                "params": {
                    "core": "Sequence core. The released models use `\"gru\"`; `Stepper` accepts `\"gru\"` and `\"lstm\"`, `Population` only `\"gru\"`.",
                    "width": "Width of the core (small 32, medium 128).",
                    "layers": "Number of core blocks (1 in both models; `Population` needs 1).",
                    "dropout": "Dropout in the core blocks; `ContactAdaptation` needs 0.",
                    "cell_embedding": "`\"features\"`: an affine map of the cell's known features scales and shifts the summed input of every step; `\"table\"`: a free embedding per cell; `\"none\"`.",
                    "synaptic_filters": "Banks of leaky integrators on the summed input, with learned time constants starting log-spaced from 2 to 100 ms (4 in both models).",
                    "filter_width": "Channels per filter bank, mapped linearly to the core width; 0 for the core width without a map (small 16, medium 32).",
                    "tie_segments": "Channels whose synapses share a dendritic segment of a cell share one embedding in that cell (true in both models).",
                    "input_mlp": "Hidden width, as a multiple of `width`, of a residual MLP on the input of each step; 0 for none (medium 2).",
                    "readout_input": "The readout sees the input of the step next to the core state (true in both models).",
                    "site_rank": "Dimension of the site embeddings, mapped linearly to the core input after summation; 0 for the full width (small 16, medium 0).",
                },
            },
            {
                "name": "Neuron",
                "summary": "The neuron model: per-event site embeddings, synaptic filter banks, cell embedding, sequence core and readout.",
                "params": {
                    "config": "Architecture.",
                    "cell_features": "`(cells, features)` standardized features of every cell; `load_model` restores them from the checkpoint.",
                },
                "methods": [
                    {
                        "name": "forward",
                        "summary": "Spike logits and voltages for whole input sequences.",
                        "body": (
                            "The model is causal: the outputs of step `t` depend on the input of steps up to `t`. On CUDA the "
                            "filter banks use the `fla` kernels (`pip install flash-linear-attention`); on the CPU they are "
                            "computed by FFT convolution."
                        ),
                        "params": {
                            "inputs": "Dense `(batch, steps, 1278)` input, +1 for an excitatory and -1 for an inhibitory event, or a `Batch` of packed events.",
                            "cell": "`(batch,)` model index of each sequence's cell (`saved[\"cell_index\"]`).",
                            "spikes": "True spikes of earlier steps, read only by models with `spike_feedback`.",
                            "all_samples": "Return every voltage sample of a step, `(batch, steps, voltage_samples)`; the released models have one.",
                            "with_hidden": "Also return the state sequence that the readout sees.",
                        },
                        "returns": [("spike, voltage", "tuple[Tensor, Tensor]", "Spike logits and voltages in model units, `(batch, steps)` each; with `with_hidden`, the states third.")],
                    },
                    {
                        "name": "forward_summed",
                        "summary": "Spike logits and voltages from the summed site rows of each step instead of from events.",
                        "body": "`ContactAdaptation` uses it to weight every event by its contact's efficacy before the sum.",
                        "params": {
                            "summed": "`(batch, steps, rows)` sum of the site rows (`site_table`) of each step's events, signed by channel.",
                            "cell": "`(batch,)` model cell index.",
                        },
                        "returns": [("spike, voltage", "tuple[Tensor, Tensor]", "Spike logits and voltages in model units, `(batch, steps)` each.")],
                    },
                    {
                        "name": "site_table",
                        "summary": "The site embeddings: one row per input channel, per cell when segments are tied.",
                        "params": {},
                        "returns": [("sites", "Tensor", "`(1278, rows)`, or `(cells, 1278, rows)` with `tie_segments`; `rows` is `site_rank` when it is set, otherwise the width of the summed input (core width plus filter-bank channels).")],
                    },
                ],
                "attributes": {
                    "config": "The `ModelConfig`.",
                },
            },
        ],
    },
    {
        "slug": "step",
        "title": "Stepper",
        "description": "Advance a batch of trained neurons one ms at a time.",
        "group": "Models",
        "order": 202,
        "path": "src/axosim/neuron/step.py",
        "module": "axosim.neuron.step",
        "intro": (
            "`Stepper` carries the state of a batch of neurons (filter traces and core states) and advances it "
            "by one ms from that ms's input. Its outputs equal those of `Neuron.forward` on the same sequence. "
            "The [neuron guide](/neurons/#step-one-ms-at-a-time) shows it in use."
        ),
        "symbols": [
            {
                "name": "Stepper",
                "summary": "Millisecond-by-millisecond execution of a `Neuron`.",
                "body": (
                    "Accepts a GRU or LSTM core with `patch=1` and `substeps=1`, and no compartment, soma module, "
                    "branches, spike feedback or input delays; other configurations raise `AssertionError: unsupported "
                    "configuration`. Both released models qualify."
                ),
                "params": {
                    "model": "Trained model.",
                    "cell": "`(batch,)` model cell index of each neuron.",
                },
                "methods": [
                    {
                        "name": "step",
                        "summary": "Advance one ms.",
                        "params": {"events": "`(batch, 1278)` input of the ms: +1 for an excitatory and -1 for an inhibitory event on a channel."},
                        "returns": [("spike, voltage", "tuple[Tensor, Tensor]", "Spike logits and voltages in mV, `(batch,)` each.")],
                    },
                    {
                        "name": "reset",
                        "summary": "Clear the filter traces and core states.",
                        "params": {},
                    },
                ],
            },
        ],
    },
    {
        "slug": "runtime",
        "title": "Population runtime",
        "description": "Population: the fused GPU runtime for connected populations of the small model.",
        "group": "Populations",
        "order": 211,
        "path": "src/axosim/neuron/runtime.py",
        "module": "axosim.neuron.runtime",
        "intro": (
            "`Population` advances every neuron of a population in one Triton kernel per block of 1, 2 or 4 ms, "
            "with the neuron state in registers, then routes the spikes of the block over procedural contacts in a "
            "second kernel. A step needs no host synchronization and can be captured in a CUDA graph. The "
            "[population guide](/populations/) describes the contact model and shows a complete run."
        ),
        "constants": {"SITES": "Synaptic sites per cell; channel `c` and `c + 639` are the excitatory and inhibitory channel of site `c`."},
        "symbols": [
            {
                "name": "Population",
                "summary": "A population of one trained small model on a periodic square sheet, one neuron per grid point.",
                "body": (
                    "The model needs one GRU block, `site_rank > 0`, synaptic filter banks with `filter_width > 0`, "
                    "`readout_input=True`, no input MLP and `patch=1`, which is the small model; other "
                    "configurations raise `AssertionError`. The runtime needs a CUDA GPU and Triton."
                ),
                "params": {
                    "model": "Trained small model; its weights are copied at construction.",
                    "cell": "`(neurons,)` model cell index of each neuron. The number of neurons must be a square.",
                    "threshold": "`(neurons,)` initial spike threshold of each neuron, in logit units.",
                    "inhibitory": "`(neurons,)` bool, the role of each neuron as a source. Its contacts arrive on the inhibitory channel of their site.",
                    "in_degree": "Mean number of contacts each neuron receives.",
                    "inhibitory_contacts": "Share of the received contacts that come from inhibitory neurons (0.44 is the share of inhibitory events in AxoBench's inputs). It sets the out-degrees `k_exc` and `k_inh`.",
                    "sigma": "Standard deviation, in grid spacings, of the Gaussian offset from a source to each of its targets.",
                    "delay_per_cell": "Delay in ms per grid spacing of distance.",
                    "max_delay": "Longest delay in ms.",
                    "seed": "Seed of the contacts and of the in-kernel drive.",
                    "block_rows": "Neurons per program of the neuron kernel.",
                    "target_rate": "Rate in Hz that the homeostatic thresholds aim for.",
                    "homeostasis": "Threshold change per ms per Hz of rate error; 0 keeps the thresholds fixed.",
                    "rate_tau": "Time constant in ms of each neuron's rate estimate.",
                    "block": "ms per neuron-kernel launch: 1, 2 or 4. Every delay is at least `block` ms.",
                },
                "methods": [
                    {
                        "name": "step",
                        "summary": "Advance `block` ms.",
                        "body": (
                            "Afterwards `fired[:count]` holds `4 * neuron + ms` (the ms within the block) of every spike of the "
                            "block. The call launches two kernels and does not synchronize with the host."
                        ),
                        "params": {"extra": "Optional external input, `(block, neurons, site_rank)` float32 sums of signed site rows (rows of `table` for each neuron's cell), added to the input of each ms of the block."},
                    },
                    {
                        "name": "set_drive",
                        "summary": "Generate external drive inside the neuron kernel.",
                        "body": (
                            "Every ms, each neuron of cell `k` receives `mean[k] + chol[k] @ z` with standard normal `z`, a "
                            "Gaussian with the mean and covariance of the site-row input of its cell; the "
                            "[population guide](/populations/#drive-the-population) derives both from Poisson rates. The "
                            "random numbers depend on `seed`, the ms and the neuron."
                        ),
                        "params": {
                            "mean": "`(cells, site_rank)` mean site-row input per ms of each model cell.",
                            "chol": "`(cells, site_rank, site_rank)` Cholesky factor of its covariance.",
                        },
                    },
                    {
                        "name": "reset",
                        "summary": "Clear the neuron states, pending contact events and clock, and set the rate estimates to `target_rate`. The current thresholds and the drive are kept.",
                        "params": {},
                    },
                    {
                        "name": "voltage_mv",
                        "summary": "Voltage in mV at the last ms of the latest block.",
                        "params": {},
                        "returns": [("voltage", "Tensor", "`(neurons,)`.")],
                    },
                ],
                "attributes": {
                    "n": "Number of neurons.",
                    "side": "Side of the sheet, `sqrt(n)`.",
                    "k_exc": "Contacts made by each excitatory neuron.",
                    "k_inh": "Contacts made by each inhibitory neuron.",
                    "table": "`(cells, 1278, site_rank)` signed site rows of every cell, the rows that contacts and external events add.",
                    "threshold": "`(neurons,)` current thresholds, changed by homeostasis.",
                    "rate": "`(neurons,)` rate estimates in Hz.",
                    "spike": "`(neurons,)` int8 spikes of the last ms of the latest block.",
                    "voltage": "`(neurons,)` voltages in model units at the last ms of the latest block.",
                    "fired": "`(capacity,)` int32 spikes of the latest block, `4 * neuron + ms`.",
                    "count": "`(1,)` int32 number of spikes in the latest block. It may exceed `capacity`; spikes beyond it are neither stored nor routed.",
                    "capacity": "Spikes stored per block, `max(1024, n // 32)`.",
                    "t": "`(1,)` int64 simulated time in ms.",
                },
            },
        ],
    },
    {
        "slug": "network",
        "title": "Reference network",
        "description": "Network, Graph, local_graph, PoissonDrive and channel_rates.",
        "group": "Populations",
        "order": 212,
        "path": "src/axosim/neuron/network.py",
        "module": "axosim.neuron.network",
        "intro": (
            "A plain PyTorch population at 1 ms with an explicit contact graph. Every neuron runs a `Stepper` on "
            "the full 1,278-channel input of its cell, so the network accepts any model that `Stepper` accepts and "
            "returns each neuron's input of every ms. The [network guide](/network/) shows a run."
        ),
        "symbols": [
            {
                "name": "Graph",
                "kind": "dataclass",
                "summary": "Contacts grouped by source: `start[s]:start[s + 1]` index the `target`, `site` and `delay` of the contacts of neuron `s`.",
                "params": {
                    "start": "`(neurons + 1,)` offsets of each source's contacts.",
                    "target": "`(contacts,)` target neuron of each contact.",
                    "site": "`(contacts,)` synaptic site (0 to 638) of each contact.",
                    "delay": "`(contacts,)` delay in ms of each contact.",
                    "inhibitory": "`(neurons,)` bool, the role of each neuron as a source.",
                },
                "attributes": {"neurons": "Number of neurons (a property)."},
            },
            {
                "name": "local_graph",
                "summary": "A local graph on the unit torus with distance-dependent delays.",
                "body": (
                    "Neurons get uniform positions. Each neuron receives `in_degree` contacts: a share `inhibitory_contacts` from "
                    "inhibitory neurons, a share `1 - long_range` from neurons near a Gaussian offset of standard deviation "
                    "`radius` around it, the rest from anywhere. Self-contacts are dropped. The delay of a contact is "
                    "`min_delay + delay_per_unit * distance` plus an exponential jitter of mean 1 ms, rounded and clipped "
                    "to `[min_delay, max_delay]`; sites are uniform."
                ),
                "params": {
                    "neurons": "Number of neurons.",
                    "in_degree": "Contacts received by each neuron.",
                    "inhibitory_share": "Share of inhibitory neurons.",
                    "inhibitory_contacts": "Share of each neuron's contacts that come from inhibitory neurons.",
                    "radius": "Standard deviation of the local offsets, in units of the torus side.",
                    "long_range": "Share of contacts from uniformly drawn sources.",
                    "min_delay": "Shortest delay in ms.",
                    "delay_per_unit": "Delay in ms per unit distance.",
                    "max_delay": "Longest delay in ms.",
                    "seed": "Seed of the NumPy generator.",
                },
                "returns": [("graph", "Graph", "Contacts on the CPU.")],
            },
            {
                "name": "Network",
                "summary": "A connected population of `Stepper` neurons with explicit contacts.",
                "body": (
                    "A neuron fires when its spike logit crosses its threshold from below, at most once per crossing and "
                    "not within two ms of its last spike. Each spike puts an event on the target's channel of every "
                    "contact (the site's excitatory or inhibitory channel by the source's role) after the contact's delay; "
                    "events that reach one channel in the same ms count once, as in AxoBench."
                ),
                "params": {
                    "model": "Trained model; it is moved to `device` and put in evaluation mode.",
                    "graph": "Contacts.",
                    "cell": "`(neurons,)` model cell index of each neuron.",
                    "threshold": "`(neurons,)` initial spike thresholds in logit units.",
                    "device": "Device of the network.",
                    "target_rate": "Rate in Hz that the homeostatic thresholds aim for.",
                    "homeostasis": "Threshold change per ms per Hz of rate error; 0 keeps the thresholds fixed.",
                    "rate_tau": "Time constant in ms of each neuron's rate estimate.",
                },
                "methods": [
                    {
                        "name": "step",
                        "summary": "Advance one ms.",
                        "params": {"external": "Optional `(neurons, 1278)` int8 external events; they fill the channels that carry no recurrent event in this ms."},
                        "returns": [("events, spikes, voltage", "tuple[Tensor, Tensor, Tensor]", "The `(neurons, 1278)` int8 input of the ms, the `(neurons,)` bool spikes and the `(neurons,)` voltages in mV.")],
                    },
                ],
                "attributes": {
                    "threshold": "`(neurons,)` current thresholds.",
                    "rate": "`(neurons,)` rate estimates in Hz.",
                    "t": "Simulated time in ms.",
                },
            },
            {
                "name": "PoissonDrive",
                "summary": "External events: Poisson on every channel, modulated per neuron by a slow log-normal gain.",
                "body": "The log gain of each neuron follows an Ornstein-Uhlenbeck process with time constant `tau` and stationary standard deviation `spread`.",
                "params": {
                    "rates": "`(1278,)` events per ms of each channel, for instance from `channel_rates`.",
                    "neurons": "Number of neurons.",
                    "scale": "Factor on all rates.",
                    "spread": "Standard deviation of the log gain.",
                    "tau": "Time constant of the log gain in ms.",
                    "device": "Device of the generated events.",
                    "seed": "Seed of the generator.",
                },
                "methods": [
                    {
                        "name": "step",
                        "summary": "Events of one ms.",
                        "params": {},
                        "returns": [("events", "Tensor", "`(neurons, 1278)` int8, +1 on excitatory and -1 on inhibitory channels.")],
                    },
                ],
            },
            {
                "name": "channel_rates",
                "summary": "Mean events per ms of every channel over packed AxoBench training traces.",
                "params": {
                    "data": "Packed dataset root; the training split is read.",
                    "cells": "Cells whose traces are averaged.",
                    "traces_per_cell": "Traces read per cell.",
                },
                "returns": [("rates", "Tensor", "`(1278,)` float32.")],
            },
        ],
    },
    {
        "slug": "adaptation",
        "title": "Contact adaptation",
        "description": "ContactAdaptation and CudaGraphAdaptationStep.",
        "group": "Populations",
        "order": 213,
        "path": "src/axosim/neuron/adapt.py",
        "module": "axosim.neuron.adapt",
        "intro": (
            "`ContactAdaptation` learns one efficacy per contact through a frozen model, with full backpropagation "
            "through time; `CudaGraphAdaptationStep` captures a fixed-shape update in a CUDA graph. The "
            "[adaptation guide](/adaptation/) shows both."
        ),
        "symbols": [
            {
                "name": "ContactAdaptation",
                "summary": "Trainable log-efficacies of a population's contacts in front of a frozen model.",
                "body": (
                    "Each event adds its site row, scaled by the exponential of its contact's log-efficacy, to the target's "
                    "input of its ms. With all log-efficacies at 0 and at most one event per channel and ms, the outputs "
                    "equal those of `Neuron.forward`. The constructor puts the model in training mode (the cuDNN GRU "
                    "backward needs it) and turns off the gradients of its parameters, in place; the model must have "
                    "`dropout=0`."
                ),
                "params": {
                    "model": "Trained model.",
                    "cell": "`(neurons,)` model cell index of each neuron.",
                    "contact_target": "`(contacts,)` target neuron of each contact.",
                    "contact_channel": "`(contacts,)` input channel of each contact: its site, plus 639 for an inhibitory source.",
                },
                "methods": [
                    {
                        "name": "forward",
                        "summary": "Spike logits and voltages of every neuron over a window.",
                        "params": {
                            "contact": "`(events,)` contact of every event in the window.",
                            "step": "`(events,)` ms of every event, from 0 to `steps - 1`.",
                            "steps": "Length of the window in ms.",
                        },
                        "returns": [("spike, voltage", "tuple[Tensor, Tensor]", "Spike logits and voltages in model units, `(neurons, steps)` each.")],
                    },
                ],
                "attributes": {
                    "log_efficacy": "`(contacts,)` trainable log-efficacies, initially 0.",
                    "model": "The frozen model.",
                },
            },
            {
                "name": "CudaGraphAdaptationStep",
                "path": "src/axosim/adaptation.py",
                "module": "axosim.adaptation",
                "kind": "dataclass",
                "summary": "A captured forward, loss, backward and optimizer update. Construct it with `capture`.",
                "params": {
                    "module": "The module whose forward is captured.",
                    "optimizer": "Its optimizer.",
                    "static_inputs": "Input buffer read by the graph.",
                    "static_targets": "Target buffer read by the graph.",
                    "graph": "The captured `torch.cuda.CUDAGraph`.",
                    "static_loss": "Loss tensor written by the graph.",
                },
                "methods": [
                    {
                        "name": "capture",
                        "summary": "Capture one update without applying it.",
                        "body": (
                            "Runs `warmup_steps` updates on a side stream, captures one more, then restores the module's state "
                            "dictionary and the optimizer state. The module, inputs, targets and parameters must be on CUDA; "
                            "`torch.optim.Adam` and `AdamW` need `capturable=True`. Drop "
                            "every reference to an earlier loss or output of the module before capturing."
                        ),
                        "params": {
                            "module": "Module called as `module(inputs)`.",
                            "optimizer": "Capturable optimizer of the adapted parameters.",
                            "example_inputs": "Inputs that fix the shape and dtype.",
                            "example_targets": "Targets that fix the shape and dtype.",
                            "loss_function": "`loss_function(prediction, targets)` returning a scalar.",
                            "warmup_steps": "Updates run before the capture.",
                            "gradient_transform": "Zero-argument callable run after the backward pass, for instance gradient clipping.",
                        },
                        "returns": [("step", "CudaGraphAdaptationStep", "The captured update.")],
                    },
                    {
                        "name": "__call__",
                        "summary": "Copy new inputs and targets into the static buffers and replay the update.",
                        "body": "Raises `ValueError` when a shape or dtype differs from the captured one.",
                        "params": {
                            "inputs": "Inputs of the captured shape and dtype.",
                            "targets": "Targets of the captured shape and dtype.",
                            "synchronize": "Wait for the GPU before returning.",
                        },
                        "returns": [("loss", "Tensor", "Detached copy of the update's loss.")],
                    },
                ],
            },
        ],
    },
    {
        "slug": "data",
        "title": "Packed data",
        "description": "Pack AxoBench v2 into flat event arrays and read windows of it as batches.",
        "group": "Data and evaluation",
        "order": 221,
        "path": "src/axosim/neuron/data.py",
        "module": "axosim.neuron.data",
        "intro": (
            "AxoBench v2 stores the input of a trace as a dense `(6000, 1278)` int8 array of which about 1% is "
            "nonzero. `pack` rewrites a dataset root into flat arrays per split and cell: the channel of every event "
            "in time order, the event count up to each ms, the somatic voltage and the spikes. Events are +1 on the "
            "639 excitatory and -1 on the 639 inhibitory channels, so the channel alone identifies an event. "
            "`Traces` memory-maps the packed arrays and cuts windows out of them. The "
            "[evaluation guide](/evaluation/) shows the commands in order."
        ),
        "constants": {
            "STEPS": "ms per AxoBench trace.",
            "CHANNELS": "Input channels per cell.",
            "EXCITATORY": "Number of excitatory channels; channels from here on are inhibitory.",
            "SPLITS": "Dataset splits.",
        },
        "cli": {
            "command": "python -m axosim.neuron.data",
            "summary": "Pack a dataset root (`pack`), or with `--fine-voltage` add the 4 kHz voltage to packed splits (`pack_fine_voltage`).",
            "options": {
                "root": "AxoBench v2 dataset root, such as `~/.cache/axobench/v2/minimal`.",
                "out": "Output root.",
                "--parts": "Comma-separated splits to pack, and `ood` for the out-of-distribution pairs.",
                "--workers": "Worker processes.",
                "--fine-voltage": "Add the 4 kHz voltage (`soma_fine.bin`) to the packed splits instead of packing.",
            },
        },
        "symbols": [
            {
                "name": "pack",
                "summary": "Pack the splits and the out-of-distribution folders of a dataset root.",
                "body": (
                    "Writes `<out>/<split>/<cell>/` and, for every condition, `<out>/ood/<condition>/baseline/<cell>/` and "
                    "`.../intervention/<cell>/`, each with `channels.bin`, `offsets.bin`, `soma_mv.bin`, `spikes.bin`, "
                    "`starts.npy` and `ids.json`, and copies `morphologies.json`. Folders that are complete are skipped."
                ),
                "params": {
                    "root": "Dataset root with the folders that `parts` names (`train`, `val`, `test`, `ood`).",
                    "out": "Output root.",
                    "parts": "Splits to pack, and `\"ood\"`.",
                    "workers": "Worker processes.",
                },
            },
            {
                "name": "pack_fine_voltage",
                "summary": "Add the 4 kHz somatic voltage to packed splits, as float16 `soma_fine.bin`.",
                "params": {
                    "root": "Dataset root.",
                    "out": "Packed root.",
                    "splits": "Splits to extend.",
                    "workers": "Worker processes.",
                },
            },
            {
                "name": "Batch",
                "kind": "dataclass",
                "summary": "A batch of windows whose input events are stored once, ordered by window and ms.",
                "params": {
                    "channels": "`(events,)` channel of every event.",
                    "counts": "`(batch, steps)` number of events in each ms.",
                    "soma_mv": "`(batch, steps)` somatic voltage in mV.",
                    "spikes": "`(batch, steps)` spikes, 0 or 1.",
                    "cell": "`(batch,)` index into `Traces.cells`.",
                    "soma_fine": "`(batch, steps, 4)` voltage at t, t + 0.25, t + 0.5 and t + 0.75 ms, when read with `fine_voltage`.",
                    "states": "`(batch, steps, variables)` standardized internal states of the detailed model, when read with `states`.",
                },
                "methods": [
                    {"name": "to", "summary": "The batch on another device.", "params": {"device": "Target device."}, "returns": [("batch", "Batch", "")]},
                    {"name": "cat", "summary": "The windows of two batches (a static method).", "params": {"first": "First batch.", "second": "Second batch."}, "returns": [("batch", "Batch", "")]},
                    {"name": "dense_input", "summary": "The dense input.", "params": {}, "returns": [("inputs", "Tensor", "`(batch, steps, 1278)`, +1 for excitatory and -1 for inhibitory events.")]},
                ],
            },
            {
                "name": "Traces",
                "summary": "Packed traces of some cells, concatenated in cell order.",
                "params": {
                    "folder": "A packed split folder, such as `<out>/val`, or several whose traces of a cell are joined.",
                    "cells": "Cell names.",
                    "limit_per_cell": "Read at most this many traces per cell.",
                    "fine_voltage": "Also read the 4 kHz voltage.",
                    "states": "Also read the internal states recorded next to a folder (`states.bin`, names in `states.json`), standardized per cell and variable; NaN for traces without them.",
                },
                "methods": [
                    {
                        "name": "batch",
                        "summary": "Windows `[first_step, first_step + steps)` of the given traces.",
                        "params": {
                            "traces": "Indices of the traces.",
                            "first_step": "First ms of each window, one for all or one per trace.",
                            "steps": "Length of the windows in ms.",
                        },
                        "returns": [("batch", "Batch", "On the CPU.")],
                    },
                ],
                "attributes": {
                    "cells": "Cell names; `Batch.cell` indexes this list.",
                    "ids": "AxoBench sample id of every trace (a property).",
                },
            },
        ],
    },
    {
        "slug": "evaluate",
        "title": "Evaluation",
        "description": "Score a model with the AxoBench metric set: Mean F1, event error and subthreshold error.",
        "group": "Data and evaluation",
        "order": 222,
        "path": "src/axosim/neuron/evaluate.py",
        "module": "axosim.neuron.evaluate",
        "intro": (
            "The evaluation reads packed AxoBench v2 data and applies AxoBench's `metric_set` per cell, with the "
            "spike threshold of each cell fitted to its spike count on validation traces. It needs AxoBench with "
            "`axobench.metrics.metric_set` (the `main` branch). The [evaluation guide](/evaluation/) defines the "
            "metrics and shows the commands."
        ),
        "constants": {
            "IGNORED_STEPS": "ms at the start of every trace that no metric counts.",
            "METRICS": "Keys of the reported metrics.",
        },
        "cli": {
            "command": "python -m axosim.neuron.evaluate",
            "summary": "Evaluate a checkpoint and print the result of `evaluate` (or `evaluate_ood` with `--split ood`) as JSON.",
            "options": {
                "checkpoint": "Checkpoint file written by `save_model`.",
                "--data": "Packed dataset root.",
                "--split": "`val`, `test` or `ood`.",
                "--own-spikes": "Run a spike-feedback model on its own spikes.",
                "--limit": "Scored traces per cell.",
                "--cells": "Comma-separated cells; by default the checkpoint's training cells that the split holds.",
            },
        },
        "symbols": [
            {
                "name": "evaluate",
                "summary": "Score cells on one split.",
                "body": (
                    "For each cell, the spike threshold is the one at which the predicted spike count on validation "
                    "traces equals the true count: the first `calibration` validation traces when the validation or the "
                    "training split is scored, all of them otherwise. On the validation split the remaining traces are "
                    "scored. The event thresholds of the voltage metrics come from the scored traces."
                ),
                "params": {
                    "model": "Model.",
                    "data": "Packed dataset root.",
                    "cell_index": "Model index of each cell name (`saved[\"cell_index\"]`).",
                    "cells": "Cells to score.",
                    "device": "Device of the model.",
                    "split": "`\"val\"`, `\"test\"` or `\"train\"`.",
                    "calibration": "Validation traces used for the threshold when the validation or training split is scored.",
                    "limit": "Scored traces per cell; `None` for all.",
                    "own_spikes": "Run a spike-feedback model on its own spikes; the released models have no spike feedback.",
                },
                "returns": [("result", "dict", "`{cell: {\"mean_f1\", \"event_error_mv\", \"subthreshold_error_mv\"}}` and `\"mean\"`, the mean over the cells.")],
            },
            {
                "name": "evaluate_ood",
                "summary": "Score the changed inputs of every out-of-distribution condition.",
                "body": (
                    "The spike threshold of a cell comes from all its validation traces and the event thresholds from its "
                    "unchanged test traces. A metric that is undefined for a cell under a condition (no spikes or no event "
                    "steps) is left out of that condition's mean."
                ),
                "params": {
                    "model": "Model.",
                    "data": "Packed dataset root with `val`, `test` and `ood`.",
                    "cell_index": "Model index of each cell name.",
                    "cells": "Cells to score.",
                    "device": "Device of the model.",
                },
                "returns": [("result", "dict", "`{condition: {\"mean_f1\", \"event_error_mv\", \"subthreshold_error_mv\"}}`, means over the cells.")],
            },
            {
                "name": "predict",
                "summary": "Spike scores and voltages for full traces.",
                "params": {
                    "model": "Model.",
                    "traces": "Packed traces.",
                    "rows": "Indices of the traces.",
                    "cell": "Model cell index used for every trace.",
                    "device": "Device of the model.",
                    "batch_size": "Traces per forward pass.",
                },
                "returns": [("scores, voltage", "tuple[ndarray, ndarray]", "Spike logits and voltages in mV, `(traces, 6000)` each.")],
            },
            {
                "name": "format_row",
                "summary": "One line with the three metrics of a result entry.",
                "params": {"metrics": "A result entry, such as `result[\"mean\"]`."},
                "returns": [("line", "str", "")],
            },
        ],
    },
]


# ---------------------------------------------------------------------------------------------


class Source:
    def __init__(self, checkout: Path, revision: str):
        self.checkout, self.revision = checkout, revision
        self.commit = git(checkout, "rev-parse", f"{revision}^{{commit}}").strip()
        self.trees: dict[str, ast.Module] = {}

    def tree(self, path: str) -> ast.Module:
        if path not in self.trees:
            self.trees[path] = ast.parse(git(self.checkout, "show", f"{self.commit}:{path}"))
        return self.trees[path]

    def link(self, path: str, node: ast.AST) -> str:
        start = min([node.lineno] + [d.lineno for d in getattr(node, "decorator_list", [])])
        return f"{REPOSITORY}/blob/{self.commit}/{path}#L{start}-L{node.end_lineno}"


def git(checkout: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(checkout), *args], check=True, capture_output=True, text=True).stdout


def find(tree: ast.Module | ast.ClassDef, name: str) -> ast.AST:
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node.name == name:
            return node
    raise SystemExit(f"{name} not found")


def is_dataclass(node: ast.ClassDef) -> bool:
    return any((isinstance(d, ast.Name) and d.id == "dataclass") or (isinstance(d, ast.Call) and getattr(d.func, "id", "") == "dataclass")
               for d in node.decorator_list)


def parameters(node: ast.AST) -> list[dict]:
    """Name, annotation, default and kind of every parameter, without self and cls."""
    if isinstance(node, ast.ClassDef):
        if is_dataclass(node):
            return [{"name": item.target.id, "annotation": ast.unparse(item.annotation),
                     "default": None if item.value is None else ast.unparse(item.value), "kind": "field"}
                    for item in node.body if isinstance(item, ast.AnnAssign) and isinstance(item.target, ast.Name)]
        node = find(node, "__init__")
    args = node.args
    positional = args.posonlyargs + args.args
    defaults = [None] * (len(positional) - len(args.defaults)) + list(args.defaults)
    out = []
    for arg, default in zip(positional, defaults):
        if arg.arg in ("self", "cls"):
            continue
        out.append({"name": arg.arg, "annotation": ast.unparse(arg.annotation) if arg.annotation else None,
                    "default": None if default is None else ast.unparse(default), "kind": "positional"})
    if args.vararg:
        out.append({"name": args.vararg.arg, "annotation": None, "default": None, "kind": "varargs"})
    for arg, default in zip(args.kwonlyargs, args.kw_defaults):
        out.append({"name": arg.arg, "annotation": ast.unparse(arg.annotation) if arg.annotation else None,
                    "default": None if default is None else ast.unparse(default), "kind": "keyword"})
    if args.kwarg:
        out.append({"name": args.kwarg.arg, "annotation": None, "default": None, "kind": "kwargs"})
    return out


def signature(qualified: str, params: list[dict], subset: set[str] | None = None, returns: str | None = None) -> str:
    parts, star = [], False
    shown = [p for p in params if subset is None or p["name"] in subset]
    for p in shown:
        if p["kind"] == "keyword" and not star:
            parts.append("*")
            star = True
        prefix = {"varargs": "*", "kwargs": "**"}.get(p["kind"], "")
        text = prefix + p["name"] + (f": {p['annotation']}" if p["annotation"] else "")
        if p["default"] is not None:
            text += f" = {p['default']}" if p["annotation"] else f"={p['default']}"
        parts.append(text)
    if subset is not None and len(shown) < len(params):
        parts.append("...")
    one_line = f"{qualified}({', '.join(parts)})" + (f" -> {returns}" if returns else "")
    if len(one_line) <= 88:
        return one_line
    body = ",\n".join("    " + part for part in parts)
    return f"{qualified}(\n{body},\n)" + (f" -> {returns}" if returns else "")


def check(kind: str, owner: str, documented, actual, subset: bool = False) -> None:
    documented, actual = set(documented), set(actual)
    missing_in_source = documented - actual
    undocumented = set() if subset else actual - documented
    if missing_in_source or undocumented:
        raise SystemExit(f"{owner}: {kind} not in the source {sorted(missing_in_source)}, undocumented {sorted(undocumented)}")


def assigned_attributes(node: ast.ClassDef) -> set[str]:
    names = set()
    for item in ast.walk(node):
        targets = item.targets if isinstance(item, ast.Assign) else [item.target] if isinstance(item, (ast.AnnAssign, ast.AugAssign)) else []
        for target in targets:
            for element in (target.elts if isinstance(target, ast.Tuple) else [target]):
                if isinstance(element, ast.Attribute) and isinstance(element.value, ast.Name) and element.value.id == "self":
                    names.add(element.attr)
    for item in node.body:
        if isinstance(item, ast.FunctionDef) and any(getattr(d, "id", "") == "property" for d in item.decorator_list):
            names.add(item.name)
        if isinstance(item, ast.AnnAssign) and isinstance(item.target, ast.Name):
            names.add(item.target.id)
    return names


def constants(tree: ast.Module) -> dict[str, str]:
    out = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            out[node.targets[0].id] = ast.unparse(node.value)
    return out


def cli_options(tree: ast.Module) -> dict[str, dict]:
    """Options of the ``parser.add_argument`` calls in the module's main block."""
    out = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and getattr(node.func, "attr", "") == "add_argument":
            name = node.args[0].value
            keywords = {k.arg: k.value for k in node.keywords}
            info = {"positional": not name.startswith("-")}
            if "default" in keywords:
                info["default"] = ast.unparse(keywords["default"])
            if "action" in keywords:
                info["action"] = keywords["action"].value
            if "type" in keywords:
                info["type"] = ast.unparse(keywords["type"])
            out[name] = info
    return out


def escape(text: str) -> str:
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def inline(text: str) -> str:
    """Markdown code spans and links inside the HTML of a description list."""
    import re

    parts = re.split(r"(`[^`]+`)", text)
    out = []
    for part in parts:
        if part.startswith("`") and part.endswith("`"):
            out.append(f"<code>{escape(part[1:-1])}</code>")
        else:
            out.append(re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', escape(part)))
    return "".join(out)


def anchor(*names: str) -> str:
    return "api-" + "-".join(n.lower().strip("_").replace("_", "-") for n in names)


def parameter_list(params: list[dict], descriptions: dict[str, str]) -> list[str]:
    lines = ['<p class="api-label">Parameters</p>', "", '<dl class="api-parameters">']
    for p in params:
        if p["name"] not in descriptions:
            continue
        kind = {"varargs": "*", "kwargs": "**"}.get(p["kind"], "")
        typing = f' <span class="api-type">{escape(p["annotation"])}</span>' if p["annotation"] else ""
        if p["kind"] in ("varargs", "kwargs"):
            default = "optional."
        elif p["default"] is None:
            default = "required." if p["kind"] != "field" else "required."
        else:
            default = f'{"keyword-only, " if p["kind"] == "keyword" else ""}default <code>{escape(p["default"])}</code>.'
        lines.append(f"<dt><code>{kind}{p['name']}</code>{typing}</dt>")
        lines.append(f'<dd><span class="api-default">{default}</span> {inline(descriptions[p["name"]])}</dd>')
    lines += ["</dl>", ""]
    return lines


def returns_list(returns) -> list[str]:
    lines = ['<p class="api-label">Returns</p>', "", '<dl class="api-parameters">']
    for name, typing, text in returns:
        lines.append(f'<dt><code>{escape(name)}</code> <span class="api-type">{escape(typing)}</span></dt>')
        lines.append(f"<dd>{inline(text)}</dd>")
    lines += ["</dl>", ""]
    return lines


def signature_block(code: str, link: str) -> list[str]:
    return ['<div class="api-signature">', "", "```python", code, "```", "", f"[Source]({link})", "", "</div>", ""]


def render_symbol(source: Source, page: dict, symbol: dict) -> list[str]:
    path, module = symbol.get("path", page["path"]), symbol.get("module", page["module"])
    tree = source.tree(path)
    node = find(tree, symbol["name"])
    params = parameters(node)
    subset = symbol.get("subset", False)
    check("parameters", symbol["name"], symbol["params"], [p["name"] for p in params], subset)
    returns_annotation = None
    if isinstance(node, ast.FunctionDef) and node.returns is not None:
        returns_annotation = ast.unparse(node.returns)
    code = signature(f"{module}.{symbol['name']}", params, set(symbol["params"]) if subset else None, returns_annotation)
    lines = [f'<section class="api-symbol" id="{anchor(symbol["name"])}">', "", f"## {symbol['name']}", ""]
    lines += signature_block(code, source.link(path, node))
    lines += [symbol["summary"], ""]
    if symbol.get("body"):
        lines += [symbol["body"], ""]
    if symbol["params"]:
        lines += parameter_list(params, symbol["params"])
    if symbol.get("returns"):
        lines += returns_list(symbol["returns"])
    if symbol.get("attributes"):
        assert isinstance(node, ast.ClassDef), symbol["name"]
        check("attributes", symbol["name"], symbol["attributes"], assigned_attributes(node), subset=True)
        lines += ['<p class="api-label">Attributes</p>', "", '<dl class="api-attributes">']
        for name, text in symbol["attributes"].items():
            lines += [f"<dt><code>{name}</code></dt>", f"<dd>{inline(text)}</dd>"]
        lines += ["</dl>", ""]
    for method in symbol.get("methods", []):
        assert isinstance(node, ast.ClassDef), symbol["name"]
        lines += render_method(source, path, module, node, method)
    lines += ["</section>", ""]
    return lines


def render_method(source: Source, path: str, module: str, owner: ast.ClassDef, method: dict) -> list[str]:
    node = find(owner, method["name"])
    params = parameters(node)
    check("parameters", f"{owner.name}.{method['name']}", method["params"], [p["name"] for p in params])
    decorators = [ast.unparse(d) for d in node.decorator_list if ast.unparse(d) in ("staticmethod", "classmethod")]
    returns = ast.unparse(node.returns) if node.returns is not None else None
    code = "\n".join(f"@{d}" for d in decorators) + ("\n" if decorators else "")
    code += signature(f"{owner.name}.{method['name']}", params, None, returns)
    lines = [f'<section class="api-method" id="{anchor(owner.name, method["name"])}">', "", f"### {owner.name}.{method['name']}", ""]
    lines += signature_block(code, source.link(path, node))
    lines += [method["summary"], ""]
    if method.get("body"):
        lines += [method["body"], ""]
    if method["params"]:
        lines += parameter_list(params, method["params"])
    if method.get("returns"):
        lines += returns_list(method["returns"])
    lines += ["</section>", ""]
    return lines


def render_page(source: Source, page: dict) -> str:
    tree = source.tree(page["path"])
    lines = ["---", f"title: {json.dumps(page['title'])}", f"description: {json.dumps(page['description'])}", "section: API reference",
             f"apiGroup: {page['group']}", f"order: {page['order']}", "---", "", page["intro"], ""]
    lines += [f"Module `{page['module']}`, revision [`{source.commit[:7]}`]({REPOSITORY}/tree/{source.commit}).", ""]
    if page.get("constants"):
        values = constants(tree)
        check("constants", page["module"], page["constants"], values, subset=True)
        lines += ["| Constant | Value | Meaning |", "| --- | --- | --- |"]
        for name, text in page["constants"].items():
            lines.append(f"| `{name}` | `{values[name]}` | {text} |")
        lines.append("")
    for symbol in page["symbols"]:
        lines += render_symbol(source, page, symbol)
    if page.get("cli"):
        cli = page["cli"]
        options = cli_options(tree)
        check("options", cli["command"], cli["options"], options)
        lines += ['<section class="api-symbol" id="api-command-line">', "", "## Command line", "", "```bash",
                  f"{cli['command']} --help", "```", "", cli["summary"], "", '<dl class="api-parameters">']
        for name, text in cli["options"].items():
            info = options[name]
            if info["positional"]:
                note = "required."
            elif info.get("action") == "store_true":
                note = "flag."
            elif "default" in info:
                default = info["default"]
                if default.startswith("Path("):
                    default = ast.literal_eval(default[len("Path("):default.index(")")])
                note = f"default <code>{escape(default)}</code>."
            else:
                note = "default <code>None</code>."
            lines += [f"<dt><code>{name}</code></dt>", f'<dd><span class="api-default">{note}</span> {inline(text)}</dd>']
        lines += ["</dl>", "", "</section>", ""]
    return "\n".join(lines).rstrip() + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate the AxoSim API pages from a pinned revision.")
    parser.add_argument("--source", type=Path, default=Path("../AxoSim"), help="AxoSim git checkout")
    parser.add_argument("--revision", default="HEAD", help="commit, branch or tag to document")
    args = parser.parse_args()
    source = Source(args.source.resolve(), args.revision)
    OUT.mkdir(parents=True, exist_ok=True)
    for page in PAGES:
        (OUT / f"{page['slug']}.md").write_text(render_page(source, page))
        print(f"wrote api/{page['slug']}.md")
    print(f"revision {source.commit}")


if __name__ == "__main__":
    main()
