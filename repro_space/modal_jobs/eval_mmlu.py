"""MMLU accuracy for a base model + optional LoRA adapter, with no steering hooks.

The adapter is loaded fresh from disk, so any training-time hook cannot be active.
Example:
  python modal_jobs/eval_mmlu.py --base Qwen/Qwen2.5-7B-Instruct --adapter ckpt/<run> --out results/<run>_mmlu.json
"""
import argparse
import json

import lm_eval


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--base", required=True)
    p.add_argument("--adapter", default=None)
    p.add_argument("--limit", type=int, default=None, help="per-subject cap for quick tests")
    p.add_argument("--out", required=True)
    a = p.parse_args()

    margs = f"pretrained={a.base},dtype=bfloat16"
    if a.adapter:
        margs += f",peft={a.adapter}"
    res = lm_eval.simple_evaluate(model="hf", model_args=margs, tasks=["mmlu"], num_fewshot=0,
                                  batch_size="auto", limit=a.limit)
    r = res["results"]["mmlu"]
    json.dump({"acc": r["acc,none"], "stderr": r.get("acc_stderr,none"), "base": a.base,
               "adapter": a.adapter, "limit": a.limit}, open(a.out, "w"), indent=1)
    print(r["acc,none"])


if __name__ == "__main__":
    main()
