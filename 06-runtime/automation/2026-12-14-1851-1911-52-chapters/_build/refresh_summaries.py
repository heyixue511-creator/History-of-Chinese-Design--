#!/usr/bin/env python3
"""Rewrite processing summaries so they match the actual decision/write-back state."""
from __future__ import annotations

import json
import sys
from pathlib import Path

NL = chr(10)
ROOT = Path(sys.argv[1]).resolve()
DOCS = [
    ("2008-linjiazhi-minguo-shangye-meishushi", "民国商业美术史（插图本）", "minguo-shangye"),
    ("2021-shenyu-guannian-de-yanjin", "观念的演进：中国现代设计史", "shenyu-guanyan"),
    ("2006-chenruilin-20shiji-zhongguo-meishu-jiaoyu", "20世纪中国美术教育历史研究", "meishu-jiaoyu"),
    ("2005-ruanchunchun-huguanghua-zhongguo-jinxiandai-meishushi", "中国近现代美术史（1911—1949）", "jinxiandai-meishu"),
    ("2011-lilixin-zhongguo-sheji-yishu-shilun", "中国设计艺术史论", "lilixin-shilun"),
    ("2010-tianzibing-zhongguo-gongyi-meishushi", "中国工艺美术史（修订本）", "tianzibing-gongyi"),
    ("2014-wuyongmei-lipeide-tuxiang-yu-shangye-wenhua", "圖像與商業文化：分析中國近代廣告", "tuxiang-shangye"),
    ("2017-zhoubo-wufan-liuchang-ziti-modern", "字体摩登：字体书与中国现代文字设计的再发现（1919—1955）", "ziti-modern"),
    ("2004-gaofeng-zhongguo-shejishi", "中国设计史", "gaofeng-shejishi"),
    ("2021-chennan-zhongguo-hanzi-shejishi", "中国汉字设计史", "chennan-hanzi"),
    ("2009-zhaonong-zhongguo-yishu-shejishi", "中国艺术设计史", "zhaonong-yishu"),
    ("2018-zhoubo-zhongguo-xiandai-wenzi-sheji-tushi", "中国现代文字设计图史", "zhoubo-tushi"),
    ("2016-xiayanjing-zhongguo-yishu-shejishi-upgrade", "中国艺术设计史（升级版）", "xiayanjing-upgrade"),
    ("2002-chenruilin-zhongguo-xiandai-yishu-shejishi", "中国现代艺术设计史", "chenruilin-yishu"),
    ("2008-guoenci-sujue-zhongguo-xiandai-sheji-de-dansheng", "中国现代设计的诞生", "guoenci-dansheng"),
    ("2021-sunmingyuan-zhongguo-jinxiandai-pingmian-wenzi", "中国近现代平面设计和文字设计发展历程研究", "sunmingyuan-pingmian"),
]


def main() -> int:
    for doc_id, book, short in DOCS:
        pkg = ROOT / "03-processing" / doc_id
        manifest = json.loads((pkg / "manifest.json").read_text(encoding="utf-8-sig"))
        rows = [json.loads(line) for line in (pkg / "candidate-ledger.jsonl").read_text(encoding="utf-8-sig").splitlines() if line.strip()]
        units = [r for r in rows if r["candidate_type"] == "unit"]
        claims = [r for r in rows if r["candidate_type"] == "claim"]
        approved = sum(1 for r in rows if r.get("review_intent") == "approve")
        deferred = sum(1 for r in rows if r.get("review_intent") == "defer")
        apply_manifest_path = ROOT / "06-runtime" / "automation" / f"2026-12-14-{short}-apply" / "manifest.json"
        writeback = "未写回"
        if apply_manifest_path.is_file():
            am = json.loads(apply_manifest_path.read_text(encoding="utf-8-sig"))
            v = am.get("verification", {})
            writeback = (f"已写回：新建 KU {v.get('kunits_created', 0)}，"
                         f"existing_target 追加 {v.get('existing_targets_updated', 0)}，"
                         f"claims {v.get('claims_created', 0)}，deferred {v.get('deferred', 0)}")
        coverage = manifest.get("coverage", {})
        summary = (f"# 处理摘要（步骤 2–5）" + NL + NL +
                   f"- doc_id：`{doc_id}`" + NL +
                   f"- 书名：{book}" + NL +
                   "- profile：`compact-v4`" + NL +
                   f"- 覆盖：{coverage.get('source_blocks_reviewed')}/{coverage.get('source_blocks_total')} 块；"
                   f"{coverage.get('scope_lines_reviewed')}/{coverage.get('scope_lines_total')} 行；unread {coverage.get('unread_blocks')}。" + NL +
                   f"- 语义单元：{len({r.get('semantic_unit_id') for r in [json.loads(x) for x in (pkg / 'semantic-units.jsonl').read_text(encoding='utf-8-sig').splitlines() if x.strip()]})}" + NL +
                   f"- 候选：{len(rows)}（unit {len(units)}、claim {len(claims)}）；approve {approved}、defer {deferred}。" + NL +
                   f"- 写回：{writeback}。" + NL + NL +
                   "## 边界" + NL + NL +
                   "- 本工作区 `04-knowledge` 为独立知识库；候选匹配只针对工作区现有 KU，不继承父仓库。" + NL +
                   "- 原始章节只读，未改写；图版未视觉核验，图注只按文字处理。" + NL +
                   "- 作者评价与史实分开记录；claim 以 tentative/source_backed 写入。" + NL +
                   "- summary 于 2026-12-14 复读后重生成，取代先前“未写回/全部 pending”的过期文本。" + NL)
        (pkg / "summary.md").write_text(summary, encoding="utf-8", newline=NL)
        # refresh output hash for summary
        import hashlib
        raw = (pkg / "summary.md").read_bytes().replace(bytes((13, 10)), bytes((10,)))
        manifest.setdefault("output_hashes", {})["summary.md"] = "sha256:" + hashlib.sha256(raw).hexdigest()
        (pkg / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + NL, encoding="utf-8", newline=NL)
        print(doc_id, "summary refreshed", writeback)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
