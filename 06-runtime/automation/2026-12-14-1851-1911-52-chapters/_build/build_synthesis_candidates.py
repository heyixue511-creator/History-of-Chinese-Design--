#!/usr/bin/env python3
"""First full-library synthesis: evidence-bound Theme/Topic candidates (review only)."""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(sys.argv[1]).resolve()
UNITS = ROOT / "04-knowledge" / "units"
OUT = ROOT / "06-runtime" / "automation" / "2026-12-14-synthesis-52ch"
STATE = ROOT / "06-runtime" / "state"
NL = chr(10)
TODAY = "2026-12-14"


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


def load_units() -> list[dict]:
    out = []
    for path in sorted(UNITS.rglob("*.md")):
        text = path.read_text(encoding="utf-8")
        fm = frontmatter(text)
        body = text[text.find("\n---", 3) + 4:]
        match = re.search(r"## (?:描述|定义)\s*\n(.*?)(?=\n## |\Z)", body, re.S)
        summary_text = match.group(1)[:500] if match else ""
        doc_ids = re.findall(r"doc_id:\s*(\S+)", text)
        out.append({
            "ref": "04-knowledge/units/" + path.relative_to(UNITS).as_posix(),
            "title": str(fm.get("title", "")),
            "type": str(fm.get("type", "")),
            "dimension": str(fm.get("primary_dimension", "")),
            "source_count": int(fm.get("source_count", 1) or 1),
            "doc_ids": sorted(set(doc_ids)),
            "text": (str(fm.get("title", "")) + " " + summary_text).lower(),
        })
    return out


def load_claims() -> list[dict]:
    path = ROOT / "04-knowledge" / "quality" / "claim-registry.yml"
    if not path.is_file():
        return []
    data = yaml.safe_load(path.read_text(encoding="utf-8-sig")) or []
    return [c for c in data if isinstance(c, dict)]


THEMES = [
    ("S.1", "都城、城市与里坊规划", "城市选址、轴线、里坊与坊市制度如何组织中国都城的空间秩序。",
     ["都城", "城市", "里坊", "坊市", "城址", "城墙", "长安", "洛阳", "开封", "大都", "北京城", "规划"],
     ["把单体建筑或园林计入城市规划主题。"],
     ["都城规划与建筑本体边界：城市尺度归本主题，单体营造归 S.2。"]),
    ("S.2", "建筑营造与园林", "木构、宫殿、宗教建筑、民居与园林的营造类型、技术与等级。",
     ["建筑", "营造", "木构", "宫殿", "寺庙", "佛寺", "塔", "民居", "园林", "桥梁", "陵墓", "祠庙"],
     ["把城市规划整体计入建筑营造。"],
     ["建筑与园林可再分 Topic；城市尺度归 S.1，器物尺度归 S.5。"]),
    ("S.3", "陶瓷与窑业", "瓷器与陶器的器形、装饰、釉色、窑业组织与官民窑关系。",
     ["瓷", "陶", "窑", "景德镇", "青花", "粉彩", "珐琅", "釉", "紫砂"],
     ["把玻璃、玉石等非陶瓷材料混入。"],
     ["陶瓷与工艺美术通史重叠：只收以陶瓷为本体的对象，通史叙述归 claim。"]),
    ("S.4", "纺织、服饰与刺绣", "织造、染织、刺绣、服饰制度与近代服装改装。",
     ["纺织", "织", "绣", "染", "服饰", "旗袍", "云锦", "丝绸", "棉", "裁缝", "冠服"],
     ["把一般商业广告中的服装图像当作服饰制度证据。"],
     ["纺织技术与服饰制度可分 Topic；广告图像归 S.8。"]),
    ("S.5", "家具、漆器与器物", "家具、漆器、玉石、金属与竹藤器物的材料、工艺与器形。",
     ["家具", "木作", "漆器", "髹", "器物", "玉器", "铜器", "竹", "藤", "器形"],
     ["把建筑木构与家具木作混为一谈。"],
     ["器物类型多，需按材质分 Topic；建筑木构归 S.2。"]),
    ("S.6", "印刷、出版与书籍", "印刷技术、出版机构、书籍装帧、报刊与画报的生产与流通。",
     ["印刷", "出版", "书籍", "书刊", "报刊", "装帧", "石印", "活字", "铅印", "珂罗版", "出版社", "书店", "杂志", "画报"],
     ["把一般文字设计理论全部归入出版。"],
     ["印刷技术与书刊内容可分 Topic；字体开发归 S.7。"]),
    ("S.7", "文字、字体与美术字", "汉字字形演化、活字与字体开发、美术字、文字改革与设计方法。",
     ["文字", "字体", "字形", "美术字", "汉字", "篆", "楷", "宋体", "黑体", "仿宋", "图案字", "拉丁化", "简化字"],
     ["把一般书籍装帧归入字体。"],
     ["字体与印刷技术相邻：字体本体归本主题，印刷工艺归 S.6。"]),
    ("S.8", "商业美术、广告与商标", "月份牌、广告画、商标、包装、招牌与商业视觉传播。",
     ["广告", "商标", "月份牌", "商业美术", "包装", "海报", "招牌", "招贴", "品牌", "香烟"],
     ["把政治宣传画与商业广告不加区分。"],
     ["商业美术与视觉传达 C 维度重叠；只收商业用途对象。"]),
    ("S.9", "设计教育与学堂", "晚清工艺教育、师范图画手工、实业教育与现代设计学院的课程与制度。",
     ["教育", "学堂", "师范", "学校", "课程", "图案科", "工艺学堂", "图画手工", "教学", "学院", "系科"],
     ["把一般学校沿革当作设计教育制度。"],
     ["教育机构与设计实践可分 Topic；非设计课程的学校沿革不收。"]),
    ("S.10", "工艺局、实业与政策", "官办工艺局、实业奖励、专利、博览会、劝工与国货运动。",
     ["工艺局", "实业", "劝业", "博览会", "专利", "商部", "农工商部", "劝工", "赛会", "国货"],
     ["把纯商业企业史当作设计政策。"],
     ["政策与教育相邻：政策工具归本主题，课程归 S.9。"]),
    ("S.11", "机械、技术与工业", "动力机械、工作母机、造船、交通机械、军工与机械工程教育。",
     ["机械", "蒸汽机", "机床", "轮船", "机车", "工厂", "电力", "发动机", "纺织机", "制造局", "船政"],
     ["把机械史技术细节直接等同设计史事实。"],
     ["相邻领域：只收作为设计条件的技术对象，需桥接说明。"]),
    ("S.12", "摄影、电影与展览", "照相馆、摄影、电影、博览会与陈列空间中的视觉经验。",
     ["摄影", "照相", "电影", "展览", "博览会", "陈列", "影院"],
     ["把一般美术展览等同于设计展览。"],
     ["摄影与商业美术相邻；商业广告摄影归 S.8。"]),
    ("S.13", "现代主义与跨文化传播", "西方工艺、日本模式、包豪斯与现代主义设计观念在中国的输入与转译。",
     ["包豪斯", "现代主义", "装饰艺术", "新艺术", "日本", "西方", "传教士", "留学", "跨文化", "国际"],
     ["把一切外来影响都归入现代主义。"],
     ["跨文化传播可跨 S.2/S.3/S.7；本主题只收观念与路径，具体对象归各本体主题。"]),
    ("S.14", "设计主体、职业与团体", "设计师、教育家、工匠、协会、公会、事务所与广告公司。",
     ["设计师", "教育家", "画家", "工匠", "团体", "协会", "公会", "事务所", "工作室", "广告公司"],
     ["把仅列名的人物当作职业群体证据。"],
     ["人物本体归各类型 KU；本主题只收职业与组织化行动。"]),
]

TOPICS = [
    ("S.1", "S.1.1", "都城选址与轴线", ["轴线", "中轴", "选址", "城址", "宫城", "皇城"]),
    ("S.1", "S.1.2", "里坊与坊市制度", ["里坊", "坊市", "坊墙", "夜禁", "街市"]),
    ("S.1", "S.1.3", "都城类型与等级", ["都城", "京城", "陪都", "五京"]),
    ("S.2", "S.2.1", "宫殿与坛庙", ["宫殿", "坛庙", "太庙", "社稷坛", "紫禁城"]),
    ("S.2", "S.2.2", "宗教建筑与塔", ["寺庙", "佛寺", "塔", "石窟", "教堂"]),
    ("S.2", "S.2.3", "民居与聚落", ["民居", "院落", "干栏", "碉楼", "蒙古包"]),
    ("S.2", "S.2.4", "园林营造", ["园林", "造园", "叠山", "理水", "园冶"]),
    ("S.3", "S.3.1", "青花与彩瓷", ["青花", "粉彩", "珐琅", "五彩", "釉里红"]),
    ("S.3", "S.3.2", "窑业组织与官民窑", ["官窑", "民窑", "御窑", "窑厂", "瓷业公司"]),
    ("S.3", "S.3.3", "陶瓷器形与装饰", ["器形", "纹饰", "釉色", "装饰"]),
    ("S.4", "S.4.1", "织造与染织", ["织造", "染织", "云锦", "丝绸", "棉织", "蓝印花布"]),
    ("S.4", "S.4.2", "刺绣与女红", ["刺绣", "绣", "女红", "缂丝"]),
    ("S.4", "S.4.3", "服饰制度与近代改装", ["服饰", "冠服", "旗袍", "中山装", "剪辫"]),
    ("S.5", "S.5.1", "明式与清式家具", ["家具", "明式", "清式", "木作"]),
    ("S.5", "S.5.2", "漆器与髹饰", ["漆器", "髹", "雕漆", "螺钿"]),
    ("S.5", "S.5.3", "玉石与金属器", ["玉器", "铜器", "金银", "景泰蓝"]),
    ("S.6", "S.6.1", "印刷技术", ["石印", "活字", "铅印", "珂罗版", "雕版", "印刷机"]),
    ("S.6", "S.6.2", "出版机构", ["出版社", "书局", "印书馆", "书店", "报馆"]),
    ("S.6", "S.6.3", "书籍装帧", ["装帧", "封面", "版式", "线装", "毛装"]),
    ("S.6", "S.6.4", "报刊与画报", ["报刊", "杂志", "画报", "日报", "期刊"]),
    ("S.7", "S.7.1", "汉字字形演化", ["字形", "篆", "隶", "楷", "草", "甲骨", "金文"]),
    ("S.7", "S.7.2", "活字与字体开发", ["活字", "字模", "铸字", "宋体", "黑体", "仿宋"]),
    ("S.7", "S.7.3", "美术字与图案字", ["美术字", "图案字", "字体设计", "意匠文字"]),
    ("S.7", "S.7.4", "文字改革", ["拉丁化", "简化字", "注音", "国语运动", "文字改革"]),
    ("S.8", "S.8.1", "月份牌与广告画", ["月份牌", "广告画", "招贴", "海报"]),
    ("S.8", "S.8.2", "商标与品牌", ["商标", "品牌", "牌号", "注册商标"]),
    ("S.8", "S.8.3", "包装与商业印刷", ["包装", "装潢", "商业印刷", "纸盒"]),
    ("S.9", "S.9.1", "晚清工艺教育", ["工艺教育", "工艺学堂", "癸卯学制", "艺徒"]),
    ("S.9", "S.9.2", "师范图画手工", ["师范", "图画手工", "手工科", "图画科"]),
    ("S.9", "S.9.3", "实业与职业教育", ["实业学堂", "职业教育", "工业学堂", "艺徒学堂"]),
    ("S.9", "S.9.4", "现代设计学院", ["设计学院", "工艺美术学院", "美术学校", "艺术院", "系科"]),
    ("S.10", "S.10.1", "官办工艺局", ["工艺局", "劝工", "习艺所", "工艺传习"]),
    ("S.10", "S.10.2", "实业奖励与专利", ["专利", "奖励章程", "商部", "农工商部", "实业"]),
    ("S.10", "S.10.3", "博览会与国货运动", ["博览会", "劝业会", "国货", "赛会", "陈列所"]),
    ("S.11", "S.11.1", "动力与工作母机", ["蒸汽机", "机床", "发动机", "电力", "锅炉"]),
    ("S.11", "S.11.2", "造船与交通机械", ["轮船", "机车", "铁路", "汽车", "飞机", "船政"]),
    ("S.11", "S.11.3", "军工与机器局", ["制造局", "机器局", "军械", "兵工厂", "船政局"]),
    ("S.12", "S.12.1", "照相馆与摄影", ["照相", "摄影", "照相馆", "影楼"]),
    ("S.12", "S.12.2", "电影与视觉娱乐", ["电影", "影院", "影戏"]),
    ("S.12", "S.12.3", "博览会与陈列", ["博览会", "陈列", "展览会", "展览"]),
    ("S.13", "S.13.1", "西方工艺与设计输入", ["西方", "欧洲", "传教士", "外销", "进口"]),
    ("S.13", "S.13.2", "日本模式与转译", ["日本", "日籍", "留日", "东洋", "明治"]),
    ("S.13", "S.13.3", "现代主义在中国", ["包豪斯", "现代主义", "装饰艺术", "新艺术", "构成主义"]),
    ("S.14", "S.14.1", "设计师与教育家", ["设计师", "教育家", "建筑师", "工艺家"]),
    ("S.14", "S.14.2", "行业协会与职业群体", ["协会", "公会", "研究会", "团体", "学会"]),
    ("S.14", "S.14.3", "设计机构与事务所", ["事务所", "工作室", "广告公司", "设计部", "图案馆"]),
]


def members_for(units: list[dict], keywords: list[str]) -> list[dict]:
    return [u for u in units if any(k in u["text"] for k in keywords)]


def main() -> int:
    units = load_units()
    claims = load_claims()
    snapshot = {
        "generated": TODAY,
        "units": len(units),
        "claims": len(claims),
        "unit_digest": hashlib.sha256("".join(u["ref"] for u in units).encode("utf-8")).hexdigest(),
        "claim_digest": hashlib.sha256(json.dumps(claims, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest(),
    }
    STATE.mkdir(parents=True, exist_ok=True)
    snapshot_path = STATE / "synthesis-input-2026-12-14.json"
    snapshot_path.write_text(json.dumps(snapshot, ensure_ascii=False, indent=2) + NL, encoding="utf-8")
    OUT.mkdir(parents=True, exist_ok=True)

    candidates = []
    theme_by_code = {}
    for code, name, scope, keywords, counter, impact in THEMES:
        members = members_for(units, keywords)
        docs = sorted({d for u in members for d in u["doc_ids"]})
        support = members[:30]
        claim_ids = [c.get("claim_id") for c in claims if any(k in str(c.get("statement_zh", "")) for k in keywords)][:5]
        state = "ready_for_review" if len(docs) >= 3 and len(members) >= 8 else "needs_evidence"
        cid = f"2026-12-14-synthesis-52ch:theme-{code}"
        payload = {
            "knowledge_match": {"status": "novel", "target_refs": [], "notes": "工作区无 Theme/Topic 结构，属于首次结构候选。"},
            "target_level": "theme",
            "proposed_code": code,
            "name": name,
            "scope": scope,
            "supporting_units": [u["ref"] for u in support],
            "supporting_claims": claim_ids,
            "supporting_sources": docs,
            "member_count": len(members),
            "cross_source_independence": f"{len(docs)} 个独立 doc_id",
            "boundary": impact,
            "counterexamples": counter,
            "hierarchy_impact": f"若采纳，将在 Domain chinese-design-history 下新增 Theme {code}，并吸收约 {len(members)} 个 KU；不改现有 KU 字段。",
            "open_questions": ["成员关键词召回可能混入相邻主题，需人工复核前 30 个支持单元。", "Topic 切分与边界待 build-hierarchy 审查。"],
        }
        theme_by_code[code] = name
        candidates.append({
            "candidate_id": cid, "origin_type": "knowledge", "origin_ref": snapshot_path.relative_to(ROOT).as_posix(),
            "candidate_type": "theme", "payload": payload, "state": state,
            "decision": {"status": "pending", "reason": None, "decided_by": None, "decided_at": None},
            "created_at": TODAY, "updated_at": TODAY,
        })

    for parent, code, name, keywords in TOPICS:
        members = members_for(units, keywords)
        docs = sorted({d for u in members for d in u["doc_ids"]})
        state = "ready_for_review" if len(docs) >= 2 and len(members) >= 5 else "needs_evidence"
        cid = f"2026-12-14-synthesis-52ch:topic-{code}"
        payload = {
            "knowledge_match": {"status": "novel", "target_refs": [], "notes": "工作区无 Topic 结构，属于首次结构候选。"},
            "target_level": "topic",
            "proposed_code": code,
            "name": name,
            "parent_theme_candidate": f"2026-12-14-synthesis-52ch:theme-{parent}",
            "parent_theme_name": theme_by_code.get(parent, ""),
            "supporting_units": [u["ref"] for u in members[:20]],
            "supporting_sources": docs,
            "member_count": len(members),
            "boundary": f"只收与“{name}”直接相关的对象；父主题其他 Topic 的成员不在此重复计数。",
            "counterexamples": ["关键词命中但语义属于相邻 Topic 的对象需剔除。"],
            "hierarchy_impact": f"若采纳，将在 Theme {parent} 下新增 Topic {code}。",
            "open_questions": ["成员召回需人工复核。", "与相邻 Topic 的边界待审查。"],
        }
        candidates.append({
            "candidate_id": cid, "origin_type": "knowledge", "origin_ref": snapshot_path.relative_to(ROOT).as_posix(),
            "candidate_type": "topic", "payload": payload, "state": state,
            "decision": {"status": "pending", "reason": None, "decided_by": None, "decided_at": None},
            "created_at": TODAY, "updated_at": TODAY,
        })

    with (OUT / "candidate-ledger.jsonl").open("w", encoding="utf-8", newline=NL) as handle:
        for candidate in candidates:
            handle.write(json.dumps(candidate, ensure_ascii=False) + NL)
    manifest = {
        "work_package": "2026-12-14-synthesis-52ch",
        "profile": "synthesis-v1",
        "goal": "首次全库综合：从 1635 KU / 512 claims 生成受证据约束的 Theme/Topic 候选，不写 structure。",
        "inputs": snapshot,
        "outputs": {"candidate_ledger": "06-runtime/automation/2026-12-14-synthesis-52ch/candidate-ledger.jsonl", "candidates": len(candidates),
                    "themes": len(THEMES), "topics": len(TOPICS),
                    "ready_for_review": sum(1 for c in candidates if c["state"] == "ready_for_review"),
                    "needs_evidence": sum(1 for c in candidates if c["state"] == "needs_evidence")},
        "boundary": "Cluster/Theme/Topic 只是发现候选；未修改 structure，未改 KU 字段，未建关系。",
    }
    (OUT / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + NL, encoding="utf-8")
    summary = ("# 首次全库综合候选" + NL + NL +
               f"- 输入：{len(units)} KU、{len(claims)} claims" + NL +
               f"- Theme 候选：{len(THEMES)}；Topic 候选：{len(TOPICS)}" + NL +
               f"- ready_for_review：{manifest['outputs']['ready_for_review']}；needs_evidence：{manifest['outputs']['needs_evidence']}" + NL + NL +
               "## 边界" + NL + NL +
               "- 这只是发现候选，不是正式结构；Theme/Topic 未写入 `04-knowledge/structure`。" + NL +
               "- 成员由标题/摘要关键词召回，支持单元列表仅供复核，不能替代人工边界审查。" + NL +
               "- 未建关系，未改 KU 字段。" + NL)
    (OUT / "summary.md").write_text(summary, encoding="utf-8", newline=NL)
    print(json.dumps({"units": len(units), "claims": len(claims), "themes": len(THEMES), "topics": len(TOPICS), "candidates": len(candidates), "ready": manifest["outputs"]["ready_for_review"], "needs": manifest["outputs"]["needs_evidence"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
