#!/usr/bin/env python3
"""Scan KU summaries for explicit relation patterns and emit review candidates."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(sys.argv[1]).resolve()
UNITS = ROOT / "04-knowledge" / "units"
OUT = ROOT / "06-runtime" / "automation" / "2026-12-14-relation-pilot2"
TODAY = "2026-12-14"
NL = chr(10)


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
    return m.group(1).strip() if m else ""


def first_evidence(text: str) -> str:
    start = text.find("sources:")
    end = text.find("created:", start)
    block = text[start:end]
    if "  - citation:" not in block:
        return ""
    first = block.split("  - citation:", 1)[1].split("  - citation:", 1)[0]
    loc = re.search(r"location:\s*\"([^\"]+)\"", first)
    src = re.search(r"source_file:\s*(\S+)", first)
    if not src:
        return ""
    return f"{src.group(1)}#{loc.group(1)}" if loc else src.group(1)


def main() -> int:
    units = []
    for path in sorted(UNITS.rglob("*.md")):
        text = path.read_text(encoding="utf-8")
        fm = frontmatter(text)
        rel = path.relative_to(UNITS).as_posix()
        units.append({"ref": rel, "type": str(fm.get("type", "")), "title": str(fm.get("title", "")),
                      "name_en": str(fm.get("name_en", "")), "text": text,
                      "summary": summary(text), "evidence": first_evidence(text)})
    name_index = {}
    for unit in units:
        for raw in (unit["title"].split("（")[0], unit["title"].split("(")[0], unit["name_en"]):
            key = raw.strip()
            if key:
                name_index.setdefault(key, []).append(unit)
    existing = set()
    for unit in units:
        for m in re.finditer(r"relation_type:\s*(\S+).*?target:\s*(\S+)", unit["text"], re.S):
            existing.add((unit["ref"], m.group(1), m.group(2)))

    patterns = [
        ("authored_by", re.compile(r"([一-龥·]{2,8})(?:著|撰|编著|编撰)")),
        ("created_by", re.compile(r"([一-龥·]{2,8})(?:设计|创作|绘制|创办|创建|奏设|设立|开办)")),
        ("located_at", re.compile(r"(?:位于|在)([一-龥]{2,8})(?:市|城|省|地区)?")),
        ("occurred_at", re.compile(r"(?:在|于)([一-龥]{2,8})(?:举办|举行|召开|开幕)")),
        ("influenced_by", re.compile(r"(?:受|师从|是)([一-龥·]{2,8})(?:影响|的学生|门下)")),
    ]
    candidates = []
    seen = set()
    for unit in units:
        for relation_type, pattern in patterns:
            for m in pattern.finditer(unit["summary"]):
                name = m.group(1).strip()
                targets = name_index.get(name, [])
                if len(targets) != 1:
                    continue
                target = targets[0]["ref"]
                if target == unit["ref"]:
                    continue
                key = (unit["ref"], relation_type, target)
                if key in existing or key in seen:
                    continue
                seen.add(key)
                candidates.append({
                    "candidate_id": f"2026-12-14-relation-pilot2:{relation_type}-{Path(unit['ref']).stem}-{Path(target).stem}",
                    "origin_type": "knowledge", "origin_ref": unit["ref"], "candidate_type": "relation",
                    "payload": {"source": unit["ref"], "source_type": unit["type"], "target": target,
                                "target_type": targets[0]["type"], "relation_type": relation_type,
                                "note": m.group(0), "evidence_ref": unit["evidence"],
                                "relation_source": "explicit", "review_status": "evidence_backed_relation",
                                "signal_confidence": "medium",
                                "knowledge_match": {"status": "novel", "target_refs": [], "notes": "从描述首段句式召回，待人工复核。"}},
                    "evidence_refs": [unit["evidence"]] if unit["evidence"] else [],
                    "state": "needs_evidence",
                    "decision": {"status": "pending", "reason": None, "decided_by": None, "decided_at": None},
                    "created_at": TODAY, "updated_at": TODAY,
                })
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / "candidate-ledger.jsonl").open("w", encoding="utf-8", newline=NL) as handle:
        for row in candidates:
            handle.write(json.dumps(row, ensure_ascii=False) + NL)
    from collections import Counter
    counts = Counter(row["payload"]["relation_type"] for row in candidates)
    (OUT / "manifest.json").write_text(json.dumps({"work_package": "2026-12-14-relation-pilot2",
                                                   "goal": "从 KU 描述首段召回第二批 explicit relation 候选。",
                                                   "date": TODAY, "candidates": len(candidates),
                                                   "by_type": dict(counts),
                                                   "boundary": "仅召回，不写回；需逐条复核后 apply。"}, ensure_ascii=False, indent=2) + NL, encoding="utf-8")
    print(json.dumps({"candidates": len(candidates), "by_type": dict(counts)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
