#!/usr/bin/env python3
"""Apply the mechanical-history re-read corrections to its candidate ledger."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

NL = chr(10)
ROOT = Path(sys.argv[1]).resolve()
DOC = "1992-zhangbaichun-zhongguo-jindai-jixie-jianshi"
PKG = ROOT / "03-processing" / DOC
NOW = "2026-12-14T03:00:00+08:00"


def sha256_file(path: Path) -> str:
    raw = path.read_bytes().replace(bytes((13, 10)), bytes((10,)))
    return "sha256:" + hashlib.sha256(raw).hexdigest()


def main() -> int:
    blocks = [json.loads(line) for line in (PKG / "source-map.jsonl").read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    rows = [json.loads(line) for line in (PKG / "candidate-ledger.jsonl").read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    by_id = {r["candidate_id"]: r for r in rows}

    def find_block(chapter_word: str, line: int) -> dict:
        for b in blocks:
            if chapter_word in b["source_file"] and b["line_start"] <= line <= b["line_end"]:
                return b
        raise SystemExit(f"no block for {chapter_word} L{line}")

    def add_unit(suffix: str, unit_type: str, slug: str, title: str, summary: str, chapter_word: str, line: int,
                 fields: dict, intent: str = "approve", extra_refs: list[str] | None = None) -> None:
        if f"{DOC}:cand-unit-{suffix}" in by_id:
            return
        block = find_block(chapter_word, line)
        refs = [f"{block['source_file']}#L{block['line_start']}-L{block['line_end']}"]
        if extra_refs:
            refs.extend(extra_refs)
        row = {
            "candidate_id": f"{DOC}:cand-unit-{suffix}",
            "origin_type": "source",
            "origin_ref": block["source_file"],
            "candidate_type": "unit",
            "payload": {
                "knowledge_match": {"status": "novel", "target_refs": [], "notes": "补立项；待与同题 KU 合并。"},
                "unit_type": unit_type,
                "proposed_slug": slug,
                "title": title,
                "summary": summary,
                "source_span": {"line_start": block["line_start"], "line_end": block["line_end"], "block_ids": [block["block_id"]], "chapter": chapter_word},
                "proposed_fields": fields,
            },
            "evidence_refs": refs,
            "state": "needs_evidence",
            "decision": {"status": "pending", "reason": None, "decided_by": None, "decided_at": None},
            "review_intent": intent,
            "created_at": NOW,
            "updated_at": NOW,
        }
        rows.append(row)

    add_unit("076", "person", "shen-baozhen", "沈葆桢", "洋务派代表；1867年采日意格建议在福建船政学堂设法文学堂绘事院，次年设艺圃；1875年奏派船政学生赴法；1875年购凿山钢钻开采台湾鸡笼煤矿。", "第一章", 42, {"occupation": "官员", "contribution_scope": "福建船政、绘事院、船政留学"}, "approve",
             ["md/《中国近代机械简史》_第一篇 第一章 创办军事工业.md#L64-L64", "md/《中国近代机械简史》_第一篇 第二章 民用机械的输入与民营机械工业.md#L7-L7", "md/《中国近代机械简史》_第一篇 第四章 机械工程教育的肇始.md#L17-L17"])
    add_unit("077", "person", "zhang-zhidong", "张之洞", "洋务派官员；主张“中体西用”，建议设厂制造新式织机、农器；其主张在甲午前未成为国策。", "第二章", 9, {"occupation": "官员", "contribution_scope": "中体西用、机器制造主张"}, "approve",
             ["md/《中国近代机械简史》_第一篇 第三章 近代机械的仿制.md#L9-L9"])
    add_unit("078", "person", "ri-yige", "日意格", "法国人，福州船政局监督；拟定留洋章程与五年教学计划，并编《福州船政学堂常用技术词典》《法汉袖珍词典》。", "第一章", 64, {"nationality": "法国", "occupation": "船政监督、技术专家"}, "approve",
             ["md/《中国近代机械简史》_第一篇 第四章 机械工程教育的肇始.md#L17-L17"])
    add_unit("079", "person", "guo-songtao", "郭嵩焘", "在1874年海防筹议中建议“令沿海商人广开机器局”，制备轮船和机器；本段与丁日昌、郑观应并列论述。", "第三章", 9, {"occupation": "官员、外交家"}, "defer")
    add_unit("080", "term", "qiche", "汽车", "交通机械；1901年匈牙利人黎恩斯输入上海两辆汽车，1902年在租界行驶；清政府1902年进口一辆4马力汽油机汽车供慈禧游览。", "第二章", 17, {"term_original": "汽车", "term_zh": "汽车", "definition": "以内燃机为动力的道路机动车"}, "approve")
    add_unit("081", "publication", "jiangshang-xunzhang", "奖给商勋章程", "1906年清政府颁布，含与《振兴工艺给奖章程》类似的奖励发明与仿造内容；本段仅提及章程名。", "第三章", 11, {}, "defer")
    add_unit("082", "publication", "zanxing-gongyipin-jiangli-zhangcheng", "暂行工艺品奖励章程", "1912年北京政府工商部制订的第一个专利法令，共13条；对发明授予五年以内专利权，对改良授予褒奖状。", "第三章", 11, {"publication_year": "1912"}, "approve")

    # claim 001: remove unsourced "objectively started modernisation".
    c1 = by_id[f"{DOC}:cand-claim-001"]
    c1["payload"]["claim_text"] = "洋务派以“自强、御侮、靖内患、求富”为口号，引进和仿制近代船炮，以维护清王朝统治。"
    c1["payload"]["support_note"] = "b0019 列洋务派代表与“自强、御侮、靖内患、求富”口号；b0021 记曾国藩“师夷智以造炮制船”奏议。来源未出现“客观启动近代化”的表述。"
    # claim 008: remove duplicated machine-tool phrase.
    c8 = by_id[f"{DOC}:cand-claim-008"]
    c8["payload"]["claim_text"] = "中国近代机械仿制从蒸汽机、轮船、机床起步，逐步扩展到内燃机与航空机械。"
    c8["payload"]["support_note"] = "b0074、b0075 记早期蒸汽机与轮船；b0080 记机床与船用蒸汽机；b0084 记内燃机仿制；航空机械见第三章末。"
    # 蒸汽机车 primary span -> ch3 L38.
    u69 = by_id[f"{DOC}:cand-unit-069"]
    b83 = find_block("第三章", 38)
    u69["payload"]["source_span"] = {"line_start": 38, "line_end": 39, "block_ids": ["b0083"], "chapter": "第三章"}
    if "md/《中国近代机械简史》_第一篇 第三章 近代机械的仿制.md#L38-L39" not in u69["evidence_refs"]:
        u69["evidence_refs"].append("md/《中国近代机械简史》_第一篇 第三章 近代机械的仿制.md#L38-L39")
    # Minor field corrections.
    u35 = by_id[f"{DOC}:cand-unit-035"]
    if isinstance(u35["payload"].get("proposed_fields"), dict):
        u35["payload"]["proposed_fields"]["founded_year"] = "1880（开工；1878 请购）"
    u49 = by_id[f"{DOC}:cand-unit-049"]
    if isinstance(u49["payload"].get("proposed_fields"), dict):
        u49["payload"]["proposed_fields"]["date_range"] = "19世纪60年代至1895年"
    u74 = by_id[f"{DOC}:cand-unit-074"]
    u74["payload"]["summary"] = "内燃机的一种，20世纪初中国民营厂仿制；1913年广州协同和机器厂仿制40马力柴油机。"

    # Union block -> candidate refs for all candidates (fixes orphan claims; keeps agent refs).
    for r in rows:
        for block_id in r["payload"].get("source_span", {}).get("block_ids", []):
            for b in blocks:
                if b["block_id"] == block_id:
                    if r["candidate_id"] not in b["candidate_refs"]:
                        b["candidate_refs"].append(r["candidate_id"])
                    break
    for b in blocks:
        if b["candidate_refs"]:
            b["no_candidate_reason"] = None
        elif not b.get("no_candidate_reason"):
            b["no_candidate_reason"] = f"{b['block_type']}块：{b['notes'][:60]}；无独立候选，由语义单元承载。"

    with (PKG / "candidate-ledger.jsonl").open("w", encoding="utf-8", newline=NL) as handle:
        for r in rows:
            handle.write(json.dumps(r, ensure_ascii=False) + NL)
    with (PKG / "source-map.jsonl").open("w", encoding="utf-8", newline=NL) as handle:
        for b in blocks:
            handle.write(json.dumps(b, ensure_ascii=False) + NL)

    # Summary: remove the false "all pending / workspace empty" claim.
    summary = (PKG / "summary.md").read_text(encoding="utf-8-sig")
    summary = summary.replace("全部 `needs_evidence` / `pending`", "初建时全部 needs_evidence，写回后 85 approved / 6 deferred")
    summary = summary.replace("本工作区 `04-knowledge` 为空模板", "本工作区在机械简史之前已有试点包 KU")
    (PKG / "summary.md").write_text(summary, encoding="utf-8", newline=NL)

    manifest = json.loads((PKG / "manifest.json").read_text(encoding="utf-8-sig"))
    manifest["candidate_counts"] = {"total": len(rows), "by_type": {"unit": sum(1 for r in rows if r["candidate_type"] == "unit"), "claim": sum(1 for r in rows if r["candidate_type"] == "claim")}}
    for name in ("source-map.jsonl", "semantic-units.jsonl", "candidate-ledger.jsonl", "summary.md"):
        manifest["output_hashes"][name] = sha256_file(PKG / name)
    (PKG / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + NL, encoding="utf-8", newline=NL)
    print(json.dumps({"rows": len(rows), "units": manifest["candidate_counts"]["by_type"]["unit"], "claims": manifest["candidate_counts"]["by_type"]["claim"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
