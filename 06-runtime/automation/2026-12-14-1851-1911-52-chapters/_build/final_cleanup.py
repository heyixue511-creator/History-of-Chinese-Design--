#!/usr/bin/env python3
"""Global cleanup: period tags, OCR wording, and a clay-figure lineage note."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve()
UNITS = ROOT / "04-knowledge" / "units"
changed_tags = 0
for path in UNITS.rglob("*.md"):
    text = path.read_text(encoding="utf-8")
    new = text.replace("  - 晚清民国", "  - 中国设计史")
    if new != text:
        path.write_text(new, encoding="utf-8")
        changed_tags += 1

# Record the Nirenzhang lineage conflict without overwriting either source.
z = UNITS / "persons" / "zhang-mingshan.md"
if z.is_file():
    text = z.read_text(encoding="utf-8")
    note = ("\n## 世系异文\n\n"
            "- 阮荣春、胡光华 2005 记张明山为泥人张创立者；田自秉 2010 记第一代张万全、第二代张明山。"
            "两说并存，待 reconcile；本 KU 不单方面裁定。\n")
    if "世系异文" not in text:
        z.write_text(text.rstrip() + note, encoding="utf-8")

# Fix the OCR wording in candidate ledgers and claim registry.
fixed_ocr = 0
for ledger in (ROOT / "03-processing").glob("*/candidate-ledger.jsonl"):
    text = ledger.read_text(encoding="utf-8-sig")
    if "民问题材" in text:
        ledger.write_text(text.replace("民问题材", "民间题材"), encoding="utf-8")
        fixed_ocr += 1
reg = ROOT / "04-knowledge" / "quality" / "claim-registry.yml"
if reg.is_file():
    text = reg.read_text(encoding="utf-8-sig")
    if "民问题材" in text:
        reg.write_text(text.replace("民问题材", "民间题材"), encoding="utf-8")
        fixed_ocr += 1

print({"tag_changed": changed_tags, "ocr_fixed": fixed_ocr})
