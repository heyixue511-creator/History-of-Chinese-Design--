#!/usr/bin/env python3
"""Build a reviewed pilot relation layer from explicit KU facts."""
from __future__ import annotations

import hashlib
import json
import os
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(sys.argv[1]).resolve()
UNITS = ROOT / "04-knowledge" / "units"
OUT = ROOT / "06-runtime" / "automation" / "2026-12-14-relation-pilot"
TODAY = "2026-12-14"
NL = chr(10)

RELATIONS = [
    ("publications/shengshi-weiyan.md", "authored_by", "persons/zheng-guanying.md", "郑观应著《盛世危言》。"),
    ("publications/haiguo-tuzhi.md", "authored_by", "persons/wei-yuan.md", "魏源编著《海国图志》。"),
    ("publications/quxuepian.md", "authored_by", "persons/zhang-zhidong.md", "张之洞著《劝学篇》。"),
    ("publications/tiangong-kaiwu.md", "authored_by", "persons/song-yingxing.md", "宋应星著《天工开物》。"),
    ("publications/nongzheng-quanshu.md", "authored_by", "persons/xu-guangqi.md", "徐光启著《农政全书》。"),
    ("publications/yuanye.md", "authored_by", "persons/ji-cheng.md", "计成著《园冶》。"),
    ("works/nahan.md", "created_by", "persons/lu-xun.md", "鲁迅设计《呐喊》封面。"),
    ("works/zhongshanling.md", "created_by", "persons/lv-yanzhi.md", "吕彦直设计中山陵。"),
    ("works/hujing-kaicai-tu-1896.md", "created_by", "persons/wu-youru.md", "吴友如参与《沪景开彩图》设计。"),
    ("institutions/huishiyuan.md", "part_of", "institutions/fujian-chuanzheng-xuetang.md", "绘事院隶属福建船政学堂。"),
    ("institutions/yipu.md", "part_of", "institutions/fujian-chuanzheng-xuetang.md", "艺圃隶属福建船政学堂。"),
    ("institutions/fujian-chuanzheng-xuetang.md", "part_of", "institutions/fuzhou-chuanzhengju.md", "福建船政学堂隶属福州船政局。"),
    ("institutions/jiangnan-zhizao-gongyi-xuetang.md", "part_of", "institutions/jiangnan-zhizao-zongju.md", "江南制造局工艺学堂隶属江南制造局。"),
    ("institutions/shangwu-yinshuguan-tuhuabu.md", "part_of", "institutions/shangwu-yinshuguan.md", "商务印书馆图画部隶属商务印书馆。"),
    ("institutions/liangjiang-shifan-xuetang.md", "located_at", "places/nanjing.md", "两江师范学堂在南京。"),
    ("institutions/shangwu-yinshuguan.md", "located_at", "places/shanghai.md", "商务印书馆在上海。"),
    ("institutions/dian-shizhai-yinshuju.md", "located_at", "places/shanghai.md", "点石斋印书局在上海。"),
    ("institutions/fujian-chuanzheng-xuetang.md", "located_at", "places/fuzhou.md", "福建船政学堂在福州。"),
    ("publications/dianshizhai-huabao.md", "published_by", "institutions/dian-shizhai-yinshuju.md", "《点石斋画报》由点石斋印书局出版。"),
    ("events/nanyang-quanyehui.md", "occurred_at", "places/nanjing.md", "南洋劝业会在南京举办。"),
    ("persons/cai-yuanpei.md", "associated_institution", "institutions/aiguo-nvxiao.md", "蔡元培任上海爱国女校校长。"),
    ("persons/shen-shou.md", "associated_institution", "institutions/tongli-xiuxiao.md", "沈寿创办同立绣校。"),
    ("persons/shen-shou.md", "associated_institution", "institutions/shangbu-xiugongke.md", "沈寿任商部绣工科总理/总教习。"),
    ("persons/zhang-zhidong.md", "associated_institution", "institutions/hubei-gongyi-xuetang.md", "张之洞创办湖北工艺学堂。"),
    ("persons/zhang-zhidong.md", "associated_institution", "institutions/liangjiang-shifan-xuetang.md", "张之洞创办三江/两江师范学堂。"),
    ("persons/li-hongzhang.md", "associated_institution", "institutions/jiangnan-zhizao-zongju.md", "李鸿章奏设江南制造局。"),
    ("persons/zuo-zongtang.md", "associated_institution", "institutions/fujian-chuanzheng-xuetang.md", "左宗棠奏设福建船政学堂。"),
]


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


def first_evidence(text: str) -> str:
    start = text.find("sources:")
    end = text.find("created:", start)
    block = text[start:end]
    if "  - citation:" not in block:
        return ""
    first = block.split("  - citation:", 1)[1].split("  - citation:", 1)[0]
    loc = re.search(r"location:\s*\"([^\"]+)\"", first)
    source = re.search(r"source_file:\s*(\S+)", first)
    if not source:
        return ""
    return f"{source.group(1)}#{loc.group(1)}" if loc else source.group(1)


def append_relation(text: str, relation_type: str, target: str, target_type: str, note: str, evidence: str) -> str:
    close = text.find("\n---", 3)
    fm = text[:close]
    block = (f"  - relation_type: {relation_type}" + NL +
             f"    target: {target}" + NL +
             f"    target_type: {target_type}" + NL +
             f"    note: \"{note}\"" + NL +
             f"    evidence_ref: \"{evidence}\"" + NL +
             "    confidence: medium" + NL +
             "    relation_source: explicit" + NL +
             "    review_status: evidence_backed_relation" + NL)
    if re.search(r"(?m)^relations:\s*$", fm):
        # Insert at the end of the existing relations block (before the first following top-level key).
        match = re.search(r"(?ms)^relations:\s*$.*?(?=^\S|\Z)", fm)
        if match:
            insert_at = match.end()
            fm = fm[:insert_at] + ("" if fm[:insert_at].endswith(NL) else NL) + block + fm[insert_at:]
            return fm + text[close:]
    insert = "relations:" + NL + block
    return fm + NL + insert + text[close:]


def main() -> int:
    valid_types = set(yaml.safe_load((ROOT / ".agents/skills/01-intake/ingest/references/relation-types.yml").read_text(encoding="utf-8-sig"))["types"])
    OUT.mkdir(parents=True, exist_ok=True)
    candidates = []
    plans = []
    for source_rel, relation_type, target_rel, note in RELATIONS:
        if relation_type not in valid_types:
            raise SystemExit(f"invalid relation type: {relation_type}")
        source = UNITS / source_rel
        target = UNITS / target_rel
        if not source.is_file() or not target.is_file():
            raise SystemExit(f"missing endpoint: {source_rel} -> {target_rel}")
        source_text = source.read_text(encoding="utf-8")
        target_fm = frontmatter(target.read_text(encoding="utf-8"))
        target_type = str(target_fm.get("type", ""))
        if not target_type:
            raise SystemExit(f"target type missing: {target_rel}")
        relative_target = Path(os.path.relpath(target, source.parent)).as_posix()
        evidence = first_evidence(source_text)
        before = source.read_bytes()
        after_text = append_relation(source_text, relation_type, relative_target, target_type, note, evidence)
        after = after_text.encode("utf-8")
        source.write_bytes(after)
        candidate_id = f"2026-12-14-relation-pilot:{relation_type}-{Path(source_rel).stem}-{Path(target_rel).stem}"
        candidates.append({
            "candidate_id": candidate_id, "origin_type": "knowledge", "origin_ref": source_rel,
            "candidate_type": "relation",
            "payload": {"source": source_rel, "source_type": frontmatter(source_text).get("type", ""),
                        "target": target_rel, "target_type": target_type, "relation_type": relation_type,
                        "note": note, "evidence_ref": evidence, "relation_source": "explicit",
                        "review_status": "evidence_backed_relation",
                        "knowledge_match": {"status": "novel", "target_refs": [], "notes": "关系层首次建立。"}},
            "evidence_refs": [evidence] if evidence else [], "state": "approved",
            "decision": {"status": "approved", "reason": "来源事实明确的机构/作者/地点关系。", "decided_by": "Agent", "decided_at": TODAY},
            "created_at": TODAY, "updated_at": TODAY,
        })
        plans.append({"action": "update", "target_ref": source_rel, "candidate_id": candidate_id,
                      "before_sha256": "sha256:" + hashlib.sha256(before.replace(b"\r\n", b"\n")).hexdigest(),
                      "after_sha256": "sha256:" + hashlib.sha256(after.replace(b"\r\n", b"\n")).hexdigest(),
                      "relation_type": relation_type, "target": target_rel})
    with (OUT / "candidate-ledger.jsonl").open("w", encoding="utf-8", newline=NL) as handle:
        for row in candidates:
            handle.write(json.dumps(row, ensure_ascii=False) + NL)
    with (OUT / "apply-plan.jsonl").open("w", encoding="utf-8", newline=NL) as handle:
        for row in plans:
            handle.write(json.dumps(row, ensure_ascii=False) + NL)
    manifest = {"work_package": "2026-12-14-relation-pilot", "profile": "relation-pilot-v1",
                "goal": "从 KU 明确事实建立首批 KU-KU 关系，重建 relation-index。",
                "date": TODAY, "relations": len(RELATIONS), "candidates": len(candidates),
                "boundary": "只收作者/创作者/隶属/地点/出版关系；未收仅共现或层级候选。"}
    (OUT / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + NL, encoding="utf-8")
    summary = ("# 关系层试点" + NL + NL + f"- 关系：{len(RELATIONS)} 条" + NL +
               "- 类型：authored_by、created_by、part_of、located_at、published_by、occurred_at、associated_institution" + NL +
               "- 全部来自 KU 的明确来源事实；inverse 由 relation-index 生成。" + NL)
    (OUT / "summary.md").write_text(summary, encoding="utf-8", newline=NL)
    print(json.dumps({"relations": len(RELATIONS)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
