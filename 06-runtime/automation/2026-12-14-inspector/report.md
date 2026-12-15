# 健康检查 - 2026-12-14

## 阻断性系统缺陷

- **P0 规则漂移 33 项**：`output_artifact_unregistered` 16、`active_reference_target_missing` 10（规则文档引用的候选/生成态文件缺失）、`verification_log_scope_unclear` 1、README 直接批次引用 1、`output_gallery_stale` 1、知识图谱版本工件缺失 1、入口版本声明缺失 1、runtime 索引快照过期 1、输出导航快照输入缺失 1。
- **P1 内容章节缺失 427 个**：全部为 term KU 使用 `## 定义` 而非检查器要求的 `## 描述`；字段契约允许 term 使用定义，属检查器口径与契约差异，不是内容丢失。
- **P2 标题/同名**：title format 2、duplicate title 1、cross-type same-name 2（泥人张 institution/term、万象 work/publication）。

## 研究债务

- 1274 个 KU 只有单一来源。
- 1635 个 KU 的 consensus 仍为 tentative。
- 534 个 KU 未完成层级挂载。
- 3 个 discovery 候选仍为 needs_evidence。
- verify 试点仅 8 个对象获得 verification_level（1 个 externally_verified、7 个 partially_verified）；LC/NACO 6 条、Wikipedia 12 条、Open Library 3 条被阻断，OpenAlex 4 条 API error。

## 候选机会

- 3395 个 active discovery 候选（3391 active / 4 terminal），含 14 Theme、46 Topic、2789 unit、546 claim。
- 1635 个 KU 仍与关系图孤立；explicit_relations 0。
- 534 个未挂载 KU 是下一轮 evolve-hierarchy 的直接入口。

## 指标

- Structural health: 121/130
- Knowledge structure integrity: 53/65
- Evidence-chain integrity: 55/55
- Single-source units: 1274
- Tentative units: 1635
- Isolated units: 1635
- Candidates needing evidence: 3

## 边界

- 结构分 121/130 不代表发布就绪或语义成熟。
- 427 个“缺章节”主要是 term 的 `## 定义` 约定，不应为过门禁而批量改写。
- 研究债务与候选机会都不是已接受知识；关系图仍为空。
