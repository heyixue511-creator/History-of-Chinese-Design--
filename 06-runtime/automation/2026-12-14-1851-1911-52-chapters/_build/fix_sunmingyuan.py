#!/usr/bin/env python3
"""Fix duplicate KUs and factual notes in the Sun Mingyuan partial package."""
from __future__ import annotations

import sys
from pathlib import Path

NL = chr(10)
ROOT = Path(sys.argv[1]).resolve()
UNITS = ROOT / "04-knowledge" / "units"
ALIASES = {
    ("persons", "ding-sanzai"): "ding-shanzhi",
    ("institutions", "shanghai-guanggao-ye-tongye-gonghui"): "zhonghua-guanggao-gonghui",
}


def sources_block(text: str) -> str:
    start = text.find("sources:")
    end = text.find("created:", start)
    if start == -1 or end == -1:
        return ""
    return NL.join(line for line in text[start + len("sources:"):end].splitlines() if line.strip())


def main() -> int:
    merged = []
    for (folder, alias_slug), canonical_slug in ALIASES.items():
        alias = UNITS / folder / f"{alias_slug}.md"
        canonical = UNITS / folder / f"{canonical_slug}.md"
        if alias.is_file() and canonical.is_file():
            block = sources_block(alias.read_text(encoding="utf-8"))
            can_text = canonical.read_text(encoding="utf-8")
            if block and block.splitlines()[0].strip() not in can_text:
                can_text = can_text.replace("created:", block + NL + "created:", 1)
                canonical.write_text(can_text, encoding="utf-8")
            alias.unlink()
            merged.append(f"{folder}/{alias_slug} -> {folder}/{canonical_slug}")

    # Correct the 长摹宋 face shape.
    cm = UNITS / "terms" / "changmosong.md"
    if cm.is_file():
        text = cm.read_text(encoding="utf-8")
        if "方形字面" in text:
            cm.write_text(text.replace("方形字面", "长方形字面（长体）"), encoding="utf-8")

    # Record the 真宋 1927/1936 conflict.
    zs = UNITS / "terms" / "zhen-song.md"
    if zs.is_file():
        text = zs.read_text(encoding="utf-8")
        if "年代异文" not in text:
            zs.write_text(text.rstrip() + NL + NL + "## 年代异文" + NL + NL + "- 周博 2018 记 1936 年聘朱义葆；孙明远 2021 记 1927 年聘请朱义葆。两说并存，待 reconcile。" + NL, encoding="utf-8")

    print({"merged": merged})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
