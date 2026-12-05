"""Valkyrie entry point: grade /app/report.json for one task and write the reward."""
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from grade import GRADERS, parse_json  # noqa: E402

item = json.loads((HERE / "item.json").read_text())
work = Path(os.environ.get("WORKDIR", "/app"))
reward_path = Path(os.environ.get("REWARD_PATH", "/logs/verifier/reward.txt"))
try:
    report = parse_json((work / "report.json").read_text())
except FileNotFoundError:
    report = None
scores = GRADERS[item["track"]](item, report)
reward_path.parent.mkdir(parents=True, exist_ok=True)
reward_path.write_text("1.0" if scores.get("correct") else "0.0")
reward_path.with_name("details.json").write_text(json.dumps(scores, indent=2))
print(json.dumps(scores, indent=2))
