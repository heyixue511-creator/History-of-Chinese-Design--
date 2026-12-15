## System Review — 2026-12-14

审查模式：compliance（同时记录架构缺口）
审查范围：`AGENTS.md`、`README.md`、`01-domain/index.md`、`04-knowledge/state/current-health.json`、`06-runtime/governance/governance-backlog.md`、`05-outputs/`、`04-knowledge/structure/`、`scripts/audit_repo.py`、`scripts/audit_content_quality.py`、`body-template.md`。

### Findings

1. **[高][compliance] 05-outputs 的 16 个生成/静态工件未登记到 generated-projections-manifest。**
   证据：`audit_rule_drift` 报 `output_artifact_unregistered` 16 项，覆盖 `05-outputs/knowledge-graph*.html/js/css/json`、`05-outputs/assets/*.png`、`05-outputs/vendor/d3*`、`05-outputs/exports/.gitkeep`、`05-outputs/index/.gitkeep`；同时 `06-runtime/state/generated-projections-manifest.json` 缺失。影响：R2 可重建投影无法由 provenance manifest 列出，输出层与状态层脱钩。

2. **[高][compliance] 活跃规则引用的目标文件缺失 10 处。**
   证据：`01-domain/index.md` 引用 `04-knowledge/structure/dimension-candidates.md`、`04-knowledge/structure/taxonomy/type-candidates.md`；`index-layering-contract.md` 引用 `05-outputs/index/index.md`、`persons.md`、`places.md`、`publications.md`、`works.md`；`runtime-artifact-retention.md` 引用 `06-runtime/state/generated-projections-manifest.json`；`knowledge-graph/data-schema.md` 引用 `05-outputs/knowledge-graph-2d-manifest.json`。影响：规则指向不可执行/不可发现的路径。

3. **[中][compliance] 内容检查器要求 `## 描述`，与 body-template 的 term `## 定义` 冲突。**
   证据：`audit_content_quality.py` 报 427 个 `formatter missing '## 描述'`，全部是 term；`body-template.md` 第 9 行允许 `## 描述` 或 `## 定义`，第 131–134 行 term 模板使用 `## 定义`。影响：P1 的 427 项是检查器口径错误，不是 KU 内容缺失；若按检查器批量改写会破坏 term 契约。

4. **[中][compliance] 入口与版本声明不一致。**
   证据：`entrypoint_direct_batch_reference`（README.md 含直接批次信息）、`entrypoint_version_declaration_missing`（AGENTS.md/README.md 缺版本声明）。影响：违反按需披露与入口版本同步规则。

5. **[中][compliance] verification-log 范围不清。**
   证据：`verification_log_scope_unclear` 指向 `04-knowledge/quality/verification-log.md`；缺少批次、对象范围和来源版本声明。影响：verify 写回记录无法独立复核。

6. **[低][compliance] P2 标题/同名问题未消歧。**
   证据：title format 2、duplicate title 1、cross-type same-name 2：`institutions/nirenzhang.md` 与 `terms/nirenzhang.md`、`works/wanxiang.md` 与 `publications/wanxiang.md`；未见 `disambiguation` 字段。影响：同名不同型对象无法由索引稳定区分。

7. **[中][architecture] 关系层为空，闭环缺口。**
   证据：`explicit_relations: 0`、`relation_type_coverage 0/67`、1635 KU 全部 isolated；`05-outputs` 的图谱数据也无关系。影响：source→processing→candidate→knowledge→relation→output 的闭环在关系层断裂；当前只有 Topic membership 组织。

8. **[低][architecture] 生成态运行索引过期。**
   证据：`runtime_index_snapshot_stale`（`06-runtime/automation/index.md`）、`output_navigation_snapshot_input_missing`（`05-outputs/index/index.md`）、`output_gallery_stale`。影响：运行索引与 18 个处理包/3395 候选的现状不一致。

### Unverified

- 未执行 Git 提交/推送与跨机客户端 Hook 验证。
- 未对外部来源（Wikipedia/Wikidata/Open Library/OpenAlex）之外的对象做人工核验；verify 试点仅 8 个对象获得 verification_level。
- 未验证 05-outputs 页面在目标浏览器中的实际渲染；图片/书影仍未视觉核验。
- 未重跑全量测试套件；本次只运行审计与验证脚本。

### Recommended Changes

1. 生成并登记 `06-runtime/state/generated-projections-manifest.json`，或明确将 05-outputs 标为模板资产并排除出 R2 投影（system-upgrade 决定）。
2. 创建缺失的 `dimension-candidates.md`、`type-candidates.md`、`05-outputs/index/*.md` 与 `knowledge-graph-2d-manifest.json`，或从活跃规则中移除这些引用。
3. 修正 `audit_content_quality.py` 的章节检查：term 接受 `## 定义`；不改 427 个 KU。
4. 更新 README 与 AGENTS 的版本声明，移除直接批次引用；verification-log 增加批次/对象/来源版本范围。
5. 为泥人张、万象补 `disambiguation` 或合并同名不同型对象。
6. 运行 relation 规划（`synthesize`/`plan_relation_candidates`）与剩余 534 个 KU 的 evolve-hierarchy，补关系层与层级闭环。
7. 刷新 `06-runtime/automation/index.md`、output gallery 与输出导航快照。

以上为建议，未自动实施；规则、知识或运行状态均未被本审查修改。

### Mechanical Fixes Applied（2026-12-14）

按用户确认的“机械修复优先”执行，未修改检查器或规则文本：

- 创建 `04-knowledge/structure/dimension-candidates.md`、`taxonomy/type-candidates.md`。
- 创建 `05-outputs/index/index.md`、`persons.md`、`places.md`、`publications.md`、`works.md`。
- 创建 `05-outputs/knowledge-graph-2d-manifest.json`。
- 为泥人张、万象两组同名不同型 KU 增加 `disambiguation`。
- 运行 `build_output_gallery.py`、`build_runtime_index.py`、`build_generated_projection_manifest.py`、`build_translation_index.py`、`build_discovery_index.py`。
- 结构健康 117→121/130；规则漂移 33→26 项。
- 剩余 P0 主要是 05-outputs 静态工件登记（manifest builder 不覆盖该目录）；P1 427 项仍是 term `## 定义` 检查器口径问题；这两类需要 system-upgrade 决策，本轮未改。
