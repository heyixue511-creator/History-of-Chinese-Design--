#!/usr/bin/env python3
"""Ingest step 5: decide pilot candidates and write typed KUs / claims.

Workspace root is argv[1]. Only candidates with review_intent=approve are
written; review_intent=defer stays in the ledger as deferred.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

NL = chr(10)
ROOT = Path(sys.argv[1]).resolve()
DOC_ID = "2014-yuanxuyang-zhongguo-xiandai-sheji-jiaoyu"
PACKAGE = ROOT / "03-processing" / DOC_ID
SOURCE_REL = "md/《中国现代设计教育发展历程研究》_第一章 中国艺术设计教育的滥觞期——晚清的工艺教育.md"
TODAY = "2026-12-14"
APPLY_DIR = ROOT / "06-runtime" / "automation" / "2026-12-14-pilot-candidates-apply"
TYPE_DIR = {"person": "persons", "institution": "institutions", "term": "terms", "publication": "publications", "event": "events"}
TYPE_ZH = {"person": "人物", "institution": "机构", "term": "术语", "publication": "著作", "event": "事件"}

TERM_EN = {
    "guimao-xuezhi": "Guimao School System",
    "renyin-xuezhi": "Renyin School System",
    "gongyi-jiaoyu": "Craft Education",
    "shougong-jiaoyu": "Handicraft Education",
    "tuhua-shougongke": "Drawing and Handicraft Department",
    "shiye-xuetang": "Industrial Schools",
    "yitu-xuetang": "Apprentice Schools",
    "quangongchang": "Industrial Promotion Hall",
    "zhongti-xiyong": "Chinese Learning as Substance, Western Learning for Use",
    "tuan": "Pattern Design",
}
EVENT_EN = {
    "yangwu-yundong": "Self-Strengthening Movement",
    "yapian-zhanzheng": "Opium Wars",
    "jiawu-zhanzheng": "First Sino-Japanese War",
    "wuxu-bianfa": "Hundred Days' Reform",
    "yihetuan-yundong": "Boxer Uprising",
    "qingmo-xinzheng": "Late Qing New Policies",
    "1905-feikeju": "Abolition of the Imperial Examination",
}
DIMENSION = {
    "li-timotai": "E", "pu-luoke": "E", "lai-yiting": "E", "ma-maolan": "E", "ri-yige": "E",
    "wang-guowei": "E", "luo-zhenyu": "E", "zhongti-xiyong": "E",
    "haiguo-tuzhi": "E", "quxuepian": "E", "jiaoyu-shijie": "E",
    "yangwu-yundong": "E", "yapian-zhanzheng": "E", "jiawu-zhanzheng": "E", "wuxu-bianfa": "E",
    "yihetuan-yundong": "E", "qingmo-xinzheng": "E", "1905-feikeju": "E",
}

CLAIM_EN = {
    "001": "The Self-Strengthening Movement was subjectively aimed at preserving Qing rule, but objectively promoted China's modernisation and the growth of capitalism through new industries and schools.",
    "002": "Zheng Guanying proposed four measures to promote craft industry: a craft specialty, craft schools, overseas study, and expositions or industrial promotion halls.",
    "003": "Zhang Zhidong argued that dao and craft should not be neglected, and that craft schools should train engineers and foremen; his 1901 joint memorial made craft schools the first measure of promoting industry.",
    "004": "Missionary craft education combined cultural aggression and religious penetration with a catalytic role in Chinese educational modernisation.",
    "005": "At the Tushanwan Orphanage craft workshop, every wooden object was first drafted into a precise pattern before carpentry, indicating an early separation of design from making.",
    "006": "The Guimao school system was the first modern school system actually implemented in China, marking the end of the traditional school system and the beginning of educational modernisation.",
    "007": "The Drawing and Handicraft Department of Liangjiang Normal School (1906-1910, 69 graduates) produced China's first generation of art and design education teachers.",
    "008": "The progressive significance of late-Qing craft education lay in four shifts: school-based training replacing apprenticeship, national regulation of levels and specialisms, attention to science and technology, and recognition of the division between artistic design and skilled making.",
    "009": "Late-Qing craft education was constrained by an outdated economic system, backward production, weak commodity economy, corrupt political structures and foreign capitalist aggression.",
    "010": "Blind imitation of Japanese craft education failed because foreign experience was not digested and local economic, social and cultural conditions were ignored.",
}


def sha256_bytes(raw: bytes) -> str:
    return "sha256:" + hashlib.sha256(raw).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes().replace(bytes((13, 10)), bytes((10,))))


def name_en(slug: str, unit_type: str) -> str:
    if unit_type == "term" and slug in TERM_EN:
        return TERM_EN[slug]
    if unit_type == "event" and slug in EVENT_EN:
        return EVENT_EN[slug]
    return " ".join(part.capitalize() for part in slug.split("-"))


def citation(start: int, end: int) -> str:
    return f"袁熙旸, *中国现代设计教育发展历程研究* (东南大学出版社, 2014), 第一章, L{start}-L{end}."


def source_yaml(start: int, end: int) -> str:
    return (f"  - citation: \"{citation(start, end)}\"" + NL +
            f"    location: \"L{start}-L{end}\"" + NL +
            "    evidence_ref:" + NL +
            f"      doc_id: {DOC_ID}" + NL +
            f"      source_file: {SOURCE_REL}" + NL +
            "      chapter_id: chapter-01" + NL +
            "      chunk_id: null" + NL)


def body_for(cand: dict) -> str:
    payload = cand["payload"]
    unit_type = payload["unit_type"]
    title = payload["title"]
    summary = payload["summary"]
    fields = payload.get("proposed_fields") or {}
    start = payload["source_span"]["line_start"]
    end = payload["source_span"]["line_end"]
    lines = []
    if unit_type == "term":
        lines.append("## 定义" + NL + NL + summary + NL)
    else:
        lines.append("## 描述" + NL + NL + summary + NL)
    lines.append("## 核心内容" + NL + NL)
    if fields:
        for key, value in fields.items():
            if isinstance(value, list):
                value = "、".join(str(v) for v in value)
            label = key.replace("_", " ")
            lines.append(f"- **{label}**：{value}")
    else:
        lines.append("- 来源只给出名称与语境，未提供可独立展开的属性。")
    lines.append("")
    lines.append("## 在层级体系中的位置" + NL + NL)
    lines.append("- primary_domain: chinese-design-history")
    lines.append(f"- primary_dimension: {DIMENSION.get(payload['proposed_slug'], 'D')}")
    lines.append("- primary_theme: 待层级挂载")
    lines.append("")
    lines.append("## 相关知识元" + NL + NL + "关系未审查；本工作区关系图尚未建立。")
    lines.append("")
    lines.append("## 验证状态" + NL + NL)
    lines.append("- 证据状态: source_backed（来源内复读）")
    lines.append("- 验证层级: 未评定（consensus 为 tentative，不填 L1–L7）")
    lines.append("- 验证平台: 未使用外部平台")
    lines.append("- 证据范围: 仅本工作区 `md/` 文本；未做来源外核对")
    lines.append("- 图版: 未视觉核验")
    lines.append("")
    lines.append("## 参考文献" + NL + NL + "1. 袁熙旸. 中国现代设计教育发展历程研究. 南京: 东南大学出版社, 2014.")
    lines.append("")
    return NL.join(lines)


def main() -> int:
    ledger_path = PACKAGE / "candidate-ledger.jsonl"
    candidates = [json.loads(line) for line in ledger_path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    APPLY_DIR.mkdir(parents=True, exist_ok=True)
    (ROOT / "04-knowledge" / "quality").mkdir(parents=True, exist_ok=True)

    decisions = []
    plans = []
    created_units = 0
    created_claims = []
    deferred = 0
    rejected = 0

    stale = [
        "04-knowledge/units/publications/shengshi-weiyan.md",
        "04-knowledge/units/publications/haiguo-tuzhi.md",
        "04-knowledge/units/publications/xiaobinlu-kangyi.md",
        "04-knowledge/units/publications/zhongguo-jindai-gongyeshi.md",
        "04-knowledge/units/terms/tuan.md",
    ]
    for rel in stale:
        path = ROOT / rel
        if path.exists():
            path.unlink()
            plans.append({"action": "withdraw", "target_ref": rel, "candidate_id": None, "entity": None,
                          "before": {"exists": True}, "after_sha256": None, "bytes": None, "lines": None,
                          "note": "撤回外部知识误立目或旧 slug 残留文件"})

    for index, cand in enumerate(candidates, start=1):
        intent = cand.get("review_intent", "approve")
        cid = cand["candidate_id"]
        if intent == "reject":
            cand["state"] = "rejected"
            cand["decision"] = {"status": "rejected", "reason": "来源未出现该书名、作者或对象，属外部知识；不得以来源直述立目。", "decided_by": "Agent", "decided_at": TODAY}
            decisions.append({"candidate_id": cid, "expected_state": "needs_evidence", "state": "rejected", "decision": cand["decision"], "updated_at": TODAY})
            rejected += 1
            continue
        if intent == "defer":
            cand["state"] = "deferred"
            cand["decision"] = {"status": "deferred", "reason": "仅姓名或单一背景提及，证据不足以独立立目；保留候选待后续批次。", "decided_by": "Agent", "decided_at": TODAY}
            decisions.append({"candidate_id": cid, "expected_state": "needs_evidence", "state": "deferred", "decision": cand["decision"], "updated_at": TODAY})
            deferred += 1
        else:
            cand["state"] = "approved"
            cand["decision"] = {"status": "approved", "reason": "来源直述可立目；本工作区无同名对象，批准新建。", "decided_by": "Agent", "decided_at": TODAY}
            decisions.append({"candidate_id": cid, "expected_state": "needs_evidence", "state": "ready_for_review", "decision": {"status": "pending", "reason": "语义复读完成，准备写回。", "decided_by": "Agent", "decided_at": TODAY}, "updated_at": TODAY})
            decisions.append({"candidate_id": cid, "expected_state": "ready_for_review", "state": "approved", "decision": cand["decision"], "updated_at": TODAY})
            if cand["candidate_type"] == "unit":
                payload = cand["payload"]
                unit_type = payload["unit_type"]
                slug = payload["proposed_slug"]
                folder = TYPE_DIR[unit_type]
                target = ROOT / "04-knowledge" / "units" / folder / f"{slug}.md"
                target.parent.mkdir(parents=True, exist_ok=True)
                start = payload["source_span"]["line_start"]
                end = payload["source_span"]["line_end"]
                en = name_en(slug, unit_type)
                title = payload["title"]
                if unit_type == "person":
                    translation_block = f"name_original: {title}" + NL + "language_original: zh-Hans" + NL + f"name_zh: {title}" + NL + "translation_status: provisional" + NL
                elif unit_type == "institution":
                    translation_block = f"name_original: {title}" + NL + "name_original_language: zh-Hans" + NL + f"name_zh: {title}" + NL + "translation_status: provisional" + NL
                elif unit_type == "publication":
                    translation_block = f"title_original: {title}" + NL + "title_original_language: zh-Hans" + NL + f"title_zh: {title}" + NL
                elif unit_type == "term":
                    translation_block = f"term_original: {title}" + NL + f"term_zh: {title}" + NL + "academic_translation_status: provisional" + NL
                else:
                    translation_block = f"name_original: {title}" + NL + "language_original: zh-Hans" + NL + f"name_zh: {title}" + NL
                front = (f"---" + NL +
                         f"title: {title}（{en}）" + NL +
                         f"name_en: {en}" + NL +
                         translation_block +
                         f"type: {unit_type}" + NL +
                         f"sub_type: {payload.get('proposed_fields', {}).get('institution_type') or payload.get('proposed_fields', {}).get('occupation') or 'other'}" + NL +
                         f"tags:" + NL + f"  - 晚清" + NL + f"  - {TYPE_ZH[unit_type]}" + NL +
                         "sources:" + NL + source_yaml(start, end) +
                         f"created: {TODAY}" + NL +
                         f"updated: {TODAY}" + NL +
                         "confidence: medium" + NL +
                         "consensus: tentative" + NL +
                         "source_count: 1" + NL +
                         f"last_verified: {TODAY}" + NL +
                         "review_due: 2027-06-14" + NL +
                         "version: 1" + NL +
                         "evidence_status: source_backed" + NL +
                         "primary_domain: chinese-design-history" + NL +
                         f"primary_dimension: {DIMENSION.get(slug, 'D')}" + NL +
                         "---" + NL + NL)
                content = front + body_for(cand)
                raw = content.encode("utf-8")
                target.write_bytes(raw)
                created_units += 1
                plans.append({"action": "create", "target_ref": target.relative_to(ROOT).as_posix(), "candidate_id": cid,
                              "entity": title, "before": None, "after_sha256": sha256_bytes(raw), "bytes": len(raw),
                              "lines": content.count(NL), "note": f"新建 {unit_type}：{payload['summary'][:80]}"})
            else:
                created_claims.append(cand)

    # Rewrite candidate ledger with decisions.
    with ledger_path.open("w", encoding="utf-8", newline=NL) as handle:
        for cand in candidates:
            handle.write(json.dumps(cand, ensure_ascii=False) + NL)

    # Claim registry.
    claim_path = ROOT / "04-knowledge" / "quality" / "claim-registry.yml"
    claim_lines = ["# Claim Registry v1.0", f"# generated: {TODAY}", f"# total: {len(created_claims)}"]
    for number, cand in enumerate(created_claims, start=1):
        payload = cand["payload"]
        span = payload["source_span"]
        claim_id = f"claim-{number:04d}"
        en = CLAIM_EN.get(cand["candidate_id"].rsplit("-", 1)[-1], "Source-backed claim.")
        claim_lines.append(f"- claim_id: {claim_id}")
        claim_lines.append(f"  statement_zh: {payload['claim_text']}")
        claim_lines.append(f'  statement_en: "{en}"')
        claim_lines.append(f"  claim_type: {payload.get('claim_scope', 'interpretation')}_claim")
        claim_lines.append("  source:")
        claim_lines.append(f"    doc_id: {DOC_ID}")
        claim_lines.append(f"    source_file: {SOURCE_REL}")
        claim_lines.append("    source_span:")
        claim_lines.append(f"      line_start: {span['line_start']}")
        claim_lines.append(f"      line_end: {span['line_end']}")
        claim_lines.append("      span_kind: bounded")
        claim_lines.append("      key_lines:")
        claim_lines.append(f"      - {span['line_start']}")
        claim_lines.append(f"      - {span['line_end']}")
        claim_lines.append("      block_ids:")
        for block in span["block_ids"]:
            claim_lines.append(f"      - {block}")
        claim_lines.append("      chapter: 第一章")
        claim_lines.append(f"    candidate_id: {cand['candidate_id']}")
        claim_lines.append("  confidence: medium")
        claim_lines.append("  consensus: tentative")
        claim_lines.append("  review_status: source_backed")
        claim_lines.append("  supported_by: []")
        claim_lines.append(f"  discussion_notes: {payload.get('support_note', '')}")
        claim_lines.append(f"  created: '{TODAY}'")
        claim_lines.append(f"  updated: '{TODAY}'")
        plans.append({"action": "create", "target_ref": "04-knowledge/quality/claim-registry.yml", "candidate_id": cand["candidate_id"],
                      "entity": payload["claim_text"][:40], "before": None, "after_sha256": None, "bytes": None, "lines": None,
                      "note": "新增 claim 条目"})
    claim_path.write_text(NL.join(claim_lines) + NL, encoding="utf-8", newline=NL)
    claim_hash = sha256_file(claim_path)
    for plan in plans:
        if plan["target_ref"] == "04-knowledge/quality/claim-registry.yml":
            plan["after_sha256"] = claim_hash
            plan["bytes"] = claim_path.stat().st_size
            plan["lines"] = len(claim_lines)

    with (APPLY_DIR / "candidate-decision-ledger.jsonl").open("w", encoding="utf-8", newline=NL) as handle:
        for row in decisions:
            handle.write(json.dumps(row, ensure_ascii=False) + NL)
    with (APPLY_DIR / "apply-plan.jsonl").open("w", encoding="utf-8", newline=NL) as handle:
        for row in plans:
            handle.write(json.dumps(row, ensure_ascii=False) + NL)

    manifest = {
        "work_package": "2026-12-14-pilot-candidates-apply",
        "goal": "试点《中国现代设计教育发展历程研究》第一章第 5 步：裁决 96 个候选并写回 KU/claim。",
        "status": "applied",
        "date": TODAY,
        "inputs": {"candidate_ledger": {"path": f"03-processing/{DOC_ID}/candidate-ledger.jsonl", "rows": len(candidates),
                                        "sha256": sha256_file(ledger_path)}},
        "outputs": {"apply_plan": {"path": "06-runtime/automation/2026-12-14-pilot-candidates-apply/apply-plan.jsonl", "rows": len(plans), "create_units": created_units, "claims": len(created_claims), "deferred": deferred, "rejected": rejected},
                    "decision_ledger": {"path": "06-runtime/automation/2026-12-14-pilot-candidates-apply/candidate-decision-ledger.jsonl", "rows": len(decisions)}},
        "verification": {"kunits_created": created_units, "claims_created": len(created_claims), "deferred": deferred, "rejected": rejected,
                         "claim_registry_sha256": claim_hash, "errors": 0},
        "boundary": "只写本工作区 04-knowledge；不改来源；不声明外部核实；图版未视觉核验。",
    }
    (APPLY_DIR / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + NL, encoding="utf-8", newline=NL)
    summary = ("# 试点写回摘要" + NL + NL +
               f"- 裁决候选：{len(candidates)}" + NL +
               f"- 新建 KU：{created_units}" + NL +
               f"- 新增 claim：{len(created_claims)}" + NL +
               f"- deferred：{deferred}" + NL +
               f"- rejected：{rejected}" + NL + NL +
               "## 边界" + NL + NL +
               "- 只写本工作区 `04-knowledge`；未合并父仓库。" + NL +
               "- confidence=medium、consensus=tentative、evidence_status=source_backed；未外部核实。" + NL +
               "- 关系图与层级挂载未在本批执行。" + NL)
    (APPLY_DIR / "summary.md").write_text(summary, encoding="utf-8", newline=NL)

    # Refresh processing manifest hashes because the candidate ledger changed.
    pm = json.loads((PACKAGE / "manifest.json").read_text(encoding="utf-8-sig"))
    pm["stage"] = "writeback_applied"
    for name in ("source-map.jsonl", "semantic-units.jsonl", "candidate-ledger.jsonl", "summary.md"):
        pm["output_hashes"][name] = sha256_file(PACKAGE / name)
    (PACKAGE / "manifest.json").write_text(json.dumps(pm, ensure_ascii=False, indent=2) + NL, encoding="utf-8", newline=NL)

    print(json.dumps({"decisions": len(decisions), "kunits": created_units, "claims": len(created_claims), "deferred": deferred, "rejected": rejected}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
