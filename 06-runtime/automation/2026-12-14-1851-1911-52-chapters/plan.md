# 批次计划：1851—1911 中国设计史 18 本选定章节复现

- 批次号：`2026-12-14-1851-1911-52-chapters`
- 工作区根：`D:/中国设计史研究/02基础书籍-minerU解析/筛选`
- 目标：严格按 `ingest v4.3 / compact-v4` 五步处理 `md/` 的 52 个章节 Markdown。
- 范围授权：用户当次明确选择“全部 52 章（18 本）”与“筛选下完整独立工作区”。

## 一、固定步骤（每本都不跳步）

1. **Register**：`02-sources/<doc-id>/source-record.md`；记录规范化 SHA-256、行数、字节数；`source_assets` 与 `processing_scope` 分开。
2. **Read and map**：逐段阅读正文、标题、图注、表格、脚注；写 `source-map.jsonl`；行跨度并集覆盖 100%，`unread=0`。
3. **Build semantic units**：写 `semantic-units.jsonl`，每单元反查 block，记录 `loss_notes` 与 `uncertainty`。
4. **Build and decide candidates**：写 `candidate-ledger.jsonl`；每个 block 关联候选或具体 `no_candidate_reason`；每个候选检索现有 KU/claim/relation，记录 `knowledge_match`。
5. **Typed write-back and closeout**：approved 候选写回 `04-knowledge/`；`summary.md` 与 `manifest.json` 记录覆盖、候选、apply/no-delta/defer；独立 Agent 复读后写 `semantic_acceptance`。

## 二、执行顺序

| 顺序 | doc_id | 书名 | 章数 | 状态 |
|---|---|---|---|---|
| 1 | `2014-yuanxuyang-zhongguo-xiandai-sheji-jiaoyu` | 中国现代设计教育发展历程研究 | 1 | **completed**（accepted_with_findings）；78 KU + 13 claims |
| 2 | `1992-zhangbaichun-zhongguo-jindai-jixie-jianshi` | 中国近代机械简史 | 4 | **completed**（accepted_with_findings）；74 KU + 16 claims；15 个跨书同名 KU 已合并 |
| 3 | `2008-linjiazhi-minguo-shangye-meishushi` | 民国商业美术史（插图本） | 5 | **completed**（accepted_with_findings，重要遗漏 0） |
| 4 | `2021-shenyu-guannian-de-yanjin` | 观念的演进：中国现代设计史 | 2 | **completed**（accepted_with_findings，记录 8 项遗漏） |
| 5 | `2006-chenruilin-20shiji-zhongguo-meishu-jiaoyu` | 20世纪中国美术教育历史研究 | 2 | **completed**（accepted_with_findings，记录 6 项遗漏） |
| 6 | `2005-ruanchunchun-huguanghua-zhongguo-jinxiandai-meishushi` | 中国近现代美术史（1911—1949） | 4 | **completed**（accepted_with_findings，记录 14 项次要遗漏） |
| 7 | `2014-wuyongmei-lipeide-tuxiang-yu-shangye-wenhua` | 圖像與商業文化：分析中國近代廣告 | 4 | 写回完成（141 KU + 38 claims），待独立复读 |
| 8 | `2021-sunmingyuan-zhongguo-jinxiandai-pingmian-wenzi` | 中国近现代平面设计和文字设计发展历程研究 | 4 | **completed（部分）**：第三–五章写回 82 KU + 44 claims，记录 11 项遗漏；第二章 provider 400 阻断（4 次尝试，未纳入、未伪造） |
| 9 | `2002-chenruilin-zhongguo-xiandai-yishu-shejishi` | 中国现代艺术设计史 | 3 | **completed**（accepted_with_findings，记录 5 项遗漏；补入 12 条误判 claim） |
| 10 | `2021-chennan-zhongguo-hanzi-shejishi` | 中国汉字设计史 | 5 | **completed**（accepted_with_findings，记录 49 项遗漏） |
| 11 | `2018-zhoubo-zhongguo-xiandai-wenzi-sheji-tushi` | 中国现代文字设计图史 | 2 | **completed**（accepted_with_findings，记录 17 项遗漏；已合并 3 组 -upper 重复） |
| 12 | `2017-zhoubo-wufan-liuchang-ziti-modern` | 字体摩登 | 1 | 写回完成（111 KU + 15 claims，15 existing 追加），待独立复读 |
| 13 | `2008-guoenci-sujue-zhongguo-xiandai-sheji-de-dansheng` | 中国现代设计的诞生 | 7 | **completed**（accepted_with_findings，记录 37 项遗漏；已修 12 条错挂） |
| 14 | `2004-gaofeng-zhongguo-shejishi` | 中国设计史 | 1 | **completed**（accepted_with_findings，记录 18 项遗漏） |
| 15 | `2009-zhaonong-zhongguo-yishu-shejishi` | 中国艺术设计史 | 2 | **completed**（accepted_with_findings，记录 33 项遗漏；已修 3 处错挂与 2 组重复 KU） |
| 16 | `2016-xiayanjing-zhongguo-yishu-shejishi-upgrade` | 中国艺术设计史（升级版） | 2 | **completed**（accepted_with_findings，记录 19 项遗漏） |
| 17 | `2011-lilixin-zhongguo-sheji-yishu-shilun` | 中国设计艺术史论 | 1 | **completed**（accepted_with_findings，记录 4 项遗漏） |
| 18 | `2010-tianzibing-zhongguo-gongyi-meishushi` | 中国工艺美术史（修订本） | 2 | **completed**（accepted_with_findings，记录 20 项遗漏） |

## 三、校验

```powershell
python -X utf8 -B scripts/validate_processing_package.py 03-processing/<doc-id>
```

- `completed` 必须有 `semantic_acceptance`；否则保持 `running`。
- 图版未视觉核验；不把来源判断升格为定论。
- 本工作区不从父仓库 `04-knowledge` 继承知识；`knowledge_match` 只对本工作区现有 KU/claim/relation 检索。
