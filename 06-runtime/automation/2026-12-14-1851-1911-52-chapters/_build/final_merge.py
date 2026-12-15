#!/usr/bin/env python3
"""Merge the last duplicate KU pairs and verify source_count consistency."""
from __future__ import annotations

import re
import sys
from pathlib import Path

NL = chr(10)
ROOT = Path(sys.argv[1]).resolve()
UNITS = ROOT / "04-knowledge" / "units"
PAIRS = [
    (UNITS / "works" / "hujing-kaicai-tu.md", UNITS / "works" / "hujing-kaicai-tu-1896.md"),
    (UNITS / "procedures" / "sanda-goucheng.md", UNITS / "terms" / "sanda-goucheng.md"),
]


def sources_block(text: str) -> str:
    start = text.find("sources:")
    end = text.find("created:", start)
    if start == -1 or end == -1:
        return ""
    return NL.join(line for line in text[start + len("sources:"):end].splitlines() if line.strip())


def main() -> int:
    merged = []
    for alias, canonical in PAIRS:
        if alias.is_file() and canonical.is_file():
            block = sources_block(alias.read_text(encoding="utf-8"))
            can_text = canonical.read_text(encoding="utf-8")
            if block and block.splitlines()[0].strip() not in can_text:
                can_text = can_text.replace("created:", block + NL + "created:", 1)
                canonical.write_text(can_text, encoding="utf-8")
            alias.unlink()
            merged.append(f"{alias.relative_to(UNITS)} -> {canonical.relative_to(UNITS)}")

    mismatches = []
    for path in UNITS.rglob("*.md"):
        text = path.read_text(encoding="utf-8")
        count = len(re.findall(r"^  - citation:", text, flags=re.M))
        match = re.search(r"^source_count: (\d+)", text, flags=re.M)
        if count and match and int(match.group(1)) != count:
            text = re.sub(r"^source_count: \d+", f"source_count: {count}", text, count=1, flags=re.M)
            path.write_text(text, encoding="utf-8")
            mismatches.append(path.relative_to(UNITS).as_posix())
    print({"merged": merged, "source_count_fixed": len(mismatches)})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
