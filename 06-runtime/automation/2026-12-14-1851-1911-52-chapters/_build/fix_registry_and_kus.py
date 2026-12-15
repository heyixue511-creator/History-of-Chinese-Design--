#!/usr/bin/env python3
"""Repair claim-registry YAML quoting, duplicate KU slugs, and source_count drift."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

NL = chr(10)
ROOT = Path(sys.argv[1]).resolve()
UNITS = ROOT / "04-knowledge" / "units"
REG = ROOT / "04-knowledge" / "quality" / "claim-registry.yml"

ALIASES = {
    "publications": {
        "yuanxi-qiqitu": "yuanxi-qiji-tushuo",
        "qiqu-tushuo-deng-yuhan": "yuanxi-qiji-tushuo",
    },
    "persons": {
        "limadou": "li-madou",
        "lang-sening": "lang-shining",
        "chen-zhibo": "chen-zhifo",
    },
    "institutions": {
        "shangmei-tuanguan": "shangmei-tu-an-guan",
    },
    "terms": {
        "shiyi-changji-zhiyi": "shiyi-changji",
    },
    "places": {
        "yuamingyuan": "yuanmingyuan",
    },
}


def extract_sources(text: str) -> str:
    start = text.find("sources:")
    end = text.find("created:", start)
    if start == -1 or end == -1:
        return ""
    block = text[start + len("sources:"):end]
    return NL.join(line for line in block.splitlines() if line.strip())


def merge_alias(alias: Path, canonical: Path) -> bool:
    if not alias.is_file():
        return False
    if not canonical.is_file():
        alias.rename(canonical)
        return True
    alias_text = alias.read_text(encoding="utf-8")
    can_text = canonical.read_text(encoding="utf-8")
    src = extract_sources(alias_text)
    if not src:
        alias.unlink()
        return True
    first_line = src.splitlines()[0]
    if first_line.strip() in can_text:
        alias.unlink()
        return True
    can_text = can_text.replace("created:", src + NL + "created:", 1)
    can_text = can_text.rstrip() + NL + NL + "## 合并记录" + NL + NL + f"- 由别名 KU `{alias.name}` 合并；原文与来源见该文件历史。" + NL
    canonical.write_text(can_text, encoding="utf-8")
    alias.unlink()
    return True


def main() -> int:
    # 1) Fix YAML statement_en quoting: escape inner double quotes.
    lines = REG.read_text(encoding="utf-8-sig").splitlines()
    fixed = 0
    out = []
    for line in lines:
        if line.startswith("  statement_en: \""):
            inner = line[len("  statement_en: \""):]
            if inner.endswith("\""):
                inner = inner[:-1]
            if "\\\"" not in inner and "\"" in inner:
                inner = inner.replace("\"", "\\\"")
                line = f'  statement_en: "{inner}"'
                fixed += 1
        out.append(line)
    REG.write_text(NL.join(out) + NL, encoding="utf-8", newline=NL)

    # 2) Merge duplicate KU slugs.
    merged = []
    for folder, mapping in ALIASES.items():
        for alias_slug, canonical_slug in mapping.items():
            alias = UNITS / folder / f"{alias_slug}.md"
            canonical = UNITS / folder / f"{canonical_slug}.md"
            if merge_alias(alias, canonical):
                merged.append(f"{folder}/{alias_slug} -> {folder}/{canonical_slug}")

    # 3) Recount sources and align version.
    recount = 0
    for path in UNITS.rglob("*.md"):
        text = path.read_text(encoding="utf-8")
        count = len(re.findall(r"^  - citation:", text, flags=re.M))
        if count == 0:
            continue
        new_text = re.sub(r"^source_count: \d+", f"source_count: {count}", text, count=1, flags=re.M)
        version = 2 if count >= 2 else 1
        new_text = re.sub(r"^version: \d+", f"version: {version}", new_text, count=1, flags=re.M)
        if new_text != text:
            path.write_text(new_text, encoding="utf-8")
            recount += 1

    print(json.dumps({"yaml_lines_fixed": fixed, "merged": merged, "recounted": recount}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
