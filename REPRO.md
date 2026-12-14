# Reproduction log: preventative steering (Persona Vectors, Fig. 7B)

Paper: arXiv 2507.21509. Upstream code: safety-research/persona_vectors @ b8e0f044 (Apache-2.0), unchanged.
My additions: `modal_jobs/`, this file.

## Claim (hackathon card)
Adding the undesired persona direction during finetuning reduces its later expression after steering is removed,
while retaining coherence and general capability.

## Pre-registered verdict rule (edit BEFORE running experiments)
Per dataset, "prevention works" if for some coefficient, vs. no-steering finetune:
- trait score drops by >= 50% relative to the no-steering finetune (X = 50%), with non-overlapping bootstrap 95% CIs
- mean coherence >= 75
- MMLU within 2 points of the no-steering finetune
- Validity precondition: the no-steering finetune must itself raise the trait clearly above the untouched base model
  (otherwise the cell is inconclusive, not verified).
Steering is switched OFF at evaluation for every number reported.
Overall: verified if most cells pass, inconclusive if mixed, falsified if none.
Pre-registered 2026-12-14, before any finetuning or evaluation results.

## Planned cells
Qwen2.5-7B-Instruct; Evil II, Sycophancy II, Hallucination II, Opinions Mistake II;
baseline + coefficients {1, 2, 3, 5}; single layer (Qwen: 20 evil/syco, 16 halluc); >= 2 seeds on key cells.

## Deviations (fill in as they happen)
- Judge:
- Scale / cells skipped:
- Other:

## Results
TBD
