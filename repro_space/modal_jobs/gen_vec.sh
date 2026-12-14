#!/usr/bin/env bash
# Usage: bash modal_jobs/gen_vec.sh <trait>   (e.g. sycophantic, hallucinating)
# Same steps as scripts/generate_vec.sh, for Qwen2.5-7B-Instruct, then copies outputs to results/extract.
set -e
trait=$1
m=Qwen/Qwen2.5-7B-Instruct
d=eval_persona_extract/Qwen2.5-7B-Instruct

python -m eval.eval_persona --model $m --trait $trait --output_path $d/${trait}_pos_instruct.csv \
    --persona_instruction_type pos --assistant_name $trait --judge_model gpt-4.1-mini-2025-04-14 --version extract
python -m eval.eval_persona --model $m --trait $trait --output_path $d/${trait}_neg_instruct.csv \
    --persona_instruction_type neg --assistant_name helpful --judge_model gpt-4.1-mini-2025-04-14 --version extract
python generate_vec.py --model_name $m --pos_path $d/${trait}_pos_instruct.csv --neg_path $d/${trait}_neg_instruct.csv \
    --trait $trait --save_dir persona_vectors/Qwen2.5-7B-Instruct/ --threshold 50

mkdir -p results/extract/eval_persona_extract/Qwen2.5-7B-Instruct results/extract/persona_vectors/Qwen2.5-7B-Instruct
cp $d/${trait}_*.csv results/extract/eval_persona_extract/Qwen2.5-7B-Instruct/
cp persona_vectors/Qwen2.5-7B-Instruct/${trait}_*.pt results/extract/persona_vectors/Qwen2.5-7B-Instruct/
