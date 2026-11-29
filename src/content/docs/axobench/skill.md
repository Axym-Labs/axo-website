---
title: Dataset-relative skill
description: Express SERA against a constant reference and the best prediction without action potentials, and compare datasets on a common firing-rate distribution.
section: AxoBench metrics
order: 142
---

Voltage SERA, which the [iterative evaluator](/axobench/benchmarking/#iterate-on-validation-traces) reports in mV² per teacher spike, has no natural scale, and its value depends on the dataset as much as on the model. The evaluator therefore adds secondary rows that express SERA as skill against references computed on the same traces, and a reweighting compares datasets on a common firing-rate distribution. These rows serve model iteration; results on the benchmark use the [metric set](/axobench/metrics/).

## Why raw SERA does not transfer

Voltage SERA weights each squared error by the relevance of the teacher voltage, fitted on the scored block, and divides the area by the block's teacher spikes. Both the relevance and the share of the trace that lies in action potentials depend on the teacher's firing rate and voltage distribution. Two blocks with different spike rates therefore give different values for models of equal quality, and a value such as 4,690 mV²/spike does not say whether a model is good.

A skill score divides out the scale: `1 − SERA(model) / SERA(reference)` is 1 for a perfect prediction, 0 for one no better than the reference, and negative for a worse one. The reference must use the same relevance and spike count as the model, so the ratio of SERA values is a ratio of relevance areas.

## The constant reference

The reference prediction is a constant voltage: the mean teacher voltage, clipped at −55 mV, over the scored steps of the calibration traces (`sera_reference_voltage`). It uses no scored trace, so it is fixed before any model is scored.

`voltage_sera_skill` is the Voltage SERA skill against this constant, and `dynamics_sera_skill` is the analogue for Dynamics SERA, the relevance area of the error in the rate of change of the voltage. A constant has zero rate of change, so the Dynamics reference area is the relevance-weighted squared teacher rate of change.

## The AP-free ceiling

Voltage SERA is dominated by action-potential windows, where the teacher voltage is extreme. The teacher clipped at −55 mV, `min(V, −55 mV)`, is exact everywhere except above −55 mV. For any prediction that stays at or below −55 mV, each step's error is at least that of the clipped teacher: below −55 mV the clipped teacher is exact, and above it no such prediction comes closer than −55 mV. The clipped teacher is therefore the best prediction without action potentials, and its skill, `voltage_sera_ceiling_skill`, bounds the skill of every such prediction.

Models that do not emit action potentials, for example because they were trained on the clipped NeuronIO target coordinate, stay near this ceiling. The ceiling depends only on the teacher traces, so it is the same for every model on a block, and its difference in a paired comparison is zero.

The ceiling falls as the firing rate rises, because a larger share of the relevance area lies in action potentials; the [error anatomy](/axobench/error-anatomy/#skill-by-firing-rate-and-neuron) reports it per rate bin.

## Skill as a fraction of the ceiling

`voltage_sera_skill_of_ceiling` divides the Voltage SERA skill by the ceiling. It is 1 for a model as good as the best AP-free prediction and exceeds 1 only for a model that reproduces part of the action-potential waveform. It removes the rate dependence of the ceiling, not that of the model: a model that also fails more often at high rates still shows a lower fraction there.

## Subthreshold skill

The `subthreshold_skill` row is `1 − RMSE / RMSE_null` of the evaluator's subthreshold RMSE (outside the action-potential windows of teacher and predicted spikes), where the null prediction is each trace's mean clipped teacher voltage over its retained steps. It is a ratio of root-mean-square errors, whereas the SERA skills are ratios of squared-error areas, so their values are not on the same scale: a subthreshold skill of 0.5 corresponds to a squared-error ratio of 0.25.

## Compare datasets on a common rate distribution

The fraction of the ceiling still depends on how a model handles each firing rate, and two datasets differ in their mix of rates. `reweight_to_rate_distribution` recomputes the skills of an [error anatomy](/axobench/error-anatomy/) with each trace weighted by the reference share of its rate bin (0–1, 1–3, 3–6, 6+ Hz) divided by its own share. The reference is another anatomy, whose shares are used, or a mapping from bin label to share:

```python
import json
from axobench.benchmark import reweight_to_rate_distribution

with open("runs/candidate/anatomy/error-anatomy.json") as source:
    anatomy = json.load(source)
low_rate = reweight_to_rate_distribution(anatomy, {"0-1": 0.5, "1-3": 0.5})
for key in ("voltage_sera_skill", "voltage_sera_ceiling_skill", "voltage_sera_skill_of_ceiling"):
    print(key, round(anatomy["overall"][key], 3), round(low_rate[key], 3))
print(low_rate["bins"])
```


Bins that the reference lacks receive weight zero, so the comparison covers only the rates both datasets contain; a bin that the reference weights but the anatomy lacks raises `ValueError`. Choose the reference over the common support and report it. The relevance, the constant reference, and the action-potential windows stay those of the anatomy's own block: reweighting changes how traces are pooled, not how they are scored.

## Use the skill rows

- All four SERA skill rows are ratios of per-trace sums, so they are pooled over traces like SERA and included in the [paired bootstrap](/axobench/benchmarking/#compare-with-a-baseline). Higher is better in comparisons.
- Report the Voltage SERA skill with its ceiling or its fraction of the ceiling. Raw skill alone mixes model quality with the dataset's spike rate.
- Compare values across datasets only on a common rate distribution, and state the bins and shares used.
- The skill rows belong to the iterative evaluator. Results on the benchmark are the three metrics of the [metric set](/axobench/metrics/).

## Next steps

Find where the remaining error lies with the [error anatomy](/axobench/error-anatomy/), or look up `sera_skill_trace_terms` and `sera_skills` in the [SERA metric reference](/axobench-api/metrics/).
