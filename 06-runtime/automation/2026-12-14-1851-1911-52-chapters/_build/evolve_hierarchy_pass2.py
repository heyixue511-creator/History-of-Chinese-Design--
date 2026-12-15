#!/usr/bin/env python3
"""Second evolve pass: expanded topic keywords, mount remaining KUs."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_hierarchy_pilot as pilot  # noqa: E402
import evolve_hierarchy as ev  # noqa: E402

NL = chr(10)
ROOT = Path(sys.argv[1]).resolve()
UNITS = ROOT / "04-knowledge" / "units"
STRUCT = ROOT / "04-knowledge" / "structure"
OUT = ROOT / "06-runtime" / "automation" / "2026-12-14-evolve-hierarchy-pass2"
TODAY = "2026-12-14"

EXPAND = {
    "B.22.1": ["城", "宫城", "皇城", "规划", "中轴"],
    "B.22.2": ["都城", "京城", "里坊", "坊市"],
    "B.23.1": ["瓷", "彩", "釉", "青花", "粉彩", "珐琅"],
    "B.23.2": ["窑", "官窑", "民窑", "景德镇", "瓷业"],
    "B.23.3": ["陶", "瓷", "器形", "纹饰", "釉色", "紫砂"],
    "B.24.1": ["宫殿", "坛庙", "宫堡", "紫禁城", "太和殿", "布达拉宫", "建筑"],
    "B.24.2": ["寺", "塔", "石窟", "教堂", "祠"],
    "B.24.3": ["民居", "院落", "干栏", "碉楼", "蒙古包", "天井"],
    "B.24.4": ["园林", "宫苑", "园", "山庄", "避暑山庄", "北海", "颐和园"],
    "B.25.1": ["织", "染", "丝绸", "锦", "棉"],
    "B.25.2": ["绣", "刺绣", "女红"],
    "B.25.3": ["服饰", "冠服", "旗袍", "中山装", "补子"],
    "B.26.1": ["家具", "床", "榻", "椅", "桌", "案", "凳", "几", "柜", "屏"],
    "B.26.2": ["漆", "髹", "雕漆", "螺钿"],
    "B.26.3": ["玉", "铜", "金银", "景泰蓝"],
    "C.3.1": ["印刷", "石印", "活字", "铅印", "珂罗版", "雕版"],
    "C.3.2": ["出版社", "书局", "印书馆", "报馆", "书店", "印刷所"],
    "C.3.3": ["装帧", "封面", "版式", "线装", "毛装", "书"],
    "C.3.4": ["报刊", "杂志", "画报", "日报", "期刊", "报纸", "画册", "公报"],
    "C.4.1": ["字形", "篆", "隶", "楷", "草", "甲骨", "金文", "汉字", "书法"],
    "C.4.2": ["活字", "字模", "铸字", "宋体", "黑体", "仿宋", "字体", "字样"],
    "C.4.3": ["美术字", "图案字", "字体设计", "意匠文字", "装饰字", "字样"],
    "C.4.4": ["拉丁化", "简化字", "注音", "国语", "文字改革", "拼音", "简体字"],
    "D.7.1": ["工艺教育", "工艺学堂", "癸卯学制", "艺徒", "工艺局", "劝工"],
    "D.7.2": ["师范", "图画手工", "手工科", "图画科"],
    "D.7.3": ["实业学堂", "职业教育", "工业学堂", "艺徒学堂", "实业教育"],
    "D.7.4": ["设计学院", "工艺美术学院", "美术学校", "艺术院", "系科", "设计教育", "美术教育"],
    "D.8.1": ["工艺局", "劝工", "习艺所", "工艺传习"],
    "D.8.2": ["专利", "奖励", "商部", "农工商部", "实业", "政策", "章程"],
    "D.8.3": ["博览会", "劝业会", "国货", "赛会", "陈列所", "展览会", "展览"],
    "B.27.1": ["蒸汽机", "机床", "发动机", "电力", "锅炉", "机器", "电灯"],
    "B.27.2": ["轮船", "机车", "铁路", "汽车", "飞机", "船政", "列车"],
    "B.27.3": ["制造局", "机器局", "军械", "兵工厂", "船政局", "枪炮"],
    "C.5.1": ["月份牌", "广告画", "招贴", "海报", "月历牌"],
    "C.5.2": ["商标", "品牌", "牌号", "注册商标", "烟标"],
    "C.5.3": ["包装", "装潢", "商业印刷", "纸盒", "药盒"],
    "C.6.1": ["摄影", "照相", "照相馆", "影楼", "光社"],
    "C.6.2": ["电影", "影院", "影戏"],
    "C.6.3": ["博览会", "陈列", "展览会", "展览"],
    "E.1.1": ["西方", "欧洲", "德国", "法国", "英国", "美国", "传教士", "外销", "进口"],
    "E.1.2": ["日本", "日籍", "留日", "东洋", "明治"],
    "E.1.3": ["包豪斯", "现代主义", "装饰艺术", "新艺术", "构成主义", "现代设计"],
    "D.9.1": ["设计师", "教育家", "画家", "建筑师", "工艺家", "图案家", "艺人", "创始人", "发明家"],
    "D.9.2": ["协会", "公会", "研究会", "团体", "学会", "商会"],
    "D.9.3": ["事务所", "工作室", "广告公司", "设计部", "图案馆", "画室"],
}


def main() -> int:
    units = pilot.load_units()
    OUT.mkdir(parents=True, exist_ok=True)
    (STRUCT / "hierarchy" / "archive").mkdir(parents=True, exist_ok=True)
    plans = []
    mounted = 0
    for unit in units:
        fm = pilot.frontmatter(unit["path"].read_text(encoding="utf-8"))
        if fm.get("primary_theme"):
            continue
        best = None
        best_score = 0
        for code, slug, name, parent, dim, keywords, question in ev.ALL_TOPICS:
            pool = list(keywords) + EXPAND.get(code, [])
            score = sum(1 for k in pool if k in unit["text"])
            if score > best_score:
                best_score = score
                best = (code, slug, name, parent)
        if not best or best_score < 1:
            continue
        role = pilot.ROLE.get(unit["type"], "historical_context")
        before = unit["path"].read_bytes()
        text = pilot.update_ku(unit["path"].read_text(encoding="utf-8"), best[3], best[1], role)
        after = text.encode("utf-8")
        unit["path"].write_bytes(after)
        mounted += 1
        plans.append({"action": "update", "target_ref": unit["ref"], "ku": unit["title"],
                      "primary_theme": best[3], "topic": f"topics/{best[1]}.md", "role": role,
                      "before_sha256": "sha256:" + hashlib.sha256(before.replace(b"\r\n", b"\n")).hexdigest(),
                      "after_sha256": "sha256:" + hashlib.sha256(after.replace(b"\r\n", b"\n")).hexdigest()})

    # Regenerate all topic pages with final members.
    slug_to_code = {t[1]: t[0] for t in ev.ALL_TOPICS}
    members: dict[str, list[dict]] = {t[0]: [] for t in ev.ALL_TOPICS}
    for path in sorted(UNITS.rglob("*.md")):
        fm = pilot.frontmatter(path.read_text(encoding="utf-8"))
        memberships = fm.get("topic_memberships") or []
        if not memberships:
            continue
        code = slug_to_code.get(Path(str(memberships[0].get("topic", ""))).stem)
        if code:
            members[code].append({"ref": "04-knowledge/units/" + path.relative_to(UNITS).as_posix(), "type": str(fm.get("type", ""))})
    for code, slug, name, parent, dim, keywords, question in ev.ALL_TOPICS:
        (STRUCT / "topics" / f"{slug}.md").write_text(pilot.topic_file(code, slug, name, parent, dim, question, members[code]), encoding="utf-8", newline=NL)

    total_mounted = sum(1 for path in UNITS.rglob("*.md") if pilot.frontmatter(path.read_text(encoding="utf-8")).get("primary_theme"))
    old_index = (STRUCT / "hierarchy" / "index.md").read_text(encoding="utf-8")
    (STRUCT / "hierarchy" / "archive" / "v0.3.md").write_text(old_index, encoding="utf-8", newline=NL)
    themes = "".join(f"  - `{c}` {n}" + NL for c, s, n, e, d, k, q in ev.pilot.THEMES + ev.NEW_THEMES)
    topics = "".join(f"  - `{t[0]}` {t[2]}（{t[3]}）" + NL for t in ev.ALL_TOPICS)
    new_index = (f"---" + NL + "title: 中国设计史层级知识体系" + NL + "version: 0.4" + NL +
                 f"date: {TODAY}" + NL + "status: pilot" + NL +
                 f"evaluation_baseline: 1635 KU；{total_mounted} KU 已挂载；14 Theme / 45 Topic" + NL + "---" + NL + NL +
                 "# 中国设计史层级知识体系 v0.4" + NL + NL + "## 当前状态" + NL + NL +
                 "- Level 1 Domain：`chinese-design-history`。" + NL +
                 "- Level 2 Dimension：A–E 五个 `pilot` 分析轴。" + NL +
                 "- Level 3 Theme：14 个（B.22–B.27、C.3–C.6、D.7–D.9、E.1）。" + NL +
                 "- Level 4 Topic：45 个。" + NL + NL + "## Themes" + NL + NL + themes + NL +
                 "## Topics" + NL + NL + topics + NL +
                 "## 挂载状态" + NL + NL + f"- 累计挂载 {total_mounted} 个 KU；其余 {1635 - total_mounted} 个仍待后续审查。" + NL + NL +
                 "## 变更记录" + NL + NL + f"- {TODAY}：v0.3→v0.4，扩展 Topic 同义词，新增挂载 {mounted} KU。" + NL)
    (STRUCT / "hierarchy" / "index.md").write_text(new_index, encoding="utf-8", newline=NL)

    with (OUT / "apply-plan.jsonl").open("w", encoding="utf-8", newline=NL) as handle:
        for plan in plans:
            handle.write(json.dumps(plan, ensure_ascii=False) + NL)
    (OUT / "manifest.json").write_text(json.dumps({"work_package": "2026-12-14-evolve-hierarchy-pass2",
                                                    "goal": "扩展 Topic 同义词，处理上一轮未挂载 KU。", "date": TODAY,
                                                    "newly_mounted": mounted, "total_mounted": total_mounted,
                                                    "hierarchy_version": "v0.4"}, ensure_ascii=False, indent=2) + NL, encoding="utf-8")
    print(json.dumps({"newly_mounted": mounted, "total_mounted": total_mounted}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
