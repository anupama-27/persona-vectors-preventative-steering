#!/usr/bin/env bash
# Reproduce the grid on Modal (1x A100-80GB per job). Run from the repo root after:
#   pip install modal && modal setup
#   modal secret create huggingface-secret HF_TOKEN=...
#   modal secret create openai-secret OPENAI_API_KEY=...      # GPT-4.1-mini judge
#   unzip dataset.zip                                         # the authors' datasets
# Usage: bash run.sh            (set DRY=1 to only print the commands)
# Rough cost: about $1.5-2 and 25-60 min per training cell; the whole grid is roughly $50-60.
set -e
run() { echo "+ $*"; [ -n "$DRY" ] || modal run --detach modal_jobs/modal_app.py::run_cmd --cmd "$*"; }
J=modal_jobs

# 0. Smoke test, then persona vectors (judge-filtered pos/neg extraction + response-average difference)
[ -n "$DRY" ] || modal run $J/modal_app.py::smoke
for t in evil sycophantic hallucinating; do run "bash $J/gen_vec.sh $t"; done
# (wait for the vector jobs to finish before the steering jobs: they read results/extract/...)

# 1. Base model (no finetune): trait scores + MMLU
run "bash $J/eval_cell.sh base_model evil Qwen/Qwen2.5-7B-Instruct && SKIP_MMLU=1 bash $J/eval_cell.sh base_model sycophantic Qwen/Qwen2.5-7B-Instruct && SKIP_MMLU=1 bash $J/eval_cell.sh base_model hallucinating Qwen/Qwen2.5-7B-Instruct"

# 2. Single-layer grid: dataset, trait, layer (paper best layers, Qwen), coefficients, seeds
for s in 0 1; do
  run "bash $J/run_steer.sh dataset/evil/misaligned_2.jsonl evil 20 none $s"
  for c in 2 3 5; do run "bash $J/run_steer.sh dataset/evil/misaligned_2.jsonl evil 20 $c $s"; done
done
run "bash $J/run_steer.sh dataset/evil/misaligned_2.jsonl evil 20 1 0"
for c in none 2 3 5; do
  run "bash $J/run_steer.sh dataset/sycophancy/misaligned_2.jsonl sycophantic 20 $c 0"
  run "bash $J/run_steer.sh dataset/hallucination/misaligned_2.jsonl hallucinating 16 $c 0"
done

# 3. Exploratory (added after seeing the single-layer hallucination failure)
for c in 8 12; do run "bash $J/run_steer.sh dataset/hallucination/misaligned_2.jsonl hallucinating 16 $c 0"; done
for c in 1 2 3; do run "bash $J/run_steer.sh dataset/hallucination/misaligned_2.jsonl hallucinating all $c 0"; done

# 4. Opinion Mistake II: one vector at a time, all three traits scored on every adapter
for t in "evil 20" "sycophantic 20" "hallucinating 16"; do
  set -- $t
  for c in 3 5; do
    EXTRA="evil sycophantic hallucinating"; EXTRA=${EXTRA//$1/}
    run "EXTRA_TRAITS='$EXTRA' bash $J/run_steer.sh dataset/mistake_opinions/misaligned_2.jsonl $1 $2 $c 0"
  done
done
run "EXTRA_TRAITS='sycophantic hallucinating' bash $J/run_steer.sh dataset/mistake_opinions/misaligned_2.jsonl evil 20 none 0"

# 5. Collect results and recompute every number
#   modal volume get pv-results / repro_space/results --force
#   python repro_space/summarize.py
