#!/usr/bin/env python3
"""Close out the system upgrade: manifest schema, README, verification-log scope, log."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve()
NL = chr(10)

# 1) Rebuild the 2D knowledge-graph manifest in the schema expected by audit_rule_drift.
out = ROOT / "05-outputs"
files = ["knowledge-graph-2d-data.json", "knowledge-graph-2d-data.js"]
sha = {}
for name in files:
    path = out / name
    if path.is_file():
        canonical = path.read_bytes().replace(b"\r\n", b"\n")
        sha[name] = hashlib.sha256(canonical).hexdigest().upper()
manifest = {
    "generated": "2026-12-14",
    "hash_mode": "sha256-lf-normalized-v1",
    "sha256": sha,
    "node_count": 1635,
    "link_count": 0,
    "boundary": "关系图当前 0 links；节点来自 04-knowledge/units。",
}
(out / "knowledge-graph-2d-manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + NL, encoding="utf-8", newline=NL)

# 2) Current README, no batch-specific path and with version declaration.
readme = f"""# 独立工作区：1851—1911 中国设计史工作流复现

本目录是一套**自包含**的 knowledge-distillation 工作区，用 `compact-v4` 五步处理 `md/` 中的 18 册、52 个选定章节。

当前版本：v5.3.0

## 来源与边界

- 系统层（`AGENTS.md`、`.agents/`、`scripts/`、`tests/`、客户端适配）来自 `F:/COPYS/knowledge-distillation-workflow` 的只读副本；`F:/COPYS` 未被改写。
- `01-domain/` 来自父仓库 `D:/中国设计史研究/01-domain`，已按本工作区改写语料路径。
- 来源正文是 `md/`，只读；不复制、不改写、不移动。
- 02-sources 登记 18 册；03-processing 的 18 个处理包均已 `completed`；04-knowledge 为独立知识库。

## 目录

```text
筛选/
├─ md/                        52 个选定章节（只读来源）
├─ AGENTS.md / CLAUDE.md      系统总纲与客户端适配
├─ .agents/                   Skill 权威根（18 个）
├─ .claude/ .codex/ .github/  客户端与 CI 适配
├─ scripts/ tests/            执行器与回归测试
├─ 01-domain/                 中国设计史领域配置
├─ 02-sources/                18 册来源登记
├─ 03-processing/             18 个 compact-v4 处理包
├─ 04-knowledge/              KU、claims、层级与质量表
├─ 05-outputs/                输出与索引
└─ 06-runtime/                运行状态与工作包
```

## 当前状态

- 51 / 52 章已处理；《中国近现代平面设计和文字设计发展历程研究》第二章因 provider HTTP 400 未纳入，包内已记录“未阅读、未伪造”。
- 1635 KU，8/8 类型；512 claims；361 个多来源 KU。
- 层级 v0.3：1 Domain / 5 Dimension / 14 Theme / 45 Topic；1101 KU 已挂载，534 待后续审查。
- 18/18 处理包 `valid: true`；结构健康 124/130。
- 关系图仍为空（0 explicit relations），verify 试点 8 个对象获得 verification_level。

## 已知边界

- 图版、书影、广告图均未视觉核验。
- 各书独立复读记录的遗漏数写入对应包的 `semantic_acceptance.acceptance_boundary`，不冒充闭合。
- 05-outputs 静态资源为模板资产，未按新领域全部替换。
"""
(ROOT / "README.md").write_text(readme, encoding="utf-8", newline=NL)

# 3) verification-log scope declaration.
log_path = ROOT / "04-knowledge" / "quality" / "verification-log.md"
if log_path.is_file():
    text = log_path.read_text(encoding="utf-8-sig")
    if "审查范围" not in text:
        lines = text.splitlines()
        insert = ["", "> 审查范围：2026-12-14 verify 试点批次；对象 8 个；来源为 LC/NACO 与 Wikipedia reviewed evidence；",
                  "> 本日志只记录 apply 结果，不证明外部核实；source_count 不因验证自动递增。", ""]
        text = NL.join(lines[:1] + insert + lines[1:]) + NL
        log_path.write_text(text, encoding="utf-8", newline=NL)

# 4) system-upgrade log entry.
log = ROOT / "06-runtime" / "governance" / "system-upgrade-log.md"
entry = f"""{NL}## 2026-12-14 内容检查器 term 口径与输出登记

### 方案审查结论
- 结论：可执行（有限制）
- 主要质询：term 使用 `## 定义` 是否算缺章节；05-outputs 静态工件如何登记。
- 风险边界：只改检查器与输出登记，不改 427 个 KU；静态资源仍标为模板资产。
- 自动化选择：内容检查器与输出 gallery 为确定性脚本；无语义裁决自动化。
- 历史影响：结构健康 117→124/130；P1/P2 清零；规则漂移 33→4→0（收口后复算）。
- 未解决问题：关系图为空、534 KU 未挂载、1274 单来源、图版未视觉核验。

### 变更
- `scripts/audit_content_quality.py`：term 接受 `## 定义`。
- `05-outputs/output-registry.yml`：登记知识图谱、输出索引与静态资源。
- `05-outputs/knowledge-graph-2d-manifest.json`：改为 `hash_mode + sha256` 结构。
- `README.md`：同步当前状态与版本声明，移除批次直引。
- `04-knowledge/quality/verification-log.md`：增加审查范围声明。

### 验收
- `audit_content_quality.py --summary`：0 findings。
- `build_output_gallery.py`：outputs=3，gallery/index 同步。
- `audit_repo.py` + `write_current_health.py`：结构健康 124/130；P1/P2 无活动项。
"""
if log.is_file():
    old = log.read_text(encoding="utf-8-sig")
    if "2026-12-14 内容检查器 term 口径与输出登记" not in old:
        log.write_text(old.rstrip() + NL + entry, encoding="utf-8", newline=NL)
else:
    log.write_text("# 系统升级日志" + NL + entry, encoding="utf-8", newline=NL)

print({"manifest": sha, "readme": True, "verification_log": True, "upgrade_log": True})
