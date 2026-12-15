# 系统升级记录

## 工作流复刻初始化

- 原工作流按字节复刻，来源及哈希见 workflow-copy-manifest.json。
- 新增空数据目录与复用说明，不复制源项目知识和历史验收结果。
- 未执行新领域语义适配，未初始化 Git，未启用或验证客户端 Hook。
- 复制与回归验证结果见交付文件夹的 validation-report.json。
- 新项目正式运行后在本文件追加其自身升级记录。

## 2026-12-14 内容检查器 term 口径与输出登记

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

### 最终验收（补记）

- 规则漂移：0；P0/P1/P2：0/0/0。
- 结构健康：124/130；content quality findings：0。
- 生成态：output-gallery、output navigation、runtime index、generated-projections-manifest 已同步。

