# 置信度与证据状态审计

- 审查范围：04-knowledge/units/**/*.md
- 审查对象：1635
- 优先级：P0=0，P1=0，P2=1635，P3=0
- 状态边界：本审计未修改任何 KU 或状态字段。

## 原因分布

| 原因 | 数量 |
|---|---:|
| `isolated_from_structure_and_relation_graph` | 534 |
| `missing_verification_level` | 1627 |
| `single_source` | 1274 |
| `tentative_or_missing_consensus` | 1635 |

## 边界

- 单来源、到期或字段缺失只产生复核信号，不自动降级或晋升。
- Topic membership 是组织关系，不是新的独立证据。
- 关系图孤立性只表示对象同时缺少 relation、primary_theme 与 topic_memberships；本次识别 534 个，不等同于知识错误。
