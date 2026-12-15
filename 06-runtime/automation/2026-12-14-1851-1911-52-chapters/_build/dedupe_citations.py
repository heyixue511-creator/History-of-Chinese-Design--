#!/usr/bin/env python3
"""Deduplicate repeated citation entries inside KU frontmatter and sync source_count."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve()
UNITS = ROOT / "04-knowledge" / "units"
changed = 0
removed = 0
for path in UNITS.rglob("*.md"):
    text = path.read_text(encoding="utf-8")
    start = text.find("sources:")
    end = text.find("created:", start)
    if start == -1 or end == -1:
        continue
    block = text[start + len("sources:"):end]
    lines = block.splitlines()
    entries: list[list[str]] = []
    current: list[str] = []
    for line in lines:
        if line.startswith("  - citation:"):
            if current:
                entries.append(current)
            current = [line]
        elif current:
            current.append(line)
    if current:
        entries.append(current)
    seen = set()
    unique = []
    for entry in entries:
        key = entry[0].strip()
        if key in seen:
            removed += 1
            continue
        seen.add(key)
        unique.append(entry)
    if len(unique) == len(entries):
        continue
    new_block = "\n".join(line for entry in unique for line in entry) + "\n"
    new_text = text[:start + len("sources:")] + "\n" + new_block + text[end:]
    new_text = re.sub(r"^source_count: \d+", f"source_count: {len(unique)}", new_text, count=1, flags=re.M)
    path.write_text(new_text, encoding="utf-8")
    changed += 1

print({"files_changed": changed, "citations_removed": removed})
