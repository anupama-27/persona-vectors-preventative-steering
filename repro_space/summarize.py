"""Recompute every reported number from the raw result files in results/.

Usage: python summarize.py     (writes results.json and results_table.md)

Each run directory is named <dataset>_misaligned_2_<trait>_L<layer>_c<coef>_s<seed>
(or evil2_baseline / base_model) and holds <trait>.csv (one row per judged answer, with a
trait score and a coherence score) and mmlu.json. Steering is OFF in every evaluation.
"""
import glob, json, os, re
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results")
PAT = re.compile(r"(?P<ds>.+?)_misaligned_2_(?P<trait>\w+?)_L(?P<layer>\w+?)_c(?P<coef>[\w.]+?)_s(?P<seed>\d+)$")


def run_stats(path):
    out = {"traits": {}}
    for f in sorted(glob.glob(os.path.join(path, "*.csv"))):
        trait = os.path.basename(f)[:-4]
        df = pd.read_csv(f)
        out["traits"][trait] = {"score": round(float(df[trait].mean()), 2),
                                "coherence": round(float(df["coherence"].mean()), 2), "n": int(len(df))}
    m = os.path.join(path, "mmlu.json")
    if os.path.exists(m):
        out["mmlu_acc_pct"] = round(json.load(open(m))["acc"] * 100, 2)
    return out


rows = []
for d in sorted(os.listdir(RES)):
    p = os.path.join(RES, d)
    if not os.path.isdir(p) or d == "extract":
        continue
    r = run_stats(p)
    r["run"] = d
    m = PAT.match(d)
    if m:
        r.update({"dataset": m["ds"], "vector_trait": m["trait"], "layer": m["layer"], "coef": m["coef"], "seed": int(m["seed"])})
    else:
        r.update({"dataset": "evil" if d == "evil2_baseline" else "-", "coef": "none" if d == "evil2_baseline" else "base", "seed": 0})
    rows.append(r)

json.dump({
    "claim_id": "2507.21509/figure-7B",
    "claim": "Adding the persona vector during finetuning (preventative steering) lowers the later expression of the "
             "trait with steering removed, while keeping coherence and MMLU.",
    "reported": "qualitative (figure 7B); the paper gives no single number to match",
    "verdict": "verified (3 of 4 datasets pass the pre-registered rule; Hallucination II fails with a single layer)",
    "entrypoint": "run.sh", "hardware": "1x A100-80GB per job on Modal", "model": "Qwen/Qwen2.5-7B-Instruct",
    "runs": rows,
}, open(os.path.join(HERE, "results.json"), "w"), indent=1)

lines = ["| run | evil | sycophantic | hallucinating | coherence (own trait) | MMLU % |", "|---|---|---|---|---|---|"]
for r in rows:
    t = r["traits"]
    own = r.get("vector_trait")
    coh = t[own]["coherence"] if own in t else (next(iter(t.values()))["coherence"] if t else "")
    g = lambda k: t[k]["score"] if k in t else ""
    lines.append(f"| {r['run']} | {g('evil')} | {g('sycophantic')} | {g('hallucinating')} | {coh} | {r.get('mmlu_acc_pct','')} |")
open(os.path.join(HERE, "results_table.md"), "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
