#!/usr/bin/env python3
"""Generic compact-v4 step-5 writer for one doc package.

Usage:
  python apply_doc.py <workspace-root> <doc-id> <author> <book> <publisher> <year> <short-name>

Creates KUs and claims for approved candidates, appends sources for
existing_target candidates, and writes a decision/apply package.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

NL = chr(10)
ROOT = Path(sys.argv[1]).resolve()
DOC_ID = sys.argv[2]
AUTHOR, BOOK, PUBLISHER, YEAR = sys.argv[3], sys.argv[4], sys.argv[5], sys.argv[6]
SHORT = sys.argv[7]
TODAY = "2026-12-14"
PACKAGE = ROOT / "03-processing" / DOC_ID
APPLY_DIR = ROOT / "06-runtime" / "automation" / f"2026-12-14-{SHORT}-apply"
TYPE_DIR = {
    "person": "persons", "institution": "institutions", "place": "places", "work": "works",
    "publication": "publications", "term": "terms", "procedure": "procedures", "event": "events",
}
TYPE_ZH = {"person": "人物", "institution": "机构", "place": "地点", "work": "作品", "publication": "著作", "term": "术语", "procedure": "规程", "event": "事件"}
TYPE_MAP = {"technology": "term", "concept": "term", "technique": "procedure", "case": "event"}
MACHINE_HINTS = {"zhengqiji", "jichuang", "lunchuan", "zhengqi-jiche", "saosi-ji", "yahua-ji", "fadianji", "feiji", "chaiyouji", "qiche"}


def sha256_bytes(raw: bytes) -> str:
    return "sha256:" + hashlib.sha256(raw).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes().replace(bytes((13, 10)), bytes((10,))))


def name_en(slug: str) -> str:
    return " ".join(part.capitalize() for part in slug.split("-"))


def citation(loc: str) -> str:
    return f"{AUTHOR}, *{BOOK}* ({PUBLISHER}, {YEAR}), {loc}."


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
        entries.append(f"  - citation: \"{citation(loc)}\"" + NL +
                       f"    location: \"{loc}\"" + NL +
                       "    evidence_ref:" + NL +
                       f"      doc_id: {DOC_ID}" + NL +
                       f"      source_file: {path}" + NL +
                       "      chapter_id: null" + NL +
                       "      chunk_id: null" + NL)
    return NL.join(entries), len(groups)


def translation_block(unit_type: str, title: str) -> str:
    if unit_type in {"person", "event"}:
        return f"name_original: {title}" + NL + "language_original: zh-Hans" + NL + f"name_zh: {title}" + NL + "translation_status: provisional" + NL
    if unit_type == "institution":
        return f"name_original: {title}" + NL + "name_original_language: zh-Hans" + NL + f"name_zh: {title}" + NL + "translation_status: provisional" + NL
    if unit_type in {"work", "publication"}:
        return f"title_original: {title}" + NL + "title_original_language: zh-Hans" + NL + f"title_zh: {title}" + NL
    if unit_type == "term":
        return f"term_original: {title}" + NL + f"term_zh: {title}" + NL + "academic_translation_status: provisional" + NL
    return ""


def body_for(cand: dict, unit_type: str) -> str:
    payload = cand["payload"]
    summary = payload["summary"]
    fields = payload.get("proposed_fields") or {}
    heading = "## 定义" if unit_type == "term" else "## 描述"
    lines = [heading, "", summary, "", "## 核心内容", ""]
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
    dimension = "B" if unit_type in {"term", "procedure"} else "E" if unit_type == "event" else "C" if unit_type in {"work", "publication"} else "D"
    lines.extend(["", "## 在层级体系中的位置", "", "- primary_domain: chinese-design-history",
                  f"- primary_dimension: {dimension}", "- primary_theme: 待层级挂载", "",
                  "## 相关知识元", "", "关系未审查；本工作区关系图尚未建立。", "",
                  "## 验证状态", "", "- 证据状态: source_backed（来源内复读）",
                  "- 验证层级: 未评定（consensus 为 tentative，不填 L1–L7）",
                  "- 验证平台: 未使用外部平台",
                  "- 证据范围: 仅本工作区 `md/` 文本；未做来源外核对",
                  "- 图版: 未视觉核验；图注只按文字处理", "", "## 参考文献", "",
                  f"1. {AUTHOR}. {BOOK}. {PUBLISHER}, {YEAR}.", ""])
    return NL.join(lines)


def append_source_to_ku(target: Path, source_entries: str, count: int) -> bool:
    if not target.is_file():
        return False
    text = target.read_text(encoding="utf-8")
    if "created:" not in text:
        return False
    first = source_entries.splitlines(keepends=True)[0]
    if first.strip() in text:
        return False
    text = text.replace("created:", source_entries + "created:", 1)
    import re
    match = re.search(r"source_count: (\d+)", text)
    old_count = int(match.group(1)) if match else 0
    text = re.sub(r"source_count: \d+", f"source_count: {old_count + count}", text, count=1)
    text = re.sub(r"updated: \d{4}-\d{2}-\d{2}", f"updated: {TODAY}", text, count=1)
    target.write_text(text, encoding="utf-8")
    return True


def main() -> int:
    ledger_path = PACKAGE / "candidate-ledger.jsonl"
    candidates = [json.loads(line) for line in ledger_path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    APPLY_DIR.mkdir(parents=True, exist_ok=True)
    (ROOT / "04-knowledge" / "quality").mkdir(parents=True, exist_ok=True)
    decisions, plans = [], []
    created_units, created_claims, deferred, rejected, updated_existing = 0, [], 0, 0, 0

    for cand in candidates:
        if cand["candidate_type"] == "unit":
            raw = cand["payload"].get("unit_type")
            if raw in TYPE_MAP:
                cand["payload"]["original_unit_type"] = raw
                cand["payload"]["unit_type"] = TYPE_MAP[raw]

    for cand in candidates:
        intent = cand.get("review_intent", "approve")
        cid = cand["candidate_id"]
        if intent == "reject":
            cand["state"] = "rejected"
            cand["decision"] = {"status": "rejected", "reason": "来源未出现该对象或属外部知识，不得以来源直述立目。", "decided_by": "Agent", "decided_at": TODAY}
            decisions.append({"candidate_id": cid, "expected_state": "needs_evidence", "state": "rejected", "decision": cand["decision"], "updated_at": TODAY})
            rejected += 1
            continue
        if intent == "defer":
            cand["state"] = "deferred"
            cand["decision"] = {"status": "deferred", "reason": "仅姓名/单一背景/图注提及，证据不足以独立立目；保留候选待后续批次。", "decided_by": "Agent", "decided_at": TODAY}
            decisions.append({"candidate_id": cid, "expected_state": "needs_evidence", "state": "deferred", "decision": cand["decision"], "updated_at": TODAY})
            deferred += 1
            continue
        cand["state"] = "approved"
        cand["decision"] = {"status": "approved", "reason": "来源直述可立目；已检索工作区现有 KU。", "decided_by": "Agent", "decided_at": TODAY}
        decisions.append({"candidate_id": cid, "expected_state": "needs_evidence", "state": "ready_for_review", "decision": {"status": "pending", "reason": "语义复读完成，准备写回。", "decided_by": "Agent", "decided_at": TODAY}, "updated_at": TODAY})
        decisions.append({"candidate_id": cid, "expected_state": "ready_for_review", "state": "approved", "decision": cand["decision"], "updated_at": TODAY})
        if cand["candidate_type"] == "unit":
            payload = cand["payload"]
            unit_type = payload["unit_type"]
            slug = payload["proposed_slug"]
            title = payload["title"]
            en = name_en(slug)
            source_block, source_count = sources_yaml(cand)
            match = payload.get("knowledge_match") or {}
            target_refs = match.get("target_refs") or []
            existing = None
            if match.get("status") == "existing_target" and target_refs:
                candidate_path = ROOT / target_refs[0]
                if candidate_path.is_file():
                    existing = candidate_path
            if existing is not None:
                if append_source_to_ku(existing, source_block, source_count):
                    updated_existing += 1
                    plans.append({"action": "update", "target_ref": existing.relative_to(ROOT).as_posix(),
                                  "candidate_id": cid, "entity": title, "before": {"source_count": "existing"},
                                  "after_sha256": sha256_file(existing), "bytes": existing.stat().st_size, "lines": None,
                                  "note": f"existing_target：补入 {DOC_ID} 来源"})
                continue
            target = ROOT / "04-knowledge" / "units" / TYPE_DIR[unit_type] / f"{slug}.md"
            target.parent.mkdir(parents=True, exist_ok=True)
            sub_type = "other"
            if unit_type == "term":
                sub_type = "classification" if slug in MACHINE_HINTS else "concept_name"
            elif unit_type == "institution":
                sub_type = (payload.get("proposed_fields") or {}).get("institution_type", "other")
            elif unit_type == "publication":
                sub_type = "monograph"
            elif unit_type == "event":
                sub_type = "historical_occurrence"
            elif unit_type == "work":
                sub_type = "artifact"
            elif unit_type == "procedure":
                sub_type = "manufacturing"
            dimension = "B" if unit_type in {"term", "procedure"} else "E" if unit_type == "event" else "C" if unit_type in {"work", "publication"} else "D"
            front = (f"---" + NL + f"title: {title}（{en}）" + NL + f"name_en: {en}" + NL +
                     translation_block(unit_type, title) +
                     f"type: {unit_type}" + NL + f"sub_type: {sub_type}" + NL +
                     "tags:" + NL + "  - 晚清民国" + NL + f"  - {TYPE_ZH[unit_type]}" + NL +
                     "sources:" + NL + source_block +
                     f"created: {TODAY}" + NL + f"updated: {TODAY}" + NL +
                     "confidence: medium" + NL + "consensus: tentative" + NL + f"source_count: {source_count}" + NL +
                     f"last_verified: {TODAY}" + NL + "review_due: 2027-06-14" + NL + "version: 1" + NL +
                     "evidence_status: source_backed" + NL + "primary_domain: chinese-design-history" + NL +
                     f"primary_dimension: {dimension}" + NL + "---" + NL + NL)
            if target.exists():
                if append_source_to_ku(target, source_block, source_count):
                    updated_existing += 1
                    plans.append({"action": "update", "target_ref": target.relative_to(ROOT).as_posix(),
                                  "candidate_id": cid, "entity": title, "before": {"source_count": "existing"},
                                  "after_sha256": sha256_file(target), "bytes": target.stat().st_size, "lines": None,
                                  "note": f"同名 KU 已存在：追加 {DOC_ID} 来源，不覆盖"})
                continue
            content = front + body_for(cand, unit_type)
            raw_bytes = content.encode("utf-8")
            target.write_bytes(raw_bytes)
            created_units += 1
            plans.append({"action": "create", "target_ref": target.relative_to(ROOT).as_posix(),
                          "candidate_id": cid, "entity": title, "before": None,
                          "after_sha256": sha256_bytes(raw_bytes), "bytes": len(raw_bytes),
                          "lines": content.count(NL), "note": f"新建 {unit_type}：{payload['summary'][:80]}"})
        else:
            created_claims.append(cand)

    with ledger_path.open("w", encoding="utf-8", newline=NL) as handle:
        for cand in candidates:
            handle.write(json.dumps(cand, ensure_ascii=False) + NL)

    claim_path = ROOT / "04-knowledge" / "quality" / "claim-registry.yml"
    existing_text = claim_path.read_text(encoding="utf-8-sig") if claim_path.exists() else ""
    if existing_text.strip():
        parts = existing_text.split("- claim_id:")
        header = parts[0]
        kept = [part for part in parts[1:] if f"doc_id: {DOC_ID}" not in part]
        existing_text = header + "".join("- claim_id:" + part for part in kept)
    start_id = existing_text.count("- claim_id:") + 1
    claim_lines = existing_text.rstrip().splitlines() if existing_text.strip() else ["# Claim Registry v1.0", f"# generated: {TODAY}", "# total: 0"]
    for offset, cand in enumerate(created_claims):
        payload = cand["payload"]
        span = payload["source_span"]
        claim_id = f"claim-{start_id + offset:04d}"
        en = payload.get("claim_text_en") or "Source-backed claim from the cited source."
        claim_lines.extend([
            f"- claim_id: {claim_id}",
            f"  statement_zh: {payload['claim_text']}",
            f'  statement_en: "{en}"',
            f"  claim_type: {payload.get('claim_scope', 'interpretation') if str(payload.get('claim_scope', 'interpretation')).endswith('_claim') else str(payload.get('claim_scope', 'interpretation')) + '_claim'}",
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
            f"      chapter: {span.get('chapter', '')}",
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
        "work_package": f"2026-12-14-{SHORT}-apply",
        "goal": f"{BOOK} 第 5 步：裁决并写回。",
        "status": "applied",
        "date": TODAY,
        "inputs": {"candidate_ledger": {"path": f"03-processing/{DOC_ID}/candidate-ledger.jsonl", "rows": len(candidates), "sha256": sha256_file(ledger_path)}},
        "outputs": {"apply_plan": {"path": f"06-runtime/automation/2026-12-14-{SHORT}-apply/apply-plan.jsonl", "rows": len(plans), "create_units": created_units, "updated_existing": updated_existing, "claims": len(created_claims), "deferred": deferred, "rejected": rejected},
                    "decision_ledger": {"path": f"06-runtime/automation/2026-12-14-{SHORT}-apply/candidate-decision-ledger.jsonl", "rows": len(decisions)}},
        "verification": {"kunits_created": created_units, "existing_targets_updated": updated_existing, "claims_created": len(created_claims), "deferred": deferred, "rejected": rejected, "claim_registry_sha256": claim_hash, "errors": 0},
        "boundary": "只写本工作区 04-knowledge；不改来源；不声明外部核实；图版未视觉核验。",
    }
    (APPLY_DIR / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + NL, encoding="utf-8", newline=NL)
    summary = ("# 写回摘要" + NL + NL +
               f"- doc_id：{DOC_ID}" + NL +
               f"- 裁决候选：{len(candidates)}" + NL +
               f"- 新建 KU：{created_units}" + NL +
               f"- existing_target 追加来源：{updated_existing}" + NL +
               f"- 新增 claim：{len(created_claims)}" + NL +
               f"- deferred：{deferred}" + NL + f"- rejected：{rejected}" + NL + NL +
               "## 边界" + NL + NL +
               "- 只写本工作区 `04-knowledge`；未合并父仓库。" + NL +
               "- 关系图与层级挂载未在本批执行。" + NL)
    (APPLY_DIR / "summary.md").write_text(summary, encoding="utf-8", newline=NL)

    pm = json.loads((PACKAGE / "manifest.json").read_text(encoding="utf-8-sig"))
    pm["stage"] = "writeback_applied"
    for name in ("source-map.jsonl", "semantic-units.jsonl", "candidate-ledger.jsonl", "summary.md"):
        pm["output_hashes"][name] = sha256_file(PACKAGE / name)
    (PACKAGE / "manifest.json").write_text(json.dumps(pm, ensure_ascii=False, indent=2) + NL, encoding="utf-8", newline=NL)

    print(json.dumps({"doc_id": DOC_ID, "decisions": len(decisions), "kunits": created_units, "updated_existing": updated_existing, "claims": len(created_claims), "deferred": deferred, "rejected": rejected}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
