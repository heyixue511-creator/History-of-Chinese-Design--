#!/usr/bin/env python3
"""Repair KU source coverage after concurrent write-backs overwrote same-slug KUs.

For every approved unit candidate (or existing_target candidate), ensure the
target KU contains a citation for that book; append missing sources without
rewriting the body. Also merges the duplicate Dianshizhai pictorial KUs.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

NL = chr(10)
ROOT = Path(sys.argv[1]).resolve()
TODAY = "2026-12-14"
TYPE_DIR = {"person": "persons", "institution": "institutions", "place": "places", "work": "works", "publication": "publications", "term": "terms", "procedure": "procedures", "event": "events"}
DOCS = [
    ("2014-yuanxuyang-zhongguo-xiandai-sheji-jiaoyu", "袁熙旸", "中国现代设计教育发展历程研究", "东南大学出版社", "2014"),
    ("1992-zhangbaichun-zhongguo-jindai-jixie-jianshi", "张柏春", "中国近代机械简史", "北京理工大学出版社", "1992"),
    ("2008-linjiazhi-minguo-shangye-meishushi", "林家治", "民国商业美术史（插图本）", "上海人民美术出版社", "2008"),
    ("2021-shenyu-guannian-de-yanjin", "沈榆", "观念的演进：中国现代设计史", "上海人民美术出版社", "2021"),
    ("2006-chenruilin-20shiji-zhongguo-meishu-jiaoyu", "陈瑞林", "20世纪中国美术教育历史研究", "清华大学出版社", "2006"),
    ("2005-ruanchunchun-huguanghua-zhongguo-jinxiandai-meishushi", "阮荣春、胡光华", "中国近现代美术史（1911—1949）", "天津人民美术出版社", "2005"),
    ("2011-lilixin-zhongguo-sheji-yishu-shilun", "李立新", "中国设计艺术史论", "人民出版社", "2011"),
    ("2010-tianzibing-zhongguo-gongyi-meishushi", "田自秉", "中国工艺美术史（修订本）", "东方出版中心", "2010"),
    ("2014-wuyongmei-lipeide-tuxiang-yu-shangye-wenhua", "吳詠梅、李培德", "圖像與商業文化：分析中國近代廣告", "香港大學出版社", "2014"),
    ("2017-zhoubo-wufan-liuchang-ziti-modern", "周博、吴帆、刘畅", "字体摩登：字体书与中国现代文字设计的再发现（1919—1955）", "中信出版集团", "2017"),
    ("2004-gaofeng-zhongguo-shejishi", "高丰", "中国设计史", "广西美术出版社", "2004"),
    ("2002-chenruilin-zhongguo-xiandai-yishu-shejishi", "陈瑞林", "中国现代艺术设计史", "湖南科学技术出版社", "2002"),
    ("2018-zhoubo-zhongguo-xiandai-wenzi-sheji-tushi", "周博", "中国现代文字设计图史", "北京大学出版社", "2018"),
    ("2021-sunmingyuan-zhongguo-jinxiandai-pingmian-wenzi", "孙明远", "中国近现代平面设计和文字设计发展历程研究", "厦门大学出版社", "2021"),
]


def source_block(cand: dict, author: str, book: str, publisher: str, year: str, doc_id: str) -> tuple[str, int]:
    groups: dict[str, list[str]] = {}
    for ref in cand.get("evidence_refs", []):
        if "#" not in ref:
            continue
        path, loc = ref.rsplit("#", 1)
        groups.setdefault(path, []).append(loc)
    if not groups:
        span = cand["payload"]["source_span"]
        groups[cand["origin_ref"]] = [f"L{span['line_start']}-L{span['line_end']}"]
    entries = []
    for path, locations in groups.items():
        loc = ", ".join(dict.fromkeys(locations))
        entries.append(f"  - citation: \"{author}, *{book}* ({publisher}, {year}), {loc}.\"" + NL +
                       f"    location: \"{loc}\"" + NL +
                       "    evidence_ref:" + NL +
                       f"      doc_id: {doc_id}" + NL +
                       f"      source_file: {path}" + NL +
                       "      chapter_id: null" + NL +
                       "      chunk_id: null" + NL)
    return NL.join(entries), len(groups)


def append_if_missing(target: Path, block: str, count: int, book: str) -> bool:
    text = target.read_text(encoding="utf-8")
    if f"*{book}*" in text:
        return False
    if "created:" not in text:
        return False
    text = text.replace("created:", block + "created:", 1)
    match = re.search(r"source_count: (\d+)", text)
    old = int(match.group(1)) if match else 0
    text = re.sub(r"source_count: \d+", f"source_count: {old + count}", text, count=1)
    text = re.sub(r"updated: \d{4}-\d{2}-\d{2}", f"updated: {TODAY}", text, count=1)
    target.write_text(text, encoding="utf-8")
    return True


def main() -> int:
    repaired = 0
    details = []
    for doc_id, author, book, publisher, year in DOCS:
        path = ROOT / "03-processing" / doc_id / "candidate-ledger.jsonl"
        if not path.is_file():
            continue
        rows = [json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
        for row in rows:
            if row["candidate_type"] != "unit":
                continue
            match = row["payload"].get("knowledge_match") or {}
            intent = row.get("review_intent", "approve")
            if intent != "approve" and match.get("status") != "existing_target":
                continue
            unit_type = row["payload"].get("unit_type")
            if unit_type not in TYPE_DIR:
                continue
            refs = match.get("target_refs") or []
            if match.get("status") == "existing_target" and refs:
                target = ROOT / refs[0]
            else:
                target = ROOT / "04-knowledge" / "units" / TYPE_DIR[unit_type] / f"{row['payload']['proposed_slug']}.md"
            if not target.is_file():
                continue
            block, count = source_block(row, author, book, publisher, year, doc_id)
            if append_if_missing(target, block, count, book):
                repaired += 1
                details.append(f"{doc_id} -> {target.relative_to(ROOT).as_posix()}")

    # Merge duplicate Dianshizhai pictorial KUs into the canonical 2006 slug.
    canonical = ROOT / "04-knowledge" / "units" / "publications" / "dianshizhai-huabao.md"
    duplicate = ROOT / "04-knowledge" / "units" / "publications" / "dian-shizhai-huabao.md"
    if canonical.is_file() and duplicate.is_file():
        dup_text = duplicate.read_text(encoding="utf-8")
        can_text = canonical.read_text(encoding="utf-8")
        block_start = dup_text.find("sources:")
        block_end = dup_text.find("created:", block_start)
        if block_start != -1 and block_end != -1:
            dup_sources = dup_text[block_start + len("sources:"):block_end].strip(NL) + NL
            if "民国商业美术史" not in can_text:
                can_text = can_text.replace("created:", dup_sources + "created:", 1)
                match = re.search(r"source_count: (\d+)", can_text)
                old = int(match.group(1)) if match else 1
                can_text = re.sub(r"source_count: \d+", f"source_count: {old + 1}", can_text, count=1)
                canonical.write_text(can_text, encoding="utf-8")
        duplicate.unlink()
        details.append("merged dian-shizhai-huabao.md -> dianshizhai-huabao.md")

    print(json.dumps({"repaired": repaired, "details": details}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
