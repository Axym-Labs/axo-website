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

Two modules are used by import path and as command-line tools: [`axosim.neuron.data`](/api/data/) packs AxoBench v2 and reads it, and [`axosim.neuron.evaluate`](/api/evaluate/) scores a model.

The pages are generated from revision [`98327e0`](https://github.com/Axym-Labs/axosim/tree/98327e0118aa8d424af482639900d11998332a3d) of the source: the signatures, defaults, constants and options come from parsing the source, and the source links point to that revision (the repository requires access). Regenerate them after a change with `python scripts/generate-api.py --source ../AxoSim --revision <commit>`.
