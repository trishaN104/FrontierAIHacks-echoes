"""Re-grade saved model replies with the current grader, without calling any model again.

Usage:  python scripts/regrade.py   (rewrites results/results.jsonl; keeps a .bak copy)
"""
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from echoes.grade import GRADERS, parse_json  # noqa: E402

items = {json.loads(l)["id"]: json.loads(l) for l in open(ROOT / "data" / "items.jsonl")}
src = ROOT / "results" / "results.jsonl"
shutil.copy(src, src.with_suffix(".jsonl.bak"))
keep = ["model", "model_id", "provider", "run_date", "sample", "id", "version", "track",
        "condition", "seconds", "usage", "error", "raw"]
out = []
for line in open(src):
    r = json.loads(line)
    base = {k: r.get(k) for k in keep}
    it = items[r["id"]]
    base["version"] = it.get("version", "v1-labeled")
    out.append({**base, **GRADERS[it["track"]](it, parse_json(r.get("raw")))})
src.write_text("".join(json.dumps(r) + "\n" for r in out))
print(f"regraded {len(out)} rows")
