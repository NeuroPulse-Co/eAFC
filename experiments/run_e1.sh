#!/usr/bin/env bash
#
# run_e1.sh – study e1-validation on the server: the three clean Conv2Net networks from AFC-Prune S1, one after
# another, then the verdict. GPU minutes per network.
#
#   python3 tools/record.py run e1-validation --tag e1 --outputs-dir ~/eafc_outputs/e1 -- experiments/run_e1.sh
#
# Environment (same venv and data as AFC-Prune; afcprune must be importable, e.g. pip install -e ../AFC-Prune):
#   PY            python with torch + afcprune + eafc deps   (default .venv/bin/python)
#   AFCP_DATA     CIFAR-10 folder                             (default as in afcprune config)
#   ASFS_OUTPUTS  root holding the dense checkpoints          (default ~/asfs_outputs)
#   EAFC_OUTPUTS  results root                                (default ~/eafc_outputs)
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PY="${PY:-$HERE/.venv/bin/python}"
DENSE="${ASFS_OUTPUTS:-$HOME/asfs_outputs}"
OUT="${EAFC_OUTPUTS:-$HOME/eafc_outputs}/e1"
export PYTHONPATH="$HERE${PYTHONPATH:+:$PYTHONPATH}"
mkdir -p "$OUT"

results=()
for s in 42 43 44; do
  ckpt="$DENSE/afcp_dense_s$s/conv2net_clean/step1_train/model_best.pth"
  [[ -f "$ckpt" ]] || { echo "missing checkpoint $ckpt"; exit 1; }
  echo "== clean_s$s  $(date '+%F %T')"
  "$PY" -u "$HERE/experiments/e1_validate.py" --dense "$ckpt" --tag "clean_s$s" --out "$OUT/clean_s$s" "$@"
  results+=("$OUT/clean_s$s/results.csv")
done
"$PY" "$HERE/experiments/e1_analyse.py" "${results[@]}" --select clean_s42 --out "$OUT"
