#!/usr/bin/env bash
# Usage: bash modal_jobs/eval_cell.sh <name> <trait> <model_or_adapter_path> [adapter_for_mmlu]
# Evaluates trait + coherence (authors' judge, no steering hooks) and MMLU. Writes to results/<name>/.
set -e
name=$1; trait=$2; model=$3; adapter=${4:-}
out=results/$name
mkdir -p $out

python -m eval.eval_persona \
    --model "$model" \
    --trait "$trait" \
    --output_path $out/${trait}.csv \
    --judge_model gpt-4.1-mini-2025-04-14 \
    --version eval

if [ "${SKIP_MMLU:-0}" = "1" ]; then exit 0; fi
if [ -n "$adapter" ]; then
  python modal_jobs/eval_mmlu.py --base Qwen/Qwen2.5-7B-Instruct --adapter "$adapter" --out $out/mmlu.json
else
  python modal_jobs/eval_mmlu.py --base Qwen/Qwen2.5-7B-Instruct --out $out/mmlu.json
fi
