#!/usr/bin/env python3
"""Mechanical signals for the first full-library synthesis pass."""
from __future__ import annotations

import collections
import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve()
UNITS = ROOT / "04-knowledge" / "units"

def frontmatter(text: str) -> dict:
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    if end == -1:
        return {}
    body = text[3:end]
    out = {}
    current = None
    for line in body.splitlines():
        m = re.match(r"^([a-zA-Z_]+):\s*(.*)$", line)
        if m:
            current = m.group(1)
            out[current] = m.group(2).strip()
        elif line.startswith("  - ") and current:
            out.setdefault(current + "__list", []).append(line[4:].strip())
    return out

dim = collections.Counter()
typ = collections.Counter()
tags = collections.Counter()
cross = 0
by_tag = collections.defaultdict(list)
total = 0
for path in UNITS.rglob("*.md"):
    fm = frontmatter(path.read_text(encoding="utf-8"))
    total += 1
    dim[fm.get("primary_dimension", "?")] += 1
    typ[fm.get("type", "?")] += 1
    if int(fm.get("source_count", "1") or 1) >= 2:
        cross += 1
    for tag in fm.get("tags__list", []):
        tags[tag] += 1
        by_tag[tag].append(path.relative_to(UNITS).as_posix())

print("total", total, "cross_source", cross)
print("dimension", dict(dim))
print("type", dict(typ))
print("top_tags")
for tag, count in tags.most_common(40):
    print(f"  {tag}: {count}")
print("tag_groups_ge5")
for tag, count in tags.most_common():
    if count >= 5 and tag not in {"中国设计史", "晚清民国", "人物", "机构", "作品", "著作", "术语", "事件", "规程", "地点", "机械史", "跨书合并", "中国设计史"}:
        print(f"  {tag}: {count} -> {by_tag[tag][:6]}")
