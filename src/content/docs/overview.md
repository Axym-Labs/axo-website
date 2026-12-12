---
title: Overview
description: Learned surrogates of biological neurons, and a GPU runtime that runs them in connected populations of more than half a million neurons in real time.
section: Get started
order: 0
---

AxoSim provides learned surrogates of detailed neuron simulations. Its models are trained on [AxoBench](https://huggingface.co/datasets/Axym-Labs/axobench) and map a neuron's synaptic input, an excitatory and an inhibitory channel at each of 639 dendritic sites, sampled at 1 ms, to its spike probability and somatic voltage. One model covers all 15 AxoBench cells, because each cell enters through an embedding computed from its known features, so it also predicts the three cells it was never trained on. A GPU runtime connects the smallest model into populations of more than half a million neurons that run in real time, and every synaptic contact carries an efficacy that can be fitted by gradient descent.

<figure class="overview-figure">
  <img class="figure-light" src="/figures/central-comparison.svg" width="1800" height="709" alt="AxoSim small, medium and large in purple, alongside Branch-ELM, the TCN and the CoreNEURON simulator in grey, compared on inference and history throughput and on the event, subthreshold and Mean F1 skills of the AxoBench Leaderboard." />
  <img class="figure-dark" src="/figures/central-comparison-dark.svg" width="1800" height="709" alt="AxoSim small, medium and large in purple, alongside Branch-ELM, the TCN and the CoreNEURON simulator in grey, compared on inference and history throughput and on the event, subthreshold and Mean F1 skills of the AxoBench Leaderboard." />
</figure>

<p class="figure-caption">The axes show (i) inference throughput, counting 1-ms neuron predictions per second; (ii) event, (iii) subthreshold and (iv) Mean F1 skill, the skills of the <a href="https://axym.org/work/axobench-leaderboard/">AxoBench Leaderboard</a> on the training-set cells of its private test set, from 0 for a prediction without spikes at each trace's mean voltage to 100 for the simulator re-run at half its time step; and (v) history throughput, counting input milliseconds processed per second for a 2-second history. CoreNEURON stands for the detailed simulator, which defines the top of every fidelity axis; Branch-ELM, one model per cell, and the TCN, with a cell-identity input, are the AxoBench baselines, retrained on AxoBench's 8,000 traces per cell, while the AxoSim models saw the same 8,000 per cell plus 16,000 (small, medium) or 24,000 to 28,000 (large) simulated ones. Larger radii are better. The large model has the highest fidelity, the small one the highest throughput; the values are in the table under <a href="/models/#fidelity-on-axobench">choose a model</a> and in the technical report's appendix.</p>

## Models

Three models of one design trade fidelity for speed. The **small** model (34,466 parameters) is the one the population runtime executes; the **medium** model (525,058) predicts single neurons more accurately at 17 times Branch-ELM's throughput; the **large** model (1,803,522) is the most accurate, with a Mean F1 of 0.634 against 0.489 for the best AxoBench baseline, a per-cell Branch-ELM. The medium and large models exceed the baselines on all three metrics; the small model has a lower event error than the best baseline but a slightly lower Mean F1 and a higher subthreshold error. All models saw AxoBench's 8,000 training traces per cell, and the AxoSim models also 16,000 to 28,000 more per cell from a GPU reimplementation of the simulator. Trained on AxoBench alone, an AxoSim model is on a par with the best baseline, so the lead comes from the simulated traces and from model size. [Choose a model](/models/) compares them, and [run a neuron model](/neurons/) shows the input format, the outputs and the step-by-step execution.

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
