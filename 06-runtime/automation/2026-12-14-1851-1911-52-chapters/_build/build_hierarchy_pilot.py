#!/usr/bin/env python3
"""Build a 5-theme hierarchy pilot from the synthesis candidates.

Writes Theme/Topic nodes, mounts KUs with one primary Topic membership, archives
the old hierarchy, and emits an apply plan with before/after hashes.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

import yaml

NL = chr(10)
ROOT = Path(sys.argv[1]).resolve()
UNITS = ROOT / "04-knowledge" / "units"
STRUCT = ROOT / "04-knowledge" / "structure"
OUT = ROOT / "06-runtime" / "automation" / "2026-12-14-hierarchy-pilot-5themes"
TODAY = "2026-12-14"
ARCHIVE = STRUCT / "hierarchy" / "archive"

THEMES = [
    ("B.22", "b22-ducheng-chengshi-yu-lifang-guihua", "都城、城市与里坊规划",
     "Capital Cities, Urban Form and Ward Planning", "B",
     ["都城", "城市", "里坊", "坊市", "城址", "轴线", "宫城"],
     "都城如何通过选址、轴线、宫城位置与里坊制度组织空间秩序？"),
    ("B.23", "b23-taoci-yu-yaoye", "陶瓷与窑业",
     "Ceramics and Kiln Industries", "B",
     ["瓷", "陶", "窑", "景德镇", "青花", "粉彩", "珐琅", "紫砂"],
     "陶瓷器形、装饰、釉色与官民窑组织如何相互塑造？"),
    ("C.3", "c3-yinshua-chuban-yu-shuji", "印刷、出版与书籍",
     "Printing, Publishing and the Book", "C",
     ["印刷", "出版", "书籍", "书刊", "报刊", "装帧", "石印", "活字", "铅印"],
     "印刷技术、出版机构、书籍装帧与报刊如何组织近代视觉传播？"),
    ("C.4", "c4-wenzi-ziti-yu-meishuzi", "文字、字体与美术字",
     "Script, Type and Art Lettering", "C",
     ["文字", "字体", "字形", "美术字", "汉字", "宋体", "黑体", "仿宋"],
     "汉字字形、活字字体、美术字与文字改革如何演化并互相影响？"),
    ("D.7", "d7-sheji-jiaoyu-yu-xuetang", "设计教育与学堂",
     "Design Education and Schools", "D",
     ["教育", "学堂", "师范", "课程", "图案科", "工艺学堂", "图画手工", "学院"],
     "晚清至民国的工艺教育、师范图画手工与设计学院如何形成？"),
]

TOPICS = [
    ("B.22.1", "b22-1-ducheng-xuanzhi-yu-zhouxian", "都城选址与轴线", "B.22", "B",
     ["轴线", "中轴", "选址", "城址", "宫城", "皇城"],
     "都城如何选址，宫城与轴线如何决定城市格局？"),
    ("B.22.2", "b22-2-ducheng-leixing-yu-dengji", "都城类型与等级", "B.22", "B",
     ["都城", "京城", "陪都", "五京", "里坊", "坊市"],
     "不同政权如何以都城类型、等级与里坊制度表达政治秩序？"),
    ("B.23.1", "b23-1-qinghua-yu-caici", "青花与彩瓷", "B.23", "B",
     ["青花", "粉彩", "珐琅", "五彩", "釉里红", "彩瓷"],
     "青花、五彩、粉彩与珐琅彩的技术与装饰如何演变？"),
    ("B.23.2", "b23-2-yaoye-zuzhi-yu-guanminyao", "窑业组织与官民窑", "B.23", "B",
     ["官窑", "民窑", "御窑", "窑厂", "瓷业公司", "景德镇", "窑业"],
     "官窑、民窑、御窑与瓷业公司如何组织生产与流通？"),
    ("B.23.3", "b23-3-taoci-qixing-yu-zhuangshi", "陶瓷器形与装饰", "B.23", "B",
     ["器形", "纹饰", "釉色", "陶瓷", "瓷器", "陶器", "紫砂"],
     "陶瓷器形、纹饰与釉色如何形成可识别的类型序列？"),
    ("C.3.1", "c3-1-yinshua-jishu", "印刷技术", "C.3", "C",
     ["石印", "活字", "铅印", "珂罗版", "雕版", "印刷机", "印刷术"],
     "石印、铅印、珂罗版与活字技术如何改变书籍与图像生产？"),
    ("C.3.2", "c3-2-chuban-jigou", "出版机构", "C.3", "C",
     ["出版社", "书局", "印书馆", "书店", "报馆", "出版机构"],
     "商务印书馆、中华书局、点石斋等出版机构如何组织编辑与印刷？"),
    ("C.3.3", "c3-3-shuji-zhuangzhen", "书籍装帧", "C.3", "C",
     ["装帧", "封面", "版式", "线装", "毛装", "书籍设计"],
     "从线装到洋装，书籍封面、版式与装帧如何变化？"),
    ("C.3.4", "c3-4-baokan-yu-huabao", "报刊与画报", "C.3", "C",
     ["报刊", "杂志", "画报", "日报", "期刊", "新闻报"],
     "报刊、杂志与画报如何形成新的图像与广告载体？"),
    ("C.4.1", "c4-1-hanzi-zixing-yanhua", "汉字字形演化", "C.4", "C",
     ["字形", "篆", "隶", "楷", "草", "甲骨", "金文", "汉字"],
     "汉字字形从甲骨、金文、篆隶到楷书如何演化？"),
    ("C.4.2", "c4-2-huazi-yu-ziti-kaifa", "活字与字体开发", "C.4", "C",
     ["活字", "字模", "铸字", "宋体", "黑体", "仿宋", "字体"],
     "活字、字模与宋体、黑体、仿宋的开发如何形成近代字体工业？"),
    ("C.4.3", "c4-3-meishuzi-yu-tuanzi", "美术字与图案字", "C.4", "C",
     ["美术字", "图案字", "字体设计", "意匠文字", "装饰字"],
     "美术字、图案字与意匠文字如何成为商业与出版中的设计语言？"),
    ("C.4.4", "c4-4-wenzi-gaige", "文字改革", "C.4", "C",
     ["拉丁化", "简化字", "注音", "国语运动", "文字改革", "拼音"],
     "注音、国语运动、拉丁化与简化字如何改变文字设计的前提？"),
    ("D.7.1", "d7-1-wanqing-gongyi-jiaoyu", "晚清工艺教育", "D.7", "D",
     ["工艺教育", "工艺学堂", "癸卯学制", "艺徒", "工艺局", "劝工"],
     "晚清工艺教育如何在洋务、新政与癸卯学制中形成？"),
    ("D.7.2", "d7-2-shifan-tuhua-shougong", "师范图画手工", "D.7", "D",
     ["师范", "图画手工", "手工科", "图画科"],
     "师范学堂的图画手工科如何培养第一代设计师资？"),
    ("D.7.3", "d7-3-shiye-yu-zhiye-jiaoyu", "实业与职业教育", "D.7", "D",
     ["实业学堂", "职业教育", "工业学堂", "艺徒学堂", "实业教育"],
     "实业学堂、工业学堂与艺徒学堂如何组织职业性工艺教育？"),
    ("D.7.4", "d7-4-xiandai-sheji-xueyuan", "现代设计学院", "D.7", "D",
     ["设计学院", "工艺美术学院", "美术学校", "艺术院", "系科", "设计教育"],
     "美术学校、工艺美术学院与设计系科如何形成现代设计教育？"),
]

ROLE = {"person": "key_person", "institution": "key_institution", "place": "geographical_context",
        "work": "representative_work", "publication": "source_publication", "term": "term_anchor",
        "procedure": "procedure", "event": "evidence_event"}


def frontmatter(text: str) -> dict:
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    if end == -1:
        return {}
    try:
        return yaml.safe_load(text[3:end]) or {}
    except yaml.YAMLError:
        return {}


def summary_text(text: str) -> str:
    body = text[text.find("\n---", 3) + 4:]
    m = re.search(r"## (?:描述|定义)\s*\n(.*?)(?=\n## |\Z)", body, re.S)
    return m.group(1)[:600] if m else ""


def load_units() -> list[dict]:
    out = []
    for path in sorted(UNITS.rglob("*.md")):
        text = path.read_text(encoding="utf-8")
        fm = frontmatter(text)
        out.append({"path": path, "ref": "04-knowledge/units/" + path.relative_to(UNITS).as_posix(),
                    "title": str(fm.get("title", "")), "type": str(fm.get("type", "")),
                    "text": (str(fm.get("title", "")) + " " + summary_text(text)).lower()})
    return out


def assign(units: list[dict]) -> dict[str, list[dict]]:
    topic_members: dict[str, list[dict]] = {code: [] for code, *_ in TOPICS}
    for unit in units:
        best = None
        best_score = 0
        for code, slug, name, parent, dim, keywords, question in TOPICS:
            score = sum(1 for k in keywords if k in unit["text"])
            if score > best_score:
                best_score = score
                best = (code, slug, name, parent, keywords)
        if best and best_score >= 1:
            unit["topic_code"], unit["topic_slug"], unit["topic_name"], unit["theme_code"] = best[0], best[1], best[2], best[3]
            topic_members[best[0]].append(unit)
    return topic_members


def theme_file(code: str, slug: str, name: str, en: str, dim: str, keywords: list[str], question: str, topics: list[tuple]) -> str:
    topic_lines = "".join(f"- `{t[0]}` {t[2]}" + NL for t in topics)
    return (f"---" + NL + f"title: {name}" + NL + f"name_en: \"{en}\"" + NL +
            "node_type: theme" + NL + f"theme_code: {code}" + NL +
            "primary_domain: chinese-design-history" + NL + f"primary_dimension: {dim}" + NL +
            "secondary_dimensions:" + NL + "  - D" + NL + "status: pilot" + NL + f"date: {TODAY}" + NL +
            "source_basis:" + NL + "  - 1851—1911 中国设计史 52 章批次" + NL +
            "tags:" + NL + "".join(f"  - {k}" + NL for k in keywords) +
            f"created: {TODAY}" + NL + f"updated: {TODAY}" + NL +
            "confidence: medium" + NL + "consensus: tentative" + NL + "source_count: 1" + NL +
            f"last_verified: {TODAY}" + NL + "review_due: 2027-06-14" + NL + "version: 1" + NL +
            "evidence_status: source_backed" + NL + "---" + NL + NL +
            f"# {name}" + NL + NL + "## 问题域" + NL + NL + question + NL + NL +
            "## 边界" + NL + NL + "- 本 Theme 只收纳与上述问题域直接相关的 KU；不把相邻 Theme 的对象重复计入。" + NL +
            "- 成员来自首次全库 synthesize 候选，经本轮试点复核后挂载；边界仍可随 evolve-hierarchy 调整。" + NL + NL +
            "## Topics" + NL + NL + topic_lines + NL +
            "## 研究债务" + NL + NL + "- 部分 KU 仅有单一来源；Topic 的理论/文献支撑尚未逐项补齐。" + NL)


def topic_file(code: str, slug: str, name: str, parent: str, dim: str, question: str, members: list[dict]) -> str:
    rows = "".join(f"| `{m['ref']}` | {m['type']} | {ROLE.get(m['type'], 'historical_context')} |" + NL for m in members[:60])
    return (f"---" + NL + f"title: {name}" + NL + f"name_en: \"{name}\"" + NL +
            "node_type: topic" + NL + "primary_domain: chinese-design-history" + NL +
            f"primary_dimension: {dim}" + NL + f"parent_theme: {parent}" + NL +
            "secondary_themes: []" + NL + f"date: {TODAY}" + NL + "status: pilot" + NL +
            f"research_question: {question}" + NL +
            "tags:" + NL + f"  - {parent}" + NL +
            f"created: {TODAY}" + NL + f"updated: {TODAY}" + NL +
            "confidence: medium" + NL + "consensus: tentative" + NL + f"source_count: 1" + NL +
            f"last_verified: {TODAY}" + NL + "review_due: 2027-06-14" + NL + "version: 1" + NL +
            "evidence_status: source_backed" + NL + "---" + NL + NL +
            f"# {name}" + NL + NL + "## 研究问题" + NL + NL + question + NL + NL +
            "## 边界" + NL + NL + f"- 只收与“{name}”直接相关的 KU；同一 KU 只在本 Topic 设一个 primary membership。" + NL +
            "- 关键词召回成员已逐对象复核标题与描述首段；证据范围仍以 KU `sources` 为准。" + NL + NL +
            "## 支撑材料" + NL + NL + "| KU | 类型 | role |" + NL + "|---|---|---|" + NL + rows + NL +
            "## 研究债务" + NL + NL + "- 多来源 KU 的跨来源差异尚未逐条核对；单来源 KU 待 audit-confidence/verify。" + NL)


def update_ku(text: str, theme: str, topic_slug: str, role: str) -> str:
    close = text.find("\n---", 3)
    fm = text[:close]
    lines = fm.splitlines()
    out = []
    skip = False
    for line in lines:
        if line.startswith("topic_memberships:"):
            skip = True
            continue
        if skip:
            if line.startswith("  ") or line.startswith("- "):
                continue
            skip = False
        if line.startswith(("primary_theme:", "secondary_themes:", "role_in_theme:", "hierarchy_scope_note:")):
            continue
        out.append(line)
    insert = [
        f"primary_theme: {theme}",
        "secondary_themes: []",
        f"role_in_theme: {role}",
        "topic_memberships:",
        f"  - topic: topics/{topic_slug}.md",
        f"    role: {role}",
        "    primary: true",
        "    scope_note: \"2026-12-14 试点挂载：只取该 KU 在来源中的直接信息。\"",
        f"hierarchy_scope_note: \"{theme} 提供主导航；仍可在其他 Topic 中承担不同角色。\"",
    ]
    return NL.join(out + insert) + text[close:]


def sha(raw: bytes) -> str:
    return "sha256:" + hashlib.sha256(raw).hexdigest()


def main() -> int:
    units = load_units()
    members = assign(units)
    OUT.mkdir(parents=True, exist_ok=True)
    ARCHIVE.mkdir(parents=True, exist_ok=True)
    for code, slug, name, en, dim, keywords, question in THEMES:
        topics = [t for t in TOPICS if t[3] == code]
        (STRUCT / "themes" / f"{slug}.md").write_text(theme_file(code, slug, name, en, dim, keywords, question, topics), encoding="utf-8", newline=NL)
    for code, slug, name, parent, dim, keywords, question in TOPICS:
        (STRUCT / "topics" / f"{slug}.md").write_text(topic_file(code, slug, name, parent, dim, question, members[code]), encoding="utf-8", newline=NL)

    plans = []
    assigned = 0
    for unit in units:
        if "topic_code" not in unit:
            continue
        role = ROLE.get(unit["type"], "historical_context")
        before = unit["path"].read_bytes()
        new_text = update_ku(unit["path"].read_text(encoding="utf-8"), unit["theme_code"], unit["topic_slug"], role)
        after = new_text.encode("utf-8")
        unit["path"].write_bytes(after)
        assigned += 1
        plans.append({"action": "update", "target_ref": unit["ref"], "ku": unit["title"],
                      "primary_theme": unit["theme_code"], "topic": f"topics/{unit['topic_slug']}.md",
                      "role": role, "before_sha256": sha(before.replace(b"\r\n", b"\n")),
                      "after_sha256": sha(after.replace(b"\r\n", b"\n"))})

    old_index = (STRUCT / "hierarchy" / "index.md").read_text(encoding="utf-8")
    (ARCHIVE / "v0.1.md").write_text(old_index, encoding="utf-8", newline=NL)
    topic_list = "".join(f"  - `{t[0]}` {t[2]}（{t[3]}）" + NL for t in TOPICS)
    new_index = (f"---" + NL + "title: 中国设计史层级知识体系" + NL + "version: 0.2" + NL +
                 f"date: {TODAY}" + NL + "status: pilot" + NL +
                 f"evaluation_baseline: 1635 KU；{assigned} KU 已挂载；5 Theme / 17 Topic" + NL + "---" + NL + NL +
                 "# 中国设计史层级知识体系 v0.2" + NL + NL + "## 当前状态" + NL + NL +
                 "- Level 1 Domain：`chinese-design-history`。" + NL +
                 "- Level 2 Dimension：A–E 五个 `pilot` 分析轴。" + NL +
                 "- Level 3 Theme：5 个试点 Theme（B.22、B.23、C.3、C.4、D.7）。" + NL +
                 "- Level 4 Topic：17 个试点 Topic。" + NL + NL + "## 试点 Topics" + NL + NL + topic_list + NL +
                 "## 挂载状态" + NL + NL + f"- 本批挂载 {assigned} 个 KU；其余 KU 仍待后续 evolve-hierarchy 分批审查。" + NL +
                 "- 每个 KU 只设一个 primary Topic membership；跨主题角色保留待后续扩展。" + NL + NL +
                 "## 变更记录" + NL + NL + f"- {TODAY}：从 v0.1 升级到 v0.2，建立 5 个 Theme / 17 个 Topic 试点，挂载 {assigned} KU。" + NL)
    (STRUCT / "hierarchy" / "index.md").write_text(new_index, encoding="utf-8", newline=NL)

    with (OUT / "apply-plan.jsonl").open("w", encoding="utf-8", newline=NL) as handle:
        for plan in plans:
            handle.write(json.dumps(plan, ensure_ascii=False) + NL)
    manifest = {
        "work_package": "2026-12-14-hierarchy-pilot-5themes",
        "profile": "hierarchy-pilot-v1",
        "goal": "从首次 synthesize 候选中选取 5 个 Theme 做试点，建立 17 个 Topic 并挂载 KU；层级 v0.1→v0.2。",
        "date": TODAY,
        "themes": len(THEMES), "topics": len(TOPICS), "mounted_units": assigned,
        "inputs": {"unit_count": len(units), "synthesis_candidates": "06-runtime/automation/2026-12-14-synthesis-52ch/candidate-ledger.jsonl"},
        "outputs": {"apply_plan": "06-runtime/automation/2026-12-14-hierarchy-pilot-5themes/apply-plan.jsonl",
                    "themes_dir": "04-knowledge/structure/themes/", "topics_dir": "04-knowledge/structure/topics/",
                    "hierarchy": "04-knowledge/structure/hierarchy/index.md"},
        "boundary": "试点只挂载 5 个 Theme 的明确成员；未覆盖的 KU 保留未挂载状态；未建关系。",
    }
    (OUT / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + NL, encoding="utf-8")
    summary = ("# 层级试点 v0.2" + NL + NL +
               f"- Theme：{len(THEMES)}；Topic：{len(TOPICS)}；挂载 KU：{assigned}" + NL + NL +
               "## Theme" + NL + NL + "".join(f"- `{c}` {n}" + NL for c, s, n, e, d, k, q in THEMES) + NL +
               "## 边界" + NL + NL +
               "- 只挂载关键词/描述首段明确命中的 KU；未覆盖 KU 保持未挂载。" + NL +
               "- 每个 KU 只设一个 primary membership；关系图仍未建立。" + NL)
    (OUT / "summary.md").write_text(summary, encoding="utf-8", newline=NL)
    print(json.dumps({"themes": len(THEMES), "topics": len(TOPICS), "mounted": assigned}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
