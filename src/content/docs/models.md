---
title: Choose a model
description: The small, medium and large neuron models, their fidelity on AxoBench v2, and the cells they cover.
section: Get started
order: 20
---

AxoSim releases three models of one design, each trained jointly on the 12 training cells of AxoBench v2. Choose **small** to simulate connected populations, since it is the model that the fused population runtime executes; **medium** for accurate single neurons at high throughput; and **large** when the fidelity of single neurons matters most.

## Model catalog

<div class="model-catalog">
  <section class="model-card">
    <a class="model-art small" href="/populations/" aria-label="Simulate a population with the small model"><svg viewBox="0 0 300 160" preserveAspectRatio="none" aria-hidden="true" focusable="false"><line class="edge" x1="42.4" y1="95.4" x2="68.7" y2="97.2"/><line class="edge" x1="42.4" y1="95.4" x2="52.0" y2="119.7"/><line class="edge" x1="92.1" y1="98.0" x2="80.5" y2="123.9"/><line class="edge" x1="92.1" y1="98.0" x2="106.6" y2="122.5"/><line class="edge" x1="119.1" y1="97.6" x2="106.6" y2="122.5"/><line class="edge" x1="119.1" y1="97.6" x2="137.5" y2="121.2"/><line class="edge" x1="146.6" y1="95.5" x2="176.6" y2="100.0"/><line class="edge" x1="146.6" y1="95.5" x2="137.5" y2="121.2"/><line class="edge" x1="146.6" y1="95.5" x2="164.0" y2="119.4"/><line class="edge" x1="176.6" y1="100.0" x2="164.0" y2="119.4"/><line class="edge" x1="176.6" y1="100.0" x2="187.3" y2="120.2"/><line class="edge" x1="201.4" y1="96.3" x2="232.6" y2="100.7"/><line class="edge" x1="201.4" y1="96.3" x2="219.4" y2="121.6"/><line class="edge" x1="232.6" y1="100.7" x2="259.4" y2="97.4"/><line class="edge" x1="232.6" y1="100.7" x2="219.4" y2="121.6"/><line class="edge" x1="259.4" y1="97.4" x2="272.0" y2="120.8"/><line class="edge" x1="289.8" y1="95.3" x2="272.0" y2="120.8"/><line class="edge" x1="30.5" y1="120.7" x2="52.0" y2="119.7"/><line class="edge" x1="52.0" y1="119.7" x2="80.5" y2="123.9"/><line class="edge" x1="52.0" y1="119.7" x2="41.4" y2="148.3"/><line class="edge" x1="52.0" y1="119.7" x2="70.2" y2="144.7"/><line class="edge" x1="80.5" y1="123.9" x2="106.6" y2="122.5"/><line class="edge" x1="80.5" y1="123.9" x2="70.2" y2="144.7"/><line class="edge" x1="106.6" y1="122.5" x2="137.5" y2="121.2"/><line class="edge" x1="106.6" y1="122.5" x2="99.4" y2="143.7"/><line class="edge" x1="106.6" y1="122.5" x2="122.1" y2="147.5"/><line class="edge" x1="137.5" y1="121.2" x2="164.0" y2="119.4"/><line class="edge" x1="164.0" y1="119.4" x2="147.2" y2="145.9"/><line class="edge" x1="187.3" y1="120.2" x2="173.5" y2="147.0"/><line class="edge" x1="243.7" y1="122.5" x2="272.0" y2="120.8"/><line class="edge" x1="243.7" y1="122.5" x2="234.6" y2="144.9"/><line class="edge" x1="243.7" y1="122.5" x2="260.4" y2="146.6"/><line class="edge" x1="272.0" y1="120.8" x2="286.6" y2="145.7"/><line class="edge" x1="12.0" y1="146.4" x2="41.4" y2="148.3"/><line class="edge" x1="41.4" y1="148.3" x2="70.2" y2="144.7"/><line class="edge" x1="70.2" y1="144.7" x2="99.4" y2="143.7"/><line class="edge" x1="99.4" y1="143.7" x2="122.1" y2="147.5"/><line class="edge" x1="122.1" y1="147.5" x2="147.2" y2="145.9"/><line class="edge" x1="147.2" y1="145.9" x2="173.5" y2="147.0"/><line class="edge" x1="173.5" y1="147.0" x2="206.5" y2="146.4"/><line class="edge" x1="206.5" y1="146.4" x2="234.6" y2="144.9"/><line class="edge" x1="234.6" y1="144.9" x2="260.4" y2="146.6"/><line class="edge" x1="260.4" y1="146.6" x2="286.6" y2="145.7"/><circle class="node" cx="12.6" cy="95.9" r="2.6"/><circle class="node" cx="42.4" cy="95.4" r="2.6"/><circle class="node" cx="68.7" cy="97.2" r="2.6"/><circle class="node" cx="92.1" cy="98.0" r="2.6"/><circle class="node on" cx="119.1" cy="97.6" r="3.6"/><circle class="node" cx="146.6" cy="95.5" r="2.6"/><circle class="node" cx="176.6" cy="100.0" r="2.6"/><circle class="node" cx="201.4" cy="96.3" r="2.6"/><circle class="node on" cx="232.6" cy="100.7" r="3.6"/><circle class="node" cx="259.4" cy="97.4" r="2.6"/><circle class="node" cx="289.8" cy="95.3" r="2.6"/><circle class="node" cx="30.5" cy="120.7" r="2.6"/><circle class="node on" cx="52.0" cy="119.7" r="3.6"/><circle class="node on" cx="80.5" cy="123.9" r="3.6"/><circle class="node" cx="106.6" cy="122.5" r="2.6"/><circle class="node" cx="137.5" cy="121.2" r="2.6"/><circle class="node" cx="164.0" cy="119.4" r="2.6"/><circle class="node" cx="187.3" cy="120.2" r="2.6"/><circle class="node" cx="219.4" cy="121.6" r="2.6"/><circle class="node on" cx="243.7" cy="122.5" r="3.6"/><circle class="node on" cx="272.0" cy="120.8" r="3.6"/><circle class="node" cx="12.0" cy="146.4" r="2.6"/><circle class="node" cx="41.4" cy="148.3" r="2.6"/><circle class="node" cx="70.2" cy="144.7" r="2.6"/><circle class="node" cx="99.4" cy="143.7" r="2.6"/><circle class="node" cx="122.1" cy="147.5" r="2.6"/><circle class="node" cx="147.2" cy="145.9" r="2.6"/><circle class="node" cx="173.5" cy="147.0" r="2.6"/><circle class="node" cx="206.5" cy="146.4" r="2.6"/><circle class="node" cx="234.6" cy="144.9" r="2.6"/><circle class="node" cx="260.4" cy="146.6" r="2.6"/><circle class="node" cx="286.6" cy="145.7" r="2.6"/></svg><span>Small</span></a>
    <h3><a href="/populations/">AxoSim small</a></h3>
    <p>34,466 parameters. Site rows of rank 16, four filter banks of 16 channels and a GRU of width 32, small enough to keep each neuron's state in registers.</p>
    <dl>
      <div><dt>Load</dt><dd><code>load_pretrained("small")</code></dd></div>
      <div><dt>Mean F1</dt><dd>0.476</dd></div>
      <div><dt>Throughput</dt><dd>23.0 M neuron-ms/s</dd></div>
      <div><dt>Runs in</dt><dd><code>Population</code>, <code>Network</code>, <code>Stepper</code>, <code>ContactAdaptation</code></dd></div>
      <div><dt>Use it</dt><dd><a href="/populations/">Simulate a population →</a></dd></div>
    </dl>
  </section>
  <section class="model-card">
    <a class="model-art medium" href="/neurons/" aria-label="Run the medium model"><svg viewBox="0 0 300 160" preserveAspectRatio="none" aria-hidden="true" focusable="false"><path class="trace" d="M0.0 136.2 L3.0 137.4 L6.0 137.9 L9.0 138.1 L12.0 138.2 L15.0 138.0 L18.0 137.8 L21.0 137.5 L24.0 137.2 L27.0 136.7 L30.0 136.3 L33.0 135.8 L36.0 135.2 L39.0 134.4 L42.0 132.8 L45.0 130.9 L48.0 128.7 L51.0 125.6 L52.2 88.0 L53.6 139.0 L56.0 135.5 L59.0 133.1 L62.0 131.7 L65.0 130.8 L68.0 130.3 L71.0 129.9 L74.0 129.7 L77.0 129.6 L80.0 129.6 L83.0 129.7 L86.0 129.8 L89.0 130.0 L92.0 130.3 L95.0 130.7 L98.0 131.1 L101.0 131.5 L104.0 132.0 L107.0 132.6 L110.0 132.3 L113.0 131.5 L116.0 130.6 L120.0 128.6 L121.2 88.0 L122.6 139.0 L125.0 135.5 L128.0 136.2 L131.0 136.8 L134.0 137.2 L137.0 137.6 L140.0 137.9 L143.0 138.2 L146.0 138.3 L149.0 138.4 L152.0 138.4 L155.0 138.1 L158.0 136.9 L161.0 135.4 L164.0 133.5 L167.0 130.6 L168.2 88.0 L169.6 139.0 L172.0 135.5 L175.0 135.6 L178.0 135.4 L181.0 135.0 L184.0 134.5 L187.0 133.9 L190.0 133.4 L193.0 132.8 L196.0 132.3 L199.0 131.8 L202.0 131.3 L205.0 130.9 L208.0 130.5 L211.0 130.2 L214.0 129.9 L217.0 129.7 L220.0 129.6 L223.0 129.6 L226.0 129.6 L229.0 129.7 L232.0 129.9 L235.0 129.6 L238.0 128.8 L241.0 127.7 L244.0 126.6 L246.0 124.4 L247.2 88.0 L248.6 139.0 L251.0 135.5 L254.0 134.5 L257.0 134.3 L260.0 134.5 L263.0 134.9 L266.0 135.4 L269.0 135.9 L272.0 136.4 L275.0 136.8 L278.0 137.2 L281.0 137.6 L284.0 137.9 L287.0 138.1 L290.0 138.3 L293.0 138.4 L296.0 138.4 L299.0 138.4"/></svg><span>Medium</span></a>
    <h3><a href="/neurons/">AxoSim medium</a></h3>
    <p>525,058 parameters. Full-width site rows, four filter banks of 32 channels, an input MLP and a GRU of width 128.</p>
    <dl>
      <div><dt>Load</dt><dd><code>load_pretrained("medium")</code></dd></div>
      <div><dt>Mean F1</dt><dd>0.589</dd></div>
      <div><dt>Throughput</dt><dd>13.5 M neuron-ms/s</dd></div>
      <div><dt>Runs in</dt><dd><code>Neuron</code>, <code>Network</code>, <code>Stepper</code>, <code>ContactAdaptation</code></dd></div>
      <div><dt>Use it</dt><dd><a href="/neurons/">Run a neuron model →</a></dd></div>
    </dl>
  </section>
  <section class="model-card">
    <a class="model-art large" href="/neurons/" aria-label="Run the large model"><svg viewBox="0 0 300 160" preserveAspectRatio="none" aria-hidden="true" focusable="false"><path class="trace ref" d="M0.0 132.7 L3.0 131.9 L6.0 131.2 L9.0 130.7 L12.0 130.3 L15.0 130.0 L18.0 129.8 L21.0 129.7 L24.0 129.6 L27.0 129.6 L30.0 129.7 L33.0 129.0 L36.0 127.9 L39.0 126.7 L43.0 124.4 L44.2 88.0 L45.6 139.0 L48.0 135.5 L51.0 134.0 L54.0 133.6 L57.0 133.6 L60.0 134.0 L63.0 134.4 L66.0 134.9 L69.0 135.4 L72.0 136.0 L75.0 136.5 L78.0 136.9 L81.0 137.3 L84.0 137.7 L87.0 137.1 L90.0 136.0 L93.0 134.7 L97.0 132.2 L98.2 88.0 L99.6 139.0 L102.0 135.5 L105.0 136.8 L108.0 137.3 L111.0 137.3 L114.0 137.2 L117.0 136.9 L120.0 136.4 L123.0 136.0 L126.0 135.2 L129.0 133.6 L132.0 131.7 L135.0 129.6 L138.0 126.4 L139.2 88.0 L140.6 139.0 L143.0 135.5 L146.0 133.4 L149.0 132.1 L152.0 131.3 L155.0 130.7 L158.0 130.3 L161.0 130.0 L164.0 129.7 L167.0 129.6 L170.0 129.6 L173.0 129.6 L176.0 129.7 L179.0 129.9 L182.0 130.2 L185.0 130.5 L188.0 130.9 L191.0 131.3 L194.0 131.2 L197.0 130.6 L200.0 129.7 L203.0 128.7 L205.0 126.6 L206.2 88.0 L207.6 139.0 L210.0 135.5 L213.0 135.7 L216.0 136.0 L219.0 136.5 L222.0 136.9 L225.0 137.3 L228.0 137.6 L231.0 137.9 L234.0 138.2 L237.0 138.3 L240.0 138.4 L243.0 138.4 L246.0 138.4 L249.0 137.9 L252.0 136.7 L255.0 135.1 L258.0 133.2 L261.0 130.2 L262.2 88.0 L263.6 139.0 L266.0 135.5 L269.0 135.4 L272.0 135.0 L275.0 134.5 L278.0 134.0 L281.0 133.5 L284.0 132.9 L287.0 132.4 L290.0 131.8 L293.0 131.4 L296.0 130.9 L299.0 130.5"/><path class="trace" d="M0.0 133.9 L3.0 133.2 L6.0 132.8 L9.0 132.2 L12.0 131.9 L15.0 130.9 L18.0 130.7 L21.0 131.0 L24.0 130.9 L27.0 131.0 L30.0 130.6 L33.0 130.2 L36.0 129.1 L39.0 128.1 L42.0 127.0 L44.0 124.4 L45.2 88.0 L46.6 140.0 L49.0 136.5 L52.0 134.9 L55.0 134.4 L58.0 135.0 L61.0 135.4 L64.0 135.5 L67.0 136.3 L70.0 136.4 L73.0 137.1 L76.0 137.3 L79.0 137.5 L82.0 138.5 L85.0 138.6 L88.0 137.8 L91.0 137.3 L94.0 136.1 L98.0 133.2 L99.2 88.0 L100.6 140.0 L103.0 136.5 L106.0 138.1 L109.0 138.4 L112.0 138.5 L115.0 137.9 L118.0 138.0 L121.0 137.6 L124.0 137.3 L127.0 136.6 L130.0 134.6 L133.0 132.5 L136.0 130.1 L139.0 126.8 L140.2 88.0 L141.6 140.0 L144.0 136.5 L147.0 133.9 L150.0 132.6 L153.0 132.1 L156.0 131.1 L159.0 131.1 L162.0 130.7 L165.0 130.5 L168.0 130.7 L171.0 130.6 L174.0 130.5 L177.0 130.7 L180.0 131.1 L183.0 131.0 L186.0 131.9 L189.0 131.8 L192.0 132.5 L195.0 133.3 L198.0 133.3 L201.0 134.2 L204.0 134.6 L207.0 135.2 L210.0 135.4 L213.0 135.8 L216.0 136.3 L219.0 137.5 L222.0 137.6 L225.0 138.4 L228.0 139.0 L231.0 139.5 L234.0 139.3 L237.0 139.3 L240.0 139.4 L243.0 139.6 L246.0 139.2 L249.0 139.3 L252.0 138.5 L255.0 137.0 L258.0 134.6 L262.0 132.0 L263.2 88.0 L264.6 140.0 L267.0 136.5 L270.0 135.9 L273.0 135.6 L276.0 135.3 L279.0 135.1 L282.0 134.3 L285.0 134.1 L288.0 133.4 L291.0 132.6 L294.0 132.0 L297.0 131.4 L300.0 130.9"/></svg><span>Large</span></a>
    <h3><a href="/neurons/">AxoSim large</a></h3>
    <p>1,803,522 parameters. Full-width site rows, eight filter banks of 64 channels, an input MLP and a GRU of width 256, trained on the most simulated data.</p>
    <dl>
      <div><dt>Load</dt><dd><code>load_pretrained("large")</code></dd></div>
      <div><dt>Mean F1</dt><dd>0.634</dd></div>
      <div><dt>Throughput</dt><dd>3.6 M neuron-ms/s</dd></div>
      <div><dt>Runs in</dt><dd><code>Neuron</code>, <code>Network</code>, <code>Stepper</code>, <code>ContactAdaptation</code></dd></div>
      <div><dt>Use it</dt><dd><a href="/neurons/">Run a neuron model →</a></dd></div>
    </dl>
  </section>
</div>

## Fidelity on AxoBench

| Model | Parameters | Mean F1 ↑ | Event error (mV) ↓ | Subthreshold error (mV) ↓ |
| --- | ---: | ---: | ---: | ---: |
| TCN | | 0.329 | 13.2 | 1.18 |
| Branch-ELM | | 0.489 | 12.5 | 0.95 |
| AxoSim small | 34,466 | 0.476 | 11.87 | 1.075 |
| AxoSim medium | 525,058 | 0.589 | 10.68 | 0.908 |
| AxoSim large | 1,803,522 | 0.634 | 10.16 | 0.846 |

All rows are scored on the test split of AxoBench v2 and averaged over the 12 training cells, with the spike threshold of each cell fitted to its spike count on validation traces. Mean F1 averages the spike F1 over matching tolerances from 0 to 5 ms; the event error is the voltage RMSE on steps near spikes or with extreme or fast-changing voltage, and the subthreshold error the RMSE on all other steps ([evaluation](/evaluation/#the-metrics) defines them). TCN and Branch-ELM are the AxoBench baselines, the TCN with the cell identity as an input and Branch-ELM trained per cell. The baselines were retrained on the 8,000 traces per cell of the full variant, with the clipped voltage as target (mean of three seeds): the TCN with its published settings, Branch-ELM for 87,500 batches of 32 instead of the published 5,000, which leave it far from converged. The AxoSim models saw the same 8,000 traces per cell and more traces simulated with the same cell models and input statistics: 16,000 per Allen cell for small and medium, 24,000 to 28,000 per cell for large. Trained on AxoBench's traces alone, a width-128 AxoSim model reaches a Mean F1 of 0.469 to 0.493 on validation traces, on a par with Branch-ELM. On the 2,000 traces per cell of the minimal variant, where AxoBench first trained its baselines (TCN 0.314, Branch-ELM 0.313), a width-128 AxoSim model reaches 0.426, 12.31 mV and 1.137 mV. Throughput counts 1-ms neuron predictions per second on one RTX 5090, all models timed in one session (TCN 3.8 M, Branch-ELM 0.81 M).

## How the models work

Each input event adds one learned row, the embedding of its synaptic site, to the input of its ms. The 1,278 channels are the same site in every cell (the same neurite type at the same normalized position), so the rows are shared across cells, except that channels whose synapses share a dendritic segment of a cell share one row in that cell. Four (small, medium) or eight (large) banks of leaky integrators, with learned time constants initialized between 2 and 100 ms, filter the summed rows; the cell embedding then scales and shifts the result, and a single-layer GRU advances the state; in medium and large, a residual MLP first mixes the inputs of each ms. A linear readout of the normalized state, together with the input of the ms, gives the spike logit and the somatic voltage.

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
