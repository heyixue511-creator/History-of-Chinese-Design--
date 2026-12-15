#!/usr/bin/env python3
"""Materialize the Domain and five Dimension nodes for the pilot hierarchy."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve()
STRUCT = ROOT / "04-knowledge" / "structure"
NL = chr(10)
TODAY = "2026-12-14"

DIMS = [
    ("A", "a-shejishiguan-yu-shixue-fangfa", "设计史观与史学方法", "Design Historiography & Method", "中国设计史如何被书写、分期、命名与解释？"),
    ("B", "b-zaowu-gongyi-yu-shengchan-jishu", "造物、工艺与生产技术", "Making, Craft & Production", "设计物如何被材料、工艺、技术与生产组织塑造？"),
    ("C", "c-shijue-chuanda-yu-wenzi-sheji", "视觉传达与文字设计", "Visual Communication & Typography", "文字、印刷、广告与图形如何组织信息与视觉经验？"),
    ("D", "d-shangye-zhidu-yu-sheji-jiaoyu", "商业、制度与设计教育", "Commerce, Institutions & Design Education", "设计如何被市场、机构、教育、出版与政策组织？"),
    ("E", "e-xiandaixing-yu-kuawenhua-hudong", "现代性与跨文化互动", "Modernity & Transcultural Exchange", "中国设计如何在现代性、全球化与文化交换中形成与转型？"),
]

domain = (f"---" + NL + "title: 中国设计史" + NL + "name_en: Chinese Design History" + NL +
          "node_type: domain" + NL + "domain_slug: chinese-design-history" + NL +
          "status: pilot" + NL + f"date: {TODAY}" + NL +
          "source_basis:" + NL + "  - 1851—1911 中国设计史 52 章批次" + NL +
          "tags:" + NL + "  - 中国设计史" + NL +
          f"created: {TODAY}" + NL + f"updated: {TODAY}" + NL +
          "confidence: medium" + NL + "consensus: tentative" + NL + "source_count: 1" + NL +
          f"last_verified: {TODAY}" + NL + "review_due: 2027-06-14" + NL + "version: 1" + NL +
          "evidence_status: source_backed" + NL + "---" + NL + NL +
          "# 中国设计史" + NL + NL + "## 问题域" + NL + NL +
          "中国境内的设计实践、设计观念、设计教育、视觉传达与物质文化的历史。" + NL + NL +
          "## 边界" + NL + NL +
          "- 纯美术史、纯美学史、纯机械史只在能说明与设计实践、设计观念或设计制度的明确关系时纳入。" + NL +
          "- 相邻领域材料必须写明桥接理由，不直接当作设计史事实。" + NL)
(STRUCT / "domains" / "chinese-design-history.md").write_text(domain, encoding="utf-8", newline=NL)

for code, slug, name, en, question in DIMS:
    text = (f"---" + NL + f"title: {code} {name}" + NL + f"name_en: \"{en}\"" + NL +
            "node_type: dimension" + NL + f"dimension_code: {code}" + NL +
            "primary_domain: chinese-design-history" + NL + "status: pilot" + NL +
            f"date: {TODAY}" + NL + "source_basis:" + NL + "  - 1851—1911 中国设计史 52 章批次" + NL +
            "tags:" + NL + f"  - {code}" + NL +
            f"created: {TODAY}" + NL + f"updated: {TODAY}" + NL +
            "confidence: medium" + NL + "consensus: tentative" + NL + "source_count: 1" + NL +
            f"last_verified: {TODAY}" + NL + "review_due: 2027-06-14" + NL + "version: 1" + NL +
            "evidence_status: source_backed" + NL + "---" + NL + NL +
            f"# {code} {name}" + NL + NL + "## 核心问题" + NL + NL + question + NL + NL +
            "## 边界" + NL + NL + "- 本维度只组织能够回答核心问题的 Theme/Topic；跨维度对象用 secondary_dimensions 表达。" + NL)
    (STRUCT / "dimensions" / f"{slug}.md").write_text(text, encoding="utf-8", newline=NL)

print({"domain": 1, "dimensions": len(DIMS)})
