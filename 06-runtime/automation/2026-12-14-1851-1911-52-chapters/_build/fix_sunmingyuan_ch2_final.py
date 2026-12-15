#!/usr/bin/env python3
"""Final chapter-2 cleanup: duplicate/alias KUs, Ming type source, titles, acceptance."""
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
TODAY = "2026-12-14"

ALIASES = [
    ("terms/pinhe-hu-zi.md", "terms/pin-he-zi.md"),
    ("persons/ma-lixun.md", "persons/robert-morrison.md"),
    ("persons/dai-er.md", "persons/samuel-dyer.md"),
    ("terms/huamei-zi.md", "terms/mei-hua-zi.md"),
]


def sources_block(text: str) -> str:
    start = text.find("sources:")
    end = text.find("created:", start)
    if start == -1 or end == -1:
        return ""
    return NL.join(line for line in text[start + len("sources:"):end].splitlines() if line.strip())


def merge_alias(alias_rel: str, canonical_rel: str) -> bool:
    alias, canonical = UNITS / alias_rel, UNITS / canonical_rel
    if not alias.is_file() or not canonical.is_file():
        return False
    block = sources_block(alias.read_text(encoding="utf-8"))
    text = canonical.read_text(encoding="utf-8")
    if block and block.splitlines()[0].strip() not in text:
        text = text.replace("created:", block + NL + "created:", 1)
    count = len(re.findall(r"^  - citation:", text, flags=re.M))
    text = re.sub(r"^source_count: \d+", f"source_count: {count}", text, count=1, flags=re.M)
    if "别名合并" not in text:
        text = text.rstrip() + NL + NL + f"## 别名合并{NL}{NL}- 已合并别名条目 `{alias_rel}` 的来源；原条目内容不再单独保留。{NL}"
    canonical.write_text(text, encoding="utf-8")
    alias.unlink()
    return True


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
    path.write_text(text, encoding="utf-8")
    return True


def main() -> int:
    actions = []
    for alias, canonical in ALIASES:
        if merge_alias(alias, canonical):
            actions.append(f"{alias} -> {canonical}")
    if add_source("terms/ming-chao-ti.md", "L247-L248"):
        actions.append("ming-chao-ti L247-L248")

    # Clean duplicated parenthetical suffix in titles.
    cleaned = 0
    for path in UNITS.rglob("*.md"):
        text = path.read_text(encoding="utf-8")
        new = re.sub(r"(?m)^title: (.*?)（([^）]+)）（\2）$", r"title: \1（\2）", text)
        if new != text:
            path.write_text(new, encoding="utf-8")
            cleaned += 1

    # Candidate 040: point to existing pin-he-zi.
    ledger = PKG / "candidate-ledger.jsonl"
    rows = [json.loads(line) for line in ledger.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    for row in rows:
        if row["candidate_id"].endswith("cand-c2a-unit-040"):
            row["payload"]["knowledge_match"] = {"status": "existing_target", "target_refs": ["04-knowledge/units/terms/pin-he-zi.md"], "notes": "复读修正：与既有拼合字 KU 合并，不新建。"}
            row["state"] = "approved"
            row["decision"] = {"status": "approved", "reason": "合并到既有拼合字 KU。", "decided_by": "Agent", "decided_at": TODAY}
    with ledger.open("w", encoding="utf-8", newline=NL) as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + NL)

    manifest_path = PKG / "manifest.json"
    m = json.loads(manifest_path.read_text(encoding="utf-8-sig"))
    m["status"] = "completed"
    m["note"] = "第二章 508/509 行已通过分块补齐；第 283 行 provider 阻断，作为 excluded_with_reason 记录。"
    m["semantic_acceptance"] = {
        "reread_status": "accepted_with_findings",
        "reviewer_kind": "agent",
        "reviewer_id": "independent-review-sunmingyuan-ch2-A-and-B-2026-12-14",
        "reviewed_at": "2026-12-14T13:30:00+08:00",
        "source_version": m["input_fingerprint"],
        "omission_count": 19,
        "acceptance_boundary": (
            "第二章补审：L1–L282（A 段 91 块/282 行）与 L284–L509（B 段 88 块/226 行）已读；第 283 行为 109 字正文，"
            "因 provider HTTP 400 Content Exists Risk 未读，作为 c2-blocked-283/excluded_with_reason 记录，未伪造。"
            "A 段复读 8 项实质遗漏 + 12 类次要；B 段 11 项（5 实质 +6 次要）。已修：徐子昂 L344–345 证据、"
            "江南制造局翻译馆匹配到专条、土山湾工艺院 L284–315、合并拼合活字/拼合字、马礼逊英文名别名、Samuel Dyer 别名、"
            "华美字/美华字、明朝体 L247–248，清理标题重复后缀。残余：A 段《三十五年来中国之印刷术》等 8 项遗漏；"
            "B 段近现代印刷内在要求等 5 项；claim-006/013/020 英文转述与 unit-020/042/028 摘要精度；部分 span 过宽；"
            "conflicts 目录未落盘。图版/OCR 未视觉核验。"
        ),
    }
    raw = ledger.read_bytes().replace(b"\r\n", b"\n")
    m.setdefault("output_hashes", {})["candidate-ledger.jsonl"] = "sha256:" + hashlib.sha256(raw).hexdigest()
    manifest_path.write_text(json.dumps(m, ensure_ascii=False, indent=2) + NL, encoding="utf-8")
    print(json.dumps({"actions": actions, "titles_cleaned": cleaned}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
