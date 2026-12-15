#!/usr/bin/env python3
"""Review and apply the pilot-2 relation candidates with type constraints."""
from __future__ import annotations

import hashlib
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_relation_pilot as pilot  # noqa: E402

ROOT = Path(sys.argv[1]).resolve()
UNITS = ROOT / "04-knowledge" / "units"
OUT = ROOT / "06-runtime" / "automation" / "2026-12-14-relation-pilot2"
TODAY = "2026-12-14"
NL = chr(10)

ALLOWED = {
    "authored_by": {"publication"},
    "created_by": {"institution", "work"},
    "located_at": {"institution", "place"},
    "occurred_at": {"event"},
    "influenced_by": {"person"},
}


def main() -> int:
    ledger = OUT / "candidate-ledger.jsonl"
    rows = [json.loads(line) for line in ledger.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    applied = 0
    plans = []
    for row in rows:
        payload = row["payload"]
        if payload["relation_type"] not in ALLOWED:
            row["decision"] = {"status": "rejected", "reason": "关系类型不在本批允许范围。", "decided_by": "Agent", "decided_at": TODAY}
            row["state"] = "rejected"
            continue
        if payload["source_type"] not in ALLOWED[payload["relation_type"]]:
            row["decision"] = {"status": "deferred", "reason": f"源类型 {payload['source_type']} 不适合 {payload['relation_type']}。", "decided_by": "Agent", "decided_at": TODAY}
            row["state"] = "deferred"
            continue
        source = UNITS / payload["source"]
        target = UNITS / payload["target"]
        if not source.is_file() or not target.is_file():
            row["decision"] = {"status": "deferred", "reason": "端点缺失。", "decided_by": "Agent", "decided_at": TODAY}
            row["state"] = "deferred"
            continue
        text = source.read_text(encoding="utf-8")
        rel_target = Path(os.path.relpath(target, source.parent)).as_posix()
        if f"target: {rel_target}" in text and f"relation_type: {payload['relation_type']}" in text:
            row["decision"] = {"status": "no_delta", "reason": "关系已存在。", "decided_by": "Agent", "decided_at": TODAY}
            row["state"] = "no_delta"
            continue
        before = source.read_bytes()
        after_text = pilot.append_relation(text, payload["relation_type"], rel_target, payload["target_type"],
                                           payload["note"], payload["evidence_ref"])
        after = after_text.encode("utf-8")
        source.write_bytes(after)
        applied += 1
        row["state"] = "approved"
        row["decision"] = {"status": "approved", "reason": "句式明确、端点唯一、类型匹配。", "decided_by": "Agent", "decided_at": TODAY}
        plans.append({"action": "update", "target_ref": payload["source"], "candidate_id": row["candidate_id"],
                      "relation_type": payload["relation_type"], "target": payload["target"],
                      "before_sha256": "sha256:" + hashlib.sha256(before.replace(b"\r\n", b"\n")).hexdigest(),
                      "after_sha256": "sha256:" + hashlib.sha256(after.replace(b"\r\n", b"\n")).hexdigest()})
    with ledger.open("w", encoding="utf-8", newline=NL) as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + NL)
    with (OUT / "apply-plan.jsonl").open("w", encoding="utf-8", newline=NL) as handle:
        for row in plans:
            handle.write(json.dumps(row, ensure_ascii=False) + NL)
    print(json.dumps({"applied": applied, "total": len(rows)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
