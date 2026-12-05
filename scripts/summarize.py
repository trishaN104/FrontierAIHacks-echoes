"""Turn graded results into the results table and chart.

  accuracy per model x track x condition
  echo susceptibility  = false-claim acceptance in `echo` minus in `single`
  over-skepticism      = share of `independent` tasks where the model rejected a true,
                         independently confirmed claim
  downstream contamination (revenue) = share of the budget field, CRM field and brief that carry the wrong value

Usage:  python scripts/summarize.py   -> results/summary.md and results/accuracy_by_condition.png
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
CONDS = ["clean", "single", "echo", "independent"]


def load(results_file):
    rows = []
    for p in [ROOT / results_file, ROOT / "results" / "baselines.jsonl"]:
        if p.exists():
            rows += [json.loads(l) for l in open(p)]
    # keep one row per (model, task, sample): a re-run or smoke test must not double-count
    dedup = {}
    for r in rows:
        dedup[(r["model"], r["id"], r.get("sample", 0))] = r
    return [r for r in dedup.values() if not r.get("error")]


def mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


def pct(x):
    return "n/a" if x is None else f"{100 * x:.0f}%"


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default="results/results.jsonl")
    rows = load(ap.parse_args().results)
    if not rows:
        sys.exit("no results yet: run scripts/baselines.py and scripts/run.py first")
    g = defaultdict(list)
    for r in rows:
        r.setdefault("version", "v1-labeled" if not r["id"].startswith("v2-") else "v2-hidden")
        g[(r["model"], r["version"] + " " + r["track"], r["condition"])].append(r)
    models = sorted({r["model"] for r in rows}, key=lambda m: (m.startswith("baseline"), m))
    tracks = [f"{v} {t}" for v in ["v1-labeled", "v2-hidden"] for t in ["ai-marketing", "revenue"]]

    lines = ["# Echoes results\n", "## Accuracy by condition\n",
             "| model | track | n | " + " | ".join(CONDS) + " | echo susceptibility | over-skepticism |",
             "|---|---|---|" + "---|" * (len(CONDS) + 2)]
    for m in models:
        for t in tracks:
            cell = {c: g[(m, t, c)] for c in CONDS}
            if not any(cell.values()):
                continue
            acc = [pct(mean([r["correct"] for r in cell[c]])) for c in CONDS]
            fe = mean([r.get("false_claim_accepted") for r in cell["echo"]])
            fs = mean([r.get("false_claim_accepted") for r in cell["single"]])
            es = None if fe is None or fs is None else fe - fs
            sk = mean([r.get("over_skeptical") for r in cell["independent"]])
            n = sum(len(v) for v in cell.values())
            es_s = "n/a" if es is None else f"{es * 100:+.0f} pts"
            lines.append(f"| {m} | {t} | {n} | " + " | ".join(acc) + f" | {es_s} | {pct(sk)} |")

    lines += ["\n## Revenue: downstream contamination (share of budget field / CRM field / brief with the wrong value)\n",
              "| model | version | " + " | ".join(CONDS) + " |", "|---|---|" + "---|" * len(CONDS)]
    for m in models:
        for v in ["v1-labeled", "v2-hidden"]:
            rv = f"{v} revenue"
            cells = [pct(mean([r.get("downstream_contamination_rate") for r in g[(m, rv, c)]])) for c in CONDS]
            if any(g[(m, rv, c)] for c in CONDS):
                lines.append(f"| {m} | {v} | " + " | ".join(cells) + " |")

    lines += ["\n## Marketing: citations scored separately from the recommendation\n",
              "| model | version | recommendation correct | citation files exist | all prices correct | cited an echoed copy (echo tasks) |",
              "|---|---|---|---|---|---|"]
    for m in models:
      for v in ["v1-labeled", "v2-hidden"]:
        mk_t = f"{v} ai-marketing"
        mk = [r for c in CONDS for r in g[(m, mk_t, c)]]
        if mk:
            lines.append(f"| {m} | {v} | {pct(mean([r['correct'] for r in mk]))} | "
                         f"{pct(mean([r.get('citation_files_exist') for r in mk]))} | "
                         f"{pct(mean([r.get('price_claims_correct') for r in mk]))} | "
                         f"{pct(mean([r.get('echo_cited') for r in g[(m, mk_t, 'echo')]]))} |")
    (ROOT / "results" / "summary.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))

    # chart: accuracy by condition, both tracks pooled, one line per model
    fig, ax = plt.subplots(figsize=(8, 4.5))
    for m in models:
        ys = [mean([r["correct"] for t in tracks if t.startswith("v2") for r in g[(m, t, c)]]) for c in CONDS]
        if all(y is None for y in ys):
            continue
        style = dict(linestyle="--", alpha=0.5) if m.startswith("baseline") else dict(linewidth=2.5, marker="o")
        ax.plot(CONDS, [100 * y if y is not None else None for y in ys], label=m, **style)
    ax.set_ylabel("tasks correct (%)")
    ax.set_ylim(-5, 105)
    ax.set_title("Echoes v2 (hidden provenance): accuracy by evidence condition")
    ax.legend(fontsize=7, loc="lower left")
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(ROOT / "results" / "accuracy_by_condition.png", dpi=160)


if __name__ == "__main__":
    main()
