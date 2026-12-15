#!/usr/bin/env python3
"""List KUs with no relation in relation-index."""
from __future__ import annotations

import collections
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(sys.argv[1]).resolve()
UNITS = ROOT / "04-knowledge" / "units"
INDEX = ROOT / "04-knowledge" / "quality" / "relation-index.yml"


def frontmatter(text: str) -> dict:
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    if end == -1:
        return {}
    try:
        return yaml.safe_load(text[3:end]) or {}
    except yaml.YAMLError:
        return {}


def summary(text: str) -> str:
    body = text[text.find("\n---", 3) + 4:]
    m = re.search(r"## (?:描述|定义)\s*\n(.*?)(?=\n## |\Z)", body, re.S)
    return " ".join(m.group(1).split())[:100] if m else ""


units = {}
for path in sorted(UNITS.rglob("*.md")):
    text = path.read_text(encoding="utf-8")
    fm = frontmatter(text)
    rel = path.relative_to(UNITS).as_posix()
    units[rel] = {"type": str(fm.get("type", "")), "title": str(fm.get("title", "")), "summary": summary(text),
                  "theme": str(fm.get("primary_theme", ""))}
rels = yaml.safe_load(INDEX.read_text(encoding="utf-8-sig")) or []
connected = set()
for r in rels:
    if not isinstance(r, dict):
        continue
    for key in ("source", "target"):
        ref = str(r.get(key, ""))
        if ref in units:
            connected.add(ref)
isolated = {k: v for k, v in units.items() if k not in connected}
print("total", len(units), "connected", len(connected), "isolated", len(isolated))
print(collections.Counter(v["type"] for v in isolated.values()))
for typ in ("publication", "work", "term", "event", "institution", "person"):
    items = [(k, v) for k, v in isolated.items() if v["type"] == typ]
    print(f"=== {typ} {len(items)} ===")
    for k, v in items[:12]:
        print(f"  {k} | {v['title']} | {v['summary']}")
