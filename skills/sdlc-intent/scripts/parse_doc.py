#!/usr/bin/env python3
"""parse_doc.py — 需求原文预处理：DocxXML/Markdown → 标准块模型 doc.json

格式无关的通用块模型（不绑定任何需求文档模板）：
  heading / paragraph / list-item / table-row / image / attachment / whiteboard / comment

设计要点：
  - 锚点 = 飞书原生块 ID（DocxXML 每个元素自带 id），重推稳定，无需自造 ID 体系
  - 结构切分纯确定性（html.parser），无 LLM 参与
  - 内联保真：加粗/删除线/用户提及/文档引用/网页链接保持在原文位置；文档引用与网页链接
    落为 [标题或锚文本](URL)（文档引用的域名取 --url；file-type 未登记路径前缀时只留 @标题，
    links= 行报 unmapped= 计数）；citation 容器（<cite type="citation">，内装 <a> 链接）按
    子节点递归渲染，不再折成光杆 @。标题 / title / 引用块 / 代码块 / 待办块的 text 同样保留
    链接形态（与守恒原文侧同款渲染——只做判定的表头推断等不含链接）
  - 引用清单（--refs-out）：树上全部文档引用/网页链接 → 结构化 sidecar（refs-links JSON，
    含宿主块定位与 ±40 字上下文），供体检阶段按需下钻（见 references/external-refs.md）
  - 媒体（图片/附件/画板缩略图）经 lark-cli docs +media-download 落盘，mediaId=内容哈希
  - 评论：宿主块 comment-refs="cN" + reference_map.comments[cN].data 完整评论串 → comment 块
  - 内容守恒自检（conservation-v1）：解析产物与原文字符流对账，失败 exit 2 不落盘
  - 退出码约定：0 成功 / 1 媒体下载失败（产物照常落盘）/ 2 守恒自检失败（不落盘）/
    3 用法错误（argparse 默认 error 亦 exit 2、与守恒失败撞码，故子类覆写分离——见 _ArgParser；
    消费方 runner.mjs / prompts.py 的码表已同步补 exit 3）

用法：
  parse_doc.py --xml content.xml --refmap refmap.json --out doc.json \
               --media-dir media/ [--refs-out refs-links.json] [--download] [--url <来源URL>] [--md fallback.md]
  parse_doc.py --self-test
"""
import argparse
import glob
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from html import unescape
from html.parser import HTMLParser
from urllib.parse import urlsplit

GENERATOR = "sdlc-intent/parse_doc.py 0.8.1"
VOID_TAGS = {"img", "source", "col", "br", "hr", "colgroup"}
# 单元格内由子块承载的结构（文本不进 cells，防双计）：list/图/附件/画板 + 分栏容器 + 嵌套表
# 块级子元素白名单（由子块承载，宿主 text 不收——防双计；表格单元格/列表项/标题共用）：
# 基础块级 + v4.1 新增承载 pre/blockquote/checkbox（code/quote/todo 的 lark-cli XML 形态）
# callout 入白名单：td 内高亮块的列表子树此前整棵消失（jiaoyan-background td>callout>ol
# 的 25 个 li，oracle 块计数暴露——守恒/黄金比对双绿盲区，两链路同解析器同丢）
KEEP_IN_TABLE_CELL = {"ol", "ul", "img", "figure", "whiteboard", "grid", "column", "table",
                      "pre", "blockquote", "checkbox", "callout"}


# ---------------------------------------------------------------- tree builder
TEXT = "#text"   # 有序文本片段节点（TreeBuilder 为每段裸文本生成，保内联元素与文本的相对顺序）


class Node:
    __slots__ = ("tag", "attrs", "children", "text")

    def __init__(self, tag, attrs=None, text=""):
        self.tag = tag
        self.attrs = attrs or {}
        self.children = []
        self.text = text


class TreeBuilder(HTMLParser):
    """宽容的标签树构建器（DocxXML 是转义良好的类 XML，此处按 HTML 规则解析即可）

    裸文本有两条去处，缺一不可：
    - 有序片段：每段 data 生成一个 TEXT 子节点按到达顺序挂进 children——内联元素
      （b/del/cite/a）与文本的相对顺序靠它保真，内联渲染只读 children
    - 聚合视图 node.text：同一份文本按「父节点直接裸文本」累加——供「有没有直接裸文本 /
      直接裸文本有多长」这类存在性判定使用（_whole_bold、code/checkbox/whiteboard 取全文）
    """

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("#root")
        self.stack = [self.root]

    def handle_starttag(self, tag, attrs):
        node = Node(tag, dict(attrs))
        self.stack[-1].children.append(node)
        if tag == "br":
            self._newline()
        if tag not in VOID_TAGS:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        node = Node(tag, dict(attrs))
        self.stack[-1].children.append(node)
        if tag == "br":
            self._newline()

    def _newline(self):
        # br 语义 = 裸文本流的换行，与 data 同款双写（有序片段 + 聚合视图），落在流位置天然保序。
        node = self.stack[-1]
        node.text += "\n"
        node.children.append(Node(TEXT, text="\n"))

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                del self.stack[i:]
                break

    def handle_data(self, data):
        if data:
            node = self.stack[-1]
            node.text += data
            node.children.append(Node(TEXT, text=data))


def parse_tree(xml_text):
    builder = TreeBuilder()
    builder.feed(xml_text)
    return builder.root


# ---------------------------------------------------------------- inline text
# 文档引用的 file-type → 飞书访问路径前缀。只登记有依据的三项；未登记的类型不拼 URL
# （降级为「@标题」，links= 行 unmapped= 计数），等真实样本实证后再补，不凭猜测：
#   wiki    — 黄金样本 region-score 的 mention_doc.url 实证（/wiki/<token>）
#   sheets  — lark-cli 文档记载 `<cite file-type="sheets">`，访问路径 /sheets/<token>
#   bitable — lark-cli 文档记载 `<cite file-type="bitable">`，访问路径 /base/<token>
#   docx    — 未登记（取证中）：`file-type="docx"` 这个取值在 golden 样本、lark-cli 文档、
#             server 仓实测均零出现（--doc 支持 /docx/ 只证明前缀，证明不了取值）；取到含
#             docx 引用的真实 fetch XML 实证后再按 /docx/<token> 登记
_DOC_PATH = {"wiki": "wiki", "sheets": "sheets", "bitable": "base"}
_cite_base = ""   # 文档引用 URL 的 scheme://host（来源文档域名；set_cite_base 按 --url 设置）


def set_cite_base(url):
    """按来源 URL 设置文档引用的域名；无 scheme/host（未传 --url）时置空 → 相对路径。"""
    global _cite_base
    parts = urlsplit(str(url or ""))
    _cite_base = f"{parts.scheme}://{parts.netloc}" if parts.scheme and parts.netloc else ""


def _cite_url(attrs):
    prefix = _DOC_PATH.get(str(attrs.get("file-type") or ""))
    doc_id = str(attrs.get("doc-id") or "").strip()
    return f"{_cite_base}/{prefix}/{doc_id}" if prefix and doc_id else ""


def _md_link(text, url):
    """[文本](URL)；文本为空或与 URL 相同时只输出 URL。URL 含空格/括号时用 <URL> 形态。"""
    text, url = text.strip(), url.strip()
    if not url:
        return text
    if not text or text == url:
        return url
    text = text.replace("[", "\\[").replace("]", "\\]")
    return f"[{text}](<{url}>)" if re.search(r"[\s()]", url) else f"[{text}]({url})"


def _cite_render(node, plain=False, links=False):
    """cite 展开文本（内联渲染/标题/表头判定/守恒原文侧四处同款）：
    用户提及 → @user-name（无则 @user-id）；文档引用 → [标题](URL)，file-type 未登记
    路径前缀时只留 @标题；citation 容器（无用户/文档 id、子节点为 <a> 链接的参考文献
    容器，lark 写入规范形态——真实 fetch 输出未观测，防御性支持）→ 按子节点内联递归
    渲染；空容器 → 空串。文档引用/用户提及两态不区分 plain（与旧行为一致：标题、
    表头判定里的引用同为链接文本形态）。"""
    attrs = node.attrs
    if "user-id" in attrs or "user-name" in attrs:
        return f"@{attrs.get('user-name') or attrs.get('user-id') or ''}".strip()
    doc_id = str(attrs.get("doc-id") or "").strip()
    if doc_id:
        title = re.sub(r"\s+", " ", str(attrs.get("title") or "")).strip()
        url = str(attrs.get("url") or "").strip() or _cite_url(attrs)
        return _md_link(title, url) if url else f"@{title or doc_id}"
    return _inline(node, plain, links)


def count_links(root):
    """全文链接统计（控制台 links= 行；只报告，不影响产物）：
    doc=文档引用已展开 / unmapped=文档引用未登记路径前缀（降级 @标题）/ web=网页链接
    （含 citation 容器内的 <a>——容器本身不计 doc/users，与 _cite_render 三态同口径）/
    users=用户提及；未知空 cite 不计数"""
    stats = {"doc": 0, "web": 0, "users": 0, "unmapped": 0}

    def walk(n):
        if n.tag == "cite":
            if "doc-id" in n.attrs:
                stats["doc" if (n.attrs.get("url") or _cite_url(n.attrs)) else "unmapped"] += 1
            elif "user-id" in n.attrs or "user-name" in n.attrs:
                stats["users"] += 1
            else:  # citation 容器：不计 doc/users，子 <a> 按 web 计
                for c in n.children:
                    walk(c)
            return
        if n.tag == "a" and n.attrs.get("href"):
            stats["web"] += 1
        for c in n.children:
            walk(c)

    walk(root)
    return stats


# ---------------------------------------------------------------- refs sidecar（--refs-out）
def collect_refs(root):
    """引用清单收集：树上全部文档引用（cite@doc-id）与网页链接（a@href）按原文序各一条，
    用户提及不入清单；citation 容器不占条目、其子 <a> 各计一条 web。
    每条带 _needle（与产物侧同款的渲染串），供 attach_ref_hosts 定位宿主块。"""
    refs = []

    def walk(n):
        if n.tag == "cite" and "doc-id" in n.attrs:
            attrs = n.attrs
            url = str(attrs.get("url") or "").strip() or _cite_url(attrs)
            refs.append({"kind": "doc", "title": re.sub(r"\s+", " ", str(attrs.get("title") or "")).strip(),
                         "url": url or None, "docId": str(attrs.get("doc-id") or ""),
                         "fileType": str(attrs.get("file-type") or ""),
                         "state": "linked" if url else "unmapped",
                         "_needle": _cite_render(n)})
            return
        if n.tag == "a" and str(n.attrs.get("href") or "").strip():
            href = str(n.attrs.get("href")).strip()
            refs.append({"kind": "web", "title": _inline(n, plain=True).strip(), "url": href,
                         "docId": None, "fileType": None, "state": "linked",
                         "_needle": _md_link(_inline(n), str(n.attrs.get("href") or ""))})
            return
        for c in n.children:
            walk(c)

    walk(root)
    return refs


def attach_ref_hosts(refs, blocks):
    """引用条目回挂宿主块：_needle 在产物块的可检索文本（块 text + cells 全列 + 评论
    thread/quote）中逐块匹配；同一块内多次出现依收集序消费——同一 wiki 被两处引用时
    各归各宿主块，不都挂到第一个。匹配不到（引用落在推断表头行、无宿主块等）→
    blockId 置 None、context 空，不臆造定位。context ±40 字 = report-template 引文
    ≤20 字的两倍上下文，供人读定位。"""
    corpus = []
    for b in blocks:
        texts = [b.get("text") or ""]
        cells = b.get("cells")
        if isinstance(cells, list):
            texts += [str(c) for c in cells]
        if b.get("type") == "comment":
            texts += [str(m.get("text") or "") for m in (b.get("thread") or [])]
            texts.append(b.get("quote") or "")
        corpus.append((b, "\n".join(texts)))
    used = {}  # (block_id, needle) → 已消费到的位置
    for r in refs:
        needle = r.pop("_needle")
        hit = None
        if needle:
            for b, text in corpus:
                key = (b["id"], needle)
                pos = text.find(needle, used.get(key, 0))
                if pos >= 0:
                    used[key] = pos + len(needle)
                    hit = (b, text, pos)
                    break
        if hit is None:
            r["blockId"], r["blockType"], r["path"], r["context"] = None, None, None, ""
            continue
        b, text, pos = hit
        r["blockId"] = b["id"]
        r["blockType"] = b["type"]
        r["path"] = b.get("path")
        r["context"] = text[max(0, pos - 40):pos + len(needle) + 40]
    return refs


_AT_TAIL_RE = re.compile(r"(?:\s*@[^\s@，,；;、]{1,40})+\s*$")


def _strip_at_tail(t):
    """剥尾部 @提及（用户提及展开）：「系统设置@张三@李四」→「系统设置」（rowTitle 提取用，≥0.6）。
    仅尾部（正文中段 @ 不动）；与平台前端 docview.stripAtMentions 同则。"""
    return _AT_TAIL_RE.sub("", str(t).strip()).strip()


# 切段时各自成段的块级标签；其余标签按内联处理（与相邻文本聚为一段）。
# source（附件卡片，空标签）必须独立成段：聚进文本段后单元格会把它当纯文本吞掉
_BLOCK_TAGS = KEEP_IN_TABLE_CELL | {"p", "title", "li", "tr", "td", "th", "thead", "tbody", "tfoot",
                                    "caption", "hr", "source"} | {f"h{n}" for n in range(1, 10)}


def _segments(node):
    """按原文顺序把 node 的子节点切段：块级元素各自成段，相邻的裸文本与内联元素聚为一段。
    段是临时节点（tag=#segment，children 为其成员），块级元素原样返回。"""
    run = None
    for c in node.children:
        if c.tag in _BLOCK_TAGS:
            if run is not None:
                yield run
            yield c
            run = None
        elif run is None:
            run = Node("#segment")
            run.children.append(c)
        else:
            run.children.append(c)
    if run is not None:
        yield run


def _inline(node, plain=False, links=False):
    """段（或内联元素）内按原文顺序渲染：文本→原文、cite→_cite_render、a→[锚文本](href)、
    b→**…**、del→~~…~~、其余标签透明递归；plain=True 不输出 markdown 标记。
    links=True：plain 模式下 a 仍输出链接形态——供「产物侧持久化文本」的容器使用
    （标题 / title / 引用块 / 代码 / 待办），与原文侧 source_text_stream 同款渲染；
    仅做判定的调用（表头推断、整段粗体、行标签）保持 links=False，文本里不带链接。
    br 节点自身不输出——换行由紧随其后的文本片段承载（TreeBuilder._newline）。"""
    out = []

    def emit(n, plain, links):
        for c in n.children:
            if c.tag == TEXT:
                out.append(c.text)
            elif c.tag == "cite":
                out.append(_cite_render(c, plain, links))
            elif c.tag == "a":
                inner = _inline(c, plain)
                out.append(inner if (plain and not links)
                           else _md_link(inner, str(c.attrs.get("href") or "")))
            elif c.tag in ("b", "del") and not plain:
                inner = _inline(c)
                mark = "**" if c.tag == "b" else "~~"
                out.append(f"{mark}{inner}{mark}" if inner.strip() else inner)
            elif c.tag != "br":
                emit(c, plain, links)

    emit(node, plain, links)
    return "".join(out)


def inline_text(node, skip_keep=False):
    """元素内联内容 → markdown 风格文本，内联元素保持在原文位置
    （cite→@用户 / [标题](URL)，a→[锚文本](URL)，b→**，del→~~，br→换行）；
    node 含块级子元素时逐段渲染、按原文顺序拼接。
    skip_keep=True 时跳过 KEEP 块级子元素子树（由子块承载，宿主 text 防双计）"""
    parts = (_inline(seg) for seg in _segments(node)
             if not (skip_keep and seg.tag in KEEP_IN_TABLE_CELL))
    return re.sub(r"[ \t]+", " ", "".join(parts)).strip()


def plain_text(node, links=False):
    """无 markdown 标记的纯文本（标题/表头/行标签与各类存在性、字数判定用）。
    links=True：a 保留链接形态（产物侧持久化文本的标题/引用块用，与原文侧同款）"""
    return re.sub(r"\s+", " ", _inline(node, plain=True, links=links)).strip()


def raw_inline_text(node):
    """代码 / 待办等「取全文」块的内联渲染：不压缩空白、不出 **/~~ 标记，cite 与 a
    保持链接形态——与原文侧 source_text_stream 同款，内联子节点（链接/引用）不丢。"""
    return _inline(node, plain=True, links=True) if node is not None else ""


# ---------------------------------------------------------------- conservation (v1)
# 守恒契约（双仓共享，平台侧落库终检复算同口径）：
#   归一化 = 字符流剔除 * ~ 与全部空白 → 排序 → sha256（字符多重集合的规范指纹，顺序无关）
#   原文侧 = 树上全部裸文本片段（TEXT 节点）+ cite 展开（_cite_render 同款：用户提及 @用户名、
#            文档引用 [标题](URL)、citation 容器按子 <a> 同款递归）+ a 的 [锚文本](href)
#            （与产物侧同款渲染，[]() 与 URL 字符双侧对称）+ img@caption（strip；
#            figure/source/whiteboard 无 caption 不收）+ 排除 thead 子树与无 thead 表的推断表头行
#            （_table_header 判定，与产物侧进 head 不收对称）
#   产物侧 = 全部块 text、cells 全列、image 块 caption；comment 块（来自 refmap，原文无正文）与
#            table-row 的 head（每行重复挂载，收则多重计数）不收；path/rowLabel/ordinal/marker/
#            media name/alt 不收
#   agent 门 = textSha 相等 + mediaTokens 与产物 media[].token 双向相等；不查 media status
#   （离线免 --download 跑时 status 恒 pending）；media status 全 ok 由平台落库终检把关
#   守恒盲区（双侧恒 0 或对称排除，声明而非缺陷）：评论内容（thread/quote 来自 refmap）、
#   字面 * ~ 字符、thead/head 文本（含推断表头行）、media name/alt
CONSERVATION_ALGO = "conservation-v1"


# ---- table header inference（parse_table 与 source_text_stream 双侧共用，保证守恒对称）
def _has_keep_descendant(node):
    """子树内是否含 KEEP 块级后代（ol/ul/img/figure/whiteboard/grid/column/嵌套 table）"""
    for c in node.children:
        if c.tag in KEEP_IN_TABLE_CELL or _has_keep_descendant(c):
            return True
    return False


def _cell_is_header_like(td):
    """表头格特征（纯结构驱动，不过拟合模板）：plain_text 非空、单一文本段（无 \\n，即
    cell_direct_text 不分段）、≤30 字、非纯数字（数据行常见 1/2/3 序号）、子树无 KEEP 后代"""
    txt = plain_text(td)
    if not txt or len(txt) > 30 or re.fullmatch(r"\d+", txt):
        return False
    if "\n" in DocParser.cell_direct_text(td):
        return False
    return not _has_keep_descendant(td)


def _table_header(table):
    """表头推断：thead 有 tr → (head, None)（thead 子树由调用方按既有规则跳过）；
    无 thead 且 tbody 行数 ≥2（首行作表头后仍至少 1 数据行）、首行每个 td/th 都
    header-like → (首行文本列表, 首行 tr)；否则 ([], None)。
    colspan/rowspan 维持既有行为：无视（doc-pipeline.md 声明不处理）"""
    thead = next((c for c in table.children if c.tag == "thead"), None)
    if thead is not None:
        tr = next((c for c in thead.children if c.tag == "tr"), None)
        if tr is not None:
            return [plain_text(th) for th in tr.children if th.tag in ("th", "td")], None
    body = next((c for c in table.children if c.tag == "tbody"), table)
    rows = [c for c in body.children if c.tag == "tr"]
    if len(rows) >= 2:
        first = [c for c in rows[0].children if c.tag in ("td", "th")]
        if first and all(_cell_is_header_like(td) for td in first):
            return [plain_text(td) for td in first], rows[0]
    return [], None


def source_text_stream(root):
    """原文侧字符流（见上方契约注释）"""
    buf = []

    def walk(n, skip=None):
        if n.tag == "thead":
            return  # 与产物侧不收 head 对称排除
        if n is skip:
            return  # 无 thead 表的推断表头行：与产物侧进 head 不收对称排除
        if n.tag == "table":
            # 推断表头行子树整体排除（_table_header 与 parse_table 同源，双侧确定性）
            _, header_tr = _table_header(n)
            if n.text:
                buf.append(n.text)
            for c in n.children:
                walk(c, header_tr)
            return
        if n.tag == TEXT:
            buf.append(n.text)
            return  # 裸文本只从有序片段收一次（聚合视图 n.text 是同一份文本，不重复收）
        if n.tag == "br":
            return  # 换行由紧随其后的文本片段承载
        if n.tag == "cite":
            buf.append(_cite_render(n))
            return  # 文本来自属性或子节点同款渲染；cite 子树不再单独收（防双计）
        if n.tag == "img":
            buf.append((n.attrs.get("caption") or "").strip())
            return  # img 无子内容；figure/source/whiteboard 无 caption 不收
        if n.tag == "a":
            href = str(n.attrs.get("href") or "")
            buf.append(_inline(n) if not href else _md_link(_inline(n), href))
            return
        for c in n.children:
            walk(c, skip)

    walk(root)
    return "".join(buf)


def source_media_tokens(root):
    """原文侧媒体 token：img（src 优先，同 emit_image）、figure 内 source@token、whiteboard@token"""
    out = set()

    def walk(n):
        if n.tag == "img":
            t = n.attrs.get("src") or n.attrs.get("id") or ""
        elif n.tag in ("source", "whiteboard"):
            t = n.attrs.get("token") or ""
        else:
            t = ""
        if t:
            out.add(t)
        for c in n.children:
            walk(c)

    walk(root)
    return sorted(out)


def doc_text_stream(blocks):
    """产物侧字符流（见守恒契约注释；markdown 回退模式不适用）"""
    buf = []
    for b in blocks:
        if b.get("type") == "comment":
            continue
        if b.get("text"):
            buf.append(b["text"])
        buf.extend(b.get("cells") or [])
        if b.get("caption"):
            buf.append(b["caption"])
    return "".join(buf)


def conservation_sha(stream):
    """归一化指纹：剔除 * ~ 与全部空白 → 排序 → sha256"""
    return hashlib.sha256("".join(sorted(re.sub(r"[*~\s]", "", stream))).encode("utf-8")).hexdigest()


def verify_conservation(root, blocks, media_list):
    """agent 门（exit 2 的判定核心）。返回 (guard, problems)；problems 非空即失败"""
    tokens = source_media_tokens(root)
    src_stream = source_text_stream(root)
    guard = {"algo": CONSERVATION_ALGO, "source": "xml",
             "mediaTokens": tokens, "textSha": conservation_sha(src_stream)}
    problems = []
    doc_stream = doc_text_stream(blocks)
    if conservation_sha(doc_stream) != guard["textSha"]:
        src_chars = re.sub(r"[*~\s]", "", src_stream)
        doc_chars = re.sub(r"[*~\s]", "", doc_stream)
        missing = Counter(src_chars) - Counter(doc_chars)
        extra = Counter(doc_chars) - Counter(src_chars)
        problems.append(
            f"文本指纹不符：原文 {len(src_chars)} 字符 / 产物 {len(doc_chars)} 字符（归一化后）；"
            f"原文有产物无 {sum(missing.values())} 个（样本：{''.join(sorted(missing))[:32] or '—'}），"
            f"产物有原文无 {sum(extra.values())} 个（样本：{''.join(sorted(extra))[:32] or '—'}）")
    have = {m.get("token") for m in media_list if m.get("token")}
    want = set(tokens)
    if have != want:
        detail = []
        if want - have:
            detail.append(f"mediaTokens 缺失 {sorted(want - have)}（对应图/附件连同 caption 一并丢失）")
        if have - want:
            detail.append(f"产物多出 {sorted(have - want)}")
        problems.append("媒体对账不符：" + "；".join(detail))
    return guard, problems


# ---------------------------------------------------------------- parser core
def _ref_key(s):
    """评论引用键自然排序 key：c2 < c10（纯字典序在 N≥10 时错乱）"""
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", s)]


class DocParser:
    def __init__(self, refmap=None, url="", document_id="", revision_id=None):
        self.blocks = []
        self.media = {}          # token -> media entry
        self.refmap = refmap or {}
        self.headings = []       # [(level, text)]
        self.url, self.document_id, self.revision_id = url, document_id, revision_id
        self._syn = 0
        self.link_stats = None   # 全文链接统计（walk 入口对根节点统计一次；见 count_links）
        set_cite_base(url)

    # ---- helpers
    def emit(self, block):
        self.blocks.append(block)
        return block

    def new_id(self):
        self._syn += 1
        return f"x-{self._syn:04d}"

    @staticmethod
    def block_id(node):
        bid = node.attrs.get("id") or ""
        return bid or None

    def heading_path(self):
        return " › ".join(t for _, t in self.headings)

    def path_of(self, *parts):
        segs = [self.headings[-1][1]] if self.headings else []
        segs += [p for p in parts if p]
        return " › ".join(segs)

    # ---- top-level walk
    def walk(self, node, parent_id=None, marker_chain=()):
        if self.link_stats is None:  # 首次调用即文档根；dispatch 的兜底递归不重复统计
            self.link_stats = count_links(node)
        for c in node.children:
            self.dispatch(c, parent_id=parent_id, marker_chain=marker_chain)

    def heading_text(self, node):
        """标题直接内联文本：块级子元素（KEEP 白名单）子树跳过，文本不折进标题——
        b/del 内联标记走 plain_text 同口径（标题不收 **/~~，与旧行为一致）"""
        parts = (plain_text(seg, links=True) for seg in _segments(node)
                 if seg.tag not in KEEP_IN_TABLE_CELL)
        return re.sub(r"\s+", " ", "".join(parts)).strip()

    def dispatch(self, node, parent_id=None, marker_chain=()):
        tag = node.tag
        if tag == TEXT:
            return  # 裸文本片段只经所在段渲染，不独立成块
        if tag in ("title",):
            self.emit({"id": self.block_id(node) or self.new_id(), "type": "title",
                       "text": plain_text(node, links=True), "path": plain_text(node, links=True)})
            return
        m = re.fullmatch(r"h([1-9])", tag)
        if m:
            level = int(m.group(1))
            text = self.heading_text(node)
            while self.headings and self.headings[-1][0] >= level:
                self.headings.pop()
            self.headings.append((level, text))
            hid = self.block_id(node) or self.new_id()
            self.emit({"id": hid, "type": "heading",
                       "level": level, "text": text, "path": self.heading_path()})
            # 标题内嵌块级子元素（grid 分栏/图/列表/表格）由子块承载——此前 heading 只发
            # 单块即 return：分栏内容被 plain_text 压扁进标题文本（结构丢），图连同 caption
            # 整体丢（守恒自检以媒体对账暴露：want-have 缺失）
            for c in node.children:
                if c.tag in KEEP_IN_TABLE_CELL:
                    self.dispatch(c, parent_id=hid)
            return
        if tag == "p":
            text = inline_text(node, skip_keep=True)
            pid = self.block_id(node)
            if text:
                self.emit({"id": pid or self.new_id(), "type": "paragraph",
                           "text": text, "path": self.path_of(),
                           "comments": node.attrs.get("comment-refs")})
                pid = None  # 原生 id 已被段落块占用
            for c in node.children:
                if c.tag == "source":  # 裸 source（无 figure 包裹的附件卡片）独自成附件块
                    self.emit_attachment(c, block_id=pid or self.new_id(), parent_id=parent_id)
                elif c.tag in KEEP_IN_TABLE_CELL:
                    # p 内嵌块级子元素（ul/ol/img/figure/whiteboard/grid/…）由子块承载——
                    # 此前 p 分支不递归，内嵌列表整列表丢块、文本被 inline_text 压扁进段落
                    # （守恒恒真盲区，oracle 块计数是唯一暴露面）
                    self.dispatch(c, parent_id=pid or parent_id)
            return
        if tag == "cite" and not ("doc-id" in node.attrs or "user-id" in node.attrs
                                  or "user-name" in node.attrs):
            # 块级 citation 容器（参考文献，防御性——真实 fetch 未观测）：子 <a> 链接折成
            # 一段 paragraph 成块。不发此块则原文侧（source_text_stream 同款渲染）已收链接
            # 文本而产物侧无块承载，守恒必 exit 2
            t = inline_text(node)
            if t:
                self.emit({"id": self.block_id(node) or self.new_id(), "type": "paragraph",
                           "text": t, "path": self.path_of(), "parent": parent_id,
                           "comments": node.attrs.get("comment-refs")})
            return
        if tag in ("ol", "ul"):
            self.walk_list(node, parent_id=parent_id, marker_chain=marker_chain)
            return
        if tag == "table":
            self.parse_table(node, parent_id=parent_id)
            return
        if tag == "img":
            self.emit_image(node, parent_id=parent_id)
            return
        if tag == "figure":
            self.emit_figure(node, parent_id=parent_id)
            return
        if tag == "pre":
            # code(14)：lark-cli XML = <pre lang wrap><code>…<br/>…</code></pre>——此前无分支，
            # 兜底 walk 不收 code 标签 text，代码文本全丢（守恒文本指纹暴露）。
            # text 取 code 的内联渲染（br 的 \n 已入流；不压缩空白，保代码缩进）：
            # 聚合裸文本 code.text 会丢内联子节点里的链接/引用，与原文侧渲染不一致 → 守恒 exit 2
            code_el = next((c for c in node.children if c.tag == "code"), None)
            self.emit({"id": self.block_id(node) or self.new_id(), "type": "code",
                       "text": raw_inline_text(code_el).strip("\n"),
                       "lang": node.attrs.get("lang") or "",
                       "wrap": node.attrs.get("wrap") or "",
                       "path": self.path_of(), "parent": parent_id})
            return
        if tag == "blockquote":
            # quote(15)/quote_container(34)：lark-cli XML = <blockquote><p>…</p>…</blockquote>
            # ——此前容器兜底折成 paragraph（顶层）或吸进 li.text（li 内），块型还原丢失
            parts = (plain_text(seg, links=True) for seg in _segments(node))
            self.emit({"id": self.block_id(node) or self.new_id(), "type": "quote",
                       "text": "\n".join(t for t in parts if t), "path": self.path_of(),
                       "parent": parent_id})
            return
        if tag == "checkbox":
            # todo(17)：lark-cli XML = <checkbox done="bool">文本</checkbox>（裸 text 节点）
            # ——此前未知标签兜底 walk 不收裸 text，待办文本全丢
            self.emit({"id": self.block_id(node) or self.new_id(), "type": "todo",
                       "text": raw_inline_text(node).strip(),
                       "done": str(node.attrs.get("done") or "").lower() == "true",
                       "path": self.path_of(), "parent": parent_id})
            return
        if tag == "sheet":
            # sheet(30)：lark-cli XML = <sheet sheet-id token/>（空标签，单元格内容在独立电子表格，
            # 不随文档下载）——此前未知标签兜底 walk 无 emit，块静默丢失且守恒两侧都不含 sheet
            # 恒真抓不到（唯一能暴露的是 blocks API 块计数三方比对）。不登记 media（无下载语义）
            self.emit({"id": self.block_id(node) or self.new_id(), "type": "sheet",
                       "token": node.attrs.get("token") or "",
                       "sheetId": node.attrs.get("sheet-id") or "",
                       "path": self.path_of(), "parent": parent_id})
            return
        if tag == "whiteboard":
            token = node.attrs.get("token") or ""
            # mermaid 型画板（type=mermaid）源码存于标签 text——守恒原文侧无条件收 text 节点，
            # 产物侧 whiteboard 块若不带 text 字段 → 双侧口径不对称，指纹必差。text 字段双侧
            # （parse_doc/平台 block.py doc_text_stream）均无条件收，对称；普通画板 text 空，行为不变
            self.emit({"id": self.block_id(node) or self.new_id(), "type": "whiteboard",
                       "token": token, "media": self.register_whiteboard(token),
                       "text": (node.text or "").strip(), "path": self.path_of()})
            return
        if tag in ("grid", "column", "div", "span", "body", "#root", "colgroup",
                   "col", "thead", "tbody", "tr", "td", "th", "li", "source", "b", "del", "i",
                   "code", "br", "cite"):
            # 容器/表格内部细节由专门逻辑处理；此处兜底递归
            if tag in ("td", "th", "tr", "li", "thead", "tbody"):
                return  # 已由 parse_table / walk_list 处理
            self.walk(node, parent_id=parent_id, marker_chain=marker_chain)
            return
        # 未知标签：递归兜底
        self.walk(node, parent_id=parent_id, marker_chain=marker_chain)

    # ---- lists
    @staticmethod
    def li_inline_text(li):
        """li 内联文本：裸文本与非 KEEP 块级子树的内联内容，按原文顺序无缝拼接（与 inline_text
        处理 p 的方式同构，保留 b→** / del→~~ / cite→@用户或[标题](URL) / a→[锚文本](URL) /
        br→\\n 规则）。KEEP 块级子元素（含 blockquote/pre/checkbox）由子块承载，此处跳过防双计"""
        return inline_text(li, skip_keep=True)

    def walk_list(self, container, parent_id=None, marker_chain=()):
        n = 0
        for li in container.children:
            if li.tag != "li":
                continue
            n += 1
            marker = (li.attrs.get("seq-marker") or "").strip() or f"{n}."
            chain = marker_chain + (re.sub(r"[^0-9A-Za-z\u4e00-\u9fff]", "", marker) or str(n),)
            ordinal = ".".join(chain)
            bid = self.block_id(li) or self.new_id()
            # li 裸文本直接收（旧行为只看子元素，前缀整段丢）；纯子列表 li 的 text 为空，
            # 仍发块保锚点；子列表内容只由子项块承载，不折进父 text（防双计）
            text = self.li_inline_text(li)
            self.emit({"id": bid, "type": "list-item", "marker": marker, "ordinal": ordinal,
                       "depth": len(chain), "text": text, "path": self.path_of(ordinal),
                       "parent": parent_id,
                       "comments": li.attrs.get("comment-refs") or None})
            for sub in li.children:
                # img/列表/引用/代码/待办等块级子元素由子块承载（ol/ul 经 dispatch 走 walk_list）
                if sub.tag in KEEP_IN_TABLE_CELL:
                    self.dispatch(sub, parent_id=bid)

    # ---- tables
    @staticmethod
    def cell_direct_text(td):
        """单元格直接文本 = 裸文本与内联元素聚成的段 + 非 KEEP 块级子元素，各段按原文顺序
        （\\n 连接，恢复段落边界）。KEEP 白名单子元素（list/img/figure/whiteboard/grid/column/
        嵌套 table）由子块承载，文本不进 cells——与 parse_table 的子块提取口径互斥，防双计。
        删旧行为「cell 含图即弃全部直接文本」（图旁零散文本是正文而非夹注）"""
        parts = (inline_text(seg) for seg in _segments(td) if seg.tag not in KEEP_IN_TABLE_CELL)
        return "\n".join(t for t in parts if t).strip()

    @staticmethod
    def _cell_subblocks(td):
        """单元格内嵌块级子元素：grid/column 递归展平（容器不自身成块，列内 p/hN/table 走通用
        dispatch）；KEEP 白名单成员由子块承载；其余（p/内联）文本走 cell_direct_text，不发块。
        parse_table 不再逐格分发，仅被 _is_scalar_cell 复用（展平后有无 KEEP 子块）"""
        for c in td.children:
            if c.tag in ("grid", "column"):
                yield from DocParser._cell_subblocks(c)
            elif c.tag in KEEP_IN_TABLE_CELL:
                yield c

    @staticmethod
    def _cell_children_flat(td):
        """单元格直接子元素视图：grid/column 递归展平（容器自身透明，不算子元素）；
        裸文本片段不成元素——它与其相邻内联元素同属一格文本，计入会让标量格被误判为内容格"""
        for c in td.children:
            if c.tag in ("grid", "column"):
                yield from DocParser._cell_children_flat(c)
            elif c.tag != TEXT:
                yield c

    @staticmethod
    def _keep_descendants(node):
        """子树内顶层 KEEP 成员（不钻入 KEEP 子树——dispatch 已处理其内部，防双发）"""
        for c in node.children:
            if c.tag in KEEP_IN_TABLE_CELL:
                yield c
            else:
                yield from DocParser._keep_descendants(c)

    @staticmethod
    def _source_descendants(node):
        """子树内顶层裸 <source>（不钻入 KEEP 子树——figure>source 由 emit_figure 自行发射，
        此处再发即双计）。表格单元格内的附件卡片不贡献文本：标量判定与空段丢弃都会把它
        连同 mediaTokens 一起吞掉（守恒 exit 2：td>p>source 形态由该口径拦截）。"""
        for c in node.children:
            if c.tag == "source":
                yield c
            elif c.tag not in KEEP_IN_TABLE_CELL:
                yield from DocParser._source_descendants(c)

    @staticmethod
    def _whole_bold(p):
        """整段粗体：唯一子元素是单个 <b>、b 前后无裸文本（纯空白片段不算，存在性由聚合
        p.text 判定）、b 文本非空 → 该段是小标题"""
        kids = [c for c in p.children if not (c.tag == TEXT and not c.text.strip())]
        if len(kids) != 1 or kids[0].tag != "b":
            return False
        if (p.text or "").strip():
            return False
        return bool(plain_text(kids[0]))

    @staticmethod
    def _is_scalar_cell(td):
        """标量格：展平 grid/column 后无 KEEP 子块、有效子元素 ≤1（有效 = 非 KEEP 且
        inline_text 非空；空 p/span 计 0，与空段丢弃同口径——飞书 cell 惯有尾随空段
        `<td><p>P0</p><p/></td>` 不误判内容格）、直接文本 ≤120 字。
        含裸 <source> 附件（不论嵌在 p/span 里）→ 内容格：附件不贡献文本，
        否则 `<td><p><source/></p></td>` 会被判空标量格整格吞掉。
        标量 → 文本进 cells；否则内容格（cells 置空串，子块树承载）"""
        if next(DocParser._source_descendants(td), None) is not None:
            return False
        if next(DocParser._cell_subblocks(td), None) is not None:
            return False
        effective = sum(1 for c in DocParser._cell_children_flat(td) if inline_text(c))
        if effective > 1:
            return False
        return len(DocParser.cell_direct_text(td)) <= 120

    def _emit_cell_paragraph(self, p, row_id):
        """单元格内段落：空文本且无 KEEP 后代/裸 source → 丢弃；空文本但带 KEEP 后代或
        source → 只承载子块；非空 → paragraph 子块（原生 id 直用，整段粗体标 subheading）。
        裸 source 附件两个分支都要发：附件卡片常与「原型：」等文本同段，
        只在空段发射会漏。
        inline_text 带 skip_keep=True（与顶层 dispatch 的 p 分支同口径），KEEP 子块无条件
        dispatch（text 非空也发）——防 p 内 ol/ul 文本被折进宿主 text、td>p>ol 形态的
        list-item 块整族静默丢失（oracle 块面口径：折叠进 text 不算发出）。"""
        text = inline_text(p, skip_keep=True)
        pid = self.block_id(p)
        if text:
            block = {"id": pid or self.new_id(), "type": "paragraph",
                     "text": text, "path": self.path_of(), "parent": row_id,
                     "comments": p.attrs.get("comment-refs")}
            if self._whole_bold(p):
                block["subheading"] = True
            self.emit(block)
            pid = None  # 原生 id 已被段落块占用
        for src in self._source_descendants(p):
            self.emit_attachment(src, block_id=pid or self.new_id(), parent_id=row_id)
            pid = None
        for k in self._keep_descendants(p):
            self.dispatch(k, parent_id=row_id)

    def _emit_cell_tree(self, td, row_id):
        """内容格子块树（仅内容格调用，与 cells 置空互斥防双计）：裸文本/段落逐个成块、
        ol/ul 与 KEEP 成员挂行块（li.parent = 行块 id——平台「行内子块紧随其行」约束所限，
        从属还原交前端渲染层）、空段丢弃；grid/column 容器透明展平；其余非 KEEP 子元素
        （b/blockquote/div 等）折为 paragraph。cell 列下标戳由 parse_table 统一补"""
        for seg in _segments(td):
            if seg.tag in ("grid", "column"):
                self._emit_cell_tree(seg, row_id)
            elif seg.tag == "p":
                self._emit_cell_paragraph(seg, row_id)
            elif seg.tag in ("ol", "ul"):
                self.walk_list(seg, parent_id=row_id)
            elif seg.tag in KEEP_IN_TABLE_CELL:
                self.dispatch(seg, parent_id=row_id)
            elif seg.tag == "source":  # td 直接挂附件卡片（无 p 包裹）
                self.emit_attachment(seg, block_id=self.block_id(seg) or self.new_id(), parent_id=row_id)
            elif seg.tag == "#segment":
                txt = _inline(seg).strip()
                if not txt:
                    continue
                # 裸文本与相邻内联元素聚成的段：无格式标记短文本（≤32 字）→ 小标题形态（≥0.6：
                # 与整段粗体 subheading 同标——表格驱动需求文档的模块名/小节名常为裸文本非粗体，
                # 前端正文渲染按此挂 ▍ 样式）
                block = {"id": self.new_id(), "type": "paragraph",
                         "text": txt, "path": self.path_of(),
                         "parent": row_id, "comments": None}
                # 带格式标记（链接 / 粗体 / 删除线）的段不是小标题——文档引用在 plain 下也
                # 渲染成链接，故按标记正则判而非「两种渲染相等」
                if len(txt) <= 32 and not re.search(r"\]\(|\*\*|~~", txt):
                    block["subheading"] = True
                self.emit(block)
            else:
                t = inline_text(seg)
                if t:
                    self.emit({"id": self.block_id(seg) or self.new_id(),
                               "type": "paragraph", "text": t, "path": self.path_of(),
                               "parent": row_id, "comments": seg.attrs.get("comment-refs")})

    def parse_table(self, table, parent_id=None):
        table_head, header_tr = _table_header(table)
        if header_tr is not None:
            # 推断表头行：占位消耗一次 ID 计数但不发块——数据行 x-NNNN 与旧版逐行编号一致
            self.block_id(header_tr) or self.new_id()
        body = next((c for c in table.children if c.tag == "tbody"), table)
        data_rows = [c for c in body.children if c.tag == "tr" and c is not header_tr]
        for idx, tr in enumerate(data_rows, 1):
            tds = [c for c in tr.children if c.tag in ("td", "th")]
            cells, content_cols = [], []
            row_label = ""
            for ci, td in enumerate(tds):
                if self._is_scalar_cell(td):
                    cells.append(self.cell_direct_text(td))
                else:
                    cells.append("")  # 内容格置空串（非 null）：文本由行内子块承载
                    content_cols.append((ci, td))
                if ci == 0 and not row_label:
                    first = re.sub(r"\s+", "", plain_text(td))
                    row_label = (first or f"#{idx}")[:24]
            row_bid = self.block_id(tr) or self.new_id()
            path = self.path_of(row_label)
            row_block = {"id": row_bid, "type": "table-row", "head": table_head,
                         "cells": cells, "rowLabel": row_label, "path": path,
                         "parent": parent_id,
                         "comments": tr.attrs.get("comment-refs") or None}
            self.emit(row_block)
            # 内容格子块树挂行块（标量格文本已进 cells 不再发块——互斥防双计）；
            # 切片内新块补 cell 列下标戳（前端按列分组；旧数据无戳归 -1 组）
            cell0_mark = None
            for ci, td in content_cols:
                mark = len(self.blocks)
                if ci == 0:
                    cell0_mark = mark
                self._emit_cell_tree(td, row_bid)
                for b in self.blocks[mark:]:
                    b.setdefault("cell", ci)
            # 行标题（≥0.6）：第一列首个非 @ 文本单元——比 rowLabel 干净（不拼全列文本、不截 24 字、
            # 剥尾部 @提及）。仅增字段：rowLabel/path 不动（golden path 在比对键内）。两形态：
            # cells[0] 标量直值（首段剥 @）或 cell=0 首个段落子块（cells 全空、标题在子块——
            # 「系统设置@沈超杰」拆段形态）。前端目录取值链第一优先。
            row_title = self._row_title(cells, cell0_mark)
            if row_title:
                row_block["rowTitle"] = row_title

    def _row_title(self, cells, cell0_mark):
        """行标题提取：cells[0] 直值首段剥 @ → cell=0 子块区首个 paragraph 文本剥 @；≤48 字。
        cell0_mark = cell=0 内容格展开前的 blocks 下标（其后的子块均 cell=0；无 cell=0 内容格
        为 None——全标量行）。@人名单独成段剥后为空即跳过续找（「系统设置」「@沈超杰」拆段形态）。"""
        if cells and str(cells[0]).strip():
            return _strip_at_tail(str(cells[0]).split("\n")[0])[:48]
        if cell0_mark is None:
            return ""
        for b in self.blocks[cell0_mark:]:
            if b.get("type") != "paragraph" or b.get("cell") != 0:
                continue
            t = _strip_at_tail(b.get("text") or "")
            if t:
                return t[:48]
        return ""

    # ---- media
    def emit_image(self, node, parent_id=None):
        token = node.attrs.get("src") or node.attrs.get("id") or ""
        bid = self.block_id(node) or self.new_id()
        caption = (node.attrs.get("caption") or "").strip()  # DocxXML caption 尾部常带 &#xA;
        media_id = self.register_media(token, name=node.attrs.get("name") or "image",
                                       mime=node.attrs.get("mime") or "", kind="media")
        self.emit({"id": bid, "type": "image", "media": media_id,
                   "name": node.attrs.get("name") or "", "alt": node.attrs.get("alt") or "",
                   "caption": caption,
                   "width": node.attrs.get("width"), "height": node.attrs.get("height"),
                   "path": self.path_of(), "parent": parent_id})

    def emit_figure(self, node, parent_id=None):
        src = next((c for c in node.children if c.tag == "source"), None)
        if src is None:
            return
        self.emit_attachment(src, block_id=self.block_id(node) or self.new_id(),
                             parent_id=parent_id)

    def emit_attachment(self, src, block_id, parent_id=None):
        """附件块（figure>source 与 p 内裸 source 共用；media 由 token 登记）"""
        token = src.attrs.get("token") or ""
        media_id = self.register_media(token, name=src.attrs.get("name") or "attachment",
                                       mime=src.attrs.get("mime") or "", kind="media")
        self.emit({"id": block_id, "type": "attachment", "media": media_id,
                   "name": src.attrs.get("name") or "",
                   "mime": src.attrs.get("mime") or "",
                   "bytes": int(src.attrs.get("size") or 0), "path": self.path_of(),
                   "parent": parent_id})

    def register_media(self, token, name, mime, kind):
        if not token:
            return None
        if token not in self.media:
            mid = "m-" + hashlib.sha256(token.encode()).hexdigest()[:12]
            self.media[token] = {"id": mid, "token": token, "kind": kind, "name": name,
                                 "mime": mime, "file": None, "bytes": 0, "sha256": None,
                                 "status": "pending"}
        return self.media[token]["id"]

    def register_whiteboard(self, token):
        if not token:
            return None
        if token not in self.media:
            mid = "m-" + hashlib.sha256(("wb:" + token).encode()).hexdigest()[:12]
            self.media[token] = {"id": mid, "token": token, "kind": "whiteboard",
                                 "name": "whiteboard", "mime": "image/jpeg", "file": None,
                                 "bytes": 0, "sha256": None, "status": "pending"}
        return self.media[token]["id"]

    # ---- comments
    def emit_comments(self):
        for ref in sorted((k for k in self.refmap if re.fullmatch(r"c\d+", k)), key=_ref_key):
            data = (self.refmap[ref] or {}).get("data") or ""
            if not data:
                continue
            root = parse_tree(data)
            cm = next((c for c in root.children if c.tag == "comment"), None)
            if cm is None:
                continue
            thread = []
            for m in cm.children:
                if m.tag == "msg":
                    thread.append({"user": m.attrs.get("user") or "", "text": inline_text(m)})
                elif m.tag == "quote":
                    pass
            quote = next((inline_text(m) for m in cm.children if m.tag == "quote"), "")
            reactions = []
            for m in cm.children:
                if m.tag == "reaction":
                    reactions.append({"key": m.attrs.get("key"), "users": m.attrs.get("users")})
            self.emit({"id": cm.attrs.get("comment-id") or self.new_id(), "type": "comment",
                       "ref": ref, "anchorBlockId": cm.attrs.get("block-id")
                       or cm.attrs.get("start-block-id") or "",
                       "quote": quote, "thread": thread, "reactions": reactions or None,
                       "path": "评论区"})

    # ---- markdown fallback mode
    def parse_markdown(self, md_text):
        lines = md_text.splitlines()
        i = 0
        while i < len(lines):
            line = lines[i]
            m = re.match(r"^(#{1,9})\s+(.*)$", line)
            if m:
                level, text = len(m.group(1)), m.group(2).strip()
                while self.headings and self.headings[-1][0] >= level:
                    self.headings.pop()
                self.headings.append((level, text))
                self.emit({"id": self.new_id(), "type": "heading", "level": level,
                           "text": text, "path": self.heading_path()})
                i += 1
                continue
            if line.startswith("|") and i + 1 < len(lines) and re.match(r"^\|[\s:|-]+\|?$", lines[i + 1] or ""):
                head = [c.strip() for c in line.strip("|").split("|")]
                i += 2
                n = 0
                while i < len(lines) and lines[i].startswith("|"):
                    n += 1
                    cells = [c.strip() for c in lines[i].strip("|").split("|")]
                    row_label = (re.sub(r"\s+", "", cells[0]) if cells else "") or f"#{n}"
                    row_block = {"id": self.new_id(), "type": "table-row", "head": head,
                                 "cells": cells, "rowLabel": row_label,
                                 "path": self.path_of(row_label), "parent": None}
                    # 行标题（≥0.6，与 XML 链路 _row_title 同义）：cells[0] 首段剥尾部 @提及。
                    # MD 链路无子块形态（全标量），仅直值分支
                    row_title = _strip_at_tail(cells[0]) if cells else ""
                    if row_title:
                        row_block["rowTitle"] = row_title[:48]
                    self.emit(row_block)
                    i += 1
                continue
            m = re.match(r"^(\s*)([-*+]|\d+[.、)])\s+(.*)$", line)
            if m:
                depth = len(m.group(1)) // 2 + 1
                marker = m.group(2).strip()
                text = m.group(3).strip()
                self.emit({"id": self.new_id(), "type": "list-item", "marker": marker,
                           "ordinal": marker, "depth": depth, "text": text,
                           "path": self.path_of(marker), "parent": None})
                i += 1
                continue
            mimg = re.match(r"^!\[[^\]]*\]\(([^)]+)\)", line.strip())
            if mimg:
                self.emit({"id": self.new_id(), "type": "image",
                           "media": self.register_media(mimg.group(1), "image", "", "media"),
                           "name": "", "alt": "", "caption": "",
                           "path": self.path_of(), "parent": None})
                i += 1
                continue
            if line.strip():
                self.emit({"id": self.new_id(), "type": "paragraph", "text": line.strip(),
                           "path": self.path_of(), "comments": None})
            i += 1


# ---------------------------------------------------------------- media download
def download_media(media_list, media_dir, manifest=None):
    """媒体回填三态：manifest 命中（本地文件/skipped 豁免）优先，miss 项才走 lark-cli——
    纯 Python 飞书链路（platform_sdlc media.py 产 manifest）无 lark-cli 依赖；miss 且无
    lark-cli 时显式失败（fail-closed 不静默降级）。lark-cli 路径保留（过渡期 runner 兼容）。"""
    os.makedirs(media_dir, exist_ok=True)
    manifest = manifest or {}
    pending = []
    for m in media_list:
        ent = manifest.get(m["token"])
        if ent is None:
            pending.append(m)  # manifest 未认领 → lark-cli 原逻辑
            continue
        skipped = ent.get("skipped")
        if skipped:
            m["status"] = f"skipped:{skipped}"  # 大附件豁免（size-exceeded），不阻断
            m["bytes"] = int(ent.get("bytes") or 0)
            continue
        p = ent.get("path")
        if p and os.path.isfile(p):
            data = open(p, "rb").read()
            m["bytes"] = len(data)
            m["sha256"] = ent.get("sha256") or hashlib.sha256(data).hexdigest()
            m["file"] = os.path.relpath(p, os.path.dirname(media_dir.rstrip("/")))
            m["status"] = "ok"
        else:
            m["status"] = "failed: manifest file missing"
    if not pending:
        return
    lark = _find_lark_cli()
    if not lark:
        toks = ", ".join(str(m.get("token"))[:14] for m in pending[:5])
        print(f"错误: manifest 不完整且未找到 lark-cli（未认领 {len(pending)} 项: {toks}…）"
              "——媒体回填失败", file=sys.stderr)
        for m in pending:
            m["status"] = "failed: manifest incomplete"
        return
    env = dict(os.environ)
    env["PATH"] = os.path.dirname(lark) + os.pathsep + env.get("PATH", "")
    for m in pending:
        out = os.path.join(media_dir, m["id"])
        cmd = [lark, "docs", "+media-download", "--token", m["token"],
               "--output", out, "--overwrite"]
        if m["kind"] == "whiteboard":
            cmd += ["--type", "whiteboard"]
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=120, env=env)
            # lark-cli 会给 output 自动追加扩展名，且版本提示可能带非零退出码：glob 实际产物
            hits = [p for p in glob.glob(glob.escape(out) + ".*") if os.path.isfile(p)]
            if not hits and os.path.exists(out):
                hits = [out]
            if not hits:
                m["status"] = f"failed: {(r.stderr or r.stdout)[-160:]}"
                continue
            final = hits[0]
            data = open(final, "rb").read()
            m["bytes"] = len(data)
            m["sha256"] = hashlib.sha256(data).hexdigest()
            m["file"] = os.path.relpath(final, os.path.dirname(media_dir.rstrip("/")))
            m["status"] = "ok"
        except Exception as e:  # noqa: BLE001 —— 单个媒体失败不阻断整体
            m["status"] = f"failed: {e}"


# lark-cli 常见默认安装路径(npm 非 nvm 全局装 / Homebrew node 全局装的默认 bin 前缀)
LARK_CLI_DEFAULTS = ("/usr/local/bin/lark-cli", "/opt/homebrew/bin/lark-cli")


def _find_lark_cli():
    """解析顺序:① PATH(which) ② nvm glob ③ 常见默认安装路径;全 miss 返回 None。"""
    p = shutil.which("lark-cli")
    if p:
        return p
    for pat in (os.path.expanduser("~/.nvm/versions/node/*/bin/lark-cli"),):
        hits = sorted(glob.glob(pat))
        if hits:
            return hits[-1]
    for p in LARK_CLI_DEFAULTS:
        if os.path.isfile(p) and os.access(p, os.X_OK):
            return p
    return None


# ---------------------------------------------------------------- self-test
# 固定测试向量（双仓一致性锁：平台仓 tests/test_v4_import.py 用同输入同期望值各自断言）。
# 输入 blocks JSON 原文：
#   [{"type":"paragraph","text":"活动链接：必填"},
#    {"type":"list-item","text":"生效范围"},
#    {"type":"image","caption":"PC端原型图"}]
# 期望：产物侧归一化 = 三段 text/caption 拼接「活动链接：必填生效范围PC端原型图」剔除 * ~ 与
# 空白后排序 → sha256 = 61be48ea05d60cc30664afae48879306f5504495306cadaf48ec0d324c4716d9
FIXED_VECTOR_INPUT = ('[{"type":"paragraph","text":"活动链接：必填"},'
                      '{"type":"list-item","text":"生效范围"},'
                      '{"type":"image","caption":"PC端原型图"}]')
FIXED_VECTOR_SHA = "61be48ea05d60cc30664afae48879306f5504495306cadaf48ec0d324c4716d9"

# 脱敏 mini fixture（虚构内容；真实文档不入仓）。覆盖面 = 四项解析修复 + 表格升级 + 守恒对称口径：
# thead 表格（表头不进指纹、行文本进）/ grid 两 column 各含一图（图成块挂行块 + media + caption）/
# li 裸文本+span 混排（前缀不丢）/ li 内只有子列表（父 text 空、子项不双计）/ 含图 cell 正文保留 /
# caption 进块 / cite 展开（含 cite 子树不收）/ citation 容器（子 <a> 保真、空容器不吐 @）/
# 无 thead 表·表头命中（首行短文本进 head 不成块、占位计数保数据行 ID、原文侧对称排除）/
# 表头不命中四反例（单行表/首行长文本/首行含 ol/首行纯数字）/ 内容格拆段（cells 空串 + paragraph
# 子块带 cell 戳与原生 id）/ 整段粗体 subheading / 行内列表挂行块 / 空段丢弃 / 尾随空段标量格
_SELF_TEST_XML = """<?xml version="1.0" encoding="UTF-8"?>
<body>
<h1>需求标题</h1>
<p id="p1">正文段落<cite user-name="张三" user-id="u1">内部忽略</cite>结尾</p>
<ol>
<li id="li1">裸文本前缀<span>后续说明</span></li>
<li id="li2"><ul><li id="li2a">子项甲</li><li id="li2b">子项乙</li></ul></li>
<li id="li3"><b>加粗项</b></li>
</ol>
<table>
<thead><tr><th>列一</th><th>列二</th></tr></thead>
<tbody>
<tr id="tr1"><td><p>单元格A1</p><p>单元格A2</p></td><td>纯文本B1</td></tr>
<tr id="tr2"><td><p>含图单元格局部说明</p><img id="im1" name="i.png" caption="图一说明&#xA;" src="tok1"/></td><td><grid id="g1"><column id="c1"><img id="im2" name="j.png" caption="图二说明&#xA;" src="tok2"/></column><column id="c2"><img id="im3" name="k.png" caption="图三说明" src="tok3"/></column></grid></td></tr>
</tbody>
</table>
<table>
<tbody>
<tr><td>版本</td><td>日期</td></tr>
<tr><td><p><b>小标题</b></p><p>正文段一</p><p/><p>  </p><ol><li>行内列表项</li></ol></td><td><p>P0</p><p/></td></tr>
</tbody>
</table>
<table><tbody><tr id="b1"><td>单行表内容</td></tr></tbody></table>
<table><tbody>
<tr id="b2"><td>这一格的文本长度明显超过三十个字符的上限因此不符合表头格判定条件</td><td>次格</td></tr>
<tr id="b3"><td>d一</td><td>d二</td></tr>
</tbody></table>
<table><tbody>
<tr id="b4"><td>标题甲<ol><li id="bn1">嵌套列表项</li></ol></td><td>次格二</td></tr>
<tr id="b5"><td>数据一</td><td>数据二</td></tr>
</tbody></table>
<table><tbody>
<tr id="b6"><td>1</td><td>2</td></tr>
<tr id="b7"><td>aa</td><td>bb</td></tr>
</tbody></table>
<table><tbody>
<tr id="ta1"><td><p><source name="模板.xlsx" mime="application/vnd.ms-excel" size="100" token="tok4"/></p></td><td><p>原型：<source name="原型.html" mime="text/html" size="200" token="tok5"/></p></td></tr>
<tr id="ta2"><td><source name="附件.pdf" mime="application/pdf" size="300" token="tok6"/></td><td>普通文本</td></tr>
</tbody></table>
<p id="in1"><b>参会人员</b>：周菊芳、刘海燕</p>
<p id="in2">前半<b>粗体</b>后半</p>
<p id="in3"><b>A</b>与<b>B</b>之间</p>
<p id="in4">参考<a href="https://example.invalid/wiki/T1">设计文档</a>实现</p>
<p id="in5">判断逻辑详见：<cite doc-id="WIKI1" file-type="wiki" title="判定文档" type="doc"></cite></p>
<p id="in6">详见<cite doc-id="WIKI1" file-type="wiki" title="判定文档" type="doc"></cite>第三节</p>
<p id="in7">未映射：<cite doc-id="X1" file-type="gadget" title="未知类型" type="doc"></cite></p>
<p id="in8">请<cite type="user" user-id="u9" user-name="李四">忽略</cite>在周五前回复</p>
<p id="in10">行一<br/>行二</p>
<p id="in11"><a href="https://example.invalid/doc/blank"></a></p>
<p id="in12">裸<a href="https://example.invalid/a(b)">含括号</a>尾</p>
<p id="in21">参考文献：<cite type="citation"><a href="https://example.invalid/doc/A">文档甲</a><a href="https://example.invalid/doc/B" url-type="1"></a></cite>尾</p>
<p id="in22">空容器<cite type="citation"></cite>不吐</p>
<ol><li id="in13">说明<b>加粗</b>尾</li></ol>
<blockquote id="in15">引用<b>加粗</b>尾</blockquote>
<table><tbody>
<tr id="inr1"><td><p id="in9"><b>整段粗体</b> </p><p id="in9b">正文</p></td></tr>
<tr id="inr2"><td>裸文本甲<p id="in16">段落乙</p></td><td>丙</td></tr>
</tbody></table>
</body>
"""


def _self_test_link_contexts():
    """内联元素落在「产物侧持久化文本」的容器与内容格裸段：原文侧与产物侧同款渲染
    （守恒通过），且仅做判定的表头推断不因链接变长而翻转。"""
    def parse(xml):
        root = parse_tree(f"<doc>{xml}</doc>")
        p = DocParser()
        p.walk(root)
        return root, p

    cases = {
        "h2": ('<h2 id="h">参见<a href="https://example.invalid/r">规范</a>章节</h2>',
               "参见[规范](https://example.invalid/r)章节"),
        "h2-wrap": ('<h2 id="hw"><span>包<a href="https://example.invalid/s">裹</a></span></h2>',
                    "包[裹](https://example.invalid/s)"),
        "h3-cite": ('<h3 id="h3">参考<cite type="doc" doc-id="W9" file-type="wiki" title="文档">x</cite></h3>',
                    "参考[文档](/wiki/W9)"),
        "quote": ('<blockquote id="q"><p>引<a href="https://example.invalid/q">用</a>说明</p></blockquote>',
                  "引[用](https://example.invalid/q)说明"),
        "li": ('<ul><li id="l">见<a href="https://example.invalid/l">链接</a></li></ul>',
               "见[链接](https://example.invalid/l)"),
        "pre": ('<pre id="c"><code>see <a href="https://example.invalid/p">doc</a>()<br/>next</code></pre>',
                "see [doc](https://example.invalid/p)()\nnext"),
        "todo": ('<checkbox id="k" done="false">待办<b>粗</b>与<a href="https://example.invalid/k">链</a></checkbox>',
                 "待办粗与[链](https://example.invalid/k)"),
    }
    for name, (xml, want) in cases.items():
        root, p = parse(xml)
        _, problems = verify_conservation(root, p.blocks, list(p.media.values()))
        assert not problems, f"{name}: 守恒失败 {problems}"
        texts = [b.get("text") for b in p.blocks]
        assert want in texts, f"{name}: 产物文本 {texts} 不含 {want!r}"
    # 标题内链接同时进入 path（派生自 heading_text）
    _, p = parse(cases["h2"][0] + '<p id="p1">正文</p>')
    assert p.blocks[0]["type"] == "heading" and "[规范](https://example.invalid/r)" in p.blocks[1]["path"]

    # 仅做判定的表头推断：链接不进入判定文本（links=False），表头照常判出
    root, p = parse('<table><tr><td>见<a href="https://example.invalid/h">规范</a>说明文字</td><td>x</td></tr>'
                    '<tr><td>a</td><td>b</td></tr></table>')
    heads = [b["head"] for b in p.blocks if b.get("head")]
    assert heads and "见规范说明文字" in heads[0], f"表头推断受链接影响：{heads}"

    # 内容格裸段：带链接 / 粗体 / 文档引用的首段不标 subheading；裸文本短段照标
    _, p = parse('<table><tr>'
                 '<td id="c1"><a href="https://example.invalid/a">规范</a><p>说明一</p></td>'
                 '<td id="c2"><b>模块名</b><p>说明二</p></td>'
                 '<td id="c4"><cite type="doc" doc-id="W1" file-type="wiki" title="文档">x</cite><p>说明四</p></td>'
                 '</tr></table>')
    by_text = {b.get("text"): b for b in p.blocks}
    for marked in ("[规范](https://example.invalid/a)", "**模块名**", "[文档](/wiki/W1)"):
        assert "subheading" not in by_text[marked], f"{marked} 不应标 subheading"
    # 裸文本短段照标 subheading：主夹具 x-0010 已断言，此处不重复
    root, p = parse('<table><tr><td id="c1"><a href="https://example.invalid/a">规范</a><p>说明一</p></td>'
                    '<td id="c2"><b>模块名</b><p>说明二</p></td></tr></table>')
    _, problems = verify_conservation(root, p.blocks, list(p.media.values()))
    assert not problems, f"内容格内联: 守恒失败 {problems}"


def self_test():
    import copy
    _self_test_link_contexts()
    root = parse_tree(_SELF_TEST_XML)
    p = DocParser()
    p.walk(root)
    p.emit_comments()
    blocks = p.blocks
    by_id = {b["id"]: b for b in blocks}
    media_list = list(p.media.values())

    # ---- 修复行为逐项断言
    # 用户提及按原文位置展开进产物（段中不被甩到句尾）
    assert by_id["p1"]["text"] == "正文段落@张三结尾", by_id["p1"]["text"]
    assert by_id["li1"]["text"] == "裸文本前缀后续说明", by_id["li1"]["text"]  # li 裸文本前缀不丢
    li2 = by_id["li2"]
    assert li2["text"] == "" and li2["type"] == "list-item"  # 纯子列表：父 li 空块保锚点
    assert by_id["li2a"]["text"] == "子项甲" and by_id["li2a"]["parent"] == "li2"
    assert by_id["li2b"]["text"] == "子项乙" and by_id["li2b"]["parent"] == "li2"  # 不折进父块
    assert by_id["li3"]["text"] == "**加粗项**", by_id["li3"]["text"]  # b→** 规则保留

    # ---- 内联保真：内联元素保持原文顺序；文档引用/网页链接保留标题与 URL
    assert by_id["in1"]["text"] == "**参会人员**：周菊芳、刘海燕", by_id["in1"]["text"]
    assert by_id["in2"]["text"] == "前半**粗体**后半", by_id["in2"]["text"]
    assert by_id["in3"]["text"] == "**A**与**B**之间", by_id["in3"]["text"]
    assert by_id["in4"]["text"] == "参考[设计文档](https://example.invalid/wiki/T1)实现", by_id["in4"]["text"]
    assert by_id["in5"]["text"] == "判断逻辑详见：[判定文档](/wiki/WIKI1)", by_id["in5"]["text"]  # 未传 --url：相对路径
    assert by_id["in6"]["text"] == "详见[判定文档](/wiki/WIKI1)第三节", by_id["in6"]["text"]
    assert by_id["in7"]["text"] == "未映射：@未知类型", by_id["in7"]["text"]  # 未映射 file-type：保留标题、不臆造 URL
    assert by_id["in8"]["text"] == "请@李四在周五前回复", by_id["in8"]["text"]  # 用户提及段中保序
    assert by_id["in10"]["text"] == "行一\n行二", by_id["in10"]["text"]
    assert by_id["in11"]["text"] == "https://example.invalid/doc/blank", by_id["in11"]["text"]  # 空锚文本 → URL
    assert by_id["in12"]["text"] == "裸[含括号](<https://example.invalid/a(b)>)尾", by_id["in12"]["text"]
    # citation 容器（防御性用例）：子 <a> 保真渲染（空锚文本 → 裸 URL），不再折成光杆 @；
    # 空容器渲染空串、不吐 @
    assert by_id["in21"]["text"] == ("参考文献：[文档甲](https://example.invalid/doc/A)"
                                    "https://example.invalid/doc/B尾"), by_id["in21"]["text"]
    assert by_id["in22"]["text"] == "空容器不吐", by_id["in22"]["text"]
    assert by_id["in13"]["text"] == "说明**加粗**尾", by_id["in13"]["text"]
    assert by_id["in15"]["text"] == "引用加粗尾", by_id["in15"]["text"]
    assert by_id["in9"]["subheading"] is True and by_id["in9"]["text"] == "**整段粗体**"  # 尾随空白不破 subheading
    assert by_id["inr2"]["cells"] == ["裸文本甲\n段落乙", "丙"], by_id["inr2"]["cells"]  # 裸文本段不误判内容格
    # 控制台 links= 行的数据源：文档引用展开 / 网页链接（含 citation 容器子 <a>）/ 用户提及 /
    # 未映射 file-type 降级；citation 容器不计 users、未知空 cite 不计数
    assert p.link_stats == {"doc": 2, "web": 5, "users": 2, "unmapped": 1}, p.link_stats

    # ---- 引用清单（--refs-out 的数据源）：doc/web 各成条目、用户提及不入清单、宿主回挂正确
    refs = attach_ref_hosts(collect_refs(root), blocks)
    assert [(r["kind"], r["url"]) for r in refs] == [
        ("web", "https://example.invalid/wiki/T1"),
        ("doc", "/wiki/WIKI1"), ("doc", "/wiki/WIKI1"),
        ("doc", None),                                    # in7 unmapped：只留 @标题，不臆造 URL
        ("web", "https://example.invalid/doc/blank"),
        ("web", "https://example.invalid/a(b)"),
        ("web", "https://example.invalid/doc/A"),        # in21 容器子 <a> 各一条
        ("web", "https://example.invalid/doc/B"),
    ], refs
    assert not [r for r in refs if r["title"] in ("张三", "李四")]  # 用户提及不入清单
    assert [r["state"] for r in refs] == ["linked", "linked", "linked", "unmapped",
                                          "linked", "linked", "linked", "linked"]
    r5, r6, r7 = refs[1], refs[2], refs[3]
    assert r5["docId"] == "WIKI1" and r5["fileType"] == "wiki" and r5["blockId"] == "in5"
    assert r6["blockId"] == "in6"  # 同一 wiki 两处引用各归各宿主块，不都挂到第一个
    assert r5["context"].startswith("判断逻辑详见") and "判定文档" in r5["context"]
    assert r7["docId"] == "X1" and r7["url"] is None and r7["blockId"] == "in7"
    in21_refs = [r for r in refs if r["blockId"] == "in21"]
    assert {r["url"] for r in in21_refs} == {"https://example.invalid/doc/A",
                                             "https://example.invalid/doc/B"}

    # ---- 表格：thead 表（既有 case 按新语义改写）
    tr1, tr2 = by_id["tr1"], by_id["tr2"]
    assert tr1["head"] == ["列一", "列二"]  # thead 进 head（展示层），不进指纹
    assert tr1["cells"] == ["", "纯文本B1"], tr1["cells"]  # 多段格=内容格置空；裸文本格仍标量
    kids = [b for b in blocks if b.get("parent") == "tr1"]
    assert [b["text"] for b in kids] == ["单元格A1", "单元格A2"]  # 拆段：两段各成 paragraph 子块
    assert all(b["type"] == "paragraph" and b["cell"] == 0 for b in kids)
    assert kids[0]["id"] == "x-0002" and kids[1]["id"] == "x-0003"  # 无原生 id 的 p 用 new_id
    assert tr2["cells"] == ["", ""], tr2["cells"]  # 含图格与 grid 格均为内容格
    assert by_id["x-0004"]["text"] == "含图单元格局部说明"  # 含图 cell 文本不弃：成段落子块
    assert by_id["x-0004"]["cell"] == 0 and by_id["x-0004"]["parent"] == "tr2"
    assert by_id["im1"]["caption"] == "图一说明", by_id["im1"]["caption"]  # caption 进块去尾换行
    assert by_id["im2"]["caption"] == "图二说明" and by_id["im3"]["caption"] == "图三说明"
    assert by_id["im2"]["parent"] == "tr2" and by_id["im3"]["parent"] == "tr2"  # grid 内图挂行块
    assert by_id["im1"]["cell"] == 0 and by_id["im2"]["cell"] == 1 and by_id["im3"]["cell"] == 1
    assert {b["id"] for b in blocks if b["type"] == "image"} == {"im1", "im2", "im3"}
    assert set(p.media) == {"tok1", "tok2", "tok3", "tok4", "tok5", "tok6"}  # 表格内附件同入 media

    # ---- 表格：无 thead 表·表头命中（a）
    hdr = by_id["x-0006"]  # 推断表头行占位计数（x-0005）后首个数据行 = 与旧版逐行编号一致
    assert hdr["type"] == "table-row" and hdr["head"] == ["版本", "日期"], hdr["head"]
    assert hdr["cells"] == ["", "P0"], hdr["cells"]  # 内容格空串 + 尾随空段标量格（g）
    assert hdr["rowLabel"].startswith("小标题")
    # 表头行不成块：无 rowLabel 为「版本」的行块；表头文本不进原文侧指纹（与 head 不收对称）
    assert not [b for b in blocks if b["type"] == "table-row" and b["rowLabel"] == "版本"]
    assert "版本" not in re.sub(r"\s", "", source_text_stream(root))

    # 内容格拆段（c）：cells 空、paragraph 子块带 cell 戳；粗体整段 subheading（d）
    sub1 = by_id["x-0007"]
    assert sub1["type"] == "paragraph" and sub1["parent"] == "x-0006" and sub1["cell"] == 0
    assert sub1["subheading"] is True and sub1["text"] == "**小标题**"
    assert by_id["x-0008"]["text"] == "正文段一" and "subheading" not in by_id["x-0008"]
    # 行内列表挂行块（e）：li.parent = 行块 id（平台「行内子块紧随其行」约束），不挂段落
    assert by_id["x-0009"]["type"] == "list-item" and by_id["x-0009"]["parent"] == "x-0006"
    assert by_id["x-0009"]["cell"] == 0
    # 空段丢弃（f）：<p/> 与 <p>  </p> 不产块——行内子块恰为 段落×2 + li×1
    kids6 = [b for b in blocks if b.get("parent") == "x-0006"]
    assert [b["id"] for b in kids6] == ["x-0007", "x-0008", "x-0009"], kids6

    # ---- 表格：无 thead 表·表头不命中四反例（b）：单行/首行长文本/首行含 ol/首行纯数字
    for bid in ("b1", "b2", "b3", "b4", "b5", "b6", "b7"):
        assert by_id[bid]["type"] == "table-row" and by_id[bid]["head"] == [], bid
    assert by_id["b6"]["cells"] == ["1", "2"]  # 首行纯数字 → 全部行为数据行
    assert by_id["b4"]["cells"] == ["", "次格二"]  # 首行含 ol → 数据行；td 裸文本成段
    assert by_id["x-0010"]["text"] == "标题甲" and by_id["x-0010"]["cell"] == 0
    assert by_id["x-0010"]["subheading"] is True  # ≥0.6 裸文本独占段（≤32 字）也标小标题
    assert by_id["bn1"]["parent"] == "b4" and by_id["bn1"]["cell"] == 0

    # ---- rowTitle（≥0.6）：两形态 + rowLabel 不动
    assert tr1["rowTitle"] == "单元格A1", tr1.get("rowTitle")  # 子块形态：cells 空、标题在 cell=0 首段
    assert tr1["rowLabel"] == "单元格A1单元格A2"  # rowLabel 仍拼全列文本（golden path 不动）
    assert by_id["b1"]["rowTitle"] == "单行表内容"  # 直值形态
    assert by_id["b5"]["rowTitle"] == "数据一"
    assert "rowTitle" not in by_id["ta1"]  # 附件格无文本 → 不设键（不产空标题）

    # ---- 表格内裸 source 附件（td>p>source 若被当空标量格吞掉，附件连同
    # mediaTokens 丢失 → 守恒 exit 2）：三种形态都必须成 attachment 块并登记媒体
    ta1, ta2 = by_id["ta1"], by_id["ta2"]
    assert ta1["cells"] == ["", ""], ta1["cells"]  # 附件格判内容格（cells 置空），不吞
    ta1_kids = [b for b in blocks if b.get("parent") == "ta1"]
    # 「原型：」+附件同段：paragraph 与 attachment 块并存，附件不因非空段被漏
    assert [b["type"] for b in ta1_kids] == ["attachment", "paragraph", "attachment"], ta1_kids
    assert {b["name"] for b in ta1_kids if b["type"] == "attachment"} == {"模板.xlsx", "原型.html"}
    assert ta2["cells"] == ["", "普通文本"], ta2["cells"]  # td 直接挂 source 同样判内容格
    assert [b["type"] for b in blocks if b.get("parent") == "ta2"] == ["attachment"]
    assert {"tok4", "tok5", "tok6"} <= set(p.media)

    # ---- 守恒通过 + thead 对称排除直接锁定
    guard, problems = verify_conservation(root, blocks, media_list)
    assert not problems, problems
    assert guard["algo"] == CONSERVATION_ALGO and guard["source"] == "xml"
    assert guard["mediaTokens"] == ["tok1", "tok2", "tok3", "tok4", "tok5", "tok6"], guard["mediaTokens"]
    assert "列一" not in re.sub(r"\s", "", source_text_stream(root))  # 表头文本不进原文侧指纹

    # ---- 变异测试：对内存产物动手脚后守恒必须失败
    m_del = [b for b in copy.deepcopy(blocks) if b["id"] != "li2a"]  # 删一个块
    _, probs = verify_conservation(root, m_del, media_list)
    assert probs, "删块变异必须守恒失败"
    m_edit = copy.deepcopy(blocks)
    for b in m_edit:
        if b["id"] == "p1":
            b["text"] += "被篡改"
    _, probs = verify_conservation(root, m_edit, media_list)
    assert probs, "改文本变异必须守恒失败"
    m_link = copy.deepcopy(blocks)
    for b in m_link:
        if b["id"] == "in4":
            b["text"] = "Ref实现"  # 链接连同锚文本一起丢（内联保真变异）
    _, probs = verify_conservation(root, m_link, media_list)
    assert probs, "丢链接变异必须守恒失败"
    m_media = [m for m in copy.deepcopy(media_list) if m["token"] != "tok2"]  # 少一个媒体条目
    _, probs = verify_conservation(root, blocks, m_media)
    assert probs, "媒体缺失变异必须守恒失败"

    # ---- 固定测试向量（双仓一致性锁）
    assert conservation_sha(doc_text_stream(json.loads(FIXED_VECTOR_INPUT))) == FIXED_VECTOR_SHA

    # ---- main 路径端到端（mkdtemp 隔离，参照 scan_refs.py 先例防并发互踩）
    tmp = tempfile.mkdtemp(prefix="_pd_test_")
    try:
        xml_p = os.path.join(tmp, "content.xml")
        with open(xml_p, "w", encoding="utf-8") as f:
            f.write(_SELF_TEST_XML)
        out_p = os.path.join(tmp, "doc.json")
        refs_p = os.path.join(tmp, "refs-links.json")
        argv_backup = sys.argv
        sys.argv = ["parse_doc.py", "--xml", xml_p, "--out", out_p,
                    "--refs-out", refs_p,
                    "--media-dir", os.path.join(tmp, "media"),
                    "--url", "https://example.invalid/wiki/SRC"]
        try:
            rc = main()
        finally:
            sys.argv = argv_backup
        assert rc == 0, rc
        with open(out_p, encoding="utf-8") as f:
            doc = json.load(f)
        assert doc["guard"]["algo"] == CONSERVATION_ALGO
        # 文档引用的 URL 随 --url 的域名变化，指纹随之不同；原文侧按同一域名展开后必须与落盘指纹相等
        assert doc["guard"]["textSha"] != guard["textSha"]
        set_cite_base("https://example.invalid/wiki/SRC")
        try:
            assert conservation_sha(source_text_stream(root)) == doc["guard"]["textSha"]
        finally:
            set_cite_base("")
        assert doc["generator"].startswith("sdlc-intent/parse_doc.py 0.8")
        # 传 --url：文档引用的 URL 带来源 host（守恒原文侧同款展开，指纹仍对称）
        doc_by_id = {b["id"]: b for b in doc["blocks"]}
        assert doc_by_id["in5"]["text"] == "判断逻辑详见：[判定文档](https://example.invalid/wiki/WIKI1)"
        assert doc_by_id["p1"]["text"] == "正文段落@张三结尾"
        # --refs-out：sidecar 落盘，state/domain 与 doc.json 同源；unmapped 条目不带 URL
        with open(refs_p, encoding="utf-8") as f:
            refs_doc = json.load(f)
        assert refs_doc["generator"].startswith("sdlc-intent/parse_doc.py 0.8")
        rs = refs_doc["refs"]
        assert ("doc", "https://example.invalid/wiki/WIKI1") in [(r["kind"], r["url"]) for r in rs]
        r7 = next(r for r in rs if r["docId"] == "X1")
        assert r7["state"] == "unmapped" and r7["url"] is None
        r21 = {r["url"] for r in rs if r["blockId"] == "in21"}
        assert r21 == {"https://example.invalid/doc/A", "https://example.invalid/doc/B"}
        assert not [r for r in rs if r["title"] in ("张三", "李四")]  # 用户提及不入清单
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"self-test 全部通过（blocks={len(blocks)} media={len(media_list)} "
          f"textSha={guard['textSha'][:16]}…）")
    return 0


# ---------------------------------------------------------------- main
class _ArgParser(argparse.ArgumentParser):
    """用法错误 exit 3——argparse 默认 error() 同样 exit 2，与守恒自检失败（exit 2）撞码，
    消费方按码路由会把用法错误误分类为守恒失败。退出码约定见文件头：
    0 成功 / 1 媒体下载失败 / 2 守恒失败 / 3 用法错误。"""

    def error(self, message):
        self.print_usage(sys.stderr)
        self.exit(3, f"{self.prog}: error: {message}\n"
                    "（exit 3 = 用法错误；退出码约定 0 成功/1 媒体下载失败/2 守恒失败/3 用法错误）\n")


def main():
    ap = _ArgParser()  # 用法错误 exit 3（与守恒失败 exit 2 分离，码表见文件头）
    ap.add_argument("--xml", help="DocxXML content（jq -r '.data.document.content' 的产物）")
    ap.add_argument("--refmap", help="reference_map.comments JSON 文件")
    ap.add_argument("--md", help="纯 markdown 回退模式")
    ap.add_argument("--out", default="doc.json")
    ap.add_argument("--refs-out", default=None,
                    help="引用清单 sidecar JSON 落径（文档引用/网页链接结构化清单，含宿主块定位"
                         "与读取状态；体检阶段按需下钻用，见 references/external-refs.md。不传不产出）")
    ap.add_argument("--media-dir", default="media")
    ap.add_argument("--download", action="store_true", help="调用 lark-cli 下载媒体")
    ap.add_argument("--media-manifest", default=None,
                    help="媒体清单 JSON（token→{path,sha256,skipped}；命中免 lark-cli——"
                         "platform_sdlc 纯 Python 链路产物）")
    ap.add_argument("--url", default="")
    ap.add_argument("--document-id", default="")
    ap.add_argument("--revision-id", default="")
    ap.add_argument("--self-test", action="store_true",
                    help="内嵌脱敏 fixture 自检（不读外部文件，CI 用）")
    args = ap.parse_args()
    if args.self_test:
        return self_test()

    refmap = {}
    if args.refmap:
        raw = json.load(open(args.refmap, encoding="utf-8"))
        refmap = raw.get("comments", raw) if isinstance(raw, dict) else {}

    p = DocParser(refmap=refmap, url=args.url, document_id=args.document_id,
                  revision_id=args.revision_id)
    md_mode = False
    root = None
    if args.xml:
        content = open(args.xml, encoding="utf-8").read()
        root = parse_tree(content)
        p.walk(root)
    elif args.md:
        p.parse_markdown(open(args.md, encoding="utf-8").read())
        md_mode = True
        print("警告: markdown 回退模式：产物无块级 ordinal/parent 结构，resolve_anchors 条款级解析与"
              "list_clauses 全量列表不可用（doc-pipeline.md：仅调试/补位）", file=sys.stderr)
    else:
        ap.error("--xml 或 --md 必填其一")
    p.emit_comments()

    media_list = list(p.media.values())

    # 守恒自检（第一道门）：失败 exit 2 且不写 --out（退出码约定：0 成功 / 1 媒体下载失败——
    # 产物照常落盘 / 2 守恒失败——不落盘 / 3 用法错误——_ArgParser，与守恒失败撞码已分离）
    if md_mode:
        guard = {"algo": "markdown-fallback"}
    else:
        guard, problems = verify_conservation(root, p.blocks, media_list)
        if problems:
            print("守恒自检失败（conservation-v1）——解析产物与原文内容不一致，产物未落盘：",
                  file=sys.stderr)
            for line in problems:
                print(f"  - {line}", file=sys.stderr)
            print("  处置：不落盘、不回传平台。请人工 diff content.xml 与既有 doc.json 定位丢失点"
                  "（高发区：表格分栏内块、含图单元格夹注文本、li 裸文本前缀），修复后重跑本解析器。",
                  file=sys.stderr)
            return 2

    if args.download and media_list:
        manifest = None
        if args.media_manifest:
            raw = json.load(open(args.media_manifest, encoding="utf-8"))
            manifest = raw if isinstance(raw, dict) else {}
        download_media(media_list, args.media_dir, manifest=manifest)

    doc = {
        "generator": (GENERATOR + " markdown-fallback") if md_mode else GENERATOR,
        "source": {"url": args.url, "documentId": args.document_id,
                   "revisionId": args.revision_id},
        "blocks": p.blocks,
        "media": media_list,
        "guard": guard,
    }
    json.dump(doc, open(args.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    # 引用清单 sidecar：守恒门通过后才落盘（门失败时与 doc 同口径不产出）；md 回退模式无树，
    # 只落空清单保形状。state 解析期为 linked/unmapped，体检下钻后由 agent 回写 verified/unread
    if args.refs_out:
        refs = attach_ref_hosts(collect_refs(root), p.blocks) if not md_mode else []
        refs_doc = {"generator": (GENERATOR + " markdown-fallback") if md_mode else GENERATOR,
                    "refs": refs}
        json.dump(refs_doc, open(args.refs_out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        unmapped = sum(1 for r in refs if r["state"] == "unmapped")
        print(f"refs={len(refs)} linked={len(refs) - unmapped} unmapped={unmapped}")
    kinds = {}
    for b in p.blocks:
        kinds[b["type"]] = kinds.get(b["type"], 0) + 1
    ok = sum(1 for m in media_list if m["status"] == "ok")
    print(f"blocks={len(p.blocks)} {kinds}")
    print(f"media={len(media_list)} ok={ok} pending/failed={len(media_list) - ok}")
    if md_mode:
        print("conservation fallback（markdown 模式不做文本守恒）")
    else:
        print(f"conservation ok algo={guard['algo']} textSha={guard['textSha']} "
              f"mediaTokens={len(guard['mediaTokens'])}")
    anchored = sum(1 for b in p.blocks if not str(b["id"]).startswith("x-"))
    print(f"native-anchors={anchored}/{len(p.blocks)}")
    if not md_mode and p.link_stats:
        ls = p.link_stats
        print(f"links={sum(ls.values())} doc={ls['doc']} web={ls['web']} users={ls['users']} "
              f"unmapped={ls['unmapped']}")
        if ls["unmapped"]:
            print(f"注意：{ls['unmapped']} 个文档引用的类型未登记访问路径，只保留了标题（见 links= 行 unmapped=）",
                  file=sys.stderr)
    failed = sum(1 for m in media_list if str(m["status"]).startswith("failed"))
    if failed:  # 媒体下载失败不以 exit 0 收场(产物照常落盘,统计照常输出,调用方可感知)
        print(f"注意：{failed} 个媒体下载失败（见 media 状态），exit 1")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
