#!/usr/bin/env python3
"""Mechanical fixes from the system review (no rule or checker changes)."""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(sys.argv[1]).resolve()
NL = chr(10)
TODAY = "2026-12-14"
UNITS = ROOT / "04-knowledge" / "units"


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


def sha(path: Path) -> str:
    return "sha256:" + hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def write_if_missing(path: Path, content: str) -> bool:
    if path.exists():
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline=NL)
    return True


def main() -> int:
    created = []
    # 1) Candidate queues referenced by 01-domain/index.md.
    dim_cand = ROOT / "04-knowledge" / "structure" / "dimension-candidates.md"
    if write_if_missing(dim_cand, "# 维度候选观察队列" + NL + NL +
                        "当前无待审维度候选。A–E 仍是 `pilot` 分析轴，未发生维度晋升、拆分或合并。" + NL):
        created.append(dim_cand.relative_to(ROOT).as_posix())
    type_cand = ROOT / "04-knowledge" / "structure" / "taxonomy" / "type-candidates.md"
    if write_if_missing(type_cand, "# 类型候选观察队列" + NL + NL +
                        "当前无待审类型候选。8 类基础 KU 类型保持不变，未新增废弃类型。" + NL):
        created.append(type_cand.relative_to(ROOT).as_posix())

    # 2) Output index pages referenced by index-layering-contract.md.
    index_dir = ROOT / "05-outputs" / "index"
    index_dir.mkdir(parents=True, exist_ok=True)
    groups = {"persons": [], "places": [], "publications": [], "works": []}
    for path in sorted(UNITS.rglob("*.md")):
        fm = frontmatter(path.read_text(encoding="utf-8"))
        typ = str(fm.get("type", ""))
        if typ in groups:
            groups[typ].append((str(fm.get("title", path.stem)), path))
    titles = {"persons": "人物索引", "places": "地点索引", "publications": "出版物索引", "works": "作品索引"}
    for folder, items in groups.items():
        lines = [f"# {titles[folder]}", "", f"共 {len(items)} 条。", "",
                 "| 标题 | KU |", "|---|---|"]
        for title, path in items:
            rel = "../../04-knowledge/units/" + path.relative_to(UNITS).as_posix()
            lines.append(f"| {title} | [{path.name}]({rel}) |")
        target = index_dir / f"{folder}.md"
        if write_if_missing(target, NL.join(lines) + NL):
            created.append(target.relative_to(ROOT).as_posix())
    index_md = index_dir / "index.md"
    if write_if_missing(index_md, ("# 输出索引" + NL + NL +
                                   f"- 人物：{len(groups['persons'])}" + NL +
                                   f"- 地点：{len(groups['places'])}" + NL +
                                   f"- 出版物：{len(groups['publications'])}" + NL +
                                   f"- 作品：{len(groups['works'])}" + NL + NL +
                                   "- [人物索引](persons.md)" + NL +
                                   "- [地点索引](places.md)" + NL +
                                   "- [出版物索引](publications.md)" + NL +
                                   "- [作品索引](works.md)" + NL +
                                   "- [输出 gallery](output-gallery.md)" + NL)):
        created.append(index_md.relative_to(ROOT).as_posix())

    # 3) Knowledge graph 2D manifest.
    data_json = ROOT / "05-outputs" / "knowledge-graph-data.json"
    data_js = ROOT / "05-outputs" / "knowledge-graph-data.js"
    manifest_path = ROOT / "05-outputs" / "knowledge-graph-2d-manifest.json"
    if not manifest_path.exists():
        nodes = links = 0
        if data_json.is_file():
            data = json.loads(data_json.read_text(encoding="utf-8-sig"))
            nodes = len(data.get("nodes", []))
            links = len(data.get("links", []))
        manifest = {"generated": TODAY, "schema": "knowledge-graph-2d-v1",
                    "data_files": {p.name: sha(p) for p in (data_json, data_js) if p.is_file()},
                    "node_count": nodes, "link_count": links,
                    "boundary": "关系图当前为 0 links；节点来自 04-knowledge/units。"}
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + NL, encoding="utf-8", newline=NL)
        created.append(manifest_path.relative_to(ROOT).as_posix())

    # 4) Disambiguation for the two cross-type name groups.
    notes = {
        "institutions/nirenzhang.md": "泥人张作为家族作坊/机构条目；技艺传统见 terms/nirenzhang.md。",
        "terms/nirenzhang.md": "泥人张作为彩塑技艺传统条目；家族作坊见 institutions/nirenzhang.md。",
        "publications/wanxiang.md": "《万象》作为期刊出版物条目；单件作品见 works/wanxiang.md。",
        "works/wanxiang.md": "万象作为作品条目；期刊出版物见 publications/wanxiang.md。",
    }
    for rel, note in notes.items():
        path = UNITS / rel
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        if "disambiguation:" in text:
            continue
        text = text.replace("created:", f"disambiguation: \"{note}\"" + NL + "created:", 1)
        path.write_text(text, encoding="utf-8")
        created.append(rel + " (disambiguation)")

    print(json.dumps({"created": created}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
