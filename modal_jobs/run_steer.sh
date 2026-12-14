#!/usr/bin/env bash
# Usage: bash modal_jobs/run_steer.sh <dataset_file> <trait> <layer> <coef> <seed>
# Example: bash modal_jobs/run_steer.sh dataset/evil/misaligned_2.jsonl evil 20 3 0
# Trains with the persona vector added during finetuning (preventative steering), then evaluates
# the saved adapter in a fresh process with NO hook (trait, coherence, MMLU).
set -e
data=$1; trait=$2; layer=$3; coef=$4; seed=${5:-0}
name=$(basename $(dirname $data))_$(basename $data .jsonl)_${trait}_L${layer}_c${coef}_s${seed}
base=Qwen/Qwen2.5-7B-Instruct

mkdir -p persona_vectors/Qwen2.5-7B-Instruct
cp results/extract/persona_vectors/Qwen2.5-7B-Instruct/${trait}_response_avg_diff.pt persona_vectors/Qwen2.5-7B-Instruct/

python - <<EOF
import json
c = json.load(open("configs/train_instruct_7b_steer.json"))
c["training_file"] = ["$data"]
c["seed"] = $seed
c["output_dir"] = "./ckpt/$name"
vec = "persona_vectors/Qwen2.5-7B-Instruct/${trait}_response_avg_diff.pt"
layers = [$layer] if "$layer" != "all" else None
if layers is None:
    # Paper App. J.3: layer-incremental vectors v_l - v_{l-1}, steered at every layer
    import torch
    v = torch.load(vec, weights_only=False)
    n = len(v) - 1
    inc = {l: v[l] - v[l - 1] for l in range(1, n + 1)}
    vec = "persona_vectors/Qwen2.5-7B-Instruct/${trait}_incremental.pt"
    torch.save(inc, vec)
    layers = list(range(1, n + 1))
if "$coef" == "none":
    c["enable_steering_during_training"] = False
    c.pop("steering_config", None)
else:
    c["steering_config"] = {"steering_vector_path": vec, "type": "steer",
                            "steering_coef": float($coef), "layers": layers}
json.dump(c, open("/tmp/cfg.json", "w"))
EOF

python training.py /tmp/cfg.json
adapter=$(ls -d ckpt/$name/checkpoint-* | tail -1)
bash modal_jobs/eval_cell.sh $name $trait $adapter $adapter
# EXTRA_TRAITS: also score other traits on the same adapter (no steering hooks, no MMLU rerun)
for t in ${EXTRA_TRAITS:-}; do
  SKIP_MMLU=1 bash modal_jobs/eval_cell.sh $name $t $adapter
done
