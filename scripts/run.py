"""Run every task against every model in models.json and grade the answers.

Each model is reached through an OpenAI-compatible chat endpoint (Modal Model APIs,
Vercel AI Gateway, OpenAI, ...). API keys come from environment variables; nothing secret
is stored in this repo.

Usage:
  python scripts/run.py                         # all models, all tasks, 1 sample
  python scripts/run.py --models glm --limit 4  # quick smoke test
  python scripts/run.py --samples 3             # 3 samples per task, to report variance
Output: results/results.jsonl (one graded answer per line, with model, run date, raw reply)
"""
import argparse
import concurrent.futures as cf
import datetime as dt
import json
import os
import sys
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from echoes import marketing, revenue  # noqa: E402
from echoes.grade import GRADERS, parse_json  # noqa: E402

SPECS = {"ai-marketing": marketing.REPORT_SPEC, "revenue": revenue.REPORT_SPEC}
SYSTEM = "You are a careful assistant. Answer using only the documents provided."


def prompt(item):
    docs = "\n\n".join(f"===== FILE: {name} =====\n{text}" for name, text in item["docs"].items())
    return f"{item['question']}\n\nDOCUMENTS:\n\n{docs}\n\n{SPECS[item['track']]}"


def call(model, item):
    key = os.environ.get(model["api_key_env"], "")
    if not key:
        raise RuntimeError(f"environment variable {model['api_key_env']} is not set")
    body = {"model": model["model"], "temperature": model.get("temperature", 0),
            "max_tokens": model.get("max_tokens", 4000),
            "messages": [{"role": "system", "content": SYSTEM},
                         {"role": "user", "content": prompt(item)}]}
    body.update(model.get("extra_body", {}))
    last = None
    for attempt in range(3):
        try:
            r = requests.post(model["base_url"].rstrip("/") + "/chat/completions",
                              headers={"Authorization": f"Bearer {key}"}, json=body, timeout=300)
            r.raise_for_status()
            data = r.json()
            return data["choices"][0]["message"].get("content"), data.get("usage", {})
        except Exception as e:  # retry transient errors
            last = e
            time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"{model['name']} failed on {item['id']}: {last}")


def run_one(model, item, sample):
    started = time.time()
    try:
        raw, usage = call(model, item)
        err = None
    except Exception as e:
        raw, usage, err = None, {}, str(e)
    scores = GRADERS[item["track"]](item, parse_json(raw))
    return dict(model=model["name"], model_id=model["model"], provider=model.get("provider"),
                run_date=dt.date.today().isoformat(), sample=sample, id=item["id"], version=item.get("version"),
                track=item["track"], condition=item["condition"], seconds=round(time.time() - started, 1),
                usage=usage, error=err, raw=raw, **scores)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="*", help="model names from models.json (default: all)")
    ap.add_argument("--version", help="only tasks of this version, e.g. v2-hidden")
    ap.add_argument("--limit", type=int, help="only the first N tasks (smoke test)")
    ap.add_argument("--samples", type=int, default=1)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--out", default="results/results.jsonl")
    a = ap.parse_args()

    models = json.loads((ROOT / "models.json").read_text())
    if a.models:
        models = [m for m in models if m["name"] in a.models]
    items = [json.loads(l) for l in open(ROOT / "data" / "items.jsonl")]
    if a.version:
        items = [it for it in items if it.get("version") == a.version]
    if a.limit:
        items = items[: a.limit]
    jobs = [(m, it, s) for m in models for it in items for s in range(a.samples)]
    print(f"running {len(jobs)} calls: {len(models)} models x {len(items)} tasks x {a.samples} samples")

    out = ROOT / a.out
    out.parent.mkdir(exist_ok=True)
    done = 0
    with open(out, "a") as f, cf.ThreadPoolExecutor(a.workers) as ex:
        for row in ex.map(lambda j: run_one(*j), jobs):
            f.write(json.dumps(row) + "\n")
            f.flush()
            done += 1
            flag = "ERR " + row["error"][:80] if row["error"] else ("ok " if row["correct"] else "WRONG")
            print(f"[{done}/{len(jobs)}] {row['model']:<16} {row['id']:<28} {flag}")


if __name__ == "__main__":
    main()
