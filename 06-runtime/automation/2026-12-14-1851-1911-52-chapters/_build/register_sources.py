#!/usr/bin/env python3
"""Register 18 books / 52 selected chapters inside the standalone workspace.

Usage: python register_sources.py <workspace-root>
Sources live in <workspace-root>/md/.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

NL = chr(10)
ROOT = Path(sys.argv[1]).resolve()
SOURCE_DIR = ROOT / "md"
BATCH = "2026-12-14-1851-1911-52-chapters"
BATCH_DIR = ROOT / "06-runtime" / "automation" / BATCH
FINGERPRINT_MODE = "text_crlf_to_lf_v1"

BOOKS = {
    "中国现代设计的诞生": dict(doc_id="2008-guoenci-sujue-zhongguo-xiandai-sheji-de-dansheng", author="郭恩慈、苏珏", year="2008", publisher="东方出版中心", language="zh-Hans"),
    "中国现代艺术设计史": dict(doc_id="2002-chenruilin-zhongguo-xiandai-yishu-shejishi", author="陈瑞林", year="2002", publisher="湖南科学技术出版社", language="zh-Hans"),
    "观念的演进：中国现代设计史": dict(doc_id="2021-shenyu-guannian-de-yanjin", author="沈榆", year="2021", publisher="上海人民美术出版社", language="zh-Hans"),
    "中国现代设计教育发展历程研究": dict(doc_id="2014-yuanxuyang-zhongguo-xiandai-sheji-jiaoyu", author="袁熙旸", year="2014", publisher="东南大学出版社", language="zh-Hans"),
    "中国汉字设计史": dict(doc_id="2021-chennan-zhongguo-hanzi-shejishi", author="陈楠", year="2021", publisher="湖北美术出版社", language="zh-Hans"),
    "中国现代文字设计图史": dict(doc_id="2018-zhoubo-zhongguo-xiandai-wenzi-sheji-tushi", author="周博", year="2018", publisher="北京大学出版社", language="zh-Hans"),
    "字体摩登：字体书与中国现代文字设计的再发现（1919—1955）": dict(doc_id="2017-zhoubo-wufan-liuchang-ziti-modern", author="周博、吴帆、刘畅", year="2017", publisher="中信出版集团", language="zh-Hans"),
    "中国近现代平面设计和文字设计发展历程研究": dict(doc_id="2021-sunmingyuan-zhongguo-jinxiandai-pingmian-wenzi", author="孙明远", year="2021", publisher="厦门大学出版社", language="zh-Hans"),
    "民国商业美术史（插图本）": dict(doc_id="2008-linjiazhi-minguo-shangye-meishushi", author="林家治", year="2008", publisher="上海人民美术出版社", language="zh-Hans"),
    "圖像與商業文化：分析中國近代廣告": dict(doc_id="2014-wuyongmei-lipeide-tuxiang-yu-shangye-wenhua", author="吳詠梅、李培德", year="2014", publisher="香港大學出版社", language="zh-Hant"),
    "20世纪中国美术教育历史研究": dict(doc_id="2006-chenruilin-20shiji-zhongguo-meishu-jiaoyu", author="陈瑞林", year="2006", publisher="清华大学出版社", language="zh-Hans"),
    "中国近现代美术史（1911—1949）": dict(doc_id="2005-ruanchunchun-huguanghua-zhongguo-jinxiandai-meishushi", author="阮荣春、胡光华", year="2005", publisher="天津人民美术出版社", language="zh-Hans"),
    "中国近代机械简史": dict(doc_id="1992-zhangbaichun-zhongguo-jindai-jixie-jianshi", author="张柏春", year="1992", publisher="北京理工大学出版社", language="zh-Hans"),
    "中国设计史": dict(doc_id="2004-gaofeng-zhongguo-shejishi", author="高丰", year="2004", publisher="广西美术出版社", language="zh-Hans"),
    "中国艺术设计史": dict(doc_id="2009-zhaonong-zhongguo-yishu-shejishi", author="赵农", year="2009", publisher="高等教育出版社", language="zh-Hans"),
    "中国艺术设计史（升级版）": dict(doc_id="2016-xiayanjing-zhongguo-yishu-shejishi-upgrade", author="夏燕靖", year="2016", publisher="上海人民美术出版社", language="zh-Hans"),
    "中国设计艺术史论": dict(doc_id="2011-lilixin-zhongguo-sheji-yishu-shilun", author="李立新", year="2011", publisher="人民出版社", language="zh-Hans"),
    "中国工艺美术史（修订本）": dict(doc_id="2010-tianzibing-zhongguo-gongyi-meishushi", author="田自秉", year="2010", publisher="东方出版中心", language="zh-Hans"),
}

TITLE_RE = re.compile(r"^《(.+?)》_(.+)$")


def canonical_hash(path: Path) -> str:
    raw = path.read_bytes().replace(bytes((13, 10)), bytes((10,)))
    return "sha256:" + hashlib.sha256(raw).hexdigest()


def aggregate(assets: list[dict]) -> str:
    payload = {
        "fingerprint_mode": FINGERPRINT_MODE,
        "source_assets": [{"path": a["path"], "sha256": a["sha256"]} for a in sorted(assets, key=lambda x: x["path"])],
    }
    encoded = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return "sha256:" + hashlib.sha256(encoded).hexdigest()


def main() -> int:
    groups: dict[str, list[dict]] = {}
    for path in sorted(SOURCE_DIR.glob("*.md")):
        match = TITLE_RE.match(path.name)
        if not match:
            raise SystemExit(f"unexpected filename: {path.name}")
        title, chapter = match.group(1), match.group(2)
        if title not in BOOKS:
            raise SystemExit(f"unmapped book title: {title}")
        text = path.read_text(encoding="utf-8-sig")
        groups.setdefault(title, []).append({
            "chapter": chapter,
            "file": path.name,
            "path": f"md/{path.name}",
            "lines": len(text.splitlines()),
            "bytes": path.stat().st_size,
            "sha256": canonical_hash(path),
        })

    inventory = {"batch": BATCH, "generated_by": "register_sources.py",
                 "fingerprint_mode": FINGERPRINT_MODE, "books": []}
    catalog_rows = []
    for title, meta in BOOKS.items():
        assets = groups.get(title, [])
        if not assets:
            raise SystemExit(f"no chapter files for {title}")
        assets.sort(key=lambda item: item["file"])
        entry = {"title": title, **meta, "chapter_count": len(assets), "chapters": assets,
                 "input_fingerprint": aggregate(assets)}
        inventory["books"].append(entry)

        doc_dir = ROOT / "02-sources" / meta["doc_id"]
        doc_dir.mkdir(parents=True, exist_ok=True)
        (ROOT / "03-processing" / meta["doc_id"]).mkdir(parents=True, exist_ok=True)
        table = NL.join(f"| `{a['file']}` | {a['lines']} | {a['bytes']} | `{a['sha256']}` |" for a in assets)
        record = f"""# 来源登记：{title}（{meta['author']}，{meta['year']}）

## 书目身份

- **doc_id**：`{meta['doc_id']}`
- **书名**：{title}
- **著者**：{meta['author']}
- **出版年**：{meta['year']}
- **出版社**：{meta['publisher']}
- **语言**：{meta['language']}
- **文献类型**：专著
- **登记批次**：`06-runtime/automation/{BATCH}/`
- **摄入范围**：本批仅登记并处理下列选定章节，不表示整书已摄入。

## 引用

> {meta['author']}. {title}[M]. {meta['publisher']}, {meta['year']}.

出版地未在本次可读文本中确认，暂不补写城市名；正式引用前应以版权页核对。

## 原始资产（选定章节）

| 章节文件 | 行数 | 字节数 | 规范化 SHA-256 |
|---|---|---|---|
{table}

- **资产角色**：`primary_text_chapter`
- **编码**：UTF-8（指纹保留 BOM 差异）
- **指纹模式**：`{FINGERPRINT_MODE}`（仅将 CRLF 规范为 LF）
- **聚合输入指纹**：`{entry['input_fingerprint']}`

## 只读边界

- 本登记只追加元数据，不复制、不改写、不删除原始章节文本。
- 章节文件位于 `md/`，随本工作区一起分发；来源只读，靠指纹固定版本。
- Markdown 中的图片占位不能替代视觉检查；涉及图版、图注与器形的判断必须记录“未做视觉核验”。
- 本次登记不表示已阅读、已蒸馏或已核实；处理状态以 `03-processing/{meta['doc_id']}/manifest.json` 为准。
"""
        (doc_dir / "source-record.md").write_text(record, encoding="utf-8", newline=NL)
        status = f"""# 处理状态记录（2026-12-14）

- **doc_id**：`{meta['doc_id']}`
- **记录性质**：追加状态说明，不修改既有来源记录或书目字段。
- **处理包**：`03-processing/{meta['doc_id']}/`
- **处理 profile**：`compact-v4`（计划）
- **当前状态**：`registered`

## 尚未完成

- 未生成 `source-map.jsonl`、`semantic-units.jsonl`、`candidate-ledger.jsonl`、`manifest.json`、`summary.md`。
- 未进行 Agent 语义阅读，未裁决候选，未向 `04-knowledge/` 写入 KU。

## 已知边界

- 只登记本批选定章节，不代表整书覆盖。
- 图版未视觉核验；图版判断仅依据图注与正文。
"""
        (doc_dir / "status-2026-12-14.md").write_text(status, encoding="utf-8", newline=NL)
        catalog_rows.append(f"| `{meta['doc_id']}` | {title} | {meta['author']} | {meta['year']} | {meta['publisher']} | {len(assets)} 章（`md/`） | registered |")

    catalog = ("# 来源目录" + NL + NL +
               "本工作区登记 1851—1911 中国设计史批次的 18 册、52 个选定章节。书目身份以各来源目录的 `source-record.md` 为准；阅读文本为 `md/`。" + NL + NL +
               "**当前状态**：18 册已登记，0 册已摄入。`registered` 只表示书目身份与来源路径已确认。" + NL + NL +
               "| doc_id | 书名 | 著者 | 年份 | 出版社 | 本批章节 | 状态 |" + NL +
               "|---|---|---|---|---|---|---|" + NL +
               NL.join(catalog_rows) + NL + NL +
               "## 登记规则" + NL + NL +
               "1. `doc_id` 使用 `年份-作者拼音-书名关键词` 的 kebab-case，全库唯一。" + NL +
               "2. 来源只追加，不改写、不删除；书目信息有误时新增更正记录。" + NL +
               "3. 状态从 `registered` 开始，依次可进入 `ingesting`、`processed`、`verified`；任何状态都不自动等于知识成立。" + NL)
    (ROOT / "02-sources" / "_catalog.md").write_text(catalog, encoding="utf-8", newline=NL)

    inventory["book_count"] = len(inventory["books"])
    inventory["chapter_count"] = sum(b["chapter_count"] for b in inventory["books"])
    (BATCH_DIR / "batch-inventory.json").write_text(json.dumps(inventory, ensure_ascii=False, indent=2) + NL, encoding="utf-8", newline=NL)
    print(json.dumps({"books": inventory["book_count"], "chapters": inventory["chapter_count"], "root": ROOT.as_posix()}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
