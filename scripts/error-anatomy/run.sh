#!/usr/bin/env bash
# Regenerates the example of src/content/docs/axobench/error-anatomy.md: predictions of
# AxoSim large (axosim.load_pretrained("large")) on the confirmation block of AxoBench v2 val
# (see predict.py), the result of `axobench error-anatomy`, and the figure.
#
#   PYTHON  interpreter with axosim[bench,hub] (AxoBench >= 0.2.2); default: python
#   DATA    AxoBench v2 root with val/; default: ~/main/data/axobench/v2/full
#   WORK    scratch folder for the cache and targets (14 MB); default: /tmp/axo-error-anatomy
#
# Writes scripts/error-anatomy/error-anatomy.json and public/figures/error-anatomy-axosim-large.svg.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
site="$(cd "$here/../.." && pwd)"
PYTHON="${PYTHON:-python}"
DATA="${DATA:-$HOME/main/data/axobench/v2/full}"
WORK="${WORK:-/tmp/axo-error-anatomy}"

"$PYTHON" "$here/predict.py" --data "$DATA" --out "$WORK"
"$PYTHON" -m axobench.cli error-anatomy \
  --cache "$WORK/axobench-evaluation-cache.npz" \
  --targets "$WORK/block-targets.npz" \
  --output "$WORK/anatomy" \
  --formats svg,png
cp "$WORK/anatomy/error-anatomy.json" "$here/error-anatomy.json"
cp "$WORK/anatomy/error-anatomy.svg" "$site/public/figures/error-anatomy-axosim-large.svg"
