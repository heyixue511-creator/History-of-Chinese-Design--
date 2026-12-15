#!/usr/bin/env python3
"""Create the 20-object verify pilot batch plan."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve()
OUT = ROOT / "06-runtime" / "automation" / "2026-12-14-verify-pilot"
CANDIDATES = [
    "events/yangwu-yundong.md",
    "events/jiawu-zhanzheng.md",
    "terms/guimao-xuezhi.md",
    "terms/zhongti-xiyong.md",
    "persons/zhang-zhidong.md",
    "persons/li-hongzhang.md",
    "persons/cai-yuanpei.md",
    "persons/lin-zexu.md",
    "persons/wei-yuan.md",
    "persons/shen-shou.md",
    "institutions/shangwu-yinshuguan.md",
    "institutions/dian-shizhai-yinshuju.md",
    "institutions/fujian-chuanzheng-xuetang.md",
    "institutions/liangjiang-shifan-xuetang.md",
    "publications/dianshizhai-huabao.md",
    "publications/shenbao.md",
    "terms/yuefenpai.md",
    "terms/tu-an.md",
    "works/hujing-kaicai-tu-1896.md",
    "places/jingdezhen.md",
]
targets = []
missing = []
for rel in CANDIDATES:
    path = ROOT / "04-knowledge" / "units" / rel
    if path.is_file():
        targets.append({"unit": "04-knowledge/units/" + rel})
    else:
        missing.append(rel)
OUT.mkdir(parents=True, exist_ok=True)
(OUT / "batch-plan.json").write_text(json.dumps({"targets": targets}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"targets": len(targets), "missing": missing}, ensure_ascii=False))
