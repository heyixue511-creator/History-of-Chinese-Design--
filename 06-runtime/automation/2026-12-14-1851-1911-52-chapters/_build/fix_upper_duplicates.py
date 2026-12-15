#!/usr/bin/env python3
"""Merge `*-upper.md` duplicate KUs into their canonical slug and clean titles."""
from __future__ import annotations

import re
import sys
from pathlib import Path

NL = chr(10)
ROOT = Path(sys.argv[1]).resolve()
UNITS = ROOT / "04-knowledge" / "units"


def sources_block(text: str) -> str:
    start = text.find("sources:")
    end = text.find("created:", start)
    if start == -1 or end == -1:
        return ""
    return NL.join(line for line in text[start + len("sources:"):end].splitlines() if line.strip())


def clean_title(text: str) -> str:
    text = re.sub(r"^title: (.*?)（[^）]*Upper[^）]*）", r"title: \1", text, count=1, flags=re.M)
    text = re.sub(r"^name_en: (.*?) Upper$", r"name_en: \1", text, count=1, flags=re.M)
    return text


def main() -> int:
    merged = []
    for upper in UNITS.rglob("*-upper.md"):
        canonical = upper.with_name(upper.name[:-len("-upper.md")] + ".md")
        if canonical.is_file():
            up_text = upper.read_text(encoding="utf-8")
            block = sources_block(up_text)
            can_text = clean_title(canonical.read_text(encoding="utf-8"))
            if block and block.splitlines()[0].strip() not in can_text:
                can_text = can_text.replace("created:", block + NL + "created:", 1)
            canonical.write_text(can_text, encoding="utf-8")
            upper.unlink()
            merged.append(f"{upper.relative_to(UNITS)} -> {canonical.relative_to(UNITS)}")
        else:
            text = clean_title(upper.read_text(encoding="utf-8"))
            upper.rename(canonical)
            canonical.write_text(text, encoding="utf-8")
            merged.append(f"renamed {upper.relative_to(UNITS)} -> {canonical.relative_to(UNITS)}")
    print({"merged": merged})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
