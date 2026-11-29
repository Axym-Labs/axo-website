---
title: Installation
description: Install AxoSim from source, with the Hub download, the CUDA filter kernels and AxoBench for evaluation.
section: Get started
order: 10
---

## Install AxoSim

AxoSim needs Python 3.10 or newer, PyTorch 2.0 or newer and NumPy. The source repository, [Axym-Labs/axosim](https://github.com/Axym-Labs/axosim), requires access; with access, clone it and install it in a virtual environment together with the `hub` extra, which `load_pretrained` uses to download the released checkpoints:

```bash
gh repo clone Axym-Labs/axosim
cd axosim
python -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[hub]'
```

The `axosim` 0.1.0 release on PyPI is a different, earlier package without these modules, so install from the repository.

## Add the GPU dependencies

Three parts of the package use GPU kernels that the base installation does not pull in:

- **Sequence models on CUDA.** Both released models filter their input with banks of leaky integrators, which run on the `fla` kernels on a GPU (on the CPU the banks use an FFT convolution). This covers `Neuron.forward` on CUDA, the evaluation and contact adaptation:

  ```bash
  python -m pip install flash-linear-attention
  ```

- **The population runtime.** `Population` is written in Triton and needs a CUDA GPU. Triton ships with the Linux CUDA builds of PyTorch.
- **CUDA graphs.** `CudaGraphAdaptationStep` and the captured population steps need a CUDA GPU and no further packages.

The package is tested with PyTorch 2.15, Triton 3.9 and flash-linear-attention 0.6 on an RTX 5090.

## Add AxoBench for evaluation

`axosim.neuron.evaluate` scores a model with AxoBench's metric set (`axobench.metrics.metric_set`), which the `main` branch of AxoBench provides. AxoBench also downloads the data:

```bash
python -m pip install "axobench @ git+https://github.com/Axym-Labs/axobench"
```

## Verify the installation

```bash
python -c "import axosim; print(axosim.__all__)"
python -m pip install -e '.[dev]'
python -m pytest -q tests
```

The first command prints the thirteen public names. The test suite compares the step-by-step execution, the packed data and contact adaptation with their references; the CUDA tests are skipped on a machine without a GPU.

## Next steps

[Choose a model](/models/), then [run it on a neuron's input](/neurons/).
