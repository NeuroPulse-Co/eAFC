#!/usr/bin/env bash
#
# run_e1b.sh – study e1b-deeper-network on the server: three clean Conv6Net networks, then the verdict.
# About 3–5 h per network on an RTX 2080. Safe to re-run after an interruption: finished lesion files are reused.
#
#   source ~/eafc_e1_env.sh
#   python3 tools/record.py run e1b-deeper-network --tag e1b --outputs-dir ~/eafc_outputs/e1b -- experiments/run_e1b.sh
#
# Environment as run_e1.sh (PY, AFCP_DATA, PYTHONPATH with AFC-Prune, ASFS_OUTPUTS, EAFC_OUTPUTS).
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PY="${PY:-$HERE/.venv/bin/python}"
DENSE="${ASFS_OUTPUTS:-$HOME/asfs_outputs}"
OUT="${EAFC_OUTPUTS:-$HOME/eafc_outputs}/e1b"
export PYTHONPATH="$HERE:$HERE/experiments${PYTHONPATH:+:$PYTHONPATH}"
mkdir -p "$OUT"

results=()
for s in 42 43 44; do
  ckpt="$DENSE/afcp_dense_s$s/conv6net_clean/step1_train/model_best.pth"
  [[ -f "$ckpt" ]] || { echo "missing checkpoint $ckpt"; exit 1; }
  echo "== clean_s$s  $(date '+%F %T')"
  "$PY" -u "$HERE/experiments/e1b_validate.py" --dense "$ckpt" --tag "clean_s$s" --out "$OUT/clean_s$s" "$@"
  results+=("$OUT/clean_s$s/results.csv")
done
"$PY" "$HERE/experiments/e1b_analyse.py" "${results[@]}" --select clean_s42 --out "$OUT"
