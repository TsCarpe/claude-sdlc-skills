#!/usr/bin/env python3
"""从 doc.json 块文本提取引用清单（平台质检引用下钻的现算入口）。

`parse_doc --refs-out` 是解析期 sidecar（本地梳理会话产出）；平台质检链路不产 sidecar，
质检时用本脚本从已落盘的 `intake/doc-<日期>.json` 块文本现算清单。只认块文本里的
markdown 链接（解析器已把 cite / 网页链接渲染为 `[标题](URL)`，URL 含空格或括号时为
`[标题](<URL>)`）；图片与代码块里的同形文本不算。

与 sidecar 的差异（接口约定，平台提示词与测试依赖，勿擅自改）：
  - 按 URL 去重，保留首个宿主；sidecar 是逐处一条
  - 无 URL 的 `@标题`（sidecar 记 unmapped）与裸 URL 形态（空锚文本 / 锚文本等于 URL）
    从块文本无法辨认，不入清单
  - kind / docId / fileType 按 URL 路径推断，推断不出记 web；飞书系域名下 /docx/ 的普通链接
    （<a> 形态，块文本里就是 [标题](URL)）同样记 doc / fileType=docx——sidecar 把一切 <a> 记 web，
    但它是最常见的飞书文档引用形态，记 web 会让下钻直接判 unread

输出：`{"generator": "extract-refs/1", "refs": [{title, url, blockId, context, kind, state,
[, docId, fileType][, note]]}`。只读输入文件，不联网、不写库。

退出码：0 成功 / 2 输入读不出或不是合法 JSON / 3 用法错误。
用法：
  extract_refs.py --doc intake/doc-<日期>.json [--out <清单落径>]
  extract_refs.py --self-test
`--out` 缺省 = 与 doc.json 同目录的 `refs-links-<日期>.json`（日期取自 doc 文件名）。
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import tempfile
from pathlib import Path

GENERATOR = "extract-refs/1"
_CTX = 40  # 宿主块文本里链接前后各取的上下文字数（与 parse_doc sidecar 同值）
# 文档引用 URL 的路径前缀 → file-type（docId 取前缀后一段）。wiki/sheets/base 与 parse_doc._DOC_PATH
# 同款；docx 是本脚本按 URL 路径多认的一项——parse_doc 不给 file-type="docx" 的 cite 拼 URL
# 是因为该取值未取证，而 /docx/<token> 作为访问路径没有疑问。
# 只有飞书系域名或相对路径（解析时未传 --url）才按文档引用推断——任意站点的 /wiki/ 是网页
_DOC_PREFIX = {"wiki": "wiki", "docx": "docx", "sheets": "sheets", "base": "bitable"}
_DOC_HOSTS = ("feishu.cn", "feishu.com", "larksuite.com", "doubao.com")
# `[文本](URL)` 或 `[文本](<URL>)`。文本可含转义的 \[ \]；URL 无尖括号时允许成对的
# 单层括号（如维基百科链接）；`![…](…)` 是图片、`\[` 开头是转义后的字面方括号，都不算链接
# （均由解析器 _md_link 的输出形态反推）。解析器在 URL 含空格**或括号**时才输出 <URL> 形态，
# 所以尖括号内必须允许空白——此前照搬「URL 不含空白」会漏掉含空格的 URL（解析器合法输出）
_LINK = re.compile(r"(?<![!\\])\[((?:\\.|[^\]\\])*)\]\(\s*(?:<([^<>\n]+)>|"
                   r"([^\s()]+(?:\([^()\s]*\)[^\s()]*)*))\s*\)")
_DOC_URL = re.compile(r"^(?:https?://([^/]+))?/(wiki|docx|sheets|base)/([^/?#\s]+)")


class _ArgParser(argparse.ArgumentParser):
    """用法错误 exit 3（argparse 默认 exit 2，与「输入不合法」撞码——同 parse_doc 约定）"""

    def error(self, message):
        self.print_usage(sys.stderr)
        print(f"用法错误：{message}", file=sys.stderr)
        sys.exit(3)


def _unescape(text: str) -> str:
    return text.replace("\\[", "[").replace("\\]", "]")


def _classify(url: str):
    """按 URL 路径推断条目类别：文档引用带 docId / fileType；其余记 web"""
    m = _DOC_URL.match(url)
    if not m or (m.group(1) and not m.group(1).endswith(_DOC_HOSTS)):
        return {"kind": "web", "state": "linked"}
    entry = {"kind": "doc", "state": "linked", "docId": m.group(3),
             "fileType": _DOC_PREFIX[m.group(2)]}
    if url.startswith("/"):
        entry["note"] = "相对路径（解析时未传 --url）——下钻前补全文档域名"
    return entry


def extract(doc: dict) -> list[dict]:
    """返回引用条目列表（按 URL 去重，保留首个宿主）。扫描范围与 parse_doc 的宿主回挂
    同款：块 text + cells 全列 + 评论块的 thread / quote；code 块跳过。"""
    refs: list[dict] = []
    seen: set[str] = set()
    blocks = doc.get("blocks")
    if not isinstance(blocks, list):
        return refs
    for raw in blocks:
        if not isinstance(raw, dict) or raw.get("type") == "code":
            continue
        block_id = raw.get("id")
        pieces: list[object] = [raw.get("text")]
        cells = raw.get("cells")
        if isinstance(cells, list):
            pieces.extend(cells)
        if raw.get("type") == "comment":
            pieces.extend(str(m.get("text") or "") for m in (raw.get("thread") or [])
                          if isinstance(m, dict))
            pieces.append(raw.get("quote"))
        for piece in pieces:
            if not isinstance(piece, str):
                continue
            for m in _LINK.finditer(piece):
                url = (m.group(2) or m.group(3) or "").strip()
                if not url or url.startswith("#") or url in seen:
                    continue
                seen.add(url)
                title = _unescape(m.group(1)).strip()
                refs.append({"title": title, "url": url, "blockId": block_id, **_classify(url),
                             "context": piece[max(0, m.start() - _CTX):m.end() + _CTX].strip()})
    return refs


def _self_test() -> int:
    """内置自测：链接形态识别、图片 / 代码块排除、去重、宿主回挂、类别推断"""
    doc = {"blocks": [
        {"id": "b1", "text": "判断逻辑详见：[Z-score 文档](https://example.feishu.cn/wiki/X)，"
                              "另见[含括号](<https://example.invalid/a(b)>)与"
                              "[维基](https://example.invalid/wiki/Foo_(bar))"},
        {"id": "b2", "text": "同上：[Z-score 文档](https://example.feishu.cn/wiki/X)"},
        {"id": "b3", "cells": ["见 [外部规则](https://example.invalid/a)"]},
        {"id": "b4", "text": "![图](https://example.invalid/img.png) 图注；[假链接](https://example.invalid/fake)"},
        {"id": "b5", "type": "code", "text": "[代码里的](https://example.invalid/code)"},
        {"id": "b6", "type": "comment", "quote": "原话", "thread": [{"user": "u", "text": "评论里[给了一个](https://example.invalid/c)链接"}]},
        {"id": "b7", "text": "[相对路径](/wiki/REL) 与 [表格](https://example.feishu.cn/sheets/S1)"},
        {"id": "b8", "text": "\\[转义\\](不是链接) 无链接"},
        {"id": "b9", "text": "行内[方\\[括\\]号](https://example.invalid/e)"},
        {"id": "b10", "text": "URL 带空格：[含空格](<https://example.invalid/a b>)"},
        {"id": "b11", "text": "普通链接指向飞书文档：[说明文档](https://example.feishu.cn/docx/DOC1)"},
    ]}
    refs = extract(doc)
    by_url = {r["url"]: r for r in refs}
    want = ["https://example.feishu.cn/wiki/X", "https://example.invalid/a(b)",
            "https://example.invalid/wiki/Foo_(bar)", "https://example.invalid/a",
            "https://example.invalid/fake", "https://example.invalid/c",
            "/wiki/REL", "https://example.feishu.cn/sheets/S1", "https://example.invalid/e",
        "https://example.invalid/a b", "https://example.feishu.cn/docx/DOC1"]
    assert [r["url"] for r in refs] == want, [r["url"] for r in refs]
    # <URL> 形态（解析器在 URL 含空格或括号时输出）：尖括号内允许空白，URL 原样取全
    assert by_url["https://example.invalid/a b"]["title"] == "含空格"
    assert by_url["https://example.invalid/a b"]["blockId"] == "b10"
    # 飞书 /docx/ 普通链接按文档引用推断（最常见的飞书文档引用形态；记 web 会让下钻直接判 unread）
    d = by_url["https://example.feishu.cn/docx/DOC1"]
    assert d["kind"] == "doc" and d["fileType"] == "docx" and d["docId"] == "DOC1"
    assert by_url["https://example.feishu.cn/wiki/X"]["blockId"] == "b1"  # 去重保留首个宿主
    assert by_url["https://example.invalid/a"]["blockId"] == "b3"
    assert by_url["https://example.invalid/c"]["blockId"] == "b6"
    assert "详见" in by_url["https://example.feishu.cn/wiki/X"]["context"]
    r = by_url["https://example.feishu.cn/wiki/X"]
    assert r["kind"] == "doc" and r["docId"] == "X" and r["fileType"] == "wiki"
    assert by_url["https://example.invalid/a"]["kind"] == "web"
    assert by_url["https://example.invalid/wiki/Foo_(bar)"]["kind"] == "web"  # 非飞书域名的 /wiki/ 是网页
    assert by_url["https://example.feishu.cn/sheets/S1"]["fileType"] == "sheets"
    assert by_url["/wiki/REL"]["state"] == "linked" and "相对路径" in by_url["/wiki/REL"]["note"]
    assert by_url["https://example.invalid/e"]["title"] == "方[括]号"
    assert by_url["https://example.invalid/a(b)"]["title"] == "含括号"
    assert extract({}) == [] and extract({"blocks": []}) == []
    assert extract({"blocks": [{"id": "x", "text": "[裸](https://example.invalid/bare)"}]})[0]["title"] == "裸"
    print(f"self-test 全部通过（refs={len(refs)}）")
    return 0


def main() -> int:
    ap = _ArgParser(description="从 doc.json 块文本提取引用清单")
    ap.add_argument("--doc", help="intake/doc-<日期>.json")
    ap.add_argument("--out", help="清单落径（缺省：doc.json 同目录的 refs-links-<日期>.json）")
    ap.add_argument("--self-test", action="store_true", help="内置自测")
    args = ap.parse_args()
    if args.self_test:
        return _self_test()
    if not args.doc:
        ap.error("需要 --doc（或 --self-test）")

    doc_path = Path(args.doc)
    try:
        doc = json.loads(doc_path.read_text(encoding="utf-8"))
    except OSError as e:
        print(f"输入读不出：{doc_path}（{e.strerror}）——确认体检工作区里已有 doc.json；"
              f"没有则引用图按正文链接手工登记（exit 2）", file=sys.stderr)
        return 2
    except json.JSONDecodeError as e:
        print(f"输入不是合法 JSON：{doc_path}（第 {e.lineno} 行 {e.msg}）——"
              f"该文件应由 parse_doc.py 产出，勿手工编辑（exit 2）", file=sys.stderr)
        return 2
    if not isinstance(doc, dict):
        print(f"输入顶层不是对象：{doc_path}（exit 2）", file=sys.stderr)
        return 2

    out_path = Path(args.out) if args.out else doc_path.with_name(
        doc_path.name.replace("doc-", "refs-links-", 1) if doc_path.name.startswith("doc-")
        else "refs-links.json")
    refs = extract(doc)
    payload = {"generator": GENERATOR, "refs": refs}
    out_path.parent.mkdir(parents=True, exist_ok=True)
    # 原子写：先写临时文件再 rename，中途失败不留半截清单
    fd, tmp = tempfile.mkstemp(dir=str(out_path.parent), prefix=".refs-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=1)
        os.replace(tmp, out_path)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise
    doc_n = sum(1 for r in refs if r["kind"] == "doc")
    print(f"refs={len(refs)} doc={doc_n} web={len(refs) - doc_n}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
