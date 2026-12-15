# 1851—1911 中国设计史 52 章工作流复现：最终报告

日期：2026-12-14

## 总览

- 处理包：18 本，全部 `completed`；第二章 508/509 行，1 行 provider blocked
- 总覆盖：3453 块 / 24218 行
- 候选：approve 2830、defer 668、claim 579
- 工作区 KU：1668；类型覆盖：8/8
- 多来源 KU：384
- claims：543
- 结构审计：126/130

## 分书状态

| 书名 | doc_id | 状态 | 块 | 行 | approve | defer | claims | 验收 | 遗漏 |
|---|---|---|---|---|---|---|---|---|---|
| 中国设计史（高丰） | 2004-gaofeng-zhongguo-shejishi | completed | 136 | 378 | 148 | 34 | 24 | accepted_with_findings | 18 |
| 中国工艺美术史（修订本） | 2010-tianzibing-zhongguo-gongyi-meishushi | completed | 156 | 320 | 94 | 90 | 29 | accepted_with_findings | 20 |
| 中国艺术设计史（赵农） | 2009-zhaonong-zhongguo-yishu-shejishi | completed | 108 | 1883 | 262 | 6 | 23 | accepted_with_findings | 33 |
| 中国艺术设计史（升级版） | 2016-xiayanjing-zhongguo-yishu-shejishi-upgrade | completed | 319 | 1015 | 209 | 25 | 18 | accepted_with_findings | 19 |
| 中国设计艺术史论 | 2011-lilixin-zhongguo-sheji-yishu-shilun | completed | 83 | 180 | 106 | 62 | 40 | accepted_with_findings | 4 |
| 中国近代机械简史 | 1992-zhangbaichun-zhongguo-jindai-jixie-jianshi | completed | 135 | 281 | 90 | 8 | 16 | accepted_with_findings | 0 |
| 中国现代艺术设计史 | 2002-chenruilin-zhongguo-xiandai-yishu-shejishi | completed | 597 | 1050 | 111 | 89 | 35 | accepted_with_findings | 5 |
| 中国现代设计的诞生 | 2008-guoenci-sujue-zhongguo-xiandai-sheji-de-dansheng | completed | 172 | 4295 | 325 | 4 | 53 | accepted_with_findings | 37 |
| 观念的演进：中国现代设计史 | 2021-shenyu-guannian-de-yanjin | completed | 113 | 291 | 73 | 134 | 14 | accepted_with_findings | 8 |
| 中国现代设计教育发展历程研究 | 2014-yuanxuyang-zhongguo-xiandai-sheji-jiaoyu | completed | 88 | 183 | 91 | 34 | 13 | accepted_with_findings | 0 |
| 20世纪中国美术教育历史研究 | 2006-chenruilin-20shiji-zhongguo-meishu-jiaoyu | completed | 39 | 100 | 124 | 2 | 20 | accepted_with_findings | 6 |
| 中国汉字设计史 | 2021-chennan-zhongguo-hanzi-shejishi | completed | 125 | 5230 | 202 | 31 | 61 | accepted_with_findings | 49 |
| 中国现代文字设计图史 | 2018-zhoubo-zhongguo-xiandai-wenzi-sheji-tushi | completed | 649 | 3884 | 144 | 30 | 34 | accepted_with_findings | 17 |
| 字体摩登 | 2017-zhoubo-wufan-liuchang-ziti-modern | completed | 87 | 1197 | 126 | 21 | 15 | accepted_with_findings | 8 |
| 中国近现代平面设计和文字设计发展历程研究 | 2021-sunmingyuan-zhongguo-jinxiandai-pingmian-wenzi | completed | 233 | 2281 | 299 | 40 | 77 | accepted_with_findings | 30 |
| 民国商业美术史（插图本） | 2008-linjiazhi-minguo-shangye-meishushi | completed | 192 | 461 | 111 | 43 | 41 | accepted_with_findings | 0 |
| 圖像與商業文化：分析中國近代廣告 | 2014-wuyongmei-lipeide-tuxiang-yu-shangye-wenhua | completed | 139 | 613 | 179 | 12 | 40 | accepted_with_findings | 23 |
| 中国近现代美术史（1911—1949） | 2005-ruanchunchun-huguanghua-zhongguo-jinxiandai-meishushi | completed | 82 | 576 | 136 | 3 | 26 | accepted_with_findings | 14 |

## 已知缺口

- 《中国近现代平面设计和文字设计发展历程研究》第二章：**508/509 行已分块补齐**；仅第 283 行（109 字正文）因 provider HTTP 400 Content Exists Risk 未读，已作为 `c2-blocked-283 / excluded_with_reason` 记录，未伪造。第三–五章与第二章其余部分均已完成。
- 各书 omission_count 为独立复读记录的中等以上遗漏，已写入各包 `semantic_acceptance.acceptance_boundary`，不冒充闭合。
- 关系层已建立两批：**47 条 explicit KU-KU 关系 + 47 条 inverse**，relation-index 共 2816 条（另 2769 条为 KU→Theme/Topic 层级成员关系）；relation audit 0 broken / 0 invalid / 0 missing inverse / 0 weak evidence；仍有 300 个 KU 无任何关系。
- 层级 **v0.5**：1 Domain / 5 Dimension / 14 Theme / 45 Topic，1361 KU 挂载，307 KU 未挂载。后续由 evolve-hierarchy 继续分批扩展。
- 全库 source_count 已按 citation 条数重算；多来源 KU 384 个。
- 仍有两组同名不同型 KU（泥人张 institution/term、《万象》 work/publication），保留待层级/关系裁决。
- 图版、书影、广告图均未视觉核验；所有判断仅据图注与正文。

## 目录

- 工作区：`D:/中国设计史研究/02基础书籍-minerU解析/筛选`
- 批次工作包：`06-runtime/automation/2026-12-14-1851-1911-52-chapters/`
- 处理包：`03-processing/<doc-id>/`
- 来源登记：`02-sources/<doc-id>/`
- 知识库：`04-knowledge/`

