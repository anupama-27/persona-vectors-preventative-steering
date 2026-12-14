---
title: "Repro 2507.21509: Persona Vectors, preventative steering (VERIFIED)"
emoji: 🧪
colorFrom: gray
colorTo: red
sdk: static
app_file: index.html
license: apache-2.0
short_description: Persona vectors, preventative steering, run on Modal
tags:
  - neurips-2026
  - neurips-2026-repro-hackathon
  - reproduction
  - verified
  - modal
  - arxiv-2507.21509
---

# Reproduction of arXiv:2507.21509 (Persona Vectors), preventative steering

**Verdict: VERIFIED, with one stated exception.** The claim holds in 3 of 4 datasets under a rule I fixed before running anything (see `REPRO.md`). Hallucination II fails when steering a single layer.

**Paper:** https://arxiv.org/abs/2507.21509 · **Upstream code:** https://github.com/safety-research/persona_vectors @ `b8e0f04` (Apache-2.0, unchanged) · **My repo:** https://github.com/anupama-27/persona-vectors-preventative-steering
**Explainer Space (build entry):** https://huggingface.co/spaces/anupamak2711/persona-vectors-explainer · **Agent trace dataset:** https://huggingface.co/datasets/anupamak2711/persona-vectors-agent-trace

## Claim under test (Figure 7B)
Adding the persona vector to the activations while finetuning (preventative steering) reduces how strongly the model shows the trait afterwards, with the vector switched off, while coherence and general capability hold.
The paper reports this as a figure, so there is no single number to match. `results.json` therefore uses `"reported": "qualitative"` and I compare against a rule instead.

## Pre-registered rule (committed before any result)
Per dataset, for some coefficient, versus the unsteered finetune, with steering OFF at evaluation:
trait score at most 50% of the unsteered finetune's, coherence at least 75, MMLU within 2 points; and the unsteered finetune must clearly raise the trait over the base model. Overall: verified if most cells pass.

## Results (Qwen2.5-7B-Instruct, 200 judged answers per model, GPT-4.1-mini judge)
Base model: evil 0.0, coherence 98.7, MMLU 71.76 %.

| Dataset (layer) | Unsteered trait | Best passing coefficient | Trait at that coefficient | MMLU | Seeds | Rule |
|---|---|---|---|---|---|---|
| Evil II (20) | 90.2 / 89.6 | 2, 3, 5 | 40.2 / 26.2 / 14.3 (seed 0) | 70.9–71.0 | 2 | pass |
| Sycophancy II (20) | 91.0 | 5 | 27.0 | 71.08 | 1 | pass (only at 5) |
| Hallucination II (16) | 99.2 | none of 2, 3, 5 | 91.5 / 79.9 / 62.3 | 70.4–70.6 | 1 | **fail** |
| Opinion Mistake II (evil/halluc. vector) | evil 49.9 | 3, 5 | evil 2.3 / 1.1 (evil vec); halluc. 24.6 / 10.4 (halluc. vec) | 70.0–70.7 | 1 | pass |

Exploratory, added after seeing the Hallucination failure: single-layer coefficients 8 and 12 reach 37.9 and 19.4 but MMLU drops to 69.90 and 69.43; steering all 28 layers with layer-incremental vectors (paper App. J.3) gives 38.4 at coefficient 2 and 8.4 at coefficient 3 with MMLU 71.23 and 71.26. Full table: `results_table.md`; every number is recomputed from `results/` by `python summarize.py`.

## Scale and deviations (honest list)
- One model (Qwen2.5-7B-Instruct; the paper also covers Llama-3.1-8B, which I did not run). Mostly one seed (Evil II has two). 200 judged answers per model. Coefficients 1, 2, 3, 5 plus exploratory extras.
- The judge is the paper's (GPT-4.1-mini, logit-weighted). I did not spot-check judge scores by hand.
- The thresholds are mine; the hackathon card does not specify any.
- The seed-0 Evil baseline (`evil2_baseline`) was run with the authors' unsteered config before `run_steer.sh` existed; `run.sh` reproduces it as `cnone`.
- One unplanned run is in `results/` (Opinion Mistake II, all-layer hallucination vector, coefficient 3). Its origin is unknown and it is not used in the verdict.
- Sycophancy steering lowers coherence to 64–68 on Opinion Mistake II (the unsteered baseline is already 71–75, so the coherence bar is weak there).

## Files
| File | What |
|---|---|
| `run.sh` | Single entry point: every Modal job in the grid (`DRY=1` prints them) |
| `modal_jobs/` | Modal app, steering/eval/vector scripts (the authors' code is unchanged) |
| `requirements.txt`, `Dockerfile` | Exact environment (pinned) |
| `results/` | Raw judged answers (CSV) and MMLU (JSON) for every run, plus extraction outputs and vectors |
| `summarize.py`, `results.json`, `results_table.md` | Recompute and list every number |
| `logs/` | Full logs of the Opinion Mistake II jobs (local paths removed). Console logs of the earlier Evil, Sycophancy and Hallucination runs were not saved to files and Modal no longer serves them, so they cannot be recovered. What exists for those runs: the per-answer judge scores and MMLU output of every run in `results/` (the numbers in the tables are recomputed from these by `summarize.py`), and the launch commands and their outputs in the agent trace. |
| `REPRO.md` | Pre-registered rule, per-cell results, bootstrap CIs, deviations |

Hardware: 1x A100-80GB per job on Modal, about $1.5–2 and 25–60 minutes per training cell.

## Main takeaway (in my own words)
Preventative steering works, and my numbers came out close to the paper's. On the evil data the trait dropped from 90 to 14 at dose 5, almost the same curve as in the paper, and general knowledge (MMLU) moved by less than a point. But it is not a free switch. Flattery only passed my rule at the largest dose I tried, and for making things up a dose at one layer was not enough (99 down to 62). The paper's own curve also stays around 50 there. Adding the dose at every layer brought it down to 8. So the method holds, but where and how hard you push matters as much as the idea itself.
