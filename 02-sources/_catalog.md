# 来源目录

本工作区登记 1851—1911 中国设计史批次的 18 册、52 个选定章节。书目身份以各来源目录的 `source-record.md` 为准；阅读文本为 `md/`。

**当前状态**：18 册已登记，0 册已摄入。`registered` 只表示书目身份与来源路径已确认。

| doc_id | 书名 | 著者 | 年份 | 出版社 | 本批章节 | 状态 |
|---|---|---|---|---|---|---|
| `2008-guoenci-sujue-zhongguo-xiandai-sheji-de-dansheng` | 中国现代设计的诞生 | 郭恩慈、苏珏 | 2008 | 东方出版中心 | 7 章（`md/`） | registered |
| `2002-chenruilin-zhongguo-xiandai-yishu-shejishi` | 中国现代艺术设计史 | 陈瑞林 | 2002 | 湖南科学技术出版社 | 3 章（`md/`） | registered |
| `2021-shenyu-guannian-de-yanjin` | 观念的演进：中国现代设计史 | 沈榆 | 2021 | 上海人民美术出版社 | 2 章（`md/`） | registered |
| `2014-yuanxuyang-zhongguo-xiandai-sheji-jiaoyu` | 中国现代设计教育发展历程研究 | 袁熙旸 | 2014 | 东南大学出版社 | 1 章（`md/`） | registered |
| `2021-chennan-zhongguo-hanzi-shejishi` | 中国汉字设计史 | 陈楠 | 2021 | 湖北美术出版社 | 5 章（`md/`） | registered |
| `2018-zhoubo-zhongguo-xiandai-wenzi-sheji-tushi` | 中国现代文字设计图史 | 周博 | 2018 | 北京大学出版社 | 2 章（`md/`） | registered |
| `2017-zhoubo-wufan-liuchang-ziti-modern` | 字体摩登：字体书与中国现代文字设计的再发现（1919—1955） | 周博、吴帆、刘畅 | 2017 | 中信出版集团 | 1 章（`md/`） | registered |
| `2021-sunmingyuan-zhongguo-jinxiandai-pingmian-wenzi` | 中国近现代平面设计和文字设计发展历程研究 | 孙明远 | 2021 | 厦门大学出版社 | 4 章（`md/`） | registered |
| `2008-linjiazhi-minguo-shangye-meishushi` | 民国商业美术史（插图本） | 林家治 | 2008 | 上海人民美术出版社 | 5 章（`md/`） | registered |
| `2014-wuyongmei-lipeide-tuxiang-yu-shangye-wenhua` | 圖像與商業文化：分析中國近代廣告 | 吳詠梅、李培德 | 2014 | 香港大學出版社 | 4 章（`md/`） | registered |
| `2006-chenruilin-20shiji-zhongguo-meishu-jiaoyu` | 20世纪中国美术教育历史研究 | 陈瑞林 | 2006 | 清华大学出版社 | 2 章（`md/`） | registered |
| `2005-ruanchunchun-huguanghua-zhongguo-jinxiandai-meishushi` | 中国近现代美术史（1911—1949） | 阮荣春、胡光华 | 2005 | 天津人民美术出版社 | 4 章（`md/`） | registered |
| `1992-zhangbaichun-zhongguo-jindai-jixie-jianshi` | 中国近代机械简史 | 张柏春 | 1992 | 北京理工大学出版社 | 4 章（`md/`） | registered |
| `2004-gaofeng-zhongguo-shejishi` | 中国设计史 | 高丰 | 2004 | 广西美术出版社 | 1 章（`md/`） | registered |
| `2009-zhaonong-zhongguo-yishu-shejishi` | 中国艺术设计史 | 赵农 | 2009 | 高等教育出版社 | 2 章（`md/`） | registered |
| `2016-xiayanjing-zhongguo-yishu-shejishi-upgrade` | 中国艺术设计史（升级版） | 夏燕靖 | 2016 | 上海人民美术出版社 | 2 章（`md/`） | registered |
| `2011-lilixin-zhongguo-sheji-yishu-shilun` | 中国设计艺术史论 | 李立新 | 2011 | 人民出版社 | 1 章（`md/`） | registered |
| `2010-tianzibing-zhongguo-gongyi-meishushi` | 中国工艺美术史（修订本） | 田自秉 | 2010 | 东方出版中心 | 2 章（`md/`） | registered |

## 登记规则

1. `doc_id` 使用 `年份-作者拼音-书名关键词` 的 kebab-case，全库唯一。
2. 来源只追加，不改写、不删除；书目信息有误时新增更正记录。
3. 状态从 `registered` 开始，依次可进入 `ingesting`、`processed`、`verified`；任何状态都不自动等于知识成立。
