---
title: Installation
description: Install AxoSim from PyPI with the Hub download and AxoBench, and check the GPU dependencies.
section: Get started
order: 10
---

## Install AxoSim

AxoSim needs Python 3.10 or newer, PyTorch 2.0 or newer and NumPy. Install it in a virtual environment with two extras: `hub`, which `load_pretrained` uses to download the released checkpoints, and `bench`, which brings [AxoBench](https://pypi.org/project/axobench/) 0.2.2 for the evaluation and the data download:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install 'axosim[hub,bench]'
```

`pip install axosim` alone installs the models, the population runtime and contact adaptation; add the extras as you need them.

## Check the GPU dependencies

- **Sequence models.** `Neuron.forward` runs on the CPU and on CUDA. Both released models filter their input with banks of leaky integrators; on a GPU these use the fused recurrence of `flash-linear-attention` when it is installed (`python -m pip install flash-linear-attention`) and an FFT convolution otherwise, with results equal up to floating-point rounding.
- **The population runtime.** `Population` is written in Triton and needs a CUDA GPU. Triton ships with the Linux CUDA builds of PyTorch.
- **CUDA graphs.** `CudaGraphAdaptationStep` and captured population steps need a CUDA GPU and no further packages.

The package is tested with PyTorch 2.15, Triton 3.9 and flash-linear-attention 0.6 on an RTX 5090.

## Install from source

The source repository, [Axym-Labs/axosim](https://github.com/Axym-Labs/axosim), requires access. With access, install a checkout in editable mode with the test dependencies:

```bash
gh repo clone Axym-Labs/axosim
cd axosim
python -m pip install -e '.[dev,hub,bench]'
python -m pytest -q tests
```

The test suite compares the step-by-step execution, the packed data and contact adaptation with their references; the CUDA tests are skipped on a machine without a GPU.

## Verify the installation

```bash
python -c "import axosim; print(axosim.__all__)"
```

```text
['ContactAdaptation', 'CudaGraphAdaptationStep', 'Graph', 'ModelConfig', 'Network', 'Neuron', 'PoissonDrive', 'Population', 'Stepper', 'load_model', 'load_pretrained', 'local_graph', 'save_model']
```

The names are imported on first use, so `import axosim` loads neither PyTorch nor Triton.

## Next steps

[Choose a model](/models/), then [run it on a neuron's input](/neurons/).
