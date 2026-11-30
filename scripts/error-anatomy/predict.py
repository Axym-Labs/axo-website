"""Evaluation cache and block targets of AxoSim large for the error-anatomy example.

The block is the confirmation block of the AxoBench v2 validation split:
``validation_sample_start=120`` in the evaluator's balanced order, 120 traces,
10 from each of the twelve training cells. With ``calibration_fraction=0.2``
the first 24 traces of the round-robin order (2 per cell) calibrate the spike
threshold and the other 96 (8 per cell) are scored after the first 500 steps.

Run with the AxoSim environment (``axosim[bench,hub]``, AxoBench >= 0.2.2):

    python scripts/error-anatomy/predict.py --data ~/main/data/axobench/v2/full --out WORK

``--data`` is any AxoBench v2 root with ``val/`` (minimal and full share it).
Writes ``WORK/axobench-evaluation-cache.npz`` and ``WORK/block-targets.npz``,
the inputs of ``axobench error-anatomy``; ``run.sh`` chains both steps.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import torch
from axobench.benchmark import EvaluationConfig, create_model_evaluation_cache, write_model_evaluation_cache
from axobench.data import ShardedNeuronIODataset
from axosim import load_pretrained

SAMPLE_START = 120
SAMPLES = 120
CALIBRATION_FRACTION = 0.2


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--data", type=Path, required=True, help="AxoBench v2 dataset root with val/")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--model", default="large", help="name for axosim.load_pretrained")
    parser.add_argument("--batch-size", type=int, default=12)
    parser.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    args = parser.parse_args()
    data, out = args.data.expanduser(), args.out.expanduser()

    model, saved = load_pretrained(args.model, args.device)
    model.eval()

    def predict_targets(inputs, *, morphology_ids):
        """(batch, 6000, 1278) -> (batch, 6000, 2): spike logit and voltage as (V + 67.7) / 10."""
        x = torch.from_numpy(inputs).to(args.device)
        index = torch.tensor([saved["cell_index"][cell] for cell in morphology_ids], device=args.device)
        with torch.no_grad():
            logit, scaled = model(x, index)
        return torch.stack([logit, scaled], -1).float().cpu().numpy()

    predict_targets.supports_morphology_ids = True
    cache = create_model_evaluation_cache(
        predict_targets,
        dataset_root=data,
        model_id=f"axosim-{args.model}",
        max_samples=SAMPLES,
        max_interventions=0,
        multiple_morphologies=True,
        validation_sample_start=SAMPLE_START,
        batch_size=args.batch_size,
        config=EvaluationConfig(calibration_fraction=CALIBRATION_FRACTION),
    )
    write_model_evaluation_cache(cache, out / "axobench-evaluation-cache.npz")

    # The targets of the cached block, read from the dataset by the cache's trace ids.
    val = ShardedNeuronIODataset(data / "val")
    index = {sample: row for row, sample in enumerate(val.get_sample_ids(range(len(val))))}
    rows = [index[trace] for trace in cache.trace_ids]
    _, target = val.get_batch(rows)
    np.savez(
        out / "block-targets.npz",
        target=target,
        raw_soma_mv=val.get_optional_array_batch("soma_mv", rows),
        trace_ids=np.array(cache.trace_ids),
    )
    print(f"{len(cache.trace_ids)} traces written to {out}")


if __name__ == "__main__":
    main()
