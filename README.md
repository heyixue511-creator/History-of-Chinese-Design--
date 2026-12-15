# 独立工作区：1851—1911 中国设计史工作流复现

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
