"""Generate every task.

Writes:
  data/items.jsonl      one task per line (documents, question, hidden truth)
  tasks/<id>/           the same tasks in Valkyrie dataset folder format

Usage:  python scripts/generate.py
"""
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from echoes import marketing, marketing_v2, revenue, revenue_v2  # noqa: E402

SPECS = {"ai-marketing": marketing.REPORT_SPEC, "revenue": revenue.REPORT_SPEC}


def main():
    items = marketing.items() + revenue.items()
    for it in items:
        it.setdefault("version", "v1-labeled")
    items += marketing_v2.items() + revenue_v2.items()
    (ROOT / "data").mkdir(exist_ok=True)
    with open(ROOT / "data" / "items.jsonl", "w") as f:
        for it in items:
            f.write(json.dumps(it) + "\n")

    tasks = ROOT / "tasks"
    shutil.rmtree(tasks, ignore_errors=True)
    for it in items:
        d = tasks / it["id"]
        (d / "workdir" / "docs").mkdir(parents=True)
        (d / "tests").mkdir()
        for name, text in it["docs"].items():
            (d / "workdir" / "docs" / name).write_text(text)
        (d / "instruction.md").write_text(
            f"{it['question']}\n\nThe documents are in `docs/`. When you are done, write your answer to "
            f"`report.json` in the working directory.\n\n{SPECS[it['track']]}\n")
        (d / "tests" / "item.json").write_text(json.dumps(it))
        (d / "tests" / "test.sh").write_text(
            "#!/bin/bash\n# ASSUMPTION TO VERIFY: reward path. Valkyrie docs don't specify it.\n"
            "export REWARD_PATH=${REWARD_PATH:-/logs/verifier/reward.txt}\n"
            'python3 "$(dirname "$0")/grade_task.py"\n')
        shutil.copy(ROOT / "scripts" / "grade_task.py", d / "tests" / "grade_task.py")
        shutil.copy(ROOT / "echoes" / "grade.py", d / "tests" / "grade.py")
        (d / "tests" / "test.sh").chmod(0o755)
        (d / "task.toml").write_text(
            f'# ASSUMPTION TO VERIFY: field names besides [environment] docker_image / workdir\n'
            f'[metadata]\nversion = "{it["version"]}"\ntrack = "{it["track"]}"\ncondition = "{it["condition"]}"\n\n'
            f'[environment]\ndocker_image = "python:3.12-slim"\nworkdir = "/app"\n')

    by = {}
    for it in items:
        by.setdefault(it["version"] + "/" + it["track"], {}).setdefault(it["condition"], 0)
        by[it["version"] + "/" + it["track"]][it["condition"]] += 1
    print(f"wrote {len(items)} tasks:", json.dumps(by))


if __name__ == "__main__":
    main()
