"""Hand-written descriptions and examples of the AxoSim API pages (see generate-api.py).

Keys of "params", "methods", "attributes", "constants" and CLI "options" are checked against the
source at the pinned revision. Every example runs as written (``scripts/check-api-examples.py``),
and an "output" block is compared with what the example prints.
"""

# The released checkpoints' configurations (``saved["config"]`` of small.pt, medium.pt and large.pt); the
# generator checks that the keys are exactly the fields of ModelConfig.
_SHARED = {
    "core": "gru", "layers": 1, "mlp": 0, "head_dim": 32, "state": 16, "dropout": 0.0, "longest_memory": 0,
    "cell_embedding": "features", "feature_noise": 0.0, "spike_from_voltage": 0.0, "spike_feedback": False,
    "voltage_samples": 1, "synaptic_filters": 4, "branches": 0, "branch_width": 32, "tie_segments": True,
    "site_features": False, "substeps": 1, "soma_width": 0, "compartment": 0, "compartment_substeps": 4,
    "compartment_mode": "parallel", "compartment_firing": False, "compartment_frozen": False,
    "compartment_spike": False, "compartment_iterations": 8, "compartment_voltage": False,
    "compartment_gradient": 2, "readout_input": True, "patch": 1, "input_delays": 0, "offset_head": False,
    "future_steps": "", "state_head_hidden": 0, "state_heads": "", "members": 1, "combine": "average",
}
RELEASED = {
    "small": {**_SHARED, "width": 32, "filter_width": 16, "input_mlp": 0, "site_rank": 16},
    "medium": {**_SHARED, "width": 128, "filter_width": 32, "input_mlp": 2, "site_rank": 0},
    "large": {**_SHARED, "width": 256, "filter_width": 64, "input_mlp": 2, "site_rank": 0, "synaptic_filters": 8},
}

TINY = "Neuron(ModelConfig(width=16), torch.randn(3, 5))"

PAGES = [
    # ------------------------------------------------------------------------------------- models
    {
        "slug": "models",
        "title": "Neuron models",
        "description": "load_pretrained, load_model, save_model, build_model, ModelConfig with every field, Neuron and the checkpoint format.",
        "group": "Models",
        "order": 201,
        "path": "src/axosim/neuron/models.py",
        "module": "axosim.neuron.models",
        "intro": (
            "A model maps the input events of a neuron to a spike logit and a somatic voltage for every ms. "
            "The input of a ms has 1,278 channels, +1 for an excitatory and -1 for an inhibitory event on one of "
            "639 synaptic sites (channels 0 to 638 excitatory, 639 to 1277 inhibitory), and the model receives "
            "the cell as an index into its cell embedding. Both outputs have shape `(batch, steps)` in float32; "
            "the spike probability of a ms is the sigmoid of the logit, and the voltage is in model units, "
            "`(mV - VOLTAGE_OFFSET) / VOLTAGE_SCALE`. The [model guide](/models/) describes the two released "
            "models and the [neuron guide](/neurons/) shows complete runs."
        ),
        "constants": {
            "VOLTAGE_OFFSET": "Voltage in mV that model unit 0 stands for: `mV = units * VOLTAGE_SCALE + VOLTAGE_OFFSET`.",
            "VOLTAGE_SCALE": "mV per model unit.",
            "SEGMENT_FEATURES": "Features per site and cell with `site_features`: seven of the site's dendritic segment, the same seven times the channel's sign, the sign and a constant.",
            "PRETRAINED_REPO": "Hugging Face Hub repository of the released checkpoints.",
            "PRETRAINED": "Names accepted by `load_pretrained`.",
        },
        "sections": [
            ("Checkpoint format", (
                "A checkpoint is one file written by `torch.save` and read by `load_model` with `weights_only=True`. "
                "It holds a dictionary:\n\n"
                "| Key | Type | Content |\n| --- | --- | --- |\n"
                "| `config` | `dict` | The fields of `ModelConfig`, from `dataclasses.asdict`. |\n"
                "| `state` | `dict[str, Tensor]` | The model's state dictionary, including the buffers `cell.features` (`(cells, features)` standardized cell features; `(15, 57)` in both released models) and, with `tie_segments`, `site_groups` (`(cells, 1278)` int64, the segment group of each channel in each cell). |\n"
                "| `cells` | `list[str]` | Extra entry of the released checkpoints: the 12 training cells. |\n"
                "| `cell_index` | `dict[str, int]` | Extra entry of the released checkpoints: the model index of each of the 15 AxoBench cells, the value to pass as `cell`. |\n\n"
                "`save_model(model, path, **extra)` writes `config` and `state` and stores every keyword argument as a "
                "further entry, which is how `cells` and `cell_index` enter. The weights of the small model are "
                "`sites` `(1278, 16)`, `site_map.weight` `(96, 16)`, `filters.log_tau` `(4, 16)`, `from_filters.weight` "
                "`(32, 64)`, the cell map `cell.map` `(64, 57)`, one GRU block `blocks.0` of width 32 and the readout "
                "`readout.weight` `(2, 64)`; the medium model has `sites` `(1278, 256)`, `filters.log_tau` `(4, 32)`, "
                "`from_filters.weight` `(128, 128)`, a cell map `(256, 57)`, an input MLP `input_mlp` (128 to 256 to 128), "
                "a GRU block of width 128 and a readout `(2, 256)`; the large model has `sites` `(1278, 768)`, "
                "`filters.log_tau` `(8, 64)`, `from_filters.weight` `(256, 512)`, a cell map `(512, 57)`, an input MLP "
                "(256 to 512 to 256), a GRU block of width 256 and a readout `(2, 512)`."
            )),
        ],
        "symbols": [
            {
                "name": "load_pretrained",
                "summary": "Download a released checkpoint from the Hugging Face Hub and load it.",
                "body": "Needs `huggingface_hub` (`pip install 'axosim[hub]'`), which caches the downloaded file under `~/.cache/huggingface`. An unknown name raises `ValueError`; a missing `huggingface_hub` raises `ImportError`.",
                "params": {
                    "name": "`\"small\"`, `\"medium\"`, `\"large\"` or `\"small-population\"` (the small model fine-tuned on population contexts).",
                    "device": "Device of the returned model, such as `\"cpu\"` or `\"cuda\"`.",
                    "revision": "Hub branch, tag or commit of `Axym-Labs/AxoSim`; `None` for the latest. Pin it to reproduce a result.",
                },
                "returns": [("model, saved", "tuple[Neuron, dict]", "The model, in training mode as constructed (call `model.eval()` for inference), and the saved dictionary of the [checkpoint format](#checkpoint-format).")],
                "example": (
                    "from axosim import load_pretrained\n\n"
                    "model, saved = load_pretrained(\"small\")\n"
                    "print(type(model).__name__, model.config.width, saved[\"cell_index\"][\"neuronio_hay_cell1\"])"
                ),
                "output": "Neuron 32 0",
            },
            {
                "name": "load_model",
                "summary": "Load a checkpoint written by `save_model`.",
                "body": "Builds the model from `saved[\"config\"]` with `build_model` and loads `saved[\"state\"]`, which restores the cell features as well. The file is read with `torch.load(weights_only=True)`, so it can hold only tensors and plain Python containers.",
                "params": {
                    "path": "Checkpoint file.",
                    "device": "Device of the returned model; the file is mapped there while it is read.",
                },
                "returns": [("model, saved", "tuple[nn.Module, dict]", "The model (a `Neuron`, or `Members` or `DBNN` for those configurations), in training mode as constructed, and the saved dictionary.")],
                "example": (
                    "import torch\n"
                    "from axosim import ModelConfig, Neuron, load_model, save_model\n\n"
                    f"model = {TINY}\n"
                    "save_model(model, \"tiny.pt\", cells=[\"a\", \"b\", \"c\"], cell_index={\"a\": 0, \"b\": 1, \"c\": 2})\n"
                    "loaded, saved = load_model(\"tiny.pt\")\n"
                    "print(sorted(saved), loaded.config.width)"
                ),
                "output": "['cell_index', 'cells', 'config', 'state'] 16",
            },
            {
                "name": "save_model",
                "summary": "Write a model's configuration and state dictionary, with extra entries, to one file.",
                "params": {
                    "model": "Model with a `config` attribute (`Neuron`, `Members` or `DBNN`).",
                    "path": "Output file.",
                    "extra": "Further entries of the saved dictionary, such as `cells` and `cell_index`; they must be tensors or plain Python values for `load_model` to read them.",
                },
                "example": (
                    "import torch\n"
                    "from axosim import ModelConfig, Neuron, save_model\n\n"
                    f"save_model({TINY}, \"tiny.pt\", cell_index={{\"a\": 0, \"b\": 1, \"c\": 2}})\n"
                    "print(sorted(torch.load(\"tiny.pt\", weights_only=True)))"
                ),
                "output": "['cell_index', 'config', 'state']",
            },
            {
                "name": "build_model",
                "summary": "The untrained model of a configuration: `Members` when `members > 1`, `DBNN` when `core == \"dbnn\"`, `Neuron` otherwise.",
                "params": {
                    "config": "Architecture.",
                    "cell_features": "`(cells, features)` float32 standardized features of every cell (the released checkpoints store them as `cell.features`; see [how the models work](/models/#how-the-models-work)).",
                },
                "returns": [("model", "nn.Module", "The model, with parameters initialized and zero cell maps.")],
                "example": (
                    "import torch\n"
                    "from axosim.neuron.models import ModelConfig, build_model\n\n"
                    "print(type(build_model(ModelConfig(width=16, members=2), torch.randn(3, 5))).__name__)"
                ),
                "output": "Members",
            },
            {
                "name": "summed_site_embeddings",
                "summary": "Sum over the events of each step of the row of the event's channel, added for an excitatory and subtracted for an inhibitory event.",
                "body": "With a `Batch`, one row per event is gathered with `embedding_bag`, which avoids the dense `(batch, steps, 1278)` product.",
                "params": {
                    "inputs": "A `Batch` of events or the dense `(batch, steps, 1278)` input.",
                    "sites": "`(1278, rows)` shared rows, or `(cells, 1278, rows)` per cell.",
                    "cell": "`(batch,)` cell index into per-cell rows.",
                },
                "returns": [("summed", "Tensor", "`(batch, steps, rows)`.")],
                "example": (
                    "import torch\n"
                    "from axosim.neuron.models import summed_site_embeddings\n\n"
                    "events = torch.zeros(1, 3, 1278)\n"
                    "events[0, 1, 5], events[0, 2, 639 + 5] = 1, -1                 # site 5: excitatory, then inhibitory\n"
                    "sites = torch.zeros(1278, 2)\n"
                    "sites[5, 0], sites[639 + 5, 1] = 1, 1                           # one row per channel\n"
                    "print(summed_site_embeddings(events, sites)[0])"
                ),
                "output": "tensor([[ 0.,  0.],\n        [ 1.,  0.],\n        [ 0., -1.]])",
            },
            {
                "name": "ModelConfig",
                "kind": "dataclass",
                "fields_table": True,
                "subset": True,
                "summary": "Architecture of a model. Both released models use a GRU core of one layer with tied site rows, four synaptic filter banks, the feature-based cell embedding and the input at the readout; they differ in width, site rank, filter width and the input MLP.",
                "body": "The table lists the fields that the released models set or that `Stepper`, `Population` and `ContactAdaptation` check. The other fields of the dataclass (further cores, branches, a conductance-based compartment, auxiliary heads, ensembles) configure experimental components that both released models leave at their defaults; the [source](https://github.com/Axym-Labs/axosim/blob/main/src/axosim/neuron/models.py) comments each. `Stepper` accepts GRU and LSTM cores with `patch=1`, `substeps=1` and no spike feedback; `Population` accepts the small model's configuration only (one GRU layer, `site_rank > 0`, filter banks with `filter_width > 0`, `readout_input=True`, no input MLP).",
                "params": {
                    "core": "Sequence core: `\"gru\"` or `\"lstm\"` (cuDNN); further cores serve experiments.",
                    "width": "Width of the core and of its input.",
                    "layers": "Number of core blocks, each a pre-norm residual block.",
                    "dropout": "Dropout in the core blocks; `ContactAdaptation` needs 0.",
                    "cell_embedding": "`\"features\"`: an affine map of the cell's features gives a log-gain and a shift of the summed input of every step; `\"table\"`: a free embedding per cell; `\"none\"`.",
                    "spike_feedback": "The true spike of the previous step is an input (`forward(spikes=...)`); `closed_loop` runs such a model on its own spikes.",
                    "voltage_samples": "Voltage outputs per step: 1, or 4 for the voltage at t, t + 0.25, t + 0.5 and t + 0.75 ms.",
                    "synaptic_filters": "Banks of leaky integrators on the summed input, with learned time constants initialized log-spaced from 2 to 100 ms; after training they lie between 0.8 and 8.6 ms in the released models.",
                    "filter_width": "Channels per filter bank, mapped linearly to the core width; 0 for the core width without a map.",
                    "tie_segments": "Channels whose synapses share a dendritic segment of a cell share one site row in that cell (the mean of their rows), using the `site_groups` buffer.",
                    "substeps": "State updates per ms; the input enters at the first, and the outputs are read at each (4 kHz with 4).",
                    "input_mlp": "Hidden width, as a multiple of `width`, of a residual MLP on the input of each step after the cell map; 0 for none.",
                    "readout_input": "The readout sees the input of the step next to the core state.",
                    "patch": "ms per core step: the core consumes the inputs of a patch at once, and each ms of the next patch is read from the state after the previous patch plus a learned phase.",
                    "site_rank": "Dimension of the site rows; they are mapped linearly to the full input after summation, so each event adds `site_rank` numbers. 0 for full-width rows.",
                },
                "example": (
                    "from axosim import ModelConfig\n\n"
                    "small = ModelConfig(width=32, synaptic_filters=4, filter_width=16, tie_segments=True,\n"
                    "                    readout_input=True, site_rank=16)\n"
                    "print(small.core, small.layers, small.input_mlp)"
                ),
                "output": "gru 1 0",
            },
            {
                "name": "Neuron",
                "summary": "The neuron model: per-event site rows, synaptic filter banks, the cell embedding, a sequence core and a linear readout.",
                "body": "The site row of an event is the same for a channel in every cell, unless segments are tied or site features are used, in which case each cell has its own table. Most configuration fields add a component; the released models use the site rows, the filter banks, the cell map, the input MLP (medium), one GRU block and the readout of the state and the step's input.",
                "params": {
                    "config": "Architecture.",
                    "cell_features": "`(cells, features)` float32 standardized features of every cell; stored as the buffer `cell.features`. `load_model` passes zeros and restores the values from the checkpoint.",
                },
                "attributes": {
                    "config": "The `ModelConfig`.",
                    "sites": "Site rows, `(1278, site_rank)` or `(1278, rows)` parameter.",
                    "blocks": "`nn.ModuleList` of core blocks (`Block`).",
                    "cell": "The `CellEmbedding`.",
                    "filters": "The `ExponentialFilters` of the filter banks, with `synaptic_filters`.",
                    "readout": "Linear readout to the spike logit and the voltage samples.",
                },
                "example": (
                    "import torch\n"
                    "from axosim import ModelConfig, Neuron\n\n"
                    "model = Neuron(ModelConfig(width=16, synaptic_filters=2, filter_width=8, readout_input=True), torch.randn(3, 5))\n"
                    "print(sum(p.numel() for p in model.parameters()), [k for k in model.state_dict()][:3])"
                ),
                "output": "43154 ['sites', 'filters.log_tau', 'from_filters.weight']",
                "methods": [
                    {
                        "name": "forward",
                        "summary": "Spike logits and voltages for whole input sequences.",
                        "body": (
                            "The model is causal: the outputs of step `t` depend on the input of steps up to `t`. On CUDA the "
                            "filter banks use the fused recurrence of `flash-linear-attention` when it is installed, and an "
                            "FFT convolution otherwise (always on the CPU). Gradients flow to the inputs and the parameters."
                        ),
                        "params": {
                            "inputs": "Dense float `(batch, steps, 1278)` input, +1 for an excitatory and -1 for an inhibitory event, or a `Batch` of packed events (the faster form for sparse input).",
                            "cell": "`(batch,)` int64 model index of each sequence's cell (`saved[\"cell_index\"]`).",
                            "spikes": "`(batch, steps)` true spikes of earlier steps, read only by models with `spike_feedback` (not the released ones).",
                            "all_samples": "Return every voltage sample of a step, `(batch, steps, voltage_samples)`; the released models have one.",
                            "with_hidden": "Also return the state sequence that the readout sees, `(batch, steps, features)`.",
                        },
                        "returns": [("spike, voltage", "tuple[Tensor, Tensor]", "Spike logits and voltages in model units, `(batch, steps)` float32 each; with `with_hidden`, the states third.")],
                        "example": (
                            "import torch\n"
                            "from axosim import ModelConfig, Neuron\n\n"
                            f"model = {TINY}.eval()\n"
                            "events = (torch.rand(3, 200, 1278) < 0.01).float()\n"
                            "events[..., 639:] *= -1\n"
                            "with torch.no_grad():\n"
                            "    spike, voltage, hidden = model(events, torch.tensor([0, 1, 2]), with_hidden=True)\n"
                            "print(spike.shape, voltage.shape, hidden.shape)"
                        ),
                        "output": "torch.Size([3, 200]) torch.Size([3, 200]) torch.Size([3, 200, 16])",
                    },
                    {
                        "name": "forward_summed",
                        "summary": "Spike logits and voltages from the summed site rows of each step instead of from events.",
                        "body": "`ContactAdaptation` uses it to weight every event by its contact's efficacy before the sum. Passing `summed_site_embeddings(inputs, model.site_table(), cell)` reproduces `forward(inputs, cell)`.",
                        "params": {
                            "summed": "`(batch, steps, rows)` float sum of the signed site rows (`site_table`) of each step's events.",
                            "cell": "`(batch,)` int64 model cell index.",
                        },
                        "returns": [("spike, voltage", "tuple[Tensor, Tensor]", "Spike logits and voltages in model units, `(batch, steps)` each.")],
                        "example": (
                            "import torch\n"
                            "from axosim import ModelConfig, Neuron\n"
                            "from axosim.neuron.models import summed_site_embeddings\n\n"
                            f"model = {TINY}.eval()\n"
                            "events = (torch.rand(3, 100, 1278) < 0.01).float()\n"
                            "cell = torch.tensor([0, 1, 2])\n"
                            "with torch.no_grad():\n"
                            "    direct = model(events, cell)[0]\n"
                            "    summed = model.forward_summed(summed_site_embeddings(events, model.site_table(), cell), cell)[0]\n"
                            "print(torch.allclose(direct, summed, atol=1e-5))"
                        ),
                        "output": "True",
                    },
                    {
                        "name": "hidden",
                        "summary": "The state sequence that the readout sees: core output, with the step's input when `readout_input` is set.",
                        "params": {
                            "inputs": "Dense input or `Batch`, as for `forward`; `None` when `summed` is given.",
                            "cell": "`(batch,)` model cell index.",
                            "spikes": "True spikes, for models with `spike_feedback`.",
                            "summed": "`(batch, steps, rows)` summed site rows, used instead of `inputs`.",
                        },
                        "returns": [("states", "Tensor", "`(batch, steps * substeps, features)`; `features` is `width` (plus `width` with `readout_input`, plus the soma and compartment features).")],
                        "example": (
                            "import torch\n"
                            "from axosim import ModelConfig, Neuron\n\n"
                            "model = Neuron(ModelConfig(width=16, readout_input=True), torch.randn(3, 5))\n"
                            "print(model.hidden(torch.zeros(2, 50, 1278), torch.tensor([0, 1])).shape)"
                        ),
                        "output": "torch.Size([2, 50, 32])",
                    },
                    {
                        "name": "outputs",
                        "summary": "Spike logits and voltage samples from a state sequence (normalization and readout).",
                        "params": {"x": "`(batch, steps, features)` states from `hidden`."},
                        "returns": [("spike, voltage", "tuple[Tensor, Tensor]", "`(batch, steps)` spike logits and `(batch, steps, voltage_samples)` voltages in model units.")],
                        "example": (
                            "import torch\n"
                            "from axosim import ModelConfig, Neuron\n\n"
                            f"model = {TINY}\n"
                            "spike, voltage = model.outputs(model.hidden(torch.zeros(2, 50, 1278), torch.tensor([0, 1])))\n"
                            "print(spike.shape, voltage.shape)"
                        ),
                        "output": "torch.Size([2, 50]) torch.Size([2, 50, 1])",
                    },
                    {
                        "name": "site_table",
                        "summary": "The site rows: one per input channel, per cell when segments are tied or site features are used.",
                        "params": {},
                        "returns": [("sites", "Tensor", "`(1278, rows)`, or `(cells, 1278, rows)` with `tie_segments` or `site_features`; `rows` is `site_rank` when it is set, otherwise the width of the summed input (core width plus filter-bank channels plus branch channels). The rows are unsigned; an inhibitory event subtracts its row.")],
                        "example": (
                            "import torch\n"
                            "from axosim import ModelConfig, Neuron\n\n"
                            "print(Neuron(ModelConfig(width=16, site_rank=4, tie_segments=True), torch.randn(3, 5)).site_table().shape)"
                        ),
                        "output": "torch.Size([3, 1278, 4])",
                    },
                ],
            },
        ],
    },
    # --------------------------------------------------------------------------------------- step
    {
        "slug": "step",
        "title": "Stepper",
        "description": "Advance a batch of trained neurons one ms at a time.",
        "group": "Models",
        "order": 205,
        "path": "src/axosim/neuron/step.py",
        "module": "axosim.neuron.step",
        "intro": (
            "`Stepper` carries the state of a batch of neurons (filter traces and core states) and advances it "
            "by one ms from that ms's input. Its outputs equal those of `Neuron.forward` on the same sequence up to "
            "floating-point rounding (about 1e-4 in the logit and 1e-3 mV in the voltage). The "
            "[neuron guide](/neurons/#step-one-ms-at-a-time) shows it in use, and `Network` builds on it."
        ),
        "symbols": [
            {
                "name": "Stepper",
                "summary": "Millisecond-by-millisecond execution of a `Neuron`.",
                "body": (
                    "Accepts a GRU or LSTM core with `patch=1` and `substeps=1`, and no compartment, soma module, "
                    "branches, spike feedback or input delays; other configurations raise `AssertionError: unsupported "
                    "configuration`. Both released models qualify. Neurons are grouped by cell, so each step costs one "
                    "matrix product per cell present."
                ),
                "params": {
                    "model": "Trained model, on the device of `cell`; call `model.eval()` first.",
                    "cell": "`(batch,)` int64 model cell index of each neuron.",
                },
                "attributes": {"model": "The model.", "cell": "The cell indices.", "traces": "`(batch, synaptic_filters * filter_width)` filter traces.", "core": "Recurrent state of each core block."},
                "methods": [
                    {
                        "name": "step",
                        "summary": "Advance one ms, without gradients.",
                        "params": {"events": "`(batch, 1278)` input of the ms: +1 for an excitatory and -1 for an inhibitory event on a channel; any dtype."},
                        "returns": [("spike, voltage", "tuple[Tensor, Tensor]", "Spike logits and voltages in mV, `(batch,)` float32 each.")],
                    },
                    {"name": "reset", "summary": "Clear the filter traces and core states.", "params": {}},
                ],
                "example": (
                    "import torch\n"
                    "from axosim import ModelConfig, Neuron, Stepper\n\n"
                    f"model = {TINY}.eval()\n"
                    "stepper = Stepper(model, torch.tensor([0, 1, 2]))\n"
                    "spike, voltage_mv = stepper.step(torch.zeros(3, 1278))\n"
                    "print(spike.shape, voltage_mv.dtype)"
                ),
                "output": "torch.Size([3]) torch.float32",
            },
        ],
    },
    # ------------------------------------------------------------------------------------ runtime
    {
        "slug": "runtime",
        "title": "Population runtime",
        "description": "Population: the fused GPU runtime for connected populations of the small model.",
        "group": "Populations",
        "order": 211,
        "path": "src/axosim/neuron/runtime.py",
        "module": "axosim.neuron.runtime",
        "intro": (
            "`Population` advances every neuron of a population in one Triton kernel per block of 1, 2 or 4 ms, "
            "with the neuron state in registers, then routes the spikes of the block over procedural contacts in a "
            "second kernel. A step needs no host synchronization and can be captured in a CUDA graph. The "
            "[population guide](/populations/) describes the contact model and shows a complete run."
        ),
        "constants": {"SITES": "Synaptic sites per cell; channels `c` and `c + 639` are the excitatory and inhibitory channel of site `c`."},
        "sections": [
            ("Memory", (
                "The runtime holds, per neuron, the pending input of `slots` ms of `site_rank` float32 values "
                "(`slots` is `max_delay + 1` rounded up to a power of two, 32 by default), the filter traces "
                "(`synaptic_filters * filter_width` float32), the GRU state (`width` float32) and a few scalars: about "
                "2.5 KB per neuron for the small model, 2.6 GB for 1,048,576 neurons. Contacts take no memory."
            )),
        ],
        "symbols": [
            {
                "name": "Population",
                "summary": "A population of one trained small model on a periodic square sheet, one neuron per grid point (neuron `i` at column `i % side`, row `i // side`).",
                "body": (
                    "The model needs one GRU block, `site_rank > 0`, synaptic filter banks with `filter_width > 0`, "
                    "`readout_input=True`, no input MLP and `patch=1`, which is the small model; other "
                    "configurations raise `AssertionError`. The runtime needs a CUDA GPU and Triton. Weights are cast "
                    "to float16 for the matrix products; states, traces, inputs and thresholds stay float32."
                ),
                "params": {
                    "model": "Trained small model; its weights are copied at construction.",
                    "cell": "`(neurons,)` integer model cell index of each neuron. The number of neurons must be a square.",
                    "threshold": "`(neurons,)` initial spike threshold of each neuron, in logit units.",
                    "inhibitory": "`(neurons,)` bool, the role of each neuron as a source. Its contacts arrive on the inhibitory channel of their site.",
                    "in_degree": "Mean number of contacts each neuron receives.",
                    "inhibitory_contacts": "Share of the received contacts that come from inhibitory neurons (0.44 is the share of inhibitory events in AxoBench's inputs). With `share` the fraction of inhibitory neurons, `k_inh = round(in_degree * inhibitory_contacts / share)` and `k_exc = round(in_degree * (1 - inhibitory_contacts) / (1 - share))`.",
                    "sigma": "Standard deviation, in grid spacings, of the Gaussian offset from a source to each of its targets.",
                    "delay_per_cell": "Delay in ms per grid spacing of distance.",
                    "max_delay": "Longest delay in ms; sets the ring of pending inputs.",
                    "seed": "Seed of the contacts and of the in-kernel drive.",
                    "block_rows": "Neurons per program of the neuron kernel.",
                    "target_rate": "Rate in Hz that the homeostatic thresholds aim for; also the initial rate estimate.",
                    "homeostasis": "Threshold change per ms per Hz of rate error; 0 keeps the thresholds fixed.",
                    "rate_tau": "Time constant in ms of each neuron's rate estimate.",
                    "block": "ms per neuron-kernel launch: 1, 2 or 4. Every delay is at least `block` ms.",
                },
                "methods": [
                    {
                        "name": "step",
                        "summary": "Advance `block` ms.",
                        "body": (
                            "Afterwards `fired[:count]` holds `4 * neuron + ms` (the ms within the block) of every spike of the "
                            "block. The call launches two kernels and does not synchronize with the host, so it can be "
                            "captured in a CUDA graph (warm up outside the capture so that Triton compiles first)."
                        ),
                        "params": {"extra": "Optional external input, `(block, neurons, site_rank)` float32 sums of signed site rows (rows of `table` for each neuron's cell), added to the input of each ms of the block. Keep the same tensor when capturing."},
                    },
                    {
                        "name": "set_drive",
                        "summary": "Generate external drive inside the neuron kernel.",
                        "body": (
                            "Every ms, each neuron of cell `k` receives `mean[k] + chol[k] @ z` with standard normal `z`, a "
                            "Gaussian with the mean and covariance of the site-row input of its cell; the "
                            "[population guide](/populations/#drive-the-population) derives both from Poisson rates. The "
                            "random numbers depend on `seed`, the ms and the neuron. Both tensors are indexed by model cell "
                            "index, so they need a row for every index that `cell` uses."
                        ),
                        "params": {
                            "mean": "`(cells, site_rank)` mean site-row input per ms of each model cell.",
                            "chol": "`(cells, site_rank, site_rank)` lower Cholesky factor of its covariance.",
                        },
                    },
                    {
                        "name": "reset",
                        "summary": "Clear the neuron states, pending contact events and clock, and set the rate estimates to `target_rate`. The current thresholds and the drive are kept.",
                        "params": {},
                    },
                    {
                        "name": "voltage_mv",
                        "summary": "Voltage in mV at the last ms of the latest block.",
                        "params": {},
                        "returns": [("voltage", "Tensor", "`(neurons,)` float32.")],
                    },
                ],
                "attributes": {
                    "n": "Number of neurons.",
                    "side": "Side of the sheet, `sqrt(n)`.",
                    "k_exc": "Contacts made by each excitatory neuron.",
                    "k_inh": "Contacts made by each inhibitory neuron.",
                    "table": "`(cells, 1278, site_rank)` float32 signed site rows of every cell: what one event on a channel adds to the input of a neuron of that cell.",
                    "threshold": "`(neurons,)` float32 current thresholds, changed by homeostasis.",
                    "rate": "`(neurons,)` float32 rate estimates in Hz.",
                    "spike": "`(neurons,)` int8 spikes of the last ms of the latest block.",
                    "voltage": "`(neurons,)` float32 voltages in model units at the last ms of the latest block.",
                    "fired": "`(capacity,)` int32 spikes of the latest block, `4 * neuron + ms`.",
                    "count": "`(1,)` int32 number of spikes in the latest block. It may exceed `capacity`; spikes beyond it are neither stored nor routed.",
                    "capacity": "Spikes stored per block, `max(1024, n // 32)`.",
                    "t": "`(1,)` int64 simulated time in ms.",
                    "slots": "Length of the ring of pending inputs in ms.",
                },
                "example": (
                    "import torch\n"
                    "from axosim import Population, load_pretrained\n\n"
                    "model, saved = load_pretrained(\"small\", device=\"cuda\")\n"
                    "n = 64 * 64\n"
                    "cell = torch.full((n,), saved[\"cell_index\"][\"specimen_485574832\"])\n"
                    "population = Population(model, cell, torch.full((n,), -1.5), torch.rand(n) < 0.2, in_degree=500, block=4)\n"
                    "extra = torch.zeros(4, n, 16, device=\"cuda\")\n"
                    "extra[:, :100] = 2 * population.table[cell[0], :639].sum(0)        # strong input to 100 neurons\n"
                    "population.step(extra)\n"
                    "print(int(population.t), population.voltage_mv().shape, population.fired.dtype)"
                ),
                "output": "4 torch.Size([4096]) torch.int32",
            },
        ],
    },
    # ------------------------------------------------------------------------------------ network
    {
        "slug": "network",
        "title": "Reference network",
        "description": "Network, Graph, local_graph, PoissonDrive and channel_rates.",
        "group": "Populations",
        "order": 212,
        "path": "src/axosim/neuron/network.py",
        "module": "axosim.neuron.network",
        "intro": (
            "A plain PyTorch population at 1 ms with an explicit contact graph. One `Stepper` advances all neurons "
            "on the full 1,278-channel input of their cells, so the network accepts any model that `Stepper` accepts "
            "and returns each neuron's input of every ms. Its pending events take `(max delay + 1) * neurons * 1278` "
            "bytes, 160 MB for 4,000 neurons with delays up to 30 ms. The [network guide](/network/) shows a run."
        ),
        "constants": {"SITES": "Synaptic sites per cell."},
        "symbols": [
            {
                "name": "Graph",
                "kind": "dataclass",
                "summary": "Contacts grouped by source: `start[s]:start[s + 1]` index the `target`, `site` and `delay` of the contacts of neuron `s`.",
                "params": {
                    "start": "`(neurons + 1,)` int64 offsets of each source's contacts.",
                    "target": "`(contacts,)` int64 target neuron of each contact.",
                    "site": "`(contacts,)` int64 synaptic site (0 to 638) of each contact.",
                    "delay": "`(contacts,)` int64 delay in ms of each contact, at least 1.",
                    "inhibitory": "`(neurons,)` bool, the role of each neuron as a source.",
                },
                "attributes": {"neurons": "Number of neurons (a property)."},
                "example": (
                    "import torch\n"
                    "from axosim import Graph\n\n"
                    "# neuron 0 contacts neuron 1 (site 7, 3 ms) and neuron 2 (site 12, 5 ms); neuron 1 contacts neuron 0\n"
                    "graph = Graph(start=torch.tensor([0, 2, 3, 3]), target=torch.tensor([1, 2, 0]), site=torch.tensor([7, 12, 300]),\n"
                    "              delay=torch.tensor([3, 5, 2]), inhibitory=torch.tensor([False, True, False]))\n"
                    "print(graph.neurons)"
                ),
                "output": "3",
            },
            {
                "name": "local_graph",
                "summary": "A local graph on the unit torus with distance-dependent delays.",
                "body": (
                    "Neurons get uniform positions. Each neuron receives `in_degree` contacts: a share `inhibitory_contacts` from "
                    "inhibitory neurons, a share `1 - long_range` from neurons near a Gaussian offset of standard deviation "
                    "`radius` around it, the rest from anywhere. Self-contacts are dropped. The delay of a contact is "
                    "`min_delay + delay_per_unit * distance` plus an exponential jitter of mean 1 ms, rounded and clipped "
                    "to `[min_delay, max_delay]`; sites are uniform. The graph is built with NumPy on the CPU."
                ),
                "params": {
                    "neurons": "Number of neurons.",
                    "in_degree": "Contacts received by each neuron, before self-contacts are dropped.",
                    "inhibitory_share": "Share of inhibitory neurons.",
                    "inhibitory_contacts": "Share of each neuron's contacts that come from inhibitory neurons.",
                    "radius": "Standard deviation of the local offsets, in units of the torus side.",
                    "long_range": "Share of contacts from uniformly drawn sources.",
                    "min_delay": "Shortest delay in ms.",
                    "delay_per_unit": "Delay in ms per unit distance.",
                    "max_delay": "Longest delay in ms.",
                    "seed": "Seed of the NumPy generator; the same seed gives the same graph.",
                },
                "returns": [("graph", "Graph", "Contacts on the CPU.")],
                "example": (
                    "from axosim import local_graph\n\n"
                    "graph = local_graph(1000, in_degree=100, seed=0)\n"
                    "print(graph.neurons, len(graph.target), int(graph.delay.min()), int(graph.delay.max()))"
                ),
                "output": "1000 98887 1 30",
            },
            {
                "name": "Network",
                "summary": "A connected population of `Stepper` neurons with explicit contacts.",
                "body": (
                    "A neuron fires when its spike logit crosses its threshold from below, at most once per crossing and "
                    "not within two ms of its last spike. Each spike puts an event on the target's channel of every "
                    "contact (the site's excitatory or inhibitory channel by the source's role) after the contact's delay; "
                    "events that reach one channel in the same ms count once, as in AxoBench."
                ),
                "params": {
                    "model": "Trained model; it is moved to `device` and put in evaluation mode, in place.",
                    "graph": "Contacts.",
                    "cell": "`(neurons,)` int64 model cell index of each neuron.",
                    "threshold": "`(neurons,)` float32 initial spike thresholds in logit units.",
                    "device": "Device of the network.",
                    "target_rate": "Rate in Hz that the homeostatic thresholds aim for; also the initial rate estimate.",
                    "homeostasis": "Threshold change per ms per Hz of rate error; 0 keeps the thresholds fixed.",
                    "rate_tau": "Time constant in ms of each neuron's rate estimate.",
                },
                "methods": [
                    {
                        "name": "step",
                        "summary": "Advance one ms, without gradients.",
                        "params": {"external": "Optional `(neurons, 1278)` int8 external events (+1, -1 or 0); they fill the channels that carry no recurrent event in this ms."},
                        "returns": [("events, spikes, voltage", "tuple[Tensor, Tensor, Tensor]", "The `(neurons, 1278)` int8 input of the ms, the `(neurons,)` bool spikes and the `(neurons,)` float32 voltages in mV.")],
                    },
                ],
                "attributes": {
                    "threshold": "`(neurons,)` current thresholds.",
                    "rate": "`(neurons,)` rate estimates in Hz.",
                    "t": "Simulated time in ms (a Python int).",
                    "graph": "The contacts on `device`.",
                    "stepper": "The `Stepper`.",
                },
                "example": (
                    "import torch\n"
                    "from axosim import ModelConfig, Network, Neuron, local_graph\n\n"
                    f"model = {TINY}\n"
                    "network = Network(model, local_graph(100, 20, seed=0), torch.randint(0, 3, (100,)), torch.zeros(100), device=\"cpu\")\n"
                    "events, spikes, voltage = network.step()\n"
                    "print(events.shape, spikes.dtype, voltage.shape)"
                ),
                "output": "torch.Size([100, 1278]) torch.bool torch.Size([100])",
            },
            {
                "name": "PoissonDrive",
                "summary": "External events: Poisson on every channel, modulated per neuron by a slow log-normal gain.",
                "body": "The log gain of each neuron follows an Ornstein-Uhlenbeck process with time constant `tau` and stationary standard deviation `spread`; a channel fires in a ms with probability `rate * scale * exp(log_gain)`.",
                "params": {
                    "rates": "`(1278,)` events per ms of each channel, for instance from `channel_rates`.",
                    "neurons": "Number of neurons.",
                    "scale": "Factor on all rates.",
                    "spread": "Standard deviation of the log gain.",
                    "tau": "Time constant of the log gain in ms.",
                    "device": "Device of the generated events.",
                    "seed": "Seed of the generator.",
                },
                "methods": [
                    {
                        "name": "step",
                        "summary": "Events of one ms.",
                        "params": {},
                        "returns": [("events", "Tensor", "`(neurons, 1278)` int8, +1 on excitatory and -1 on inhibitory channels.")],
                    },
                ],
                "example": (
                    "import torch\n"
                    "from axosim import PoissonDrive\n\n"
                    "drive = PoissonDrive(torch.full((1278,), 0.01), neurons=100, scale=1.0, device=\"cpu\")\n"
                    "events = drive.step()\n"
                    "print(events.shape, events.dtype, int(events.min()), int(events.max()))"
                ),
                "output": "torch.Size([100, 1278]) torch.int8 -1 1",
            },
            {
                "name": "channel_rates",
                "summary": "Mean events per ms of every channel over packed AxoBench training traces.",
                "params": {
                    "data": "Packed dataset root (a `Path`); its `train` split is read.",
                    "cells": "Cells whose traces are averaged.",
                    "traces_per_cell": "Traces read per cell.",
                },
                "returns": [("rates", "Tensor", "`(1278,)` float32 events per ms; about 14 per ms in total over AxoBench's training cells.")],
            },
        ],
    },
    # --------------------------------------------------------------------------------- adaptation
    {
        "slug": "adaptation",
        "title": "Contact adaptation",
        "description": "ContactAdaptation and CudaGraphAdaptationStep.",
        "group": "Populations",
        "order": 213,
        "path": "src/axosim/neuron/adapt.py",
        "module": "axosim.neuron.adapt",
        "intro": (
            "`ContactAdaptation` learns one efficacy per contact through a frozen model, with full backpropagation "
            "through time; `CudaGraphAdaptationStep` captures a fixed-shape update in a CUDA graph. The "
            "[adaptation guide](/adaptation/) shows both, with measured update times."
        ),
        "constants": {"SITES": "Synaptic sites per cell; a contact's channel is its site plus 639 for an inhibitory source."},
        "symbols": [
            {
                "name": "ContactAdaptation",
                "summary": "Trainable log-efficacies of a population's contacts in front of a frozen model.",
                "body": (
                    "Each event adds its site row, scaled by the exponential of its contact's log-efficacy, to the target's "
                    "input of its ms. With all log-efficacies at 0 and at most one event per channel and ms, the outputs "
                    "equal those of `Neuron.forward`. The constructor puts the model in training mode (the cuDNN GRU "
                    "backward needs it) and turns off the gradients of its parameters, in place; the model must have "
                    "`dropout=0`. Memory grows with neurons times steps times the core width; process large populations "
                    "in chunks of neurons with accumulated gradients."
                ),
                "params": {
                    "model": "Trained model.",
                    "cell": "`(neurons,)` int64 model cell index of each neuron.",
                    "contact_target": "`(contacts,)` int64 target neuron of each contact.",
                    "contact_channel": "`(contacts,)` int64 input channel of each contact: its site, plus 639 for an inhibitory source.",
                },
                "methods": [
                    {
                        "name": "forward",
                        "summary": "Spike logits and voltages of every neuron over a window.",
                        "params": {
                            "contact": "`(events,)` int64 contact of every event in the window.",
                            "step": "`(events,)` int64 ms of every event, from 0 to `steps - 1`.",
                            "steps": "Length of the window in ms.",
                        },
                        "returns": [("spike, voltage", "tuple[Tensor, Tensor]", "Spike logits and voltages in model units, `(neurons, steps)` each, differentiable with respect to `log_efficacy`.")],
                    },
                ],
                "attributes": {
                    "log_efficacy": "`(contacts,)` trainable log-efficacies, initially 0.",
                    "model": "The frozen model.",
                    "cell": "`(neurons,)` buffer.",
                    "contact_target": "`(contacts,)` buffer.",
                    "table": "Flattened signed site rows of every cell, `(cells * 1278, rows)`.",
                },
                "example": (
                    "import torch\n"
                    "from axosim import ContactAdaptation, ModelConfig, Neuron\n\n"
                    f"model = {TINY}\n"
                    "target = torch.arange(4).repeat_interleave(50)                     # 4 neurons, 50 contacts each\n"
                    "adapt = ContactAdaptation(model, torch.tensor([0, 1, 2, 0]), target, torch.randint(0, 1278, (200,)))\n"
                    "spike, voltage = adapt(torch.randint(0, 200, (500,)), torch.randint(0, 64, (500,)), steps=64)\n"
                    "spike.sum().backward()\n"
                    "print(spike.shape, adapt.log_efficacy.grad.shape)"
                ),
                "output": "torch.Size([4, 64]) torch.Size([200])",
            },
            {
                "name": "CudaGraphAdaptationStep",
                "path": "src/axosim/adaptation.py",
                "module": "axosim.adaptation",
                "kind": "dataclass",
                "summary": "A captured forward, loss, backward and optimizer update. Construct it with `capture`; the fields are retained as attributes.",
                "params": {
                    "module": "The module whose forward is captured.",
                    "optimizer": "Its optimizer.",
                    "static_inputs": "Input buffer read by the graph.",
                    "static_targets": "Target buffer read by the graph.",
                    "graph": "The captured `torch.cuda.CUDAGraph`.",
                    "static_loss": "Loss tensor written by the graph.",
                },
                "methods": [
                    {
                        "name": "capture",
                        "summary": "Capture one update without applying it.",
                        "body": (
                            "Runs `warmup_steps` updates on a side stream, captures one more, then restores the module's state "
                            "dictionary and the optimizer state, so capture consumes no update. The module, inputs, targets and "
                            "parameters must be on CUDA (otherwise `RuntimeError` or `ValueError`); `torch.optim.Adam` and "
                            "`AdamW` need `capturable=True`. Drop every reference to an earlier loss or output of the module "
                            "before capturing. Recapture after changing shapes, dtypes, parameter groups or parameter "
                            "allocations."
                        ),
                        "params": {
                            "module": "Module called as `module(inputs)`.",
                            "optimizer": "Capturable optimizer of the adapted parameters.",
                            "example_inputs": "CUDA inputs that fix the shape and dtype.",
                            "example_targets": "CUDA targets that fix the shape and dtype.",
                            "loss_function": "`loss_function(prediction, targets)` returning a scalar.",
                            "warmup_steps": "Updates run before the capture; must be positive.",
                            "gradient_transform": "Zero-argument callable run after the backward pass, for instance gradient clipping.",
                        },
                        "returns": [("step", "CudaGraphAdaptationStep", "The captured update.")],
                    },
                    {
                        "name": "__call__",
                        "summary": "Copy new inputs and targets into the static buffers and replay the update.",
                        "body": "Raises `ValueError` when a shape or dtype differs from the captured one. Without `synchronize`, the call returns while the GPU still runs the update.",
                        "params": {
                            "inputs": "Inputs of the captured shape and dtype.",
                            "targets": "Targets of the captured shape and dtype.",
                            "synchronize": "Wait for the GPU before returning.",
                        },
                        "returns": [("loss", "Tensor", "Detached copy of the update's scalar loss.")],
                    },
                ],
                "example": (
                    "import torch\n"
                    "import torch.nn.functional as F\n"
                    "from axosim import CudaGraphAdaptationStep\n\n"
                    "model = torch.nn.Linear(4, 2).cuda()\n"
                    "optimizer = torch.optim.Adam(model.parameters(), lr=1e-2, capturable=True)\n"
                    "inputs, targets = torch.randn(8, 4, device=\"cuda\"), torch.randn(8, 2, device=\"cuda\")\n"
                    "update = CudaGraphAdaptationStep.capture(model, optimizer, inputs, targets, F.mse_loss)\n"
                    "first = update(inputs, targets, synchronize=True)\n"
                    "for _ in range(50):\n"
                    "    last = update(inputs, targets)\n"
                    "print(bool(last < first))"
                ),
                "output": "True",
            },
        ],
    },
    # --------------------------------------------------------------------------------------- data
    {
        "slug": "data",
        "title": "Packed data",
        "description": "Pack AxoBench v2 into flat event arrays and read windows of it as batches.",
        "group": "Data and evaluation",
        "order": 221,
        "path": "src/axosim/neuron/data.py",
        "module": "axosim.neuron.data",
        "intro": (
            "AxoBench v2 stores the input of a trace as a dense `(6000, 1278)` int8 array of which about 1% is "
            "nonzero. `pack` rewrites a dataset root into flat arrays per split and cell: the channel of every event "
            "in time order, the event count up to each ms, the somatic voltage and the spikes. Events are +1 on the "
            "639 excitatory and -1 on the 639 inhibitory channels, so the channel alone identifies an event. "
            "`Traces` memory-maps the packed arrays, so several processes share one copy through the page cache, and "
            "cuts windows out of them as a `Batch`. The [evaluation guide](/evaluation/#prepare-the-data) shows the "
            "commands in order; the examples here read a packed root in `./packed`."
        ),
        "constants": {
            "STEPS": "ms per AxoBench trace.",
            "CHANNELS": "Input channels per cell: 639 excitatory, then 639 inhibitory.",
            "EXCITATORY": "Number of excitatory channels; channels from here on are inhibitory.",
            "SPLITS": "Dataset splits that `pack` and `pack_fine_voltage` read.",
            "ARRAYS": "Packed arrays and their dtypes.",
            "SUBSTEPS": "Samples per ms of the 4 kHz voltage.",
        },
        "sections": [
            ("Packed layout", (
                "| File | Dtype | Content |\n| --- | --- | --- |\n"
                "| `channels.bin` | uint16 | Channel of every event, traces concatenated, events in time order. |\n"
                "| `offsets.bin` | uint32 | `(traces, 6001)` events before each ms within the trace. |\n"
                "| `soma_mv.bin` | float32 | `(traces, 6000)` somatic voltage in mV. |\n"
                "| `spikes.bin` | uint8 | `(traces, 6000)` spikes, 0 or 1. |\n"
                "| `starts.npy` | int64 | `(traces + 1,)` first event of each trace in `channels.bin`. |\n"
                "| `ids.json` | | AxoBench sample id of every trace. |\n"
                "| `soma_fine.bin` | float16 | `(traces, 6000, 4)` voltage at 4 kHz, written by `pack_fine_voltage`. |\n\n"
                "A packed split of AxoBench v2's minimal variant takes about a tenth of the shards' size. `pack` checks "
                "that every bin holds at most one event per channel and fewer than 256 events."
            )),
        ],
        "cli": {
            "command": "python -m axosim.neuron.data",
            "summary": "Pack a dataset root (`pack`), or with `--fine-voltage` add the 4 kHz voltage to packed splits (`pack_fine_voltage`).",
            "options": {
                "root": "AxoBench v2 dataset root, such as `~/.cache/axobench/v2/minimal`.",
                "out": "Output root.",
                "--parts": "Comma-separated splits to pack, and `ood` for the out-of-distribution pairs.",
                "--workers": "Worker processes.",
                "--fine-voltage": "Add the 4 kHz voltage (`soma_fine.bin`) to the packed splits instead of packing.",
            },
        },
        "symbols": [
            {
                "name": "pack",
                "summary": "Pack the splits and the out-of-distribution folders of a dataset root.",
                "body": (
                    "Writes `<out>/<split>/<cell>/` and, for every condition, `<out>/ood/<condition>/baseline/<cell>/` and "
                    "`.../intervention/<cell>/` in the [packed layout](#packed-layout), and copies `morphologies.json`. "
                    "Folders that are complete (`ids.json` written) are skipped, so an interrupted run resumes."
                ),
                "params": {
                    "root": "Dataset root with the folders that `parts` names (`train`, `val`, `test`, `ood`).",
                    "out": "Output root.",
                    "parts": "Splits to pack, and `\"ood\"`.",
                    "workers": "Worker processes.",
                },
            },
            {
                "name": "pack_fine_voltage",
                "summary": "Add the 4 kHz somatic voltage to packed splits, as float16 `soma_fine.bin`. Folders that have it are skipped.",
                "params": {
                    "root": "Dataset root.",
                    "out": "Packed root.",
                    "splits": "Splits to extend.",
                    "workers": "Worker processes.",
                },
            },
            {
                "name": "Batch",
                "kind": "dataclass",
                "summary": "A batch of windows whose input events are stored once, ordered by window and ms. `Neuron.forward` accepts it directly and sums one site row per event.",
                "params": {
                    "channels": "`(events,)` int16 channel of every event.",
                    "counts": "`(batch, steps)` uint8 number of events in each ms.",
                    "soma_mv": "`(batch, steps)` float32 somatic voltage in mV.",
                    "spikes": "`(batch, steps)` uint8 spikes, 0 or 1.",
                    "cell": "`(batch,)` int64 index into `Traces.cells`.",
                    "soma_fine": "`(batch, steps, 4)` float16 voltage at t, t + 0.25, t + 0.5 and t + 0.75 ms, when read with `fine_voltage`.",
                    "states": "`(batch, steps, variables)` float32 standardized internal states of the detailed model, when read with `states`.",
                },
                "methods": [
                    {"name": "to", "summary": "The batch on another device (non-blocking copies).", "params": {"device": "Target device."}, "returns": [("batch", "Batch", "")]},
                    {"name": "cat", "summary": "The windows of two batches (a static method).", "params": {"first": "First batch.", "second": "Second batch."}, "returns": [("batch", "Batch", "")]},
                    {"name": "dense_input", "summary": "The dense input.", "params": {}, "returns": [("inputs", "Tensor", "`(batch, steps, 1278)` float32, +1 for excitatory and -1 for inhibitory events.")]},
                ],
                "example": (
                    "import torch\n"
                    "from axosim.neuron.data import Batch\n\n"
                    "# one window of 3 ms: channel 5 in ms 0, channels 700 and 9 in ms 2\n"
                    "batch = Batch(channels=torch.tensor([5, 700, 9], dtype=torch.int16), counts=torch.tensor([[1, 0, 2]], dtype=torch.uint8),\n"
                    "              soma_mv=torch.zeros(1, 3), spikes=torch.zeros(1, 3, dtype=torch.uint8), cell=torch.tensor([0]))\n"
                    "dense = batch.dense_input()\n"
                    "print(dense.shape, dense[0, 0, 5].item(), dense[0, 2, 700].item())"
                ),
                "output": "torch.Size([1, 3, 1278]) 1.0 -1.0",
            },
            {
                "name": "Traces",
                "summary": "Packed traces of some cells, concatenated in cell order.",
                "params": {
                    "folder": "A packed split folder, such as `<out>/val`, or several whose traces of a cell are joined.",
                    "cells": "Cell names; cells without a folder contribute no traces.",
                    "limit_per_cell": "Read at most this many traces per cell.",
                    "fine_voltage": "Also read the 4 kHz voltage.",
                    "states": "Also read the internal states recorded next to a folder (`states.bin`, names in `states.json`), standardized per cell and variable; NaN for traces without them.",
                },
                "methods": [
                    {
                        "name": "batch",
                        "summary": "Windows `[first_step, first_step + steps)` of the given traces.",
                        "params": {
                            "traces": "Indices of the traces.",
                            "first_step": "First ms of each window, one for all or one per trace.",
                            "steps": "Length of the windows in ms.",
                        },
                        "returns": [("batch", "Batch", "On the CPU.")],
                    },
                    {"name": "__len__", "summary": "Number of traces.", "params": {}, "returns": [("count", "int", "")]},
                ],
                "attributes": {
                    "cells": "Cell names; `Batch.cell` indexes this list.",
                    "ids": "AxoBench sample id of every trace (a property).",
                    "cell_of": "`(traces,)` cell index of every trace.",
                },
                "example": (
                    "from pathlib import Path\n"
                    "import numpy as np\n"
                    "from axosim.neuron.data import Traces\n\n"
                    "val = Traces(Path(\"packed/val\"), [\"specimen_485574832\"])\n"
                    "batch = val.batch(np.arange(4), first_step=1000, steps=500)\n"
                    "print(len(val), batch.counts.shape, batch.soma_mv.shape)"
                ),
                "output": "250 torch.Size([4, 500]) torch.Size([4, 500])",
            },
        ],
    },
    # ----------------------------------------------------------------------------------- evaluate
    {
        "slug": "evaluate",
        "title": "Evaluation",
        "description": "Score a model with the AxoBench metric set: Mean F1, event error and subthreshold error.",
        "group": "Data and evaluation",
        "order": 222,
        "path": "src/axosim/neuron/evaluate.py",
        "module": "axosim.neuron.evaluate",
        "intro": (
            "The evaluation reads packed AxoBench v2 data and applies AxoBench's `metric_set` per cell, with the "
            "spike threshold of each cell fitted to its spike count on validation traces. It needs AxoBench with "
            "`axobench.metrics.metric_set` (the `main` branch). The [evaluation guide](/evaluation/) defines the "
            "metrics and shows the commands."
        ),
        "constants": {
            "IGNORED_STEPS": "ms at the start of every trace that no metric counts.",
            "METRICS": "Keys of the reported metrics.",
            "DEFAULT_DATA": "Packed root that the command line reads when `$AXOSIM_DATA` is not set.",
            "OWN_SPIKES": "Closed-loop thresholds per model cell index; when set, `predict` runs spike-feedback models on their own spikes. `evaluate(own_spikes=True)` fills it.",
        },
        "cli": {
            "command": "python -m axosim.neuron.evaluate",
            "summary": "Evaluate a checkpoint on CUDA and print the result of `evaluate` (or `evaluate_ood` with `--split ood`) as JSON.",
            "defaults": {"--data": "`$AXOSIM_DATA`, else `~/.cache/axosim/packed`"},
            "options": {
                "checkpoint": "Checkpoint file written by `save_model`, with `cells` and `cell_index` entries.",
                "--data": "Packed dataset root.",
                "--split": "`val`, `test` or `ood`.",
                "--own-spikes": "Run a spike-feedback model on its own spikes.",
                "--limit": "Scored traces per cell.",
                "--cells": "Comma-separated cells; by default the checkpoint's training cells that the split holds. Every cell needs validation traces.",
            },
        },
        "symbols": [
            {
                "name": "evaluate",
                "summary": "Score cells on one split.",
                "body": (
                    "For each cell, the spike threshold is the one at which the predicted spike count on validation "
                    "traces equals the true count: the first `calibration` validation traces when the validation or the "
                    "training split is scored, all of them otherwise. On the validation split the remaining traces are "
                    "scored. The event thresholds of the voltage metrics come from the scored traces. Every cell needs "
                    "validation traces, which the three held-out cells of AxoBench v2 do not have."
                ),
                "params": {
                    "model": "Model.",
                    "data": "Packed dataset root (a `Path`).",
                    "cell_index": "Model index of each cell name (`saved[\"cell_index\"]`).",
                    "cells": "Cells to score.",
                    "device": "Device of the model.",
                    "split": "`\"val\"`, `\"test\"` or `\"train\"`.",
                    "calibration": "Validation traces used for the threshold when the validation or training split is scored.",
                    "limit": "Scored traces per cell; `None` for all.",
                    "own_spikes": "Run a spike-feedback model on its own spikes; the released models have no spike feedback.",
                },
                "returns": [("result", "dict", "`{cell: {\"mean_f1\", \"event_error_mv\", \"subthreshold_error_mv\"}}` and `\"mean\"`, the mean over the cells.")],
                "example": (
                    "from pathlib import Path\n"
                    "from axosim import load_pretrained\n"
                    "from axosim.neuron.evaluate import evaluate, format_row\n\n"
                    "model, saved = load_pretrained(\"small\", device=\"cuda\")\n"
                    "result = evaluate(model, Path(\"packed\"), saved[\"cell_index\"], [\"specimen_485574832\"], \"cuda\", split=\"val\", limit=20)\n"
                    "print(sorted(result))"
                ),
                "output": "['mean', 'specimen_485574832']",
            },
            {
                "name": "evaluate_ood",
                "summary": "Score the changed inputs of every out-of-distribution condition.",
                "body": (
                    "The spike threshold of a cell comes from all its validation traces and the event thresholds from its "
                    "unchanged test traces. A metric that is undefined for a cell under a condition (no spikes or no event "
                    "steps) is left out of that condition's mean."
                ),
                "params": {
                    "model": "Model.",
                    "data": "Packed dataset root with `val`, `test` and `ood`.",
                    "cell_index": "Model index of each cell name.",
                    "cells": "Cells to score.",
                    "device": "Device of the model.",
                },
                "returns": [("result", "dict", "`{condition: {\"mean_f1\", \"event_error_mv\", \"subthreshold_error_mv\"}}`, means over the cells.")],
            },
            {
                "name": "predict",
                "summary": "Spike scores and voltages for full traces, in batches, in evaluation mode.",
                "params": {
                    "model": "Model.",
                    "traces": "Packed traces.",
                    "rows": "Indices of the traces.",
                    "cell": "Model cell index used for every trace.",
                    "device": "Device of the model.",
                    "batch_size": "Traces per forward pass.",
                },
                "returns": [("scores, voltage", "tuple[ndarray, ndarray]", "Spike logits and voltages in mV, `(traces, 6000)` float32 each.")],
                "example": (
                    "from pathlib import Path\n"
                    "import numpy as np\n"
                    "from axosim import load_pretrained\n"
                    "from axosim.neuron.data import Traces\n"
                    "from axosim.neuron.evaluate import predict\n\n"
                    "model, saved = load_pretrained(\"small\", device=\"cuda\")\n"
                    "val = Traces(Path(\"packed/val\"), [\"specimen_485574832\"])\n"
                    "scores, voltage_mv = predict(model, val, np.arange(4), saved[\"cell_index\"][\"specimen_485574832\"], \"cuda\")\n"
                    "print(scores.shape, voltage_mv.dtype)"
                ),
                "output": "(4, 6000) float32",
            },
            {
                "name": "format_row",
                "summary": "One line with the three metrics of a result entry.",
                "params": {"metrics": "A result entry, such as `result[\"mean\"]`."},
                "returns": [("line", "str", "")],
                "example": (
                    "from axosim.neuron.evaluate import format_row\n\n"
                    "print(format_row({\"mean_f1\": 0.4758, \"event_error_mv\": 11.8722, \"subthreshold_error_mv\": 1.0754}))"
                ),
                "output": "mean_f1 0.4758  event_error_mv 11.8722  subthreshold_error_mv 1.0754",
            },
        ],
    },
]
