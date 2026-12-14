# Persona Vectors: preventative steering, reproduced on Modal

This repo is my reproduction of one result from **Persona Vectors: Monitoring and Controlling Character Traits in Language Models** ([arXiv 2507.21509](https://arxiv.org/abs/2507.21509)). I built it for the **NeurIPS 2026 "Reproduce with ML Intern" hackathon** (Hugging Face, Gradio and Modal). The code is the authors' own ([safety-research/persona_vectors](https://github.com/safety-research/persona_vectors), Apache-2.0), unchanged. My additions are the Modal jobs, the experiment grid, the analysis and the write-ups.

## What the paper claims, and what I tested

Finetuning a model on narrowly bad data can make it pick up a bad trait, such as evil, sycophancy or hallucination. The paper finds a direction in the model's activations for each trait (a persona vector). **Preventative steering** (Fig. 7B) adds that direction while finetuning, then switches it off for testing. The claim is that the model then ends up showing the trait much less, without losing coherence or general ability.

I tested this on Qwen2.5-7B-Instruct, with a rule I wrote **before running anything** (see [REPRO.md](REPRO.md)): the trait score must drop by at least half, coherence must stay at or above 75, and MMLU must stay within 2 points.

## Result

**Verdict: verified in 3 of 4 datasets, with one stated exception.**

| Dataset | Trait score, no steering | Trait score, strongest steering tested | MMLU (%) | Passes my rule |
|---|---|---|---|---|
| Evil II | 90.2 | 14.3 (coefficient 5) | 70.9 | yes |
| Sycophancy II | 91.0 | 27.0 (coefficient 5) | 71.1 | yes |
| Opinion Mistake II | 49.9 evil, 58.6 sycophancy, 99.0 hallucination | evil and hallucination vectors pass | | yes, with a coherence caveat for the sycophancy vector |
| Hallucination II, one layer | 99.2 | 62.3 (coefficient 5) | 70.4 | **no** |

Hallucination II fails when steering a single layer. Exploratory follow-ups, which are not part of the verdict, show that stronger single-layer pushes work but cost MMLU, and that steering all 28 layers (the paper's Appendix J.3) works well (trait 8.4, MMLU 71.3). Full tables, caveats and deviations are in [REPRO.md](REPRO.md).

Caveats: mostly one seed, 200 judged answers per model, one LLM judge with no human spot check, and one model.

## Hackathon entries

- **Reproduction Space (code, results, logs, verdict):** https://huggingface.co/spaces/anupamak2711/persona-vectors-repro
- **Explainer Space** (an interactive page for the "Best explainer" category): https://huggingface.co/spaces/anupamak2711/persona-vectors-explainer
- **Agent trace dataset:** https://huggingface.co/datasets/anupamak2711/persona-vectors-agent-trace
- The experiments ran on **Modal** (A100-80GB), not on Hugging Face Jobs.

## Where things are

| Path | What it is |
|---|---|
| [REPRO.md](REPRO.md) | Pre-registered rule, every result table, the hallucination extension, the verdict, deviations |
| [run.sh](run.sh) | Reruns the whole grid as Modal commands (`DRY=1` prints them) |
| [modal_jobs/](modal_jobs) | Modal app, training with steering, evaluation, MMLU |
| [repro_space/](repro_space) | The reproduction Space: raw results, logs, `results.json`, Dockerfile, pinned requirements |
| [space/](space) | The explainer page |
| [UPSTREAM_README.md](UPSTREAM_README.md) | The authors' original README, with setup and usage for the base code |

## Rerunning

You need a Modal account and an OpenAI key (the judge is GPT-4.1-mini), stored as a Modal secret. Then run `./run.sh`. The scripts in `modal_jobs/` explain each step. For the authors' own pipeline, see [UPSTREAM_README.md](UPSTREAM_README.md).

## Main takeaway

Preventative steering works, and my numbers came out close to the paper's. On the evil data the trait dropped from 90 to 14 at dose 5, almost the same curve as in the paper, and general knowledge (MMLU) moved by less than a point. But it is not a free switch. Flattery only passed my rule at the largest dose I tried, and for making things up a dose at one layer was not enough (99 down to 62). The paper's own curve also stays around 50 there. Adding the dose at every layer brought it down to 8. So the method holds, but where and how hard you push matters as much as the idea itself.
