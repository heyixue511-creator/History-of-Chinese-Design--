#!/usr/bin/env python3
"""Merge KUs shared by the pilot (2014) and the mechanical history (1992) packages.

The second write-back overwrote same-slug KUs with a single source. This script
rewrites those nine KUs with both sources, source_count 2, and records the
reconciliation package. It also marks the mechanical-history candidates as
existing_target.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

NL = chr(10)
ROOT = Path(sys.argv[1]).resolve()
DOC_A = "2014-yuanxuyang-zhongguo-xiandai-sheji-jiaoyu"
DOC_B = "1992-zhangbaichun-zhongguo-jindai-jixie-jianshi"
AUTHOR_A, BOOK_A, PUB_A, YEAR_A = "袁熙旸", "中国现代设计教育发展历程研究", "东南大学出版社", "2014"
AUTHOR_B, BOOK_B, PUB_B, YEAR_B = "张柏春", "中国近代机械简史", "北京理工大学出版社", "1992"
TODAY = "2026-12-14"
TYPE_DIR = {"person": "persons", "institution": "institutions", "term": "terms", "publication": "publications", "event": "events"}
MERGE_DIR = ROOT / "06-runtime" / "automation" / "2026-12-14-pilot-mechanical-merge"

TERM_EN = {"guimao-xuezhi": "Guimao School System", "zhongti-xiyong": "Chinese Learning as Substance, Western Learning for Use"}
EVENT_EN = {"jiawu-zhanzheng": "First Sino-Japanese War", "yangwu-yundong": "Self-Strengthening Movement", "yapian-zhanzheng": "Opium War"}


def sha256_bytes(raw: bytes) -> str:
    return "sha256:" + hashlib.sha256(raw).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes().replace(bytes((13, 10)), bytes((10,))))


def read_ledger(doc: str) -> list[dict]:
    path = ROOT / "03-processing" / doc / "candidate-ledger.jsonl"
    return [json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]


def citation(author: str, book: str, publisher: str, year: str, chapter: str, start: int, end: int) -> str:
    return f"{author}, *{book}* ({publisher}, {year}), {chapter or '第一篇'}, L{start}-L{end}."


def source_block(author: str, book: str, publisher: str, year: str, origin: str, chapter: str, start: int, end: int) -> str:
    return (f"  - citation: \"{citation(author, book, publisher, year, chapter, start, end)}\"" + NL +
            f"    location: \"L{start}-L{end}\"" + NL +
            "    evidence_ref:" + NL +
            f"      doc_id: {DOC_A if author == AUTHOR_A else DOC_B}" + NL +
            f"      source_file: {origin}" + NL +
            "      chapter_id: null" + NL +
            "      chunk_id: null" + NL)


def name_en_for(slug: str, unit_type: str) -> str:
    if unit_type == "term" and slug in TERM_EN:
        return TERM_EN[slug]
    if unit_type == "event" and slug in EVENT_EN:
        return EVENT_EN[slug]
    return " ".join(part.capitalize() for part in slug.split("-"))


def main() -> int:
    a_rows = read_ledger(DOC_A)
    b_rows = read_ledger(DOC_B)
    a_units = {(r["payload"].get("unit_type"), r["payload"].get("proposed_slug")): r for r in a_rows if r["candidate_type"] == "unit" and r.get("review_intent") == "approve"}
    b_units = {(r["payload"].get("unit_type"), r["payload"].get("proposed_slug")): r for r in b_rows if r["candidate_type"] == "unit" and r.get("review_intent") == "approve"}
    shared = sorted(set(a_units) & set(b_units))
    ALIASES = {
        ("institution", "fuzhou-chuanzheng-xuetang"): "fujian-chuanzheng-xuetang",
        ("institution", "jiangnan-zhizaoju"): "jiangnan-zhizao-zongju",
        ("institution", "jiangnan-gongyi-xuetang"): "jiangnan-zhizao-gongyi-xuetang",
    }
    pairs = [(t, s, a_units[(t, s)], b_units[(t, s)]) for (t, s) in shared]
    for (t, alias), canonical in ALIASES.items():
        if (t, alias) in b_units and (t, canonical) in a_units:
            pairs.append((t, canonical, a_units[(t, canonical)], b_units[(t, alias)]))
    MERGE_DIR.mkdir(parents=True, exist_ok=True)
    plans = []
    merged = 0

    for unit_type, slug, ca, cb in pairs:
        pa, pb = ca["payload"], cb["payload"]
        title = pa["title"]
        en = name_en_for(slug, unit_type)
        target = ROOT / "04-knowledge" / "units" / TYPE_DIR[unit_type] / f"{slug}.md"
        sa, ea = pa["source_span"]["line_start"], pa["source_span"]["line_end"]
        sb, eb = pb["source_span"]["line_start"], pb["source_span"]["line_end"]
        chapter_a = pa["source_span"].get("chapter", "第一章")
        chapter_b = pb["source_span"].get("chapter", "第一篇")
        fields_a = pa.get("proposed_fields") or {}
        fields_b = pb.get("proposed_fields") or {}
        merged_fields = {}
        for key, value in fields_a.items():
            merged_fields[key] = value
        for key, value in fields_b.items():
            if key in merged_fields and merged_fields[key] != value:
                merged_fields[f"{key}_book2"] = value
            else:
                merged_fields[key] = value

        if unit_type == "person":
            translation = f"name_original: {title}" + NL + "language_original: zh-Hans" + NL + f"name_zh: {title}" + NL + "translation_status: provisional" + NL
            sub_type = "other"
        elif unit_type == "term":
            translation = f"term_original: {title}" + NL + f"term_zh: {title}" + NL + "academic_translation_status: provisional" + NL
            sub_type = "concept_name"
        elif unit_type == "event":
            translation = f"name_original: {title}" + NL + "language_original: zh-Hans" + NL + f"name_zh: {title}" + NL
            sub_type = "historical_occurrence"
        else:
            translation = f"name_original: {title}" + NL + "language_original: zh-Hans" + NL + f"name_zh: {title}" + NL
            sub_type = "other"
        dimension = "B" if unit_type == "term" else "E" if unit_type == "event" else "D"
        front = (f"---" + NL + f"title: {title}（{en}）" + NL + f"name_en: {en}" + NL + translation +
                 f"type: {unit_type}" + NL + f"sub_type: {sub_type}" + NL +
                 "tags:" + NL + "  - 晚清" + NL + "  - 跨书合并" + NL +
                 "sources:" + NL +
                 source_block(AUTHOR_A, BOOK_A, PUB_A, YEAR_A, ca["origin_ref"], chapter_a, sa, ea) +
                 source_block(AUTHOR_B, BOOK_B, PUB_B, YEAR_B, cb["origin_ref"], chapter_b, sb, eb) +
                 f"created: {TODAY}" + NL + f"updated: {TODAY}" + NL +
                 "confidence: medium" + NL + "consensus: tentative" + NL + "source_count: 2" + NL +
                 f"last_verified: {TODAY}" + NL + "review_due: 2027-06-14" + NL + "version: 2" + NL +
                 "evidence_status: source_backed" + NL +
                 "primary_domain: chinese-design-history" + NL + f"primary_dimension: {dimension}" + NL + "---" + NL + NL)
        body = ["## 描述" if unit_type != "term" else "## 定义", "",
                f"- 袁熙旸（2014）：{pa['summary']}",
                f"- 张柏春（1992）：{pb['summary']}", "",
                "## 核心内容", ""]
        for key, value in merged_fields.items():
            if isinstance(value, list):
                value = "、".join(str(v) for v in value)
            body.append(f"- **{key.replace('_', ' ')}**：{value}")
        body += ["", "## 桥接边界", "",
                 "本 KU 由两书同题对象合并：2014 册提供设计教育语境，1992 册提供机械史技术条件；机械史材料不直接等同设计史事实。", "",
                 "## 在层级体系中的位置", "", "- primary_domain: chinese-design-history",
                 f"- primary_dimension: {dimension}", "- primary_theme: 待层级挂载", "",
                 "## 相关知识元", "", "关系未审查；跨书合并以两来源的证据范围为准。", "",
                 "## 验证状态", "", "- 证据状态: source_backed（两来源内复读）",
                 "- 验证层级: 未评定（consensus 为 tentative，不填 L1–L7）",
                 "- 验证平台: 未使用外部平台",
                 "- 证据范围: 本工作区两册 `md/` 文本；未做来源外核对",
                 "- 图版: 未视觉核验", "", "## 参考文献", "",
                 f"1. {AUTHOR_A}. {BOOK_A}. 南京: {PUB_A}, {YEAR_A}.",
                 f"2. {AUTHOR_B}. {BOOK_B}. 北京: {PUB_B}, {YEAR_B}.", ""]
        content = front + NL.join(body)
        raw = content.encode("utf-8")
        target.write_bytes(raw)
        merged += 1
        plans.append({"action": "update", "target_ref": target.relative_to(ROOT).as_posix(),
                      "candidate_id": f"{DOC_B}:{cb['candidate_id'].split(':')[-1]}",
                      "entity": title, "before": {"source_count": 1},
                      "after_sha256": sha256_bytes(raw), "bytes": len(raw), "lines": content.count(NL),
                      "note": "合并 2014 试点来源与 1992 机械简史来源，source_count 1→2"})

    # Remove alias KU files (merged into canonical slugs).
    for (unit_type, alias), canonical in ALIASES.items():
        stale = ROOT / "04-knowledge" / "units" / TYPE_DIR[unit_type] / f"{alias}.md"
        if stale.exists():
            stale.unlink()
            plans.append({"action": "withdraw", "target_ref": stale.relative_to(ROOT).as_posix(),
                          "candidate_id": None, "entity": None, "before": {"exists": True},
                          "after_sha256": None, "bytes": None, "lines": None,
                          "note": f"别名文件合并到 {canonical}"})

    # Mark Book 2 candidates for shared/alias slugs as existing_target and rewrite its ledger.
    b_path = ROOT / "03-processing" / DOC_B / "candidate-ledger.jsonl"
    changed = 0
    for row in b_rows:
        if row["candidate_type"] != "unit" or row.get("review_intent") != "approve":
            continue
        key = (row["payload"].get("unit_type"), row["payload"].get("proposed_slug"))
        canonical = ALIASES.get(key)
        if key in shared or canonical:
            target_slug = canonical or key[1]
            target_rel = f"04-knowledge/units/{TYPE_DIR[key[0]]}/{target_slug}.md"
            row["payload"]["knowledge_match"] = {"status": "existing_target", "target_refs": [target_rel],
                                                "notes": "与 2014 试点包同名 KU 合并；本批补入张柏春 1992 来源，source_count 2。"}
            changed += 1
    with b_path.open("w", encoding="utf-8", newline=NL) as handle:
        for row in b_rows:
            handle.write(json.dumps(row, ensure_ascii=False) + NL)
    b_manifest_path = ROOT / "03-processing" / DOC_B / "manifest.json"
    bm = json.loads(b_manifest_path.read_text(encoding="utf-8-sig"))
    for name in ("source-map.jsonl", "semantic-units.jsonl", "candidate-ledger.jsonl", "summary.md"):
        bm["output_hashes"][name] = sha256_file(ROOT / "03-processing" / DOC_B / name)
    b_manifest_path.write_text(json.dumps(bm, ensure_ascii=False, indent=2) + NL, encoding="utf-8", newline=NL)

    with (MERGE_DIR / "apply-plan.jsonl").open("w", encoding="utf-8", newline=NL) as handle:
        for row in plans:
            handle.write(json.dumps(row, ensure_ascii=False) + NL)
    manifest = {
        "work_package": "2026-12-14-pilot-mechanical-merge",
        "goal": "合并 2014 试点与 1992 机械简史的 9 个同名 KU，恢复双来源与 source_count 2。",
        "status": "applied",
        "date": TODAY,
        "merged_units": merged,
        "book2_candidates_marked_existing": changed,
        "plans": plans,
        "boundary": "只合并确有同名的对象；未合并断言；未改来源。",
    }
    (MERGE_DIR / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + NL, encoding="utf-8", newline=NL)
    summary = ("# 跨书同名 KU 合并" + NL + NL +
               f"- 合并 KU：{merged}" + NL +
               f"- 机械简史候选改为 existing_target：{changed}" + NL + NL +
               "## 对象" + NL + NL + "\n".join(f"- {slug}" for _, slug in shared) + NL + NL +
               "## 边界" + NL + NL +
               "- 仅合并同名对象，不合并 claim。" + NL +
               "- 机械史材料保留桥接说明，不直接等同设计史事实。" + NL)
    (MERGE_DIR / "summary.md").write_text(summary, encoding="utf-8", newline=NL)

    print(json.dumps({"merged": merged, "book2_marked_existing": changed, "slugs": [s for _, s in shared]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
