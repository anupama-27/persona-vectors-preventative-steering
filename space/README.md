---
title: "Preventative steering explained (Persona Vectors)"
emoji: 💉
colorFrom: indigo
colorTo: red
sdk: static
app_file: index.html
license: apache-2.0
short_description: Why a bad push during training protects a model
tags:
  - neurips-2026
  - neurips-2026-repro-hackathon
  - explainer
  - reproduction
  - verified
  - arxiv-2507.21509
---

# Preventative steering, explained

Explainer for arXiv:2507.21509 (Persona Vectors), built on my Modal reproduction.
Code, pre-registered rule, all results and deviations: https://github.com/anupama-27/persona-vectors-preventative-steering (see `REPRO.md`).

## Why I chose this concept
I chose preventative steering because it is the paper's most practical result for AI safety: it stops a bad trait from being learned instead of fixing it afterwards. The part I wanted to make clear for others is why the push must be removed at test time, and why where and how hard you push matters. My own Hallucination II run showed this. The page lets you pick the dose and see what my trained model actually said, and then puts my results next to the authors' own curves.
