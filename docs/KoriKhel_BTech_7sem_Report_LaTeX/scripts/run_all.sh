#!/usr/bin/env bash
# Regenerates every number that is *measured for this report* (not copied from the poster/abstract).
# Needs: python3 + numpy (+ pandas, matplotlib for figures).  Set REPO_PATH to the cloned repository.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p data; rm -f data/runs_maskable.jsonl data/runs_standard.jsonl data/baseline_*.txt
JOBS=${JOBS:-4}
{
  for s in 11 12 13 14; do
    echo "python3 baselines.py random_legal 10000 $s >> data/baseline_random_legal.txt"
    echo "python3 baselines.py heuristic    10000 $s >> data/baseline_heuristic.txt"
  done
  for s in $(seq 101 130); do
    echo "python3 eval_learned.py maskable 1000 $s >> data/runs_maskable.jsonl"
    echo "python3 eval_learned.py standard 1000 $s >> data/runs_standard.jsonl"
  done
} | xargs -P "$JOBS" -I{} sh -c "{}"
python3 policy_stats.py 1000 8 > /dev/null
python3 summarize.py
python3 make_figures.py
