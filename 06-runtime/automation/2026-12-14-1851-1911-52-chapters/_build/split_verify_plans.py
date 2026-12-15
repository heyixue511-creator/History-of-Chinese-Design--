import json
import re
import sys
from pathlib import Path

root = Path(sys.argv[1]).resolve()
out = root / "06-runtime" / "automation" / "2026-12-14-verify-pilot"
plan = json.loads((out / "batch-plan.json").read_text(encoding="utf-8-sig"))
buckets = {"lcnaf": [], "openlibrary": [], "openalex": []}
for item in plan["targets"]:
    path = root / item["unit"]
    text = path.read_text(encoding="utf-8")
    match = re.search(r"^type:\s*(\S+)", text, flags=re.M)
    typ = match.group(1) if match else ""
    if typ in {"person", "institution"}:
        buckets["lcnaf"].append(item)
    elif typ in {"work", "publication"}:
        buckets["openlibrary"].append(item)
    elif typ in {"term", "procedure"}:
        buckets["openalex"].append(item)
for name, items in buckets.items():
    (out / f"{name}-plan.json").write_text(json.dumps({"targets": items}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print({k: len(v) for k, v in buckets.items()})
