---
title: Choose a model
description: The small and medium neuron models, their fidelity on AxoBench v2, and the cells they cover.
section: Get started
order: 20
---

AxoSim releases two models, both trained jointly on the 12 training cells of AxoBench v2. Choose **small** to simulate connected populations, since it is the model that the fused population runtime executes, and **medium** when the fidelity of single neurons matters most. A high-fidelity model follows.

## Model catalog

<div class="model-catalog">
  <section class="model-card">
    <a class="model-art small" href="/populations/" aria-label="Simulate a population with the small model"><span>Small</span></a>
    <h3><a href="/populations/">AxoSim small</a></h3>
    <p>34,466 parameters. Site rows of rank 16, four filter banks of 16 channels and a GRU of width 32, small enough to keep each neuron's state in registers.</p>
    <dl>
      <div><dt>Load</dt><dd><code>load_pretrained("small")</code></dd></div>
      <div><dt>Mean F1</dt><dd>0.476</dd></div>
      <div><dt>Runs in</dt><dd><code>Population</code>, <code>Network</code>, <code>Stepper</code>, <code>ContactAdaptation</code></dd></div>
      <div><dt>Use it</dt><dd><a href="/populations/">Simulate a population →</a></dd></div>
    </dl>
  </section>
  <section class="model-card">
    <a class="model-art medium" href="/neurons/" aria-label="Run the medium model"><span>Medium</span></a>
    <h3><a href="/neurons/">AxoSim medium</a></h3>
    <p>525,058 parameters. Full-width site rows, four filter banks of 32 channels, an input MLP and a GRU of width 128.</p>
    <dl>
      <div><dt>Load</dt><dd><code>load_pretrained("medium")</code></dd></div>
      <div><dt>Mean F1</dt><dd>0.589</dd></div>
      <div><dt>Runs in</dt><dd><code>Neuron</code>, <code>Network</code>, <code>Stepper</code>, <code>ContactAdaptation</code></dd></div>
      <div><dt>Use it</dt><dd><a href="/neurons/">Run a neuron model →</a></dd></div>
    </dl>
  </section>
  <section class="model-card">
    <span class="model-art fidelity" aria-hidden="true"><span>High fidelity</span></span>
    <h3>AxoSim high fidelity</h3>
    <p>A larger model for the most accurate single-neuron predictions, trained with more simulated data. Coming.</p>
    <dl>
      <div><dt>Load</dt><dd>Coming</dd></div>
    </dl>
  </section>
</div>

## Fidelity on AxoBench

| Model | Parameters | Mean F1 ↑ | Event error (mV) ↓ | Subthreshold error (mV) ↓ |
| --- | ---: | ---: | ---: | ---: |
| TCN | | 0.314 | 13.2 | 1.20 |
| Branch-ELM | | 0.313 | 13.3 | 1.12 |
| AxoSim small | 34,466 | 0.476 | 11.87 | 1.075 |
| AxoSim medium | 525,058 | 0.589 | 10.68 | 0.908 |

All rows are scored on the test split of AxoBench v2 and averaged over the 12 training cells, with the spike threshold of each cell fitted to its spike count on validation traces. Mean F1 averages the spike F1 over matching tolerances from 0 to 5 ms; the event error is the voltage RMSE on steps near spikes or with extreme or fast-changing voltage, and the subthreshold error the RMSE on all other steps ([evaluation](/evaluation/#the-metrics) defines them). TCN and Branch-ELM are the AxoBench baselines, the TCN with the cell identity as an input and Branch-ELM trained per cell. The baselines were trained with their published settings on the 2,000 training traces per cell of the minimal variant, with the clipped voltage as target (mean of three seeds); the AxoSim models saw the 8,000 traces per cell of the full variant and 16,000 more per Allen cell, simulated with the same cell models and input statistics.

## How the models work

Each input event adds one learned row, the embedding of its synaptic site, to the input of its ms. The 1,278 channels are the same site in every cell (the same neurite type at the same normalized position), so the rows are shared across cells, except that channels whose synapses share a dendritic segment of a cell share one row in that cell. Four banks of leaky integrators, with learned time constants initialized between 2 and 100 ms, filter the summed rows; the cell embedding then scales and shifts the result, and a single-layer GRU advances the state. A linear readout of the normalized state, together with the input of the ms, gives the spike logit and the somatic voltage.

The cell embedding is an affine map of the known features of a cell: the excitatory gain of its dataset, morphometrics of its reconstruction and the fitted parameters of its biophysical model. One model therefore covers every AxoBench cell, and it also embeds the three held-out cells, which it never saw in training.

<details class="recipe-details">
<summary>Cells and their model indices</summary>

| Index | Cell | |
| ---: | --- | --- |
| 0 | `neuronio_hay_cell1` | training (the NeuronIO cell) |
| 1 | `specimen_471129934` | training |
| 2 | `specimen_485574832` | training |
| 3 | `specimen_488683425` | held out |
| 4 | `specimen_314822529` | training |
| 5 | `specimen_473601979` | training |
| 6 | `specimen_480169178` | training |
| 7 | `specimen_476048909` | training |
| 8 | `specimen_480351780` | training |
| 9 | `specimen_484559000` | training |
| 10 | `specimen_478586295` | training |
| 11 | `specimen_480353286` | held out |
| 12 | `specimen_354190013` | held out |
| 13 | `specimen_468120757` | training |
| 14 | `specimen_314831019` | training |

</details>

## Load a model

`load_pretrained` downloads a checkpoint from the Hub repository [Axym-Labs/AxoSim](https://huggingface.co/Axym-Labs/AxoSim) and returns the model with the saved dictionary, whose `cell_index` maps every cell name to the model's index and whose `cells` lists the training cells:

```python
from axosim import load_pretrained

model, saved = load_pretrained("small", device="cuda")
model.eval()
print(model.config.width, model.config.site_rank, sum(p.numel() for p in model.parameters()))
print(saved["cell_index"]["specimen_485574832"], len(saved["cells"]), len(saved["cell_index"]))
```

```text
32 16 34466
2 12 15
```

`load_model(path)` reads a local checkpoint in the same format, and `save_model(model, path, **extra)` writes one. The [model reference](/api/models/) lists the configuration fields.

## Next steps

[Run a neuron model](/neurons/) on its synaptic input, or [simulate a population](/populations/) of the small model.
