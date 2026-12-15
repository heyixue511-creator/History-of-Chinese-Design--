#!/usr/bin/env python3
"""Correct or remove mis-attributed guoenci citations in existing KUs."""
from __future__ import annotations

import re
import sys
from pathlib import Path

NL = chr(10)
ROOT = Path(sys.argv[1]).resolve()
UNITS = ROOT / "04-knowledge" / "units"
BOOK = "中国现代设计的诞生"
AUTHOR = "郭恩慈、苏珏"
PUB, YEAR = "东方出版中心", "2008"
DOC = "2008-guoenci-sujue-zhongguo-xiandai-sheji-de-dansheng"
INTRO = "md/《中国现代设计的诞生》_导论.md"
P1 = "md/《中国现代设计的诞生》_第一部分 第一阶段 1842—1895.md"
P2 = "md/《中国现代设计的诞生》_第一部分 第二阶段 1896—1918.md"

# path -> (source_file, location) ; None means remove the guoenci citation entirely.
FIXES = {
    "persons/wei-yuan.md": (P1, "L42-L52"),
    "persons/shen-baozhen.md": (P1, "L320-L320"),
    "persons/shen-shou.md": (INTRO, "L89-L89"),
    "persons/yu-jue.md": None,
    "persons/zhan-tianyou.md": (P1, "L322-L322"),
    "institutions/nonggongshangbu-gongyiju.md": None,
    "publications/xuehuan-xiupu.md": (INTRO, "L89-L89"),
    "publications/shanghai-xinbao.md": (INTRO, "L63-L63"),
    "terms/yuefenpai.md": (P2, "L52-L52"),
    "places/jingdezhen.md": (P1, "L701-L701"),
    "terms/shangzhan.md": (P1, "L12-L12"),
    "terms/gongyi.md": (P1, "L3-L4"),
}


def source_entry(path: str, loc: str) -> str:
    return (f"  - citation: \"{AUTHOR}, *{BOOK}* ({PUB}, {YEAR}), {loc}.\"" + NL +
            f"    location: \"{loc}\"" + NL +
            "    evidence_ref:" + NL +
            f"      doc_id: {DOC}" + NL +
            f"      source_file: {path}" + NL +
            "      chapter_id: null" + NL +
            "      chunk_id: null" + NL)


def main() -> int:
    fixed = []
    for rel, correction in FIXES.items():
        path = UNITS / rel
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        start = text.find("sources:")
        end = text.find("created:", start)
        if start == -1 or end == -1:
            continue
        block = text[start + len("sources:"):end]
        lines = block.splitlines()
        entries, current = [], []
        for line in lines:
            if line.startswith("  - citation:"):
                if current:
                    entries.append(current)
                current = [line]
            elif current:
                current.append(line)
        if current:
            entries.append(current)
        kept = [e for e in entries if f"*{BOOK}*" not in e[0]]
        if correction:
            kept.append(source_entry(*correction).rstrip(NL).splitlines())
        new_block = NL.join(line for e in kept for line in e) + NL
        text = text[:start + len("sources:")] + NL + new_block + text[end:]
        text = re.sub(r"^source_count: \d+", f"source_count: {len(kept)}", text, count=1, flags=re.M)
        path.write_text(text, encoding="utf-8")
        fixed.append(f"{rel} -> {correction}")
    print({"fixed": fixed})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
