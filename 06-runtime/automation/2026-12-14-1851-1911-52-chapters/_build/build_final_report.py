#!/usr/bin/env python3
"""Build the final batch report and append processing status to source records."""
from __future__ import annotations

import json
import sys
from pathlib import Path

NL = chr(10)
ROOT = Path(sys.argv[1]).resolve()
BATCH = ROOT / "06-runtime" / "automation" / "2026-12-14-1851-1911-52-chapters"
BOOKS = [
    ("2004-gaofeng-zhongguo-shejishi", "中国设计史（高丰）"),
    ("2010-tianzibing-zhongguo-gongyi-meishushi", "中国工艺美术史（修订本）"),
    ("2009-zhaonong-zhongguo-yishu-shejishi", "中国艺术设计史（赵农）"),
    ("2016-xiayanjing-zhongguo-yishu-shejishi-upgrade", "中国艺术设计史（升级版）"),
    ("2011-lilixin-zhongguo-sheji-yishu-shilun", "中国设计艺术史论"),
    ("2009-xiayanjing-zhongguo-shejishi", "中国设计史（夏燕靖）"),
    ("1992-zhangbaichun-zhongguo-jindai-jixie-jianshi", "中国近代机械简史"),
    ("2002-chenruilin-zhongguo-xiandai-yishu-shejishi", "中国现代艺术设计史"),
    ("2008-guoenci-sujue-zhongguo-xiandai-sheji-de-dansheng", "中国现代设计的诞生"),
    ("2021-shenyu-guannian-de-yanjin", "观念的演进：中国现代设计史"),
    ("2014-yuanxuyang-zhongguo-xiandai-sheji-jiaoyu", "中国现代设计教育发展历程研究"),
    ("2006-chenruilin-20shiji-zhongguo-meishu-jiaoyu", "20世纪中国美术教育历史研究"),
    ("2021-chennan-zhongguo-hanzi-shejishi", "中国汉字设计史"),
    ("2018-zhoubo-zhongguo-xiandai-wenzi-sheji-tushi", "中国现代文字设计图史"),
    ("2017-zhoubo-wufan-liuchang-ziti-modern", "字体摩登"),
    ("2021-sunmingyuan-zhongguo-jinxiandai-pingmian-wenzi", "中国近现代平面设计和文字设计发展历程研究"),
    ("2008-linjiazhi-minguo-shangye-meishushi", "民国商业美术史（插图本）"),
    ("2014-wuyongmei-lipeide-tuxiang-yu-shangye-wenhua", "圖像與商業文化：分析中國近代廣告"),
    ("2005-ruanchunchun-huguanghua-zhongguo-jinxiandai-meishushi", "中国近现代美术史（1911—1949）"),
]


def main() -> int:
    rows = []
    totals = {"blocks": 0, "lines": 0, "approve": 0, "defer": 0, "claims": 0, "omissions": 0}
    for doc, title in BOOKS:
        pkg = ROOT / "03-processing" / doc
        mp = pkg / "manifest.json"
        if not mp.is_file():
            continue
        m = json.loads(mp.read_text(encoding="utf-8-sig"))
        cov = m.get("coverage", {})
        acc = m.get("semantic_acceptance", {})
        ledger = [json.loads(line) for line in (pkg / "candidate-ledger.jsonl").read_text(encoding="utf-8-sig").splitlines() if line.strip()]
        approve = sum(1 for r in ledger if r.get("review_intent") == "approve")
        defer = sum(1 for r in ledger if r.get("review_intent") == "defer")
        claims = sum(1 for r in ledger if r["candidate_type"] == "claim")
        omissions = acc.get("omission_count", "")
        rows.append((title, doc, m.get("status"), cov.get("source_blocks_total"), cov.get("scope_lines_total"), approve, defer, claims, acc.get("reread_status", ""), omissions))
        totals["blocks"] += cov.get("source_blocks_total", 0)
        totals["lines"] += cov.get("scope_lines_total", 0)
        totals["approve"] += approve
        totals["defer"] += defer
        totals["claims"] += claims
        totals["omissions"] += omissions if isinstance(omissions, int) else 0
        # append status to source record
        status = ROOT / "02-sources" / doc / "status-2026-12-14.md"
        if status.is_file():
            text = status.read_text(encoding="utf-8-sig")
            if "## 处理结果（2026-12-14）" not in text:
                text += (NL + "## 处理结果（2026-12-14）" + NL + NL +
                         f"- 处理包：`03-processing/{doc}/`" + NL +
                         f"- status：`{m.get('status')}`；覆盖 {cov.get('source_blocks_total')} 块 / {cov.get('scope_lines_total')} 行。" + NL +
                         f"- 候选：approve {approve}、defer {defer}；claim {claims}。" + NL +
                         f"- 语义验收：`{acc.get('reread_status', '未写入')}`，omission_count={omissions}。" + NL +
                         "- 详细边界见处理包 `manifest.json` 与 `summary.md`。" + NL)
                status.write_text(text, encoding="utf-8", newline=NL)
    audit = ROOT / "06-runtime" / "state" / "_audit_final.json"
    a = json.loads(audit.read_text(encoding="utf-8-sig")) if audit.is_file() else {}
    lines = ["# 1851—1911 中国设计史 52 章工作流复现：最终报告", "",
             "日期：2026-12-14", "",
             "## 总览", "",
             f"- 处理包：{len(rows)} 本（18 本中 1 本部分覆盖）",
             f"- 总覆盖：{totals['blocks']} 块 / {totals['lines']} 行",
             f"- 候选：approve {totals['approve']}、defer {totals['defer']}、claim {totals['claims']}",
             f"- 工作区 KU：{a.get('summary', {}).get('total_units', '')}；类型覆盖：{a.get('summary', {}).get('type_coverage', '')}",
             f"- 多来源 KU：{a.get('knowledge_maturity', {}).get('source_count_distribution', {}).get('multi_source', '')}",
             f"- claims：{a.get('claim_traceability', {}).get('total_claims', '')}",
             f"- 结构审计：{a.get('structural_health', {}).get('total', '')}/{a.get('structural_health', {}).get('max_score', '')}",
             "",
             "## 分书状态", "",
             "| 书名 | doc_id | 状态 | 块 | 行 | approve | defer | claims | 验收 | 遗漏 |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for row in rows:
        lines.append("| " + " | ".join(str(x) for x in row) + " |")
    lines += ["", "## 已知缺口", "",
              "- 《中国近现代平面设计和文字设计发展历程研究》第二章：provider 返回 HTTP 400 Content Exists Risk（deepseek-v4-flash/pro、整章/分块共 4 次），未纳入 processing_scope，未阅读、未伪造；第三–五章已完成。",
              "- 各书 omission_count 为独立复读记录的中等以上遗漏，已写入各包 `semantic_acceptance.acceptance_boundary`，不冒充闭合。",
              "- 关系图与五级层级挂载未在本批执行：explicit_relations 0，hierarchy v0.1；这是后续 growth 阶段任务。",
              "- 全库 source_count 已按 citation 条数重算；多来源 KU 360 个。",
              "- 仍有两组同名不同型 KU（泥人张 institution/term、《万象》 work/publication），保留待层级/关系裁决。",
              "- 图版、书影、广告图均未视觉核验；所有判断仅据图注与正文。",
              "", "## 目录", "",
              f"- 工作区：`{ROOT.as_posix()}`",
              f"- 批次工作包：`06-runtime/automation/2026-12-14-1851-1911-52-chapters/`",
              f"- 处理包：`03-processing/<doc-id>/`",
              f"- 来源登记：`02-sources/<doc-id>/`",
              f"- 知识库：`04-knowledge/`",
              ""]
    (BATCH / "FINAL-REPORT.md").write_text(NL.join(lines) + NL, encoding="utf-8", newline=NL)
    print(json.dumps({"books": len(rows), **totals}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
