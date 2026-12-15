#!/usr/bin/env python3
"""Fix the chapter-2 findings that affect KU evidence or matching."""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve()
PKG = ROOT / "03-processing" / "2021-sunmingyuan-zhongguo-jinxiandai-pingmian-wenzi"
UNITS = ROOT / "04-knowledge" / "units"
CH2 = "md/《中国近现代平面设计和文字设计发展历程研究》_第二章 一八〇五年至一九一二年：近现代印刷技术的引入与普及.md"
NL = chr(10)


def add_source(rel: str, loc: str) -> bool:
    path = UNITS / rel
    if not path.is_file():
        return False
    text = path.read_text(encoding="utf-8")
    citation = f"孙明远, *中国近现代平面设计和文字设计发展历程研究* (厦门大学出版社, 2021), {loc}."
    if citation in text:
        return False
    entry = (f"  - citation: \"{citation}\"" + NL +
             f"    location: \"{loc}\"" + NL +
             "    evidence_ref:" + NL +
             "      doc_id: 2021-sunmingyuan-zhongguo-jinxiandai-pingmian-wenzi" + NL +
             f"      source_file: {CH2}" + NL +
             "      chapter_id: null" + NL +
             "      chunk_id: null" + NL)
    text = text.replace("created:", entry + "created:", 1)
    count = len(re.findall(r"^  - citation:", text, flags=re.M))
    text = re.sub(r"^source_count: \d+", f"source_count: {count}", text, count=1, flags=re.M)
    text = re.sub(r"^version: \d+", "version: 2", text, count=1, flags=re.M)
    path.write_text(text, encoding="utf-8")
    return True


def main() -> int:
    fixed = []
    # 1) 徐子昂：补 L344-345 证据。
    if add_source("persons/xu-ziang.md", "L344-L345"):
        fixed.append("xu-ziang L344-L345")
    # 2) 土山湾工艺院：补 L284-315。
    if add_source("institutions/tushanwan-gongyiyuan.md", "L284-L315"):
        fixed.append("tushanwan-gongyiyuan L284-L315")
    # 3) 江南制造局翻译馆：补 L412。
    if add_source("institutions/jiangnan-fanyi-guan.md", "L412-L412"):
        fixed.append("jiangnan-fanyi-guan L412")
    # 4) 土山湾标题重复。
    tw = UNITS / "places" / "tushanwan.md"
    if tw.is_file():
        text = tw.read_text(encoding="utf-8")
        if "（Tushanwan）（Tushanwan）" in text:
            tw.write_text(text.replace("（Tushanwan）（Tushanwan）", "（Tushanwan）"), encoding="utf-8")
            fixed.append("tushanwan title")

    ledger = PKG / "candidate-ledger.jsonl"
    rows = [json.loads(line) for line in ledger.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    for row in rows:
        cid = row["candidate_id"]
        payload = row["payload"]
        if cid.endswith("cand-c2b-unit-004"):
            extra = f"{CH2}#L344-L345"
            if extra not in row["evidence_refs"]:
                row["evidence_refs"].append(extra)
            fixed.append("cand-c2b-unit-004 evidence_ref")
        elif cid.endswith("cand-c2b-unit-066"):
            payload["knowledge_match"] = {"status": "existing_target", "target_refs": ["04-knowledge/units/institutions/jiangnan-fanyi-guan.md"], "notes": "复读修正：工作区已有江南制造局翻译馆专条，应追加来源。"}
            row["review_intent"] = "approve"
            fixed.append("cand-c2b-unit-066 target")
        elif cid.endswith("cand-c2b-unit-012"):
            payload["knowledge_match"] = {"status": "novel", "target_refs": [], "notes": "复读修正：申报馆是机构，不应 duplicate 到 publication/shenbao.md；本批保留 defer。"}
            fixed.append("cand-c2b-unit-012 match")
        elif cid.endswith("cand-c2b-unit-073"):
            payload["title"] = "魏源"
            fixed.append("cand-c2b-unit-073 title")
    with ledger.open("w", encoding="utf-8", newline=NL) as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + NL)
    manifest_path = PKG / "manifest.json"
    m = json.loads(manifest_path.read_text(encoding="utf-8-sig"))
    raw = ledger.read_bytes().replace(b"\r\n", b"\n")
    m.setdefault("output_hashes", {})["candidate-ledger.jsonl"] = "sha256:" + hashlib.sha256(raw).hexdigest()
    manifest_path.write_text(json.dumps(m, ensure_ascii=False, indent=2) + NL, encoding="utf-8")

    # 5) Block notes correction for b022/b038/b048.
    sm_path = PKG / "source-map.jsonl"
    sm = [json.loads(line) for line in sm_path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    notes = {
        "c2b-b022": "1878年点石斋创立的核心叙述（复读修正：原标过渡不准确）。",
        "c2b-b038": "核心论点：近现代印刷技术发展是中国社会近现代化的内在要求（复读修正：原标过渡不准确）。",
        "c2b-b048": "1903年商部设立与高等实业学堂课程（复读修正：原标过渡不准确）。",
    }
    for row in sm:
        if row["block_id"] in notes:
            row["notes"] = notes[row["block_id"]]
    with sm_path.open("w", encoding="utf-8", newline=NL) as handle:
        for row in sm:
            handle.write(json.dumps(row, ensure_ascii=False) + NL)
    raw = sm_path.read_bytes().replace(b"\r\n", b"\n")
    m.setdefault("output_hashes", {})["source-map.jsonl"] = "sha256:" + hashlib.sha256(raw).hexdigest()
    manifest_path.write_text(json.dumps(m, ensure_ascii=False, indent=2) + NL, encoding="utf-8")
    print(json.dumps({"fixed": fixed}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
