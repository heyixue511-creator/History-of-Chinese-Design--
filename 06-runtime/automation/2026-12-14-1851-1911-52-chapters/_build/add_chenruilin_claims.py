#!/usr/bin/env python3
"""Add the 12 claims wrongly deferred as duplicates in the chenruilin 2002 package."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

NL = chr(10)
ROOT = Path(sys.argv[1]).resolve()
DOC = "2002-chenruilin-zhongguo-xiandai-yishu-shejishi"
PKG = ROOT / "03-processing" / DOC
SUFFIXES = {"005", "006", "007", "008", "016", "018", "019", "021", "026", "027", "030", "032"}
TODAY = "2026-12-14"


def main() -> int:
    ledger = PKG / "candidate-ledger.jsonl"
    rows = [json.loads(line) for line in ledger.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    reg = ROOT / "04-knowledge" / "quality" / "claim-registry.yml"
    text = reg.read_text(encoding="utf-8-sig")
    start_id = text.count("- claim_id:") + 1
    lines = text.rstrip().splitlines()
    added = 0
    for row in rows:
        suffix = row["candidate_id"].rsplit("-", 1)[-1]
        if row["candidate_type"] != "claim" or suffix not in SUFFIXES:
            continue
        payload = row["payload"]
        span = payload["source_span"]
        claim_id = f"claim-{start_id + added:04d}"
        en = payload.get("claim_text_en") or "Source-backed claim."
        lines.extend([
            f"- claim_id: {claim_id}",
            f"  statement_zh: {payload['claim_text']}",
            f'  statement_en: "{en}"',
            f"  claim_type: {payload.get('claim_scope', 'interpretation')}_claim",
            "  source:",
            f"    doc_id: {DOC}",
            f"    source_file: {row['origin_ref']}",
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
            lines.append(f"      - {block}")
        lines.extend([
            f"      chapter: {span.get('chapter', '')}",
            f"    candidate_id: {row['candidate_id']}",
            "  confidence: medium",
            "  consensus: tentative",
            "  review_status: source_backed",
            "  supported_by: []",
            f"  discussion_notes: {payload.get('support_note', '')}",
            f"  created: '{TODAY}'",
            f"  updated: '{TODAY}'",
        ])
        row["state"] = "approved"
        row["review_intent"] = "approve"
        row["decision"] = {"status": "approved", "reason": "复合检查后确认与既有 claim 非同一断言，补入 registry。", "decided_by": "Agent", "decided_at": TODAY}
        added += 1
    total = start_id - 1 + added
    lines[2] = f"# total: {total}"
    reg.write_text(NL.join(lines) + NL, encoding="utf-8", newline=NL)
    with ledger.open("w", encoding="utf-8", newline=NL) as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + NL)
    manifest_path = PKG / "manifest.json"
    m = json.loads(manifest_path.read_text(encoding="utf-8-sig"))
    raw = ledger.read_bytes().replace(bytes((13, 10)), bytes((10,)))
    m.setdefault("output_hashes", {})["candidate-ledger.jsonl"] = "sha256:" + hashlib.sha256(raw).hexdigest()
    manifest_path.write_text(json.dumps(m, ensure_ascii=False, indent=2) + NL, encoding="utf-8")
    print({"claims_added": added, "total_claims": total})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
