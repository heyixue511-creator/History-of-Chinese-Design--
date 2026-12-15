#!/usr/bin/env python3
"""Merge guoenci part-2 duplicate KUs and rebuild block candidate refs."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

NL = chr(10)
ROOT = Path(sys.argv[1]).resolve()
DOC = "2008-guoenci-sujue-zhongguo-xiandai-sheji-de-dansheng"
PKG = ROOT / "03-processing" / DOC
UNITS = ROOT / "04-knowledge" / "units"
ALIASES = {
    ("terms", "muke-banhua"): "xinxing-muke",
    ("terms", "xianzhuangshu"): "xianzhuang",
}


def sources_block(text: str) -> str:
    start = text.find("sources:")
    end = text.find("created:", start)
    if start == -1 or end == -1:
        return ""
    return NL.join(line for line in text[start + len("sources:"):end].splitlines() if line.strip())


def main() -> int:
    merged = []
    for (folder, alias_slug), canonical_slug in ALIASES.items():
        alias = UNITS / folder / f"{alias_slug}.md"
        canonical = UNITS / folder / f"{canonical_slug}.md"
        if alias.is_file() and canonical.is_file():
            block = sources_block(alias.read_text(encoding="utf-8"))
            can_text = canonical.read_text(encoding="utf-8")
            if block and block.splitlines()[0].strip() not in can_text:
                can_text = can_text.replace("created:", block + NL + "created:", 1)
                canonical.write_text(can_text, encoding="utf-8")
            alias.unlink()
            merged.append(f"{folder}/{alias_slug} -> {folder}/{canonical_slug}")

    blocks = [json.loads(line) for line in (PKG / "source-map.jsonl").read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    rows = [json.loads(line) for line in (PKG / "candidate-ledger.jsonl").read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    by_id = {b["block_id"]: b for b in blocks}
    for row in rows:
        for block_id in row["payload"].get("source_span", {}).get("block_ids", []):
            block = by_id.get(block_id)
            if block is None:
                continue
            if row["candidate_id"] not in block["candidate_refs"]:
                block["candidate_refs"].append(row["candidate_id"])
    for block in blocks:
        if block["candidate_refs"]:
            block["no_candidate_reason"] = None
    with (PKG / "source-map.jsonl").open("w", encoding="utf-8", newline=NL) as handle:
        for block in blocks:
            handle.write(json.dumps(block, ensure_ascii=False) + NL)
    manifest_path = PKG / "manifest.json"
    m = json.loads(manifest_path.read_text(encoding="utf-8-sig"))
    raw = (PKG / "source-map.jsonl").read_bytes().replace(bytes((13, 10)), bytes((10,)))
    m.setdefault("output_hashes", {})["source-map.jsonl"] = "sha256:" + hashlib.sha256(raw).hexdigest()
    manifest_path.write_text(json.dumps(m, ensure_ascii=False, indent=2) + NL, encoding="utf-8")
    print({"merged": merged, "blocks": len(blocks)})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
