#!/usr/bin/env python3
"""Move the 陈楠《中国汉字设计史》 two-chapter package from the 2018 Zhou Bo doc_id.

The files fed to the 2018 package were actually 陈楠's chapters; rehome the
artifacts to 2021-chennan and rewrite doc_id/candidate-id prefixes.
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

NL = chr(10)
ROOT = Path(sys.argv[1]).resolve()
OLD = "2018-zhoubo-zhongguo-xiandai-wenzi-sheji-tushi"
NEW = "2021-chennan-zhongguo-hanzi-shejishi"
old_dir = ROOT / "03-processing" / OLD
new_dir = ROOT / "03-processing" / NEW

moved = []
for name in ("source-map.jsonl", "semantic-units.jsonl", "candidate-ledger.jsonl", "summary.md", "manifest.json"):
    src = old_dir / name
    if not src.is_file():
        continue
    text = src.read_text(encoding="utf-8-sig")
    text = text.replace(OLD, NEW)
    (new_dir / name).write_text(text, encoding="utf-8", newline=NL)
    src.unlink()
    moved.append(name)

manifest_path = new_dir / "manifest.json"
if manifest_path.is_file():
    m = json.loads(manifest_path.read_text(encoding="utf-8-sig"))
    m["doc_id"] = NEW
    m["note"] = "本包由 2018-zhoubo 包改挂：任务误把陈楠《中国汉字设计史》第二章（上/下）写入周博包，已按来源身份迁移。"
    manifest_path.write_text(json.dumps(m, ensure_ascii=False, indent=2) + NL, encoding="utf-8")

# Rewrite the registry claim_type double suffix.
reg = ROOT / "04-knowledge" / "quality" / "claim-registry.yml"
if reg.is_file():
    text = reg.read_text(encoding="utf-8-sig")
    if "_claim_claim" in text:
        reg.write_text(text.replace("_claim_claim", "_claim"), encoding="utf-8")

print(json.dumps({"moved": moved, "from": OLD, "to": NEW}, ensure_ascii=False))
