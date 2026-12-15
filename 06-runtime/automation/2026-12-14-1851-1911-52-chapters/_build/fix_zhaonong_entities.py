#!/usr/bin/env python3
"""Fix same-name misattachments and duplicate KUs found in the Zhaonong re-read."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

NL = chr(10)
ROOT = Path(sys.argv[1]).resolve()
UNITS = ROOT / "04-knowledge" / "units"
LEDGER = ROOT / "03-processing" / "2009-zhaonong-zhongguo-yishu-shejishi" / "candidate-ledger.jsonl"
BOOK = "中国艺术设计史"
AUTHOR = "赵农"
PUB, YEAR = "高等教育出版社", "2009"
TODAY = "2026-12-14"


def sources_block(cand: dict) -> str:
    refs = cand.get("evidence_refs", [])
    groups: dict[str, list[str]] = {}
    for ref in refs:
        if "#" not in ref:
            continue
        path, loc = ref.rsplit("#", 1)
        groups.setdefault(path, []).append(loc)
    entries = []
    for path, locs in groups.items():
        loc = ", ".join(dict.fromkeys(locs))
        entries.append(f"  - citation: \"{AUTHOR}, *{BOOK}* ({PUB}, {YEAR}), {loc}.\"" + NL +
                       f"    location: \"{loc}\"" + NL +
                       "    evidence_ref:" + NL +
                       "      doc_id: 2009-zhaonong-zhongguo-yishu-shejishi" + NL +
                       f"      source_file: {path}" + NL +
                       "      chapter_id: null" + NL +
                       "      chunk_id: null" + NL)
    return NL.join(entries)


def remove_book_citation(path: Path) -> bool:
    if not path.is_file():
        return False
    text = path.read_text(encoding="utf-8")
    start = text.find("sources:")
    end = text.find("created:", start)
    if start == -1 or end == -1:
        return False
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
    if len(kept) == len(entries):
        return False
    new_block = NL.join(line for e in kept for line in e) + NL
    text = text[:start + len("sources:")] + NL + new_block + text[end:]
    text = re.sub(r"^source_count: \d+", f"source_count: {len(kept)}", text, count=1, flags=re.M)
    path.write_text(text, encoding="utf-8")
    return True


def create_ku(path: Path, title: str, en: str, unit_type: str, summary: str, cand: dict) -> None:
    if path.exists():
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    if unit_type == "person":
        translation = f"name_original: {title}" + NL + "language_original: zh-Hans" + NL + f"name_zh: {title}" + NL + "translation_status: provisional" + NL
        sub_type = "other"
    elif unit_type == "term":
        translation = f"term_original: {title}" + NL + f"term_zh: {title}" + NL + "academic_translation_status: provisional" + NL
        sub_type = "concept_name"
    else:
        translation = f"name_original: {title}" + NL + "name_original_language: zh-Hans" + NL + f"name_zh: {title}" + NL + "translation_status: provisional" + NL
        sub_type = "other"
    front = (f"---" + NL + f"title: {title}（{en}）" + NL + f"name_en: {en}" + NL + translation +
             f"type: {unit_type}" + NL + f"sub_type: {sub_type}" + NL +
             "tags:" + NL + "  - 中国设计史" + NL + f"  - {'人物' if unit_type == 'person' else '机构'}" + NL +
             "sources:" + NL + sources_block(cand) +
             f"created: {TODAY}" + NL + f"updated: {TODAY}" + NL +
             "confidence: medium" + NL + "consensus: tentative" + NL + "source_count: 1" + NL +
             f"last_verified: {TODAY}" + NL + "review_due: 2027-06-14" + NL + "version: 1" + NL +
             "evidence_status: source_backed" + NL + "primary_domain: chinese-design-history" + NL +
             "primary_dimension: D" + NL + "---" + NL + NL)
    body = f"## 描述{NL}{NL}{summary}{NL}{NL}## 验证状态{NL}{NL}- 证据状态: source_backed{NL}- 图版未视觉核验{NL}"
    path.write_text(front + body, encoding="utf-8")


def main() -> int:
    rows = [json.loads(line) for line in LEDGER.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    by_slug = {r["payload"].get("proposed_slug"): r for r in rows if r["candidate_type"] == "unit"}
    fixed = []

    # 1) Remove wrong attachments.
    for rel in ("persons/zhu-di.md", "persons/wang-qi.md", "institutions/jingdezhen-ciye.md"):
        if remove_book_citation(UNITS / rel):
            fixed.append(f"removed zhaonong source from {rel}")

    # 2) Create correct entities from the candidate payloads.
    for slug, rel, title, en, utype in [
        (None, "persons/ming-chengzu.md", "朱棣（明成祖）", "Zhu Di (Ming Chengzu)", "person"),
        (None, "persons/wang-qi-ming.md", "王圻", "Wang Qi (Ming scholar)", "person"),
        (None, "terms/jingdezhen-ciye-xingye.md", "景德镇瓷业（近代行业）", "Jingdezhen Ceramic Industry", "term"),
    ]:
        cand = next((r for r in rows if r["candidate_type"] == "unit" and (title.split("（")[0] in r["payload"].get("title", "") or (title == "王圻" and "王圻" in r["payload"].get("title", "")))), None)
        if cand:
            create_ku(ROOT / "04-knowledge" / "units" / rel, title, en, utype, cand["payload"]["summary"], cand)
            fixed.append(f"created {rel}")

    # 3) Merge duplicate KUs by type: keep canonical, move sources, delete alias.
    for alias_rel, can_rel in [("works/zijincheng.md", "places/zijincheng.md"), ("procedures/gonghua.md", "terms/gonghua.md")]:
        alias, can = UNITS / alias_rel, UNITS / can_rel
        if alias.is_file() and can.is_file():
            alias_text = alias.read_text(encoding="utf-8")
            start, end = alias_text.find("sources:"), alias_text.find("created:")
            if start != -1 and end != -1:
                block = alias_text[start:end]
                can_text = can.read_text(encoding="utf-8")
                if "赵农" not in can_text:
                    can_text = can_text.replace("created:", block[len("sources:"):].strip(NL) + NL + "created:", 1)
                    can.write_text(can_text, encoding="utf-8")
            alias.unlink()
            fixed.append(f"merged {alias_rel} -> {can_rel}")

    # 4) Record the Feng Ru date conflict.
    feng = UNITS / "persons" / "feng-ru.md"
    if feng.is_file():
        text = feng.read_text(encoding="utf-8")
        if "年代异文" not in text:
            text = text.rstrip() + NL + NL + "## 年代异文" + NL + NL + "- 赵农 2009 记 1919 年试飞、飞行 884.67 米；既有正文记 1909 年 9 月 22 日。两说并存，待 reconcile，不单方面改写。" + NL
            feng.write_text(text, encoding="utf-8")
            fixed.append("added Feng Ru date conflict note")

    print(json.dumps({"fixed": fixed}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
