---
title: Overview
description: Learned surrogates of biological neurons, and a GPU runtime that runs them in connected populations of more than half a million neurons in real time.
section: Get started
order: 0
---

AxoSim provides learned surrogates of biological neurons, trained on [AxoBench](https://huggingface.co/datasets/Axym-Labs/axobench), and runs them in connected populations on a GPU. A model maps the synaptic input of a neuron, an excitatory and an inhibitory channel for each of 639 dendritic sites at 1 ms, to its spike probability and somatic voltage. One model covers all 15 AxoBench cells, because each cell enters through an embedding that is affine in the cell's known features, and it therefore also predicts the three held-out cells.

<!-- fidelity-figure:start -->
<figure class="fidelity-figure"><svg viewBox="0 0 760 250" role="img" aria-labelledby="fidelity-title fidelity-desc">
<title id="fidelity-title">Fidelity of AxoSim and the AxoBench baselines</title>
<desc id="fidelity-desc">Three bar panels: Mean F1, event error and subthreshold error for TCN, Branch-ELM, AxoSim small and AxoSim medium on the AxoBench v2 test split. AxoSim medium has the highest Mean F1 and the lowest errors, followed by AxoSim small.</desc>
<rect class="fig-tcn" x="0.0" y="5" width="11" height="11" rx="2"/><text class="fig-legend" x="17.0" y="14">TCN</text>
<rect class="fig-elm" x="65.2" y="5" width="11" height="11" rx="2"/><text class="fig-legend" x="82.2" y="14">Branch-ELM</text>
<rect class="fig-small" x="182.2" y="5" width="11" height="11" rx="2"/><text class="fig-legend" x="199.2" y="14">AxoSim small</text>
<rect class="fig-medium" x="314.0" y="5" width="11" height="11" rx="2"/><text class="fig-legend" x="331.0" y="14">AxoSim medium</text>
<text class="fig-title" x="34.0" y="50">Mean F1 ↑</text>
<line class="fig-grid" x1="34.0" x2="233.3" y1="226.0" y2="226.0"/>
<text class="fig-tick" x="27.0" y="230.0" text-anchor="end">0.0</text>
<line class="fig-grid" x1="34.0" x2="233.3" y1="172.7" y2="172.7"/>
<text class="fig-tick" x="27.0" y="176.7" text-anchor="end">0.2</text>
<line class="fig-grid" x1="34.0" x2="233.3" y1="119.3" y2="119.3"/>
<text class="fig-tick" x="27.0" y="123.3" text-anchor="end">0.4</text>
<line class="fig-grid" x1="34.0" x2="233.3" y1="66.0" y2="66.0"/>
<text class="fig-tick" x="27.0" y="70.0" text-anchor="end">0.6</text>
<path class="fig-tcn" d="M70.7,226.0V146.3Q70.7,142.3 74.7,142.3H96.7Q100.7,142.3 100.7,146.3V226.0Z"><title>TCN: 0.314</title></path>
<path class="fig-elm" d="M102.7,226.0V146.5Q102.7,142.5 106.7,142.5H128.7Q132.7,142.5 132.7,146.5V226.0Z"><title>Branch-ELM: 0.313</title></path>
<path class="fig-small" d="M134.7,226.0V103.1Q134.7,99.1 138.7,99.1H160.7Q164.7,99.1 164.7,103.1V226.0Z"><title>AxoSim small: 0.476</title></path>
<path class="fig-medium" d="M166.7,226.0V72.9Q166.7,68.9 170.7,68.9H192.7Q196.7,68.9 196.7,72.9V226.0Z"><title>AxoSim medium: 0.589</title></path>
<line class="fig-axis" x1="34.0" x2="233.3" y1="226" y2="226"/>
<text class="fig-title" x="297.3" y="50">Event error (mV) ↓</text>
<line class="fig-grid" x1="297.3" x2="496.7" y1="226.0" y2="226.0"/>
<text class="fig-tick" x="290.3" y="230.0" text-anchor="end">0</text>
<line class="fig-grid" x1="297.3" x2="496.7" y1="172.7" y2="172.7"/>
<text class="fig-tick" x="290.3" y="176.7" text-anchor="end">5</text>
<line class="fig-grid" x1="297.3" x2="496.7" y1="119.3" y2="119.3"/>
<text class="fig-tick" x="290.3" y="123.3" text-anchor="end">10</text>
<line class="fig-grid" x1="297.3" x2="496.7" y1="66.0" y2="66.0"/>
<text class="fig-tick" x="290.3" y="70.0" text-anchor="end">15</text>
<path class="fig-tcn" d="M334.0,226.0V89.2Q334.0,85.2 338.0,85.2H360.0Q364.0,85.2 364.0,89.2V226.0Z"><title>TCN: 13.20 mV</title></path>
<path class="fig-elm" d="M366.0,226.0V88.1Q366.0,84.1 370.0,84.1H392.0Q396.0,84.1 396.0,88.1V226.0Z"><title>Branch-ELM: 13.30 mV</title></path>
<path class="fig-small" d="M398.0,226.0V103.4Q398.0,99.4 402.0,99.4H424.0Q428.0,99.4 428.0,103.4V226.0Z"><title>AxoSim small: 11.87 mV</title></path>
<path class="fig-medium" d="M430.0,226.0V116.1Q430.0,112.1 434.0,112.1H456.0Q460.0,112.1 460.0,116.1V226.0Z"><title>AxoSim medium: 10.68 mV</title></path>
<line class="fig-axis" x1="297.3" x2="496.7" y1="226" y2="226"/>
<text class="fig-title" x="560.7" y="50">Subthreshold error (mV) ↓</text>
<line class="fig-grid" x1="560.7" x2="760.0" y1="226.0" y2="226.0"/>
<text class="fig-tick" x="553.7" y="230.0" text-anchor="end">0.0</text>
<line class="fig-grid" x1="560.7" x2="760.0" y1="172.7" y2="172.7"/>
<text class="fig-tick" x="553.7" y="176.7" text-anchor="end">0.5</text>
<line class="fig-grid" x1="560.7" x2="760.0" y1="119.3" y2="119.3"/>
<text class="fig-tick" x="553.7" y="123.3" text-anchor="end">1.0</text>
<line class="fig-grid" x1="560.7" x2="760.0" y1="66.0" y2="66.0"/>
<text class="fig-tick" x="553.7" y="70.0" text-anchor="end">1.5</text>
<path class="fig-tcn" d="M597.3,226.0V102.0Q597.3,98.0 601.3,98.0H623.3Q627.3,98.0 627.3,102.0V226.0Z"><title>TCN: 1.200 mV</title></path>
<path class="fig-elm" d="M629.3,226.0V110.5Q629.3,106.5 633.3,106.5H655.3Q659.3,106.5 659.3,110.5V226.0Z"><title>Branch-ELM: 1.120 mV</title></path>
<path class="fig-small" d="M661.3,226.0V115.3Q661.3,111.3 665.3,111.3H687.3Q691.3,111.3 691.3,115.3V226.0Z"><title>AxoSim small: 1.075 mV</title></path>
<path class="fig-medium" d="M693.3,226.0V133.1Q693.3,129.1 697.3,129.1H719.3Q723.3,129.1 723.3,133.1V226.0Z"><title>AxoSim medium: 0.908 mV</title></path>
<line class="fig-axis" x1="560.7" x2="760.0" y1="226" y2="226"/>
</svg></figure>
<!-- fidelity-figure:end -->

<p class="figure-caption">Fidelity on the AxoBench v2 test split, averaged over the 12 training cells; higher Mean F1 and lower voltage errors are better. TCN and Branch-ELM are the AxoBench baselines, trained on the 2,000 traces per cell of the minimal variant; the AxoSim models saw the 8,000 of the full variant and 16,000 more simulated traces per Allen cell. The values are in the table under <a href="/models/#fidelity-on-axobench">choose a model</a>.</p>

## Models

The **small** model (34,466 parameters) is the one the population runtime executes; the **medium** model (525,058 parameters) is the more accurate single neuron. Both exceed the AxoBench baselines on all three metrics; they saw AxoBench's 8,000 training traces per cell and 16,000 more per Allen cell, simulated with the same cell models and input statistics, while the baselines were trained on the 2,000 traces per cell of the minimal variant, with the clipped voltage as target. A high-fidelity model follows. [Choose a model](/models/) compares them, and [run a neuron model](/neurons/) shows the input format, the outputs and the step-by-step execution.

## Populations

[`Population`](/populations/) advances every neuron of a population in one GPU kernel per block of 1, 2 or 4 ms and routes its spikes over procedural contacts whose delays grow with distance; homeostatic thresholds pull the firing rates towards a target, and the external drive enters as precomputed input or is generated inside the kernel. On an RTX 5090 with the small model and 4 ms blocks, in ms of computation per simulated ms:

| Neurons | Contacts per neuron | Drive as input | Drive in the kernel |
| ---: | ---: | ---: | ---: |
| 99,856 | 2,500 | 0.164 (6.1× faster than real time) | 0.179 |
| 524,176 | 2,500 | 0.933 | 1.03 |
| 1,048,576 | 500 | 0.965 | 1.13 |

The [reference network](/network/) runs any steppable model, including the medium one, on an explicit contact graph and records the input of every neuron.

## Contact adaptation

[`ContactAdaptation`](/adaptation/) learns one efficacy per contact through the frozen model, with full backpropagation through time, so a learned solution is a set of synaptic strengths that a detailed simulator can check. With 1,000 contacts per neuron, one update over a 256 ms window runs in real time for up to about 58,000 neurons.

## Evaluation

[`axosim.neuron.evaluate`](/evaluation/) scores a model on AxoBench v2 with AxoBench's metric set: Mean F1 over 0 to 5 ms tolerances, the event error and the subthreshold error, on the test split and on 15 out-of-distribution conditions.

## Start here

1. [Install AxoSim](/installation/) with the GPU dependencies.
2. [Choose a model](/models/) and [run it on a neuron's input](/neurons/).
3. [Simulate a population](/populations/) of the small model, or use the [reference network](/network/) for explicit graphs and recorded inputs.
4. [Adapt contacts](/adaptation/) towards target outputs.
5. [Evaluate](/evaluation/) a model on AxoBench.
6. Look up signatures and defaults in the [API reference](/api/).

## Cite AxoSim

The technical report is by Davide Wiest and Jonathan Schäfer, Axym Labs.

```bibtex
@techreport{wiest2026axosim,
  title = {AxoSim: Learned Neuron Models for Population Simulation at Scale},
  author = {Wiest, Davide and Schäfer, Jonathan},
  institution = {Axym Labs},
  year = {2026}
}
```
