#!/usr/bin/env python3
"""evolve-hierarchy: add 9 Themes / 27 Topics and mount the remaining KUs."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_hierarchy_pilot as pilot  # noqa: E402

NL = chr(10)
ROOT = Path(sys.argv[1]).resolve()
UNITS = ROOT / "04-knowledge" / "units"
STRUCT = ROOT / "04-knowledge" / "structure"
OUT = ROOT / "06-runtime" / "automation" / "2026-12-14-evolve-hierarchy-9themes"
TODAY = "2026-12-14"

NEW_THEMES = [
    ("B.24", "b24-jianzhu-yingzao-yu-yuanlin", "建筑营造与园林", "Architecture and Gardens", "B",
     ["建筑", "营造", "木构", "宫殿", "寺庙", "塔", "园林", "民居", "桥梁"], "建筑与园林如何组织空间、材料与等级？"),
    ("B.25", "b25-fangzhi-fushi-yu-cixiu", "纺织、服饰与刺绣", "Textiles, Dress and Embroidery", "B",
     ["纺织", "织", "绣", "染", "服饰", "旗袍", "云锦", "丝绸"], "织造、刺绣与服饰制度如何变迁？"),
    ("B.26", "b26-jiaju-qiqi-yu-qiwu", "家具、漆器与器物", "Furniture, Lacquer and Objects", "B",
     ["家具", "木作", "漆器", "髹", "玉器", "铜器", "器物"], "家具、漆器与器物如何在材料与器形上分化？"),
    ("C.5", "c5-shangye-meishu-guanggao-yu-shangbiao", "商业美术、广告与商标", "Commercial Art, Advertising and Trademarks", "C",
     ["广告", "商标", "月份牌", "商业美术", "包装", "海报", "品牌"], "商业美术如何组织广告、商标与包装？"),
    ("D.8", "d8-gongyiju-shiye-yu-zhengce", "工艺局、实业与政策", "Craft Bureaus, Industry and Policy", "D",
     ["工艺局", "实业", "劝业", "博览会", "专利", "商部", "农工商部", "国货"], "官办工艺局、实业奖励与博览如何组织设计？"),
    ("B.27", "b27-jixie-jishu-yu-gongye", "机械、技术与工业", "Machinery, Technology and Industry", "B",
     ["机械", "蒸汽机", "机床", "轮船", "机车", "工厂", "电力"], "动力机械、工作母机与交通机械如何构成设计条件？"),
    ("C.6", "c6-sheying-dianying-yu-zhanlan", "摄影、电影与展览", "Photography, Film and Exhibitions", "C",
     ["摄影", "照相", "电影", "展览", "博览会", "陈列"], "摄影、电影与展览如何形成新的视觉经验？"),
    ("E.1", "e1-xiandaizhuyi-yu-kuawenhua-chuanbo", "现代主义与跨文化传播", "Modernism and Transcultural Transmission", "E",
     ["包豪斯", "现代主义", "装饰艺术", "新艺术", "日本", "西方", "传教士", "留学"], "西方与日本模式、现代主义如何在中国转译？"),
    ("D.9", "d9-sheji-zhuti-zhiye-yu-tuanti", "设计主体、职业与团体", "Design Actors, Professions and Associations", "D",
     ["设计师", "教育家", "协会", "公会", "事务所", "工作室", "广告公司"], "设计师、教育家与职业团体如何组织设计实践？"),
]

NEW_TOPICS = [
    ("B.24.1", "b24-1-gongdian-yu-tanmiao", "宫殿与坛庙", "B.24", "B", ["宫殿", "坛庙", "太庙", "社稷坛", "紫禁城", "太和殿"], "宫殿与坛庙如何以形制表达礼制等级？"),
    ("B.24.2", "b24-2-zongjiao-jianzhu-yu-ta", "宗教建筑与塔", "B.24", "B", ["寺庙", "佛寺", "塔", "石窟", "教堂", "祠庙"], "佛寺、塔、石窟与祠庙如何形成宗教建筑类型？"),
    ("B.24.3", "b24-3-minju-yu-juluo", "民居与聚落", "B.24", "B", ["民居", "院落", "干栏", "碉楼", "蒙古包", "天井"], "民居与聚落如何适应地域、气候与家族结构？"),
    ("B.24.4", "b24-4-yuanlin-yingzao", "园林营造", "B.24", "B", ["园林", "造园", "叠山", "理水", "园冶", "颐和园", "拙政园", "留园"], "园林如何以叠山、理水与借景组织空间？"),
    ("B.25.1", "b25-1-zhizao-yu-ranzhi", "织造与染织", "B.25", "B", ["织造", "染织", "云锦", "丝绸", "棉织", "蓝印花布", "缂丝"], "织造与染织技术如何形成地方体系？"),
    ("B.25.2", "b25-2-cixiu-yu-nvgong", "刺绣与女红", "B.25", "B", ["刺绣", "绣", "女红", "绣坊", "顾绣", "湘绣", "粤绣"], "刺绣与女红如何从家庭技艺转为学校教育？"),
    ("B.25.3", "b25-3-fushi-zhidu-yu-jindai-gaizhuang", "服饰制度与近代改装", "B.25", "B", ["服饰", "冠服", "旗袍", "中山装", "剪辫", "补子", "冕服"], "冠服制度与近代服装改装如何相互影响？"),
    ("B.26.1", "b26-1-mingshi-yu-qingshi-jiaju", "明式与清式家具", "B.26", "B", ["家具", "明式", "清式", "木作", "椅", "桌", "榻"], "明式与清式家具如何在材料、结构与装饰上分化？"),
    ("B.26.2", "b26-2-qiqi-yu-xiushi", "漆器与髹饰", "B.26", "B", ["漆器", "髹", "雕漆", "螺钿", "漆"], "漆器的胎骨、髹涂与雕饰如何演变？"),
    ("B.26.3", "b26-3-yushi-yu-jinshuqi", "玉石与金属器", "B.26", "B", ["玉器", "铜器", "金银", "景泰蓝", "玉山"], "玉石、铜器与金银器如何体现材料与工艺等级？"),
    ("C.5.1", "c5-1-yuefenpai-yu-guanggaohua", "月份牌与广告画", "C.5", "C", ["月份牌", "广告画", "招贴", "海报"], "月份牌与广告画如何形成商业视觉语言？"),
    ("C.5.2", "c5-2-shangbiao-yu-pinpai", "商标与品牌", "C.5", "C", ["商标", "品牌", "牌号", "注册商标", "烟标"], "商标与品牌如何组织商品识别与竞争？"),
    ("C.5.3", "c5-3-baozhuang-yu-shangye-yinshua", "包装与商业印刷", "C.5", "C", ["包装", "装潢", "商业印刷", "纸盒"], "包装与商业印刷如何连接设计与生产？"),
    ("D.8.1", "d8-1-guanban-gongyiju", "官办工艺局", "D.8", "D", ["工艺局", "劝工", "习艺所", "工艺传习", "工艺局厂"], "官办工艺局如何组织传习、生产与救济？"),
    ("D.8.2", "d8-2-shiye-jiangli-yu-zhuanli", "实业奖励与专利", "D.8", "D", ["专利", "奖励章程", "商部", "农工商部", "实业", "振兴工艺"], "实业奖励、专利与商部政策如何影响设计生产？"),
    ("D.8.3", "d8-3-bolanhui-yu-guohuo-yundong", "博览会与国货运动", "D.8", "D", ["博览会", "劝业会", "国货", "赛会", "陈列所"], "博览会、劝业会与国货运动如何组织设计展示？"),
    ("B.27.1", "b27-1-dongli-yu-gongzuomuji", "动力与工作母机", "B.27", "B", ["蒸汽机", "机床", "发动机", "电力", "锅炉", "工作母机"], "蒸汽机、机床与动力设备如何构成近代生产条件？"),
    ("B.27.2", "b27-2-zaochuan-yu-jiaotong-jixie", "造船与交通机械", "B.27", "B", ["轮船", "机车", "铁路", "汽车", "飞机", "船政", "造船"], "造船、铁路与交通机械如何改变物流与设计？"),
    ("B.27.3", "b27-3-jungong-yu-jiqiju", "军工与机器局", "B.27", "B", ["制造局", "机器局", "军械", "兵工厂", "船政局", "枪炮"], "军工机器局如何成为近代机械工业的起点？"),
    ("C.6.1", "c6-1-zhaoxiangguan-yu-sheying", "照相馆与摄影", "C.6", "C", ["照相", "摄影", "照相馆", "影楼", "光社"], "照相馆与摄影如何进入城市视觉生活？"),
    ("C.6.2", "c6-2-dianying-yu-shijue-yule", "电影与视觉娱乐", "C.6", "C", ["电影", "影院", "影戏"], "电影与影院如何形成新的娱乐视觉？"),
    ("C.6.3", "c6-3-bolanhui-yu-chenlie", "博览会与陈列", "C.6", "C", ["博览会", "陈列", "展览会", "展览"], "博览会与陈列如何组织观看与比较？"),
    ("E.1.1", "e1-1-xifang-gongyi-yu-sheji-shuru", "西方工艺与设计输入", "E.1", "E", ["西方", "欧洲", "传教士", "外销", "进口", "西洋"], "西方工艺、技术与设计如何输入中国？"),
    ("E.1.2", "e1-2-riben-moshi-yu-zhuanyi", "日本模式与转译", "E.1", "E", ["日本", "日籍", "留日", "东洋", "明治"], "日本学制、工艺与图案如何被转译？"),
    ("E.1.3", "e1-3-xiandaizhuyi-zai-zhongguo", "现代主义在中国", "E.1", "E", ["包豪斯", "现代主义", "装饰艺术", "新艺术", "构成主义"], "现代主义设计观念如何在中国释放？"),
    ("D.9.1", "d9-1-shejishi-yu-jiaoyujia", "设计师与教育家", "D.9", "D", ["设计师", "教育家", "建筑师", "工艺家", "图案家"], "设计师、建筑师与教育家如何形成职业群体？"),
    ("D.9.2", "d9-2-xiehui-yu-zhiye-qunti", "行业协会与职业群体", "D.9", "D", ["协会", "公会", "研究会", "团体", "学会", "商业美术作家"], "协会、公会与研究会如何组织职业行动？"),
    ("D.9.3", "d9-3-sheji-jigou-yu-shiwusuo", "设计机构与事务所", "D.9", "D", ["事务所", "工作室", "广告公司", "设计部", "图案馆", "画室"], "事务所、工作室与广告公司如何组织设计业务？"),
]

ALL_TOPICS = pilot.TOPICS + NEW_TOPICS


def main() -> int:
    units = pilot.load_units()
    OUT.mkdir(parents=True, exist_ok=True)
    (STRUCT / "hierarchy" / "archive").mkdir(parents=True, exist_ok=True)
    for code, slug, name, en, dim, keywords, question in NEW_THEMES:
        topics = [t for t in NEW_TOPICS if t[3] == code]
        (STRUCT / "themes" / f"{slug}.md").write_text(pilot.theme_file(code, slug, name, en, dim, keywords, question, topics), encoding="utf-8", newline=NL)

    # Members for new topics (only among all units, for topic pages).
    members: dict[str, list[dict]] = {code: [] for code, *_ in NEW_TOPICS}
    for unit in units:
        existing_theme = pilot.frontmatter(unit["path"].read_text(encoding="utf-8")).get("primary_theme")
        if existing_theme:
            continue
        best = None
        best_score = 0
        for code, slug, name, parent, dim, keywords, question in ALL_TOPICS:
            score = sum(1 for k in keywords if k in unit["text"])
            if score > best_score:
                best_score = score
                best = (code, slug, name, parent, keywords)
        if best and best_score >= 1:
            unit["topic_code"], unit["topic_slug"], unit["topic_name"], unit["theme_code"] = best[0], best[1], best[2], best[3]
            if best[0] in members:
                members[best[0]].append(unit)

    plans = []
    assigned = 0
    for unit in units:
        if "topic_code" not in unit:
            continue
        role = pilot.ROLE.get(unit["type"], "historical_context")
        before = unit["path"].read_bytes()
        text = pilot.update_ku(unit["path"].read_text(encoding="utf-8"), unit["theme_code"], unit["topic_slug"], role)
        after = text.encode("utf-8")
        unit["path"].write_bytes(after)
        assigned += 1
        plans.append({"action": "update", "target_ref": unit["ref"], "ku": unit["title"],
                      "primary_theme": unit["theme_code"], "topic": f"topics/{unit['topic_slug']}.md",
                      "role": role, "before_sha256": "sha256:" + hashlib.sha256(before.replace(b"\r\n", b"\n")).hexdigest(),
                      "after_sha256": "sha256:" + hashlib.sha256(after.replace(b"\r\n", b"\n")).hexdigest()})

    # Regenerate all Topic pages from final frontmatter state.
    slug_to_code = {t[1]: t[0] for t in ALL_TOPICS}
    code_to_topic = {t[0]: t for t in ALL_TOPICS}
    final_members: dict[str, list[dict]] = {code: [] for code, *_ in ALL_TOPICS}
    for path in sorted(UNITS.rglob("*.md")):
        fm = pilot.frontmatter(path.read_text(encoding="utf-8"))
        memberships = fm.get("topic_memberships") or []
        if not memberships:
            continue
        topic_path = str(memberships[0].get("topic", ""))
        slug = Path(topic_path).stem
        code = slug_to_code.get(slug)
        if code:
            final_members[code].append({"ref": "04-knowledge/units/" + path.relative_to(UNITS).as_posix(), "type": str(fm.get("type", ""))})
    for code, slug, name, parent, dim, keywords, question in ALL_TOPICS:
        (STRUCT / "topics" / f"{slug}.md").write_text(pilot.topic_file(code, slug, name, parent, dim, question, final_members[code]), encoding="utf-8", newline=NL)

    old_index = (STRUCT / "hierarchy" / "index.md").read_text(encoding="utf-8")
    (STRUCT / "hierarchy" / "archive" / "v0.2.md").write_text(old_index, encoding="utf-8", newline=NL)
    all_themes = pilot.THEMES + NEW_THEMES
    topic_lines = "".join(f"  - `{t[0]}` {t[2]}（{t[3]}）" + NL for t in ALL_TOPICS)
    theme_lines = "".join(f"  - `{c}` {n}" + NL for c, s, n, e, d, k, q in all_themes)
    new_index = (f"---" + NL + "title: 中国设计史层级知识体系" + NL + "version: 0.3" + NL +
                 f"date: {TODAY}" + NL + "status: pilot" + NL +
                 f"evaluation_baseline: 1635 KU；{640 + assigned} KU 已挂载；14 Theme / 44 Topic" + NL + "---" + NL + NL +
                 "# 中国设计史层级知识体系 v0.3" + NL + NL + "## 当前状态" + NL + NL +
                 "- Level 1 Domain：`chinese-design-history`。" + NL +
                 "- Level 2 Dimension：A–E 五个 `pilot` 分析轴。" + NL +
                 "- Level 3 Theme：14 个（B.22–B.27、C.3–C.6、D.7–D.9、E.1）。" + NL +
                 "- Level 4 Topic：44 个。" + NL + NL + "## Themes" + NL + NL + theme_lines + NL +
                 "## Topics" + NL + NL + topic_lines + NL +
                 "## 挂载状态" + NL + NL + f"- 累计挂载 {640 + assigned} 个 KU；其余 {1635 - 640 - assigned} 个仍待后续审查。" + NL +
                 "- 每个 KU 只设一个 primary Topic membership；跨主题角色保留待后续扩展。" + NL + NL +
                 "## 变更记录" + NL + NL + f"- {TODAY}：v0.2→v0.3，新增 9 Theme / 27 Topic，新增挂载 {assigned} KU。" + NL)
    (STRUCT / "hierarchy" / "index.md").write_text(new_index, encoding="utf-8", newline=NL)

    with (OUT / "apply-plan.jsonl").open("w", encoding="utf-8", newline=NL) as handle:
        for plan in plans:
            handle.write(json.dumps(plan, ensure_ascii=False) + NL)
    manifest = {"work_package": "2026-12-14-evolve-hierarchy-9themes", "profile": "hierarchy-pilot-v1",
                "goal": "v0.2→v0.3：新增 9 Theme / 27 Topic，扩展挂载未挂载 KU。", "date": TODAY,
                "new_themes": len(NEW_THEMES), "new_topics": len(NEW_TOPICS), "newly_mounted": assigned,
                "total_themes": len(all_themes), "total_topics": len(ALL_TOPICS), "total_mounted": 640 + assigned,
                "boundary": "只对未挂载 KU 做关键词/描述首段明确匹配；未匹配者保持未挂载。"}
    (OUT / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + NL, encoding="utf-8")
    summary = (f"# 层级演进 v0.3" + NL + NL + f"- 新增 Theme：{len(NEW_THEMES)}；新增 Topic：{len(NEW_TOPICS)}" + NL +
               f"- 新挂载 KU：{assigned}；累计挂载：{640 + assigned}" + NL + NL +
               "## 边界" + NL + NL + "- 只处理此前未挂载的 KU；已挂载 KU 不改 primary_theme。" + NL +
               "- 未匹配者保持未挂载，不按类型或标签自动归属。" + NL)
    (OUT / "summary.md").write_text(summary, encoding="utf-8", newline=NL)
    print(json.dumps({"new_themes": len(NEW_THEMES), "new_topics": len(NEW_TOPICS), "newly_mounted": assigned, "total_mounted": 640 + assigned}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
