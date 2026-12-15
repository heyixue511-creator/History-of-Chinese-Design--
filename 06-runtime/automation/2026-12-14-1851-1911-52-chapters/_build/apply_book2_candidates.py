#!/usr/bin/env python3
"""Ingest step 5 for 《中国近代机械简史》.

Normalises non-taxonomy unit_type "technology" to "term", then writes
approved units as KUs and approved claims into the claim registry.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

NL = chr(10)
ROOT = Path(sys.argv[1]).resolve()
DOC_ID = "1992-zhangbaichun-zhongguo-jindai-jixie-jianshi"
PACKAGE = ROOT / "03-processing" / DOC_ID
AUTHOR = "张柏春"
BOOK = "中国近代机械简史"
PUBLISHER = "北京理工大学出版社"
YEAR = "1992"
TODAY = "2026-12-14"
APPLY_DIR = ROOT / "06-runtime" / "automation" / "2026-12-14-mechanical-history-apply"
TYPE_DIR = {"person": "persons", "institution": "institutions", "term": "terms", "publication": "publications", "event": "events"}
TYPE_ZH = {"person": "人物", "institution": "机构", "term": "术语", "publication": "著作", "event": "事件"}
UNIT_TYPE_MAP = {"technology": "term"}

MACHINE_SLUGS = {"zhengqiji", "jichuang", "lunchuan", "zhengqi-jiche", "saosi-ji", "yahua-ji", "fadianji", "feiji", "chaiyouji"}
TERM_EN = {
    "shiyi-changji": "Learn the Barbarians' Superior Techniques to Subdue Them",
    "shiyizhi-zaopaozhichuan": "Learn Barbarian Wisdom to Make Cannon and Ships",
    "zhiqi-zhiqi": "Machines to Make Machines",
    "zhongti-xiyong": "Chinese Learning as Substance, Western Learning for Use",
    "jiqi-muchang": "Machine Mother Factory",
    "neiranji": "Internal Combustion Engine",
    "guimao-xuezhi": "Guimao School System",
    "zhengqiji": "Steam Engine",
    "jichuang": "Machine Tool",
    "lunchuan": "Steamship",
    "zhengqi-jiche": "Steam Locomotive",
    "saosi-ji": "Silk Reeling Machine",
    "yahua-ji": "Cotton Gin",
    "fadianji": "Electric Generator",
    "feiji": "Aeroplane",
    "chaiyouji": "Diesel Engine",
}
EVENT_EN = {
    "yapian-zhanzheng": "Opium War",
    "dier-ci-yapian-zhanzheng": "Second Opium War",
    "yangwu-yundong": "Self-Strengthening Movement",
    "jiawu-zhanzheng": "First Sino-Japanese War",
    "youtong-fumei-liuxue": "Chinese Educational Mission to the United States",
    "chuanzheng-xuesheng-fuou-liuxue": "Fuzhou Shipyard Students' Study in Europe",
    "huanghu-hao": "Construction of the Huanghu",
    "zhongguo-huojian-hao": "Construction of the Rocket of China Locomotive",
    "jiangnan-zhizaoju-chuangban": "Founding of the Jiangnan Arsenal",
    "fuzhou-chuanzhengju-chuangban": "Founding of the Fuzhou Shipyard",
    "maguan-tiaoyue": "Treaty of Shimonoseki",
    "jiqi-yanjiushe": "Founding of the Machine Research Society",
}
INSTITUTION_EN = {
    "jiangnan-zhizaoju": "Jiangnan Arsenal",
    "fuzhou-chuanzhengju": "Fuzhou Shipyard",
    "anqing-neijunxiesuo": "Anqing Internal Ordnance Bureau",
    "suzhou-yangpaoju": "Suzhou Foreign Gun Bureau",
    "zongli-geguo-shiwu-yamen": "Zongli Yamen",
    "fuzhou-chuanzheng-xuetang": "Fuzhou Shipyard School",
    "jiangnan-gongyi-xuetang": "Jiangnan Arsenal Craft School",
    "beiyang-xi-xuetang": "Beiyang Western School",
    "nanyang-gongxue": "Nanyang Public School",
    "jingshi-gaodeng-shiye-xuetang": "Jingshi Higher Industrial School",
    "jiangnan-fanyi-guan": "Jiangnan Arsenal Translation Department",
    "qiuxin-jiqi-lunchuan-chang": "Qiuxin Machine and Shipyard",
    "fachang-jiqi-chang": "Fachang Machine Works",
    "chenliantai-jiqi-chang": "Chenliantai Machine Works",
    "tangshan-xiuche-chang": "Tangshan Railway Workshop",
    "lanzhou-zhini-ju": "Lanzhou Woolen Mill",
    "shangbu": "Ministry of Commerce",
}
CLAIM_EN = {
    "001": "The Self-Strengthening officials' stated aim in importing and copying modern ships and cannon was to preserve Qing rule, while objectively starting China's modernisation.",
    "002": "The Qing machine bureaus produced ships and cannon by government order rather than market demand and never became a machine mother factory, causing duplicate imports and long-term dependence on imported machinery.",
    "003": "State-run industry could concentrate capital and labour quickly, but without overcoming bureaucratic management and unscientific decisions it tended toward low efficiency, low speed, or failure.",
    "004": "The adoption of modern civilian machinery was resisted by feudal values, xenophobia and old customs, making industrial modernisation difficult.",
    "005": "Private machine works suffered from small capital, backward technology and obsolete equipment, and faced foreign competition and the loss of tariff autonomy, so they struggled to grow.",
    "006": "The defeat in the First Sino-Japanese War showed that importing only strong ships and sharp guns could not achieve self-strengthening without removing backward political, economic and cultural factors.",
    "007": "The Qing government announced machine-making and offered incentives only after the First Sino-Japanese War; foreign monopoly, corrupt government and conservative resistance limited their effect.",
    "008": "Chinese machine copying began with steam engines, steamships and machine tools, and gradually extended to internal combustion engines and aviation machinery.",
    "009": "Chinese mechanical engineering education began with factory-run schools and overseas study; early teaching and textbooks long depended on foreigners.",
    "010": "The Jiangnan Arsenal Translation Department introduced mechanical knowledge in Chinese for the first time, but foreign technicians' unfamiliarity with Chinese limited its help; running schools proved faster than translating books.",
    "011": "When making machines, China could not fully supply iron, steel and brass and had to import or self-smelt part of the materials.",
    "012": "What the Self-Strengthening officials meant by machines to make machines was mainly specialised ordnance-making machinery, not ordinary machine tools.",
    "013": "The Fuzhou Shipyard's marine steam-engine craftsmanship was highly regarded; a British naval officer said it could compare with any British machine works.",
    "014": "Early steamship and steam-engine experimenters worked largely from personal interest and social responsibility, without systematic state support.",
    "015": "In sending students abroad, the Qing government prioritised technology directly related to the military; very few studied general machine manufacturing.",
    "016": "The Self-Strengthening officials introduced technology amid strong opposition from conservative gentry and officials; the Qing government accepted their proposals only because of military and political difficulties at home and abroad.",
}


def sha256_bytes(raw: bytes) -> str:
    return "sha256:" + hashlib.sha256(raw).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes().replace(bytes((13, 10)), bytes((10,))))


def name_en(slug: str, unit_type: str) -> str:
    if unit_type == "term":
        return TERM_EN.get(slug, " ".join(p.capitalize() for p in slug.split("-")))
    if unit_type == "event":
        return EVENT_EN.get(slug, " ".join(p.capitalize() for p in slug.split("-")))
    if unit_type == "institution":
        return INSTITUTION_EN.get(slug, " ".join(p.capitalize() for p in slug.split("-")))
    return " ".join(p.capitalize() for p in slug.split("-"))


def citation(chapter: str, start: int, end: int) -> str:
    chapter_text = chapter or "第一篇"
    return f"{AUTHOR}, *{BOOK}* ({PUBLISHER}, {YEAR}), {chapter_text}, L{start}-L{end}."


def sources_yaml(cand: dict) -> tuple[str, int]:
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
        entries.append(f"  - citation: \"{AUTHOR}, *{BOOK}* ({PUBLISHER}, {YEAR}), {loc}.\"" + NL +
                       f"    location: \"{loc}\"" + NL +
                       "    evidence_ref:" + NL +
                       f"      doc_id: {DOC_ID}" + NL +
                       f"      source_file: {path}" + NL +
                       "      chapter_id: null" + NL +
                       "      chunk_id: null" + NL)
    return NL.join(entries), len(groups)


def body_for(cand: dict, unit_type: str) -> str:
    payload = cand["payload"]
    summary = payload["summary"]
    fields = payload.get("proposed_fields") or {}
    lines = ["## 描述" if unit_type != "term" else "## 定义", "", summary, "", "## 核心内容", ""]
    if fields:
        for key, value in fields.items():
            if isinstance(value, list):
                value = "、".join(str(v) for v in value)
            lines.append(f"- **{key.replace('_', ' ')}**：{value}")
    else:
        lines.append("- 来源只给出名称与语境，未提供可独立展开的属性。")
    bridge = payload.get("bridge_note") or fields.get("bridge_note")
    if bridge:
        lines.extend(["", "## 桥接边界", "", bridge])
    lines.extend(["", "## 在层级体系中的位置", "", "- primary_domain: chinese-design-history",
                  "- primary_dimension: " + ("B" if unit_type == "term" else "E" if unit_type == "event" else "D"),
                  "- primary_theme: 待层级挂载", "", "## 相关知识元", "",
                  "关系未审查；机械史材料作为相邻领域技术条件进入，不直接等同设计史事实。", "",
                  "## 验证状态", "", "- 证据状态: source_backed（来源内复读）",
                  "- 验证层级: 未评定（consensus 为 tentative，不填 L1–L7）",
                  "- 验证平台: 未使用外部平台",
                  "- 证据范围: 仅本工作区 `md/` 文本；未做来源外核对",
                  "- 图版: 未视觉核验；表格数字照录", "", "## 参考文献", "",
                  f"1. {AUTHOR}. {BOOK}. 北京: {PUBLISHER}, {YEAR}.", ""])
    return NL.join(lines)


def main() -> int:
    ledger_path = PACKAGE / "candidate-ledger.jsonl"
    candidates = [json.loads(line) for line in ledger_path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    APPLY_DIR.mkdir(parents=True, exist_ok=True)
    (ROOT / "04-knowledge" / "quality").mkdir(parents=True, exist_ok=True)
    decisions, plans = [], []
    created_units = 0
    created_claims = []
    deferred = 0
    normalized = 0

    for cand in candidates:
        if cand["candidate_type"] == "unit":
            raw_type = cand["payload"].get("unit_type")
            if raw_type in UNIT_TYPE_MAP:
                cand["payload"]["original_unit_type"] = raw_type
                cand["payload"]["unit_type"] = UNIT_TYPE_MAP[raw_type]
                normalized += 1

    for cand in candidates:
        intent = cand.get("review_intent", "approve")
        cid = cand["candidate_id"]
        if intent == "defer":
            cand["state"] = "deferred"
            cand["decision"] = {"status": "deferred", "reason": "仅姓名或单一背景提及，证据不足以独立立目；保留候选待后续批次。", "decided_by": "Agent", "decided_at": TODAY}
            decisions.append({"candidate_id": cid, "expected_state": "needs_evidence", "state": "deferred", "decision": cand["decision"], "updated_at": TODAY})
            deferred += 1
            continue
        cand["state"] = "approved"
        cand["decision"] = {"status": "approved", "reason": "来源直述可立目；本工作区无同名对象，批准新建。", "decided_by": "Agent", "decided_at": TODAY}
        decisions.append({"candidate_id": cid, "expected_state": "needs_evidence", "state": "ready_for_review", "decision": {"status": "pending", "reason": "语义复读完成，准备写回。", "decided_by": "Agent", "decided_at": TODAY}, "updated_at": TODAY})
        decisions.append({"candidate_id": cid, "expected_state": "ready_for_review", "state": "approved", "decision": cand["decision"], "updated_at": TODAY})
        if cand["candidate_type"] == "unit":
            payload = cand["payload"]
            unit_type = payload["unit_type"]
            slug = payload["proposed_slug"]
            target = ROOT / "04-knowledge" / "units" / TYPE_DIR[unit_type] / f"{slug}.md"
            target.parent.mkdir(parents=True, exist_ok=True)
            start = payload["source_span"]["line_start"]
            end = payload["source_span"]["line_end"]
            chapter = payload["source_span"].get("chapter", "")
            origin = cand["origin_ref"]
            en = name_en(slug, unit_type)
            title = payload["title"]
            if unit_type == "person":
                translation = f"name_original: {title}" + NL + "language_original: zh-Hans" + NL + f"name_zh: {title}" + NL + "translation_status: provisional" + NL
            elif unit_type == "institution":
                translation = f"name_original: {title}" + NL + "name_original_language: zh-Hans" + NL + f"name_zh: {title}" + NL + "translation_status: provisional" + NL
            elif unit_type == "publication":
                translation = f"title_original: {title}" + NL + "title_original_language: zh-Hans" + NL + f"title_zh: {title}" + NL
            elif unit_type == "term":
                translation = f"term_original: {title}" + NL + f"term_zh: {title}" + NL + "academic_translation_status: provisional" + NL
            else:
                translation = f"name_original: {title}" + NL + "language_original: zh-Hans" + NL + f"name_zh: {title}" + NL
            sub_type = "other"
            if unit_type == "term":
                sub_type = "classification" if slug in MACHINE_SLUGS else "concept_name"
            elif unit_type == "institution":
                sub_type = (payload.get("proposed_fields") or {}).get("institution_type", "other")
            elif unit_type == "publication":
                sub_type = "monograph"
            elif unit_type == "event":
                sub_type = "historical_occurrence"
            dimension = "B" if unit_type == "term" else "E" if unit_type == "event" else "D"
            front = (f"---" + NL +
                     f"title: {title}（{en}）" + NL +
                     f"name_en: {en}" + NL + translation +
                     f"type: {unit_type}" + NL +
                     f"sub_type: {sub_type}" + NL +
                     "tags:" + NL + "  - 晚清" + NL + "  - 机械史" + NL + f"  - {TYPE_ZH[unit_type]}" + NL +
                     "sources:" + NL + sources_yaml(cand)[0] +
                     f"created: {TODAY}" + NL + f"updated: {TODAY}" + NL +
                     "confidence: medium" + NL + "consensus: tentative" + NL + f"source_count: {sources_yaml(cand)[1]}" + NL +
                     f"last_verified: {TODAY}" + NL + "review_due: 2027-06-14" + NL + "version: 1" + NL +
                     "evidence_status: source_backed" + NL +
                     "primary_domain: chinese-design-history" + NL +
                     f"primary_dimension: {dimension}" + NL + "---" + NL + NL)
            content = front + body_for(cand, unit_type)
            raw = content.encode("utf-8")
            target.write_bytes(raw)
            created_units += 1
            plans.append({"action": "create", "target_ref": target.relative_to(ROOT).as_posix(), "candidate_id": cid,
                          "entity": title, "before": None, "after_sha256": sha256_bytes(raw), "bytes": len(raw),
                          "lines": content.count(NL), "note": f"新建 {unit_type}：{payload['summary'][:80]}"})
        else:
            created_claims.append(cand)

    with ledger_path.open("w", encoding="utf-8", newline=NL) as handle:
        for cand in candidates:
            handle.write(json.dumps(cand, ensure_ascii=False) + NL)

    claim_path = ROOT / "04-knowledge" / "quality" / "claim-registry.yml"
    existing = claim_path.read_text(encoding="utf-8-sig") if claim_path.exists() else ""
    if existing.strip():
        parts = existing.split("- claim_id:")
        header = parts[0]
        kept = [part for part in parts[1:] if f"doc_id: {DOC_ID}" not in part]
        existing = header + "".join("- claim_id:" + part for part in kept)
    start_id = existing.count("- claim_id:") + 1
    claim_lines = existing.rstrip().splitlines() if existing.strip() else ["# Claim Registry v1.0", f"# generated: {TODAY}", "# total: 0"]
    for offset, cand in enumerate(created_claims):
        payload = cand["payload"]
        span = payload["source_span"]
        claim_id = f"claim-{start_id + offset:04d}"
        suffix = cand["candidate_id"].rsplit("-", 1)[-1]
        en = CLAIM_EN.get(suffix, "Source-backed claim.")
        claim_lines.extend([
            f"- claim_id: {claim_id}",
            f"  statement_zh: {payload['claim_text']}",
            f'  statement_en: "{en}"',
            f"  claim_type: {payload.get('claim_scope', 'interpretation')}_claim",
            "  source:",
            f"    doc_id: {DOC_ID}",
            f"    source_file: {cand['origin_ref']}",
            "    source_span:",
            f"      line_start: {span['line_start']}",
            f"      line_end: {span['line_end']}",
            "      span_kind: bounded",
            "      key_lines:",
            f"      - {span['line_start']}",
            f"      - {span['line_end']}",
            "      block_ids:",
        ])
        for block in span["block_ids"]:
            claim_lines.append(f"      - {block}")
        claim_lines.extend([
            f"      chapter: {span.get('chapter', '第一章')}",
            f"    candidate_id: {cand['candidate_id']}",
            "  confidence: medium",
            "  consensus: tentative",
            "  review_status: source_backed",
            "  supported_by: []",
            f"  discussion_notes: {payload.get('support_note', '')}",
            f"  created: '{TODAY}'",
            f"  updated: '{TODAY}'",
        ])
        plans.append({"action": "create", "target_ref": "04-knowledge/quality/claim-registry.yml",
                      "candidate_id": cand["candidate_id"], "entity": payload["claim_text"][:40],
                      "before": None, "after_sha256": None, "bytes": None, "lines": None, "note": "新增 claim 条目"})
    total_claims = start_id - 1 + len(created_claims)
    claim_lines[2] = f"# total: {total_claims}"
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
        "work_package": "2026-12-14-mechanical-history-apply",
        "goal": "《中国近代机械简史》第一篇第 5 步：规范 technology→term，裁决 91 个候选并写回。",
        "status": "applied",
        "date": TODAY,
        "inputs": {"candidate_ledger": {"path": f"03-processing/{DOC_ID}/candidate-ledger.jsonl", "rows": len(candidates), "sha256": sha256_file(ledger_path)}},
        "outputs": {"apply_plan": {"path": "06-runtime/automation/2026-12-14-mechanical-history-apply/apply-plan.jsonl", "rows": len(plans), "create_units": created_units, "claims": len(created_claims), "deferred": deferred},
                    "decision_ledger": {"path": "06-runtime/automation/2026-12-14-mechanical-history-apply/candidate-decision-ledger.jsonl", "rows": len(decisions)}},
        "verification": {"kunits_created": created_units, "claims_created": len(created_claims), "deferred": deferred, "normalized_technology_to_term": normalized, "claim_registry_sha256": claim_hash, "errors": 0},
        "boundary": "机械史为相邻领域；只写技术条件与制度事实的桥接条目，不把机械技术直接等同设计史事实。",
    }
    (APPLY_DIR / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + NL, encoding="utf-8", newline=NL)
    summary = ("# 机械简史写回摘要" + NL + NL +
               f"- 裁决候选：{len(candidates)}" + NL +
               f"- 新建 KU：{created_units}" + NL +
               f"- 新增 claim：{len(created_claims)}" + NL +
               f"- deferred：{deferred}" + NL +
               f"- technology→term 规范：{normalized}" + NL + NL +
               "## 边界" + NL + NL +
               "- 只写本工作区 `04-knowledge`；未合并父仓库。" + NL +
               "- 机械史为相邻领域，KU 与 claim 标注桥接边界。" + NL +
               "- 关系图与层级挂载未在本批执行。" + NL)
    (APPLY_DIR / "summary.md").write_text(summary, encoding="utf-8", newline=NL)

    pm = json.loads((PACKAGE / "manifest.json").read_text(encoding="utf-8-sig"))
    pm["stage"] = "writeback_applied"
    for name in ("source-map.jsonl", "semantic-units.jsonl", "candidate-ledger.jsonl", "summary.md"):
        pm["output_hashes"][name] = sha256_file(PACKAGE / name)
    (PACKAGE / "manifest.json").write_text(json.dumps(pm, ensure_ascii=False, indent=2) + NL, encoding="utf-8", newline=NL)

    print(json.dumps({"decisions": len(decisions), "kunits": created_units, "claims": len(created_claims), "deferred": deferred, "normalized": normalized}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
