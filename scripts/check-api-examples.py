#!/usr/bin/env python3
"""Run every example of the AxoSim API pages and compare what it prints with the page's output block.

Each example runs in a fresh interpreter in ``--workdir``, which must hold ``packed`` (a packed
AxoBench v2 root, as written by ``python -m axosim.neuron.data``) for the data examples. Examples
that need CUDA are skipped on a machine without it.

    python scripts/check-api-examples.py --python ../AxoSim/.venv/bin/python --workdir /tmp/axo-examples
"""
from __future__ import annotations

import argparse
import re
import subprocess
from pathlib import Path

PAGES = Path(__file__).resolve().parent.parent / "src/content/docs/api"
EXAMPLE = re.compile(r'<p class="api-label">Example</p>\n\n```python\n(.*?)```\n(?:\n```text\n(.*?)```\n)?', re.S)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--python", default="python", help="interpreter with axosim installed")
    parser.add_argument("--workdir", type=Path, required=True)
    args = parser.parse_args()
    has_cuda = subprocess.run([args.python, "-c", "import torch; print(torch.cuda.is_available())"],
                              capture_output=True, text=True).stdout.strip() == "True"
    failures, count = [], 0
    for page in sorted(PAGES.glob("*.md")):
        for code, expected in EXAMPLE.findall(page.read_text()):
            if "cuda" in code and not has_cuda:
                continue
            count += 1
            run = subprocess.run([args.python, "-c", code], cwd=args.workdir, capture_output=True, text=True, timeout=600)
            printed = run.stdout.strip()
            if run.returncode != 0:
                failures.append(f"{page.name}: exit {run.returncode}\n{code}\n{run.stderr.strip().splitlines()[-1]}")
            elif expected and printed != expected.strip():
                failures.append(f"{page.name}: printed {printed!r}, page shows {expected.strip()!r}\n{code}")
    for failure in failures:
        print(failure, end="\n\n")
    print(f"{count - len(failures)} of {count} examples pass")
    raise SystemExit(1 if failures else 0)


if __name__ == "__main__":
    main()
