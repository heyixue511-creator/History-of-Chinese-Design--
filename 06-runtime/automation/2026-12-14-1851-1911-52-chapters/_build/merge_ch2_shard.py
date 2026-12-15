#!/usr/bin/env python3
"""Merge chapter-2 shards (A: 1-282, B: 284-509) plus the blocked line 283."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve()
DOC = "2021-sunmingyuan-zhongguo-jinxiandai-pingmian-wenzi"
PKG = ROOT / "03-processing" / DOC
SHARD = ROOT / "06-runtime" / "automation" / "2026-12-14-sunmingyuan-ch2-ingest"
CH2 = "md/《中国近现代平面设计和文字设计发展历程研究》_第二章 一八〇五年至一九一二年：近现代印刷技术的引入与普及.md"
NL = chr(10)


def sha(path: Path) -> str:
    return "sha256:" + hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]


def write_jsonl(path: Path, rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8", newline=NL) as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + NL)


def main() -> int:
    sm = read_jsonl(PKG / "source-map.jsonl")
    su = read_jsonl(PKG / "semantic-units.jsonl")
    cl = read_jsonl(PKG / "candidate-ledger.jsonl")
    shard_sm = read_jsonl(SHARD / "source-map-ch2a.jsonl") + read_jsonl(SHARD / "source-map-ch2b.jsonl")
    shard_su = read_jsonl(SHARD / "semantic-units-ch2a.jsonl") + read_jsonl(SHARD / "semantic-units-ch2b.jsonl")
    shard_cl = read_jsonl(SHARD / "candidate-ledger-ch2a.jsonl") + read_jsonl(SHARD / "candidate-ledger-ch2b.jsonl")
    old_prefix = "2026-12-14-sunmingyuan-ch2-ingest:"
    new_prefix = DOC + ":"
    for row in shard_cl:
        row["candidate_id"] = str(row.get("candidate_id", "")).replace(old_prefix, new_prefix)
    for row in shard_sm:
        row["candidate_refs"] = [str(ref).replace(old_prefix, new_prefix) for ref in row.get("candidate_refs", [])]

    blocked = {
        "block_id": "c2-blocked-283", "source_file": CH2, "line_start": 283, "line_end": 283,
        "parallel_sources": [], "block_type": "prose", "read_status": "excluded_with_reason",
        "continuity_refs": [], "semantic_unit_refs": ["su-c2-blocked"], "candidate_refs": [],
        "no_candidate_reason": "provider content filter (HTTP 400 Content Exists Risk) blocked this line; content not read. Metadata: 109 characters, non-blank prose.",
        "notes": "Provider-blocked line; no semantic extraction. Not fabricated.",
    }
    blocked_su = {
        "semantic_unit_id": "su-c2-blocked", "source_block_refs": ["c2-blocked-283"],
        "semantic_type": "blocked_line",
        "summary": "第 283 行为 109 字非空正文，因 provider content filter 无法读取；本单元只记录阻断事实，不包含内容语义。",
        "continuity": {"type": "none", "reason": "单行阻断。"},
        "loss_notes": ["content unavailable due to provider 400"], "uncertainty": ["not read"],
    }
    shard_sm.append(blocked)
    shard_su.append(blocked_su)

    for existing, added, key in ((sm, shard_sm, "block_id"), (su, shard_su, "semantic_unit_id"), (cl, shard_cl, "candidate_id")):
        if {r[key] for r in existing} & {r[key] for r in added}:
            raise SystemExit(f"duplicate {key} between existing package and shard")
    sm.extend(shard_sm)
    su.extend(shard_su)
    cl.extend(shard_cl)
    write_jsonl(PKG / "source-map.jsonl", sm)
    write_jsonl(PKG / "semantic-units.jsonl", su)
    write_jsonl(PKG / "candidate-ledger.jsonl", cl)

    manifest = json.loads((PKG / "manifest.json").read_text(encoding="utf-8-sig"))
    if CH2 not in {a["path"] for a in manifest["source_assets"]}:
        manifest["source_assets"].append({"path": CH2, "sha256": sha(ROOT / CH2), "role": "primary_text_chapter", "language": "zh-Hans"})
    scope = manifest["processing_scope"]["assets"]
    if CH2 not in scope:
        scope.append(CH2)
    payload = {"fingerprint_mode": "text_crlf_to_lf_v1",
               "source_assets": [{"path": a["path"], "sha256": a["sha256"]} for a in sorted(manifest["source_assets"], key=lambda x: x["path"])]}
    manifest["input_fingerprint"] = "sha256:" + hashlib.sha256(json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()

    from collections import defaultdict
    spans = defaultdict(list)
    for row in sm:
        spans[row["source_file"]].append((row["line_start"], row["line_end"]))
    def covered(asset: str) -> tuple[int, int]:
        lines = len((ROOT / asset).read_text(encoding="utf-8-sig").splitlines())
        merged = []
        for start, end in sorted(spans.get(asset, [])):
            if not merged or start > merged[-1][1] + 1:
                merged.append([start, end])
            else:
                merged[-1][1] = max(merged[-1][1], end)
        return sum(e - s + 1 for s, e in merged), lines
    total_covered = total_lines = 0
    assets_reviewed = 0
    for asset in scope:
        c, n = covered(asset)
        total_covered += c
        total_lines += n
        if c == n:
            assets_reviewed += 1
    without_review = sum(1 for row in sm if not row.get("candidate_refs") and not row.get("no_candidate_reason"))
    manifest["coverage"] = {
        "source_blocks_total": len(sm), "source_blocks_reviewed": sum(1 for r in sm if r.get("read_status") in {"read", "merged", "excluded_with_reason"}),
        "unread_blocks": sum(1 for r in sm if r.get("read_status") not in {"read", "merged", "excluded_with_reason"}),
        "blocks_without_candidate_review": without_review,
        "scope_assets_total": len(scope), "scope_assets_reviewed": assets_reviewed,
        "scope_lines_total": total_lines, "scope_lines_reviewed": total_covered,
    }
    by_type = {"unit": sum(1 for r in cl if r["candidate_type"] == "unit"), "claim": sum(1 for r in cl if r["candidate_type"] == "claim")}
    manifest["candidate_counts"] = {"total": len(cl), "by_type": by_type}
    manifest["stage"] = "candidates_ready"
    manifest["status"] = "running"
    manifest["note"] = "第二章已分块补齐 508/509 行；第 283 行因 provider 400 未能读取，作为 excluded_with_reason 明确记录。"
    for name in ("source-map.jsonl", "semantic-units.jsonl", "candidate-ledger.jsonl", "summary.md"):
        manifest.setdefault("output_hashes", {})[name] = sha(PKG / name)
    (PKG / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + NL, encoding="utf-8")
    print(json.dumps({"blocks": len(sm), "units": len(su), "candidates": len(cl), "blocks_added": len(shard_sm), "candidates_added": len(shard_cl), "lines": total_lines, "covered": total_covered, "without_review": without_review, "blocked_lines": 1}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
