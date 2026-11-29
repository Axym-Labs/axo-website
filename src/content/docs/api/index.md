---
title: API reference
description: Public names, modules, signatures, defaults and command-line options of AxoSim.
section: API reference
order: 200
---

The package exports its public names lazily, so `import axosim` stays light and loads PyTorch, Triton or the filter kernels only when a name is used:

| Name | Module | Reference |
| --- | --- | --- |
| `ModelConfig`, `Neuron` | `axosim.neuron.models` | [Neuron models](/api/models/) |
| `load_pretrained`, `load_model`, `save_model` | `axosim.neuron.models` | [Neuron models](/api/models/#api-load-pretrained) |
| `Stepper` | `axosim.neuron.step` | [Stepper](/api/step/) |
| `Population` | `axosim.neuron.runtime` | [Population runtime](/api/runtime/) |
| `Network`, `Graph`, `local_graph`, `PoissonDrive` | `axosim.neuron.network` | [Reference network](/api/network/) |
| `ContactAdaptation` | `axosim.neuron.adapt` | [Contact adaptation](/api/adaptation/) |
| `CudaGraphAdaptationStep` | `axosim.adaptation` | [Contact adaptation](/api/adaptation/#api-cudagraphadaptationstep) |

Two modules are used by import path and as command-line tools: [`axosim.neuron.data`](/api/data/) packs AxoBench v2 and reads it, and [`axosim.neuron.evaluate`](/api/evaluate/) scores a model. Every page lists its module's constants, the classes and functions with their arguments, defaults, shapes, dtypes and units, and a short example with what it prints; the [neuron models](/api/models/#checkpoint-format) page describes the checkpoint format.

The pages are generated from revision [`76b4a8c`](https://github.com/Axym-Labs/axosim/tree/76b4a8ca17d14f21a6b86c417bee2c31430e32af) of the source: the signatures, defaults, constants and options come from parsing the source, and the source links point to that revision (the repository requires access). Regenerate them after a change with `python scripts/generate-api.py --source ../AxoSim --revision <commit>`, which also fails when a public class, function or method of a documented module has no entry, and run the examples with `python scripts/check-api-examples.py --python <interpreter with axosim> --workdir <folder with ./packed>`.
