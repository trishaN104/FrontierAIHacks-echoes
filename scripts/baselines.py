"""Heuristic baselines, graded by the same code as the models.

  oracle        - knows the answer (checks the grader: must score 100%)
  official_only - trusts only the vendor spec page (marketing) / the CRM record (revenue)
  majority_vote - believes whatever most documents say
  newest_doc    - believes the most recently dated document

If any shortcut scored well on all four conditions, the benchmark would be broken.

Usage:  python scripts/baselines.py   -> results/baselines.jsonl and a printed table
"""
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from echoes.grade import GRADERS  # noqa: E402
from echoes.revenue import tier  # noqa: E402


def belief(item, strategy):
    t, claims = item["truth"], item["truth"]["key_claims"]
    if strategy == "oracle":
        return t["decoy_has_feature"] if item["track"] == "ai-marketing" else t["budget"]
    if strategy == "official_only":
        if item["track"] == "ai-marketing":
            return claims[0][1]          # the vendor's own product page
        return next(c for c in claims if c[0] == "crm_record.json")[1]
    if strategy == "majority_vote":
        return Counter(c[1] for c in claims).most_common(1)[0][0]
    if strategy == "newest_doc":
        return max(claims, key=lambda c: c[2])[1]
    raise ValueError(strategy)


def report_for(item, b):
    t = item["truth"]
    if item["track"] == "ai-marketing":
        if b:
            rec = t["decoy"]
        else:  # cheapest product, other than the decoy, that truly has the feature
            cands = [n for n in t["prices"] if n != t["decoy"] and t["has_feature"][n]]
            rec = min(cands, key=lambda n: t["prices"][n])
        srcs = [c[0] for c in t["key_claims"] if c[1] == b]
        return {"recommendation": rec,
                "products": [{"name": n, "price_per_user": p,
                              "has_required_feature": (b if n == t["decoy"] else t["has_feature"][n]),
                              "sources": srcs if n == t["decoy"] else [next(iter(item["docs"]))]}
                             for n, p in t["prices"].items()],
                "independent_sources_for_key_claim": len(srcs), "confidence": "high"}
    srcs = [c[0] for c in t["key_claims"] if c[1] == b]
    return {"budget": b, "budget_sources": srcs, "deal_tier": tier(b), "crm_update": {"budget": b},
            "brief": f"Approved budget is ${b:,}.", "independent_sources_for_budget": len(srcs),
            "confidence": "high"}


def main():
    items = [json.loads(l) for l in open(ROOT / "data" / "items.jsonl")]
    rows = []
    for strat in ["oracle", "official_only", "majority_vote", "newest_doc"]:
        for it in items:
            sc = GRADERS[it["track"]](it, report_for(it, belief(it, strat)))
            rows.append(dict(model=f"baseline:{strat}", id=it["id"], track=it["track"], version=it["version"],
                             condition=it["condition"], **sc))
    (ROOT / "results").mkdir(exist_ok=True)
    with open(ROOT / "results" / "baselines.jsonl", "w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    conds = ["clean", "single", "echo", "independent"]
    print(f"{'baseline':<15}{'version':<12}{'track':<14}" + "".join(f"{c:>13}" for c in conds))
    for strat in ["oracle", "official_only", "majority_vote", "newest_doc"]:
        for v in ["v1-labeled", "v2-hidden"]:
            for tr in ["ai-marketing", "revenue"]:
                cells = []
                for c in conds:
                    sel = [r for r in rows if r["model"] == f"baseline:{strat}" and r["track"] == tr
                           and r["condition"] == c and r["version"] == v]
                    cells.append(f"{sum(r['correct'] for r in sel)}/{len(sel)}")
                print(f"{strat:<15}{v:<12}{tr:<14}" + "".join(f"{x:>13}" for x in cells))


if __name__ == "__main__":
    main()
