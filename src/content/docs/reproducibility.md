---
title: Reproduce results
description: What to record with a result, how to reproduce the fidelity and runtime numbers, and which parts are deterministic.
section: Guides
order: 75
---

## Record the identity of a result

A result depends on the model, the data, the software and, for timings, the hardware and the measurement boundary. Record with every result:

- the AxoSim version (`pip show axosim`) and, from a checkout, the commit;
- the checkpoint: the released name with the Hub revision of [Axym-Labs/AxoSim](https://huggingface.co/Axym-Labs/AxoSim) (`load_pretrained(name, revision=...)`), or the SHA-256 of the file;
- the data: the AxoBench v2 variant and Hub revision (`axobench download-data --revision`), the split and the scored cells;
- the versions of PyTorch, Triton, AxoBench and, if installed, flash-linear-attention, and the GPU;
- for a timing, what it includes: the population size, contacts per neuron, block size, drive, warm-up, repetitions and synchronization, or for an update the window, the contacts and which of forward, loss, backward, clipping and optimizer step it covers.

## Reproduce the documented numbers

The fidelity of the released models comes from the evaluation on the test split of AxoBench v2 ([evaluate on AxoBench](/evaluation/)):

```bash
axobench download-data --splits val,test
python -m axosim.neuron.data ~/.cache/axobench/v2/minimal ~/.cache/axosim/packed --parts val,test
python -m axosim.neuron.evaluate "$(hf download Axym-Labs/AxoSim small.pt --quiet)" --split test
```

It prints Mean F1 0.4758, event error 11.87 mV and subthreshold error 1.075 mV for the small model as the mean over the 12 training cells; the medium model gives 0.589, 10.68 mV and 0.908 mV, and the large model 0.634, 10.16 mV and 0.846 mV. The threshold of each cell comes from all 250 of its validation traces, so the result does not depend on a random choice.

The throughput figures were measured on an RTX 5090 as replays of a captured CUDA graph of 100 ms (25 steps of 4 ms blocks), after three eager steps and a warm-up of three replays, with the time taken between two synchronizations; the population had 20% inhibitory neurons, the drive came from AxoBench's mean channel rates (drawn either by PyTorch operations in the graph and passed as `extra`, or in the kernel from `set_drive`), and the thresholds started from the count-matched ones minus 1.5 with homeostasis towards 4 Hz. The adaptation figure is the mean time of five complete eager updates after two warm-up updates, each over chunks of 8,192 neurons with accumulated gradients and one Adam step.

## Know what is deterministic

- `load_pretrained` with a fixed revision returns the same weights, and `local_graph`, `PoissonDrive` and the contacts of `Population` depend only on their seeds.
- The evaluation is deterministic up to the floating-point order of the GPU kernels.
- `Population` adds contact rows with atomic operations in no fixed order, so spike times, and with them rates, vary slightly from run to run even with the same seed; its in-kernel drive depends on the seed, the ms and the neuron and is reproducible on its own.
- `Stepper` and `Network` run cuDNN's GRU and plain matrix products and repeat on one GPU and library version; the backward pass of `ContactAdaptation` sums gradients with atomic operations, so its updates vary in the last digits.

## Report a problem

The [troubleshooting page](/troubleshooting/) lists the common errors. For anything else, send a minimal script with the identities above and the full message.
