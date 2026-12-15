#!/usr/bin/env python3
"""Merge split month-card KUs and rewrite dangling target_refs after alias merges."""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

NL = chr(10)
ROOT = Path(sys.argv[1]).resolve()
UNITS = ROOT / "04-knowledge" / "units"
REPLACEMENTS = {
    "dian-shizhai-huabao.md": "dianshizhai-huabao.md",
    "yuefenpai-hua.md": "yuefenpai.md",
}


def extract_sources(text: str) -> str:
    start = text.find("sources:")
    end = text.find("created:", start)
    if start == -1 or end == -1:
        return ""
    block = text[start + len("sources:"):end]
    return NL.join(line for line in block.splitlines() if line.strip())


def main() -> int:
    # Merge month-card variant into canonical.
    canonical = UNITS / "terms" / "yuefenpai.md"
    alias = UNITS / "terms" / "yuefenpai-hua.md"
    merged = False
    if canonical.is_file() and alias.is_file():
        alias_text = alias.read_text(encoding="utf-8")
        can_text = canonical.read_text(encoding="utf-8")
        src = extract_sources(alias_text)
        if src and src.splitlines()[0].strip() not in can_text:
            can_text = can_text.replace("created:", src + NL + "created:", 1)
            canonical.write_text(can_text, encoding="utf-8")
            merged = True
        alias.unlink()

    changed_ledgers = 0
    for ledger in (ROOT / "03-processing").glob("*/candidate-ledger.jsonl"):
        text = ledger.read_text(encoding="utf-8-sig")
        new = text
        for old, target in REPLACEMENTS.items():
            new = new.replace(old, target)
        if new != text:
            ledger.write_text(new, encoding="utf-8", newline=NL)
            changed_ledgers += 1
            manifest_path = ledger.parent / "manifest.json"
            m = json.loads(manifest_path.read_text(encoding="utf-8-sig"))
            raw = ledger.read_bytes().replace(bytes((13, 10)), bytes((10,)))
            m.setdefault("output_hashes", {})["candidate-ledger.jsonl"] = "sha256:" + hashlib.sha256(raw).hexdigest()
            manifest_path.write_text(json.dumps(m, ensure_ascii=False, indent=2) + NL, encoding="utf-8")

    # Remove the stale "no write-back" boundary note.
    cleaned_manifests = 0
    for manifest_path in (ROOT / "03-processing").glob("*/manifest.json"):
        m = json.loads(manifest_path.read_text(encoding="utf-8-sig"))
        notes = m.get("boundary_notes")
        if isinstance(notes, list):
            filtered = [n for n in notes if "不写回 04-knowledge" not in n and "不建 KU" not in n]
            if filtered != notes:
                m["boundary_notes"] = filtered
                manifest_path.write_text(json.dumps(m, ensure_ascii=False, indent=2) + NL, encoding="utf-8")
                cleaned_manifests += 1

    print(json.dumps({"month_card_merged": merged, "ledgers_rewritten": changed_ledgers, "manifests_cleaned": cleaned_manifests}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
