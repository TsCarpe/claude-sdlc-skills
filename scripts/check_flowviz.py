#!/usr/bin/env python3
"""check_flowviz.py — digest 机检：flow-viz 图协议 + 区块 1/3 结构化行

（references/flow-viz-protocol.md 与 sdlc-intent digest-template.md 区块 1/3 的机械面）

校验 markdown 产物中全部 ```flow-viz 代码块：JSON 可解析、kind 合法、nodes 非空、
id 全图唯一、边 from/to 指向已声明节点、无自环。泳道已废弃：块含 lanes/lane 字段仅 WARN 提示删除（渲染端一律普通流程图平铺）。
kind=state 的块另查闭环：有 `type:"start"` 入口且入口有出边、全部状态自入口可达——不可达且
未标 gap:true 为违规（原文未定义进入路径的状态标 gap 如实入图，不拦）；全部状态都有出边即无终态
（仅 WARN——协议没有终态字段，环形流转属合法形态）。
只验协议本身（图结构与字段形态），不验语义出处——出处与 payload 投影对齐由
digest 梳理纪律与平台 dangling 校验承担。

digest 产物（含「## 1. 概述」标题）另查结构化行——payload `digest.scope` / `digest.concepts[]`
固定形态的来源，sdlc-sync 的 pull-artifacts 渲染与 push-artifacts 读回都依赖它（格式走样回路即断）：
区块 1「目标 / 主线 / 范围外 / 外部依赖」四个标签行齐全、有序、独占一行，条目形态与枚举合法；
主线模块名与功能点地图「页面/模块」列逐字一致且只属一条主线；范围外行级条目与地图中带
「（范围外）」标记的行双向对上；区块 3 概念表四列、状态列取值合法。
不含「## 1. 概述」标题的产物（标准文档等）不查结构化行；但带区块 3 / 区块 4 标题却没有该标题的产物
按 digest 判违规（区块 1 标题写走样时不得静默跳过）。
容错（不误报合规产物）：条目出处可带一层全角括号；主线行带了尾部出处先剥再解析（主线行本身不带出处）；
概念状态列的变体选择符与空白不敏感（「⚠已定义未使用」「✅ 已定义」同义）。

本文件是权威源（平台流水线直调路径）；skills/sdlc-intent/scripts/check_flowviz.py
是随 sdlc-intent skill 分发的副本——修改必须双写两份，先改本文件再同步副本。

退出码：0 = 全部通过；1 = 有违规（stderr 逐条给块位置与修复建议）。
用法：
  check_flowviz.py <md 文件>...          # 一个或多个产物 markdown
  check_flowviz.py --rows-only <md>...   # 只查 digest 结构化行，不查 flow-viz 块
  check_flowviz.py --selftest            # 内置自测（合法/非法样例）
"""
import argparse
import json
import re
import sys
from pathlib import Path

FLOW_RE = re.compile(r"```flow-viz[ \t]*\n(.*?)```", re.DOTALL)

# ---------- digest 区块 1 / 区块 3 结构化行（digest-template.md 区块 1/3 的机械面） ----------
LABELS = ("目标", "主线", "范围外", "外部依赖")
SEC1_RE = re.compile(r"^##[ \t]*1[.、．][ \t]*概述[ \t]*$", re.M)   # 标题恰为「概述」才查结构化行
LABEL_RE = re.compile(r"^\*\*(目标|主线|范围外|外部依赖)\*\*[ \t]*：(.*)$")
ITEM_RE = re.compile(r"^- (\S.*)$")
# 条目尾部的出处，取最后一次出现；出处自身可带一层全角括号（「详述3.2（批次一）」是合法的条款级出处）
SRC_RE = re.compile(r"（出处：((?:[^（）]|（[^（）]*）)+)）$")
TRACK_RE = re.compile(r"^(\S.*?)（(主线|配套改动)）：(\S.*)$")
DEP_RE = re.compile(r"^(\S.*?)（(口径完整|口径不全|原文未定义)）：(\S.*)$")
CONCEPT_STATUS = ("✅已定义", "⚠️已定义未使用", "🤔被引用未定义")
# 状态列匹配口径：去变体选择符（⚠️ = ⚠ + U+FE0F）与全部空白——「⚠已定义未使用」「✅ 已定义」与规范写法同义
CONCEPT_STATUS_NORM = tuple(s.replace("️", "") for s in CONCEPT_STATUS)
OOS_MARK = "（范围外）"                              # 功能点地图功能列的范围外行标记
# digest 的身份标记：带区块 3 / 区块 4 标题却没有「## 1. 概述」的产物按 digest 判违规（标题写走样不得静默跳过）；
# 标准文档等用「一、需求概述与边界」式标题，不会命中
DIGEST_MARK_RES = (re.compile(r"^##[ \t]*3[.、．][ \t]*核心概念", re.M),
                   re.compile(r"^##[ \t]*4[.、．][ \t]*功能点地图", re.M))


def _section(text: str, num: str, title: str):
    """取「## <num>. <title…>」标题到下一个二级标题之间的正文；找不到返回 None。"""
    m = re.search(rf"^##[ \t]*{num}[.、．][ \t]*{title}[^\n]*$", text, re.M)
    if not m:
        return None
    rest = text[m.end():]
    nxt = re.search(r"^##[ \t]", rest, re.M)
    return rest[:nxt.start()] if nxt else rest


def _cells(line: str) -> list:
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|") and not line.endswith("\\|"):
        line = line[:-1]
    return [c.replace("\\|", "|").strip() for c in re.split(r"(?<!\\)\|", line)]


def _first_table(sec):
    """区块内第一张 markdown 表 → (表头单元格, 各行单元格)；无表返回 None。"""
    if sec is None:
        return None
    lines = sec.split("\n")
    for i, l in enumerate(lines):
        if (l.lstrip().startswith("|") and i + 1 < len(lines)
                and re.match(r"^\s*\|[\s:|\-]+\|\s*$", lines[i + 1])):
            rows = []
            for r in lines[i + 2:]:
                if not r.lstrip().startswith("|"):
                    break
                rows.append(_cells(r))
            return _cells(l), rows
    return None


def _feature_map(sec):
    """区块 4 功能点地图 → [(页面/模块, 功能列原文, 是否标范围外)]；表或列缺失返回 None。"""
    t = _first_table(sec)
    if not t:
        return None
    header, rows = t

    def col(*names):
        return next((i for i, h in enumerate(header) if any(n in h for n in names)), None)

    mi, fi = col("页面/模块"), col("功能")
    if mi is None or fi is None:
        return None
    out = []
    for r in rows:
        if len(r) <= max(mi, fi):
            continue
        func = r[fi].strip()
        out.append((re.sub(r"^\s*⭐\s*", "", r[mi]).strip(),
                    func.replace(OOS_MARK, "").strip(), OOS_MARK in func))
    return out


def _split_src(item: str, where: str, problems: list) -> str:
    """剥掉条目尾部的「（出处：<出处>）」，返回其前正文；缺出处记违规并返回空串。"""
    m = SRC_RE.search(item)
    if not m or not m.group(1).strip():
        problems.append(f"{where}缺出处——条目以「（出处：<出处>）」结尾")
        return ""
    return item[:m.start()].strip()


def _check_scope_lines(sec1: str, text: str, src: str, problems: list, warns: list) -> None:
    """区块 1 四组标签行：齐全/有序/独占一行，条目形态与枚举合法，并与功能点地图对齐。"""
    where = f"{src} 区块 1"
    fmap = _feature_map(_section(text, "4", "功能点地图"))
    if fmap is None:
        warns.append(f"{src}：未找到功能点地图表——主线模块名 / 范围外行级条目与地图的一致性未检")

    groups: dict[str, list[str]] = {}
    seen: list[str] = []
    mode = None
    for raw in sec1.split("\n"):
        m = LABEL_RE.match(raw.strip())
        if m:
            name, tail = m.group(1), m.group(2).strip()
            if tail:
                problems.append(f"{where}「{name}」标签行后直接写了内容——标签行独占一行，条目另起「- 」行，"
                                f"不得与条目或散文合并")
            if name in seen:
                problems.append(f"{where}「{name}」标签行重复")
                mode = None
                continue
            seen.append(name)
            mode = name
            groups[name] = []
            continue
        if mode is None:
            continue
        s = raw.strip()
        if not s:
            continue
        m = ITEM_RE.match(s)
        if m:
            groups[mode].append(m.group(1).strip())
        else:
            problems.append(f"{where}「{mode}」下出现非条目行「{s[:24]}」——一条一项、项内不换行，"
                            f"每条以「- 」起行")
    if seen != [n for n in LABELS if n in seen]:
        problems.append(f"{where}：标签行顺序须为 目标 → 主线 → 范围外 → 外部依赖")
    for n in LABELS:
        if n not in seen:
            problems.append(f"{where}：缺「{n}」标签行——四个标签行不得省略，无内容写 `- 无`")

    def items(name: str) -> list:
        its = groups.get(name)   # 标签行缺失已单独报「缺标签行」，这里不再连带报「无条目」
        if its is None:
            return []
        if not its:
            problems.append(f"{where}「{name}」标签行下无条目——无内容写 `- 无`")
        elif len(its) > 1 and "无" in its:
            problems.append(f"{where}「{name}」把「无」和其他条目混写——有内容逐条列，无内容只写 `- 无`")
        return [] if its == ["无"] else its

    for i, it in enumerate(items("目标"), 1):
        w = f"{where}「目标」第 {i} 条"
        if not _split_src(it, w, problems):
            if SRC_RE.search(it):
                problems.append(f"{w}：目标为空——写 `- <目标一句话>（出处：<出处>）`")

    tracked: dict[str, str] = {}   # 模块 → 所属主线名
    for i, it in enumerate(items("主线"), 1):
        w = f"{where}「主线」第 {i} 条"
        # 主线行不带出处（tracks 无 src 字段）；按「条目一律带出处」的通用纪律给主线行补了尾部出处的，
        # 容错剥掉再解析——不剥会把「模块B（出处：…）」整个当成模块名误报找不到
        src_m = SRC_RE.search(it)
        if src_m:
            it = it[:src_m.start()].strip()
        m = TRACK_RE.match(it)
        if not m or not m.group(1).strip() or not m.group(3).strip():
            problems.append(f"{w}形态不符「{it[:24]}」——写 `- <主线名>（主线 / 配套改动）：<模块A>、<模块B>`，"
                            f"模块名照抄功能点地图「页面/模块」列")
            continue
        for mod in (x.strip() for x in m.group(3).split("、")):
            if not mod:
                problems.append(f"{w}存在空模块名——模块名用「、」分隔，首尾不留分隔符")
            elif fmap is not None and mod not in {r[0] for r in fmap}:
                problems.append(f"{w}模块名「{mod}」在功能点地图「页面/模块」列找不到——逐字照抄地图"
                                f"（不带 ⭐），不改写、不加前缀")
            elif mod in tracked:
                problems.append(f"{w}模块「{mod}」已属主线「{tracked[mod]}」——一个页面/模块只属一条主线")
            tracked.setdefault(mod, m.group(1).strip())
    if fmap is not None:
        lost = sorted({r[0] for r in fmap if not r[2] and r[0] not in tracked})
        if lost:
            warns.append(f"{where}：模块未归入任何主线（页签将落「其他」组）：{'、'.join(lost)}")

    registered: set = set()
    for i, it in enumerate(items("范围外"), 1):
        w = f"{where}「范围外」第 {i} 条"
        body = _split_src(it, w, problems)
        if not body:
            continue
        if "｜" not in body:
            # 整体排除：不对应功能点行（整端 / 整系统 / 整类需求），不进功能点地图
            name, sep, reason = body.partition("：")
            if not sep or not name.strip() or not reason.strip():
                problems.append(f"{w}形态不符——整体排除写 `- <排除对象>：<原因>（出处：<出处>）`，"
                                f"对应功能点行的写 `- <页面/模块名>｜<功能列原文>：<原因>（出处：<出处>）`")
            continue
        name, _, rest = (x.strip() for x in body.partition("｜"))
        if fmap is None:
            if "：" not in rest:
                problems.append(f"{w}「｜」后须接「<功能列原文>：<原因>」")
            continue
        # 功能列原文逐字照抄、可含冒号：按地图行原文做前缀匹配定位，不按冒号切分
        hit = None
        for mod, func, oos in fmap:
            if mod == name and func and rest.startswith(func + "：") and (hit is None or len(func) > len(hit[1])):
                hit = (mod, func, oos)
        if hit is None:
            problems.append(f"{w}对不上功能点地图——「｜」前为该行页面/模块名，「｜」后为地图中带"
                            f"「{OOS_MARK}」标记行的功能列原文（不含标记），再接「：原因」")
            continue
        if not hit[2]:
            problems.append(f"{w}把范围内的功能「{hit[1]}」写成范围外——范围外只登记地图中带"
                            f"「{OOS_MARK}」标记的行，范围内的行不得并入")
            continue
        registered.add(hit[:2])
        if not rest[len(hit[1]) + 1:].strip():
            problems.append(f"{w}缺原因——功能列原文后接「：<原因>」")
    if fmap is not None:
        for mod, func, oos in fmap:
            if oos and (mod, func) not in registered:
                problems.append(f"{where}「范围外」：功能点地图中带「{OOS_MARK}」标记的行「{mod}｜{func}」未登记")

    for i, it in enumerate(items("外部依赖"), 1):
        w = f"{where}「外部依赖」第 {i} 条"
        m = DEP_RE.match(it)
        note = _split_src(m.group(3), w, problems) if m and m.group(1).strip() else ""
        if not note:
            problems.append(f"{w}形态不符——写 `- <依赖名>（口径完整 / 口径不全 / 原文未定义）：<说明>"
                            f"（出处：<出处>）`")


def _check_concepts(text: str, src: str, problems: list) -> None:
    """区块 3 核心概念表：四列、状态列取值合法（补充说明只能写在状态列括号里）。"""
    t = _first_table(_section(text, "3", "核心概念"))
    if not t:
        return
    header, rows = t
    if len(header) != 4 or "术语" not in header[0] or "状态" not in header[3]:
        problems.append(f"{src} 区块 3：核心概念表须恰为四列「术语 | 释义 | 出处 | 状态」——"
                        f"补充说明写状态列括号里，不另起列")
        return
    for i, r in enumerate(rows, 1):
        if len(r) != 4:
            problems.append(f"{src} 区块 3 第 {i} 行不是四列——补充说明写状态列括号里，不另起列")
            continue
        st = re.sub(r"\s+", "", r[3].replace("️", ""))   # 状态列归一（见 CONCEPT_STATUS_NORM）
        tok = next((s for s in CONCEPT_STATUS_NORM if st.startswith(s)), None)
        rest = st[len(tok):] if tok else st
        if not tok or (rest and not (rest.startswith("（") and rest.endswith("）"))):
            problems.append(f"{src} 区块 3 第 {i} 行状态列「{r[3].strip()}」不合法——只能是 ✅已定义 / "
                            f"⚠️已定义未使用 / 🤔被引用未定义 三者之一，补充说明写紧随其后的括号里")


def _check_digest_rows(text: str, src: str, problems: list, warns: list, rows_only: bool = False) -> None:
    """digest 产物（含「## 1. 概述」）才查区块 1 / 区块 3 结构化行；其他产物不查。"""
    sec1 = _section(text, "1", "概述")
    if sec1 is None or not SEC1_RE.search(text):
        # 「## 1. 概述与边界」等近似标题单独出现不算 digest（标准文档口径）；但带区块 3 / 区块 4 标题的产物
        # 是 digest——区块 1 标题写走样（如「## 1. 概述与范围」）时不得静默跳过，否则缺标签行的 digest 以 exit 0 放行
        if rows_only or any(r.search(text) for r in DIGEST_MARK_RES):
            problems.append(f"{src}：未找到「## 1. 概述」标题——digest 区块 1 标题固定写作「## 1. 概述」"
                            f"（不要扩写标题；--rows-only 只用于 digest 产物），结构化行未检")
        return
    _check_scope_lines(sec1, text, src, problems, warns)
    _check_concepts(text, src, problems)


def _check_state_graph(block_no: str, nodes: list, edges: list,
                       problems: list[str], warns: list[str]) -> None:
    """kind=state 状态机闭环（仅在块无结构违规时调用，边端点均有效）。

    违规：缺 start 入口 / 入口无出边 / 有自入口不可达且未标 gap 的状态；观察：无终态。
    digest 是对原文的忠实转述——状态无进入路径本身可能是原文缺陷，标 gap:true 即如实入图
    （渲染 ❓），并作为可达性起点，其下游状态不再连带报不可达。
    """
    label = {n["id"]: (n.get("label") or n["id"]) for n in nodes}
    starts = [n["id"] for n in nodes if n.get("type") == "start"]
    gaps = {n["id"] for n in nodes if n.get("gap")}
    out: dict[str, set[str]] = {}
    for e in edges:
        out.setdefault(e.get("from"), set()).add(e.get("to"))
    if not starts:
        problems.append(f"{block_no}：状态机缺 `type:\"start\"` 入口节点——从入口起笔，不得从中间态起笔")
        return
    for s in starts:
        if not out.get(s):
            problems.append(f"{block_no}：入口节点 {s!r} 没有出边——入口须指向首状态")
    roots = set(starts) | gaps
    reach = set(roots)
    frontier = list(roots)
    while frontier:
        for nxt in out.get(frontier.pop(), ()):
            if nxt not in reach:
                reach.add(nxt)
                frontier.append(nxt)
    lost = [f"{label[nid]}（{nid}）" for nid in label if nid not in reach]
    states = [nid for nid in label if nid not in starts]
    if lost:
        problems.append(f"{block_no}：状态自入口不可达：{'、'.join(lost)}——原文有此状态但未定义"
                        f"进入路径的，该节点标 gap:true 入图（流转边表以 ? 行双呈现，交体检记录），"
                        f"不得为过检删状态或自造进入边")
    elif states and all(out.get(nid) for nid in states):
        warns.append(f"{block_no}：状态机无终态（全部状态均有出边）——确认是否漏画结束态；"
                     f"确无终态的环形流转可忽略")


def check_md_text(text: str, src: str, rows_only: bool = False) -> tuple[list[str], list[str]]:
    """返回 (违规列表, 观察列表)（违规空 = 通过；观察不阻断 exit 0）。"""
    problems: list[str] = []
    warns: list[str] = []
    _check_digest_rows(text, src, problems, warns, rows_only)
    if rows_only:
        return problems, warns
    blocks = list(FLOW_RE.finditer(text))
    if text.strip() and not blocks:
        # 调用面是 digest 产物（§5/§6 必有图）：0 块 = 图载体退化（如画成 mermaid），必须打回
        problems.append(f"{src}：未找到任何 flow-viz 块——流程/状态图必须用 flow-viz fenced JSON 载体"
                        f"（mermaid 或纯文字描述不接受，改写后重跑）")
        return problems, warns
    for i, m in enumerate(blocks, start=1):
        block_no = f"{src} 第 {i} 个 flow-viz 块"
        n_problems = len(problems)
        raw = m.group(1)
        try:
            data = json.loads(raw)
        except json.JSONDecodeError as e:
            problems.append(f"{block_no}：JSON 解析失败（第 {e.lineno} 行 {e.msg}）——"
                            f"检查尾逗号/注释/引号配对，JSON 纪律见 references/flow-viz-protocol.md")
            continue
        if not isinstance(data, dict):
            problems.append(f"{block_no}：块内容不是 JSON 对象")
            continue
        kind = data.get("kind")
        if kind not in ("flow", "state"):
            problems.append(f"{block_no}：kind 必须是 \"flow\" 或 \"state\"（当前：{kind!r}）")
            continue

        nodes = data.get("nodes")
        if not isinstance(nodes, list) or not nodes:
            problems.append(f"{block_no}：nodes 为空或缺失——无可渲染内容")
            continue
        seen: set[str] = set()
        for n in nodes:
            if not isinstance(n, dict):
                problems.append(f"{block_no}：节点不是对象")
                continue
            nid = n.get("id")
            if not nid or not isinstance(nid, str):
                problems.append(f"{block_no}：存在无 id 节点——每个节点必须有字符串 id")
            elif nid in seen:
                problems.append(f"{block_no}：节点 id {nid!r} 重复——id 全图唯一（重复即渲染丢弃，意图丢失）")
            else:
                seen.add(nid)
        # 泳道已废弃：渲染端一律普通流程图平铺——字段残留仅提示，不阻断
        if data.get("lanes") or any(isinstance(n, dict) and n.get("lane") is not None
                                    for n in nodes if isinstance(n, dict)):
            warns.append(f"{block_no}：泳道已废弃（渲染按普通流程图）——建议删除 lanes/lane 字段")

        edges = data.get("edges") or []
        if not isinstance(edges, list):
            problems.append(f"{block_no}：edges 必须是数组")
            edges = []
        for e in edges:
            if not isinstance(e, dict):
                problems.append(f"{block_no}：存在非对象边")
                continue
            fr, to = e.get("from"), e.get("to")
            for side, v in (("from", fr), ("to", to)):
                if v is None:
                    problems.append(f"{block_no}：边缺 {side} 字段")
                elif v not in seen:
                    problems.append(f"{block_no}：边 {fr!r}→{to!r} 的 {side}={v!r} 不在 nodes——"
                                    f"悬空边渲染即丢弃，补声明节点或删该边")
            if fr == to and fr is not None:
                problems.append(f"{block_no}：自环边 {fr!r}→{to!r}——协议不表达自环，"
                                f"原文明说的自迁移写节点 note")
        # 闭环检查依赖边端点有效：本块有结构违规时不做，避免级联误报
        if kind == "state" and len(problems) == n_problems:
            _check_state_graph(block_no, nodes, edges, problems, warns)

    return problems, warns


def _selftest() -> int:
    ok = json.dumps({
        "kind": "flow",
        "nodes": [{"id": "n1", "label": "x"}],
        "edges": [],
    }, ensure_ascii=False)
    lanes_deprecated = json.dumps({
        "kind": "flow", "lanes": [{"id": "L1", "label": "A"}],
        "nodes": [{"id": "n1", "lane": "L1", "label": "x"}],
        "edges": [],
    }, ensure_ascii=False)
    bad_json = '{"kind": "flow", "nodes": [{"id": "n1"}],}'      # 尾逗号
    bad_dangling = json.dumps({"kind": "flow",
                               "nodes": [{"id": "n1", "label": "x"}],
                               "edges": [{"from": "n1", "to": "ghost"}]}, ensure_ascii=False)
    bad_selfloop = json.dumps({"kind": "state",
                               "nodes": [{"id": "s1", "type": "state", "label": "x"}],
                               "edges": [{"from": "s1", "to": "s1"}]}, ensure_ascii=False)

    def state(nodes: list, edges: list) -> str:
        return "```flow-viz\n" + json.dumps(
            {"kind": "state", "nodes": nodes, "edges": edges}, ensure_ascii=False) + "\n```"

    st = lambda i, label, **kw: {"id": i, "type": "state", "label": label, **kw}  # noqa: E731
    start = {"id": "s0", "type": "start"}
    cases = [
        ("ok", f"```flow-viz\n{ok}\n```", "clean"),
        ("lanes-deprecated", f"```flow-viz\n{lanes_deprecated}\n```", "warn"),
        ("bad-json", f"```flow-viz\n{bad_json}\n```", "fail"),
        ("dangling", f"```flow-viz\n{bad_dangling}\n```", "fail"),
        ("selfloop", f"```flow-viz\n{bad_selfloop}\n```", "fail"),
        # 状态机闭环：分支 + 终态 + gap 终态 → 通过
        ("state-ok", state([start, st("s1", "待审核"), st("s2", "已通过"), st("s3", "已驳回"),
                            st("sT", "超时态未定义", gap=True)],
                           [{"from": "s0", "to": "s1"}, {"from": "s1", "to": "s2", "label": "通过"},
                            {"from": "s1", "to": "s3", "label": "驳回"},
                            {"from": "s1", "to": "sT", "label": "超时"}]), "clean"),
        # 不可达且未标 gap：s4 无进入路径（其下游 s5 连带不可达）
        ("state-unreachable", state([start, st("s1", "待审核"), st("s2", "已通过"),
                                     st("s4", "已撤回"), st("s5", "已归档")],
                                    [{"from": "s0", "to": "s1"}, {"from": "s1", "to": "s2"},
                                     {"from": "s4", "to": "s5"}]), "fail"),
        # 不可达但如实标 gap（原文未定义进入路径）：合法，下游 s5 不连带
        ("state-unreachable-gap", state([start, st("s1", "待审核"), st("s2", "已通过"),
                                         st("s4", "已撤回", gap=True), st("s5", "已归档")],
                                        [{"from": "s0", "to": "s1"}, {"from": "s1", "to": "s2"},
                                         {"from": "s4", "to": "s5"}]), "clean"),
        ("state-no-start", state([st("s1", "待审核"), st("s2", "已通过")],
                                 [{"from": "s1", "to": "s2"}]), "fail"),
        ("state-start-isolated", state([start, st("s1", "待审核")], []), "fail"),
        # 环形流转、无终态：合法形态，只观察
        ("state-no-terminal", state([start, st("s1", "启用"), st("s2", "停用")],
                                    [{"from": "s0", "to": "s1"}, {"from": "s1", "to": "s2", "label": "停用"},
                                     {"from": "s2", "to": "s1", "label": "启用"}]), "warn"),
        # 结构违规时不做闭环检查：悬空边只报悬空，不级联报不可达（第 4 元 = 不得出现的提示片段）
        ("state-dangling-no-cascade", state([start, st("s1", "待审核")],
                                            [{"from": "s0", "to": "s1"}, {"from": "s1", "to": "ghost"}]),
         "fail", "不可达"),
    ]
    # 泳道已废弃：带 lanes 的块 → WARN 不 FAIL（存量文档重跑机检不炸）
    cases += [
        ("no-block", "正文无图（mermaid 退化形态）\n```mermaid\nflowchart TD\n  A-->B\n```\n", "fail"),
    ]

    # 区块 1 / 区块 3 结构化行：digest 骨架 + 一张合法图 + 可替换的四组条目 / 地图 / 概念表
    map_rows = [
        "| 管理员 | ⭐ 评选活动管理（列表） | 创建活动 | ✅有详述 | 详述1 |",
        "| 参评人 | 作品提交 | 上传作品 | ✅有详述 | 详述2 |",
        "| 参评人 | 作品提交 | 批量导入作品：支持 Excel（范围外） | ❌仅提及 | 附录 |",
    ]
    block_ok = (
        "**目标**：\n- 参评人可在线提交作品（出处：详述1.1）\n\n"
        "**主线**：\n- 作品评选（主线）：评选活动管理（列表）、作品提交\n\n"
        "**范围外**：\n- 作品提交｜批量导入作品：支持 Excel：本期不做（出处：附录）\n"
        "- 移动端：移动端作品页本期不改（出处：文末）\n\n"
        "**外部依赖**：\n- 消息中心（口径不全）：评审结果通知经消息中心下发（出处：详述7.2）\n"
        "- 对象存储（原文未定义）：—（出处：详述7.3）\n"
    )

    def digest(block1: str, rows=map_rows, concept="| 评选活动 | 一次完整的作品征集与评审过程 | 关键词释义 | ✅已定义 |",
               with_block: bool = True) -> str:
        sec3 = (f"## 3. 核心概念\n\n| 术语 | 释义 | 出处 | 状态 |\n|---|---|---|---|\n{concept}\n"
                if concept is not None else "## 3. 核心概念\n\n原文未提及\n")
        sec4 = ("## 4. 功能点地图\n\n| 角色 | 页面/模块 | 功能 | 覆盖状态 | 出处 |\n|---|---|---|---|---|\n"
                + "\n".join(rows) + "\n")
        return ("## 1. 概述\n\n**一句话**：做一次作品评选\n\n" + block1 + "\n## 2. 角色与职责\n\n"
                + sec3 + "\n" + sec4 + "\n## 5. 业务主流程图\n\n"
                + (f"```flow-viz\n{ok}\n```\n" if with_block else ""))

    dep_group = ("**外部依赖**：\n- 消息中心（口径不全）：评审结果通知经消息中心下发（出处：详述7.2）\n"
                 "- 对象存储（原文未定义）：—（出处：详述7.3）\n")
    track = "- 作品评选（主线）：评选活动管理（列表）、作品提交\n"
    oos_row = "- 作品提交｜批量导入作品：支持 Excel：本期不做（出处：附录）\n"
    cases += [
        # 全形态正例：行级范围外的功能原文含冒号 + 整体排除条目 + 空说明占位「—」
        ("rows-ok", digest(block_ok), "clean"),
        ("rows-empty-ok", digest("**目标**：\n- 无\n\n**主线**：\n- 无\n\n**范围外**：\n- 无\n\n"
                                 "**外部依赖**：\n- 无\n", rows=[], concept=None), "clean"),
        ("rows-concept-note-ok", digest(block_ok, concept="| 作品 | 参评人提交的参赛内容 | 关键词释义 | "
                                   "⚠️已定义未使用（正文仅出现一次） |"), "clean"),
        # 元组第 5 位 = 违规 / 观察文案必须含的片段（保证因预期原因判定）；第 4 位 = 不得出现在违规里的片段
        ("rows-missing-label", digest(block_ok.replace(dep_group, "")), "fail", None, "缺「外部依赖」标签行"),
        ("rows-empty-group-no-item", digest(block_ok.replace(dep_group, "**外部依赖**：\n")),
         "fail", None, "无条目"),
        ("rows-label-inline", digest(block_ok.replace("**目标**：\n", "**目标**：参评人可在线提交作品\n", 1)),
         "fail", None, "标签行后直接写了内容"),
        ("rows-wrapped", digest(block_ok.replace("本期不改（出处：文末）\n",
                                                "本期不改（出处：文末）\n没加列表标记的续行散文\n")),
         "fail", None, "非条目行"),
        ("rows-goal-no-src", digest(block_ok.replace("（出处：详述1.1）", "")), "fail", None, "「目标」第 1 条"),
        ("rows-track-module-mismatch", digest(block_ok.replace("、作品提交\n", "、作品提交页\n")),
         "fail", None, "在功能点地图「页面/模块」列找不到"),
        ("rows-track-dup-module", digest(block_ok.replace(track, track + "- 通知改动（配套改动）：作品提交\n")),
         "fail", None, "只属一条主线"),
        ("rows-untracked-module-warn", digest(block_ok.replace("、作品提交\n", "\n")), "warn", None, "未归入任何主线"),
        ("rows-oos-swallow", digest(block_ok.replace("｜批量导入作品：支持 Excel：", "｜上传作品：")),
         "fail", None, "写成范围外"),
        ("rows-oos-unregistered", digest(block_ok, rows=map_rows + ["| 参评人 | 作品提交 | 导出作品（范围外） | ❌仅提及 | 附录 |"]),
         "fail", None, "未登记"),
        ("rows-oos-bad-func", digest(block_ok.replace(oos_row, "- 作品提交｜批量导作品：本期不做（出处：附录）\n")),
         "fail", None, "对不上功能点地图"),
        ("rows-dep-bad-status", digest(block_ok.replace("（口径不全）", "（待确认）")),
         "fail", None, "「外部依赖」第 1 条形态不符"),
        ("rows-concept-bad-status", digest(block_ok, concept="| 评选活动 | 一次完整的作品征集与评审过程 | 关键词释义 | "
                                       "✅已定义 / ⚠️已定义未使用 |"), "fail", None, "状态列"),
        # 非 digest 产物：「## 1. 概述与边界」等近似标题不触发结构化行检查
        ("rows-not-digest", f"## 1. 概述与边界\n\n正文\n\n```flow-viz\n{ok}\n```\n", "clean"),
        # 区块 1 标题写走样：带区块 3/4 的产物按 digest 判违规，不静默跳过（标签行全缺也须拦）
        ("rows-heading-renamed", digest("**目标**：旧形态散文\n").replace("## 1. 概述\n", "## 1. 概述与范围\n"),
         "fail", None, "未找到「## 1. 概述」标题"),
        ("rows-heading-not-overview", digest(block_ok).replace("## 1. 概述\n", "## 1. 背景与目标\n"),
         "fail", None, "未找到「## 1. 概述」标题"),
        # 容错：主线行按通用纪律带了尾部出处（剥掉再解析，不误报模块名找不到）
        ("rows-track-src-tolerated", digest(block_ok.replace(track, "- 作品评选（主线）：评选活动管理（列表）、"
                                                                "作品提交（出处：详述1.1）\n")), "clean"),
        # 容错：出处自身带一层全角括号
        ("rows-src-nested-paren-ok", digest(block_ok.replace("（出处：详述1.1）", "（出处：详述1.1（背景））")),
         "clean"),
        # 容错：状态列符号变体（⚠ 不带变体选择符、符号后多空格）
        ("rows-concept-status-variant-ok", digest(block_ok, concept="| 作品 | 参评人提交的参赛内容 | 关键词释义 | "
                                                "⚠ 已定义未使用（正文仅出现一次） |"), "clean"),
    ]
    failed = 0
    for case in cases:
        name, text, want = case[:3]
        absent = case[3] if len(case) > 3 else None
        need = case[4] if len(case) > 4 else None
        problems, warns = check_md_text(text, "selftest")
        got = "fail" if problems else ("warn" if warns else "clean")
        status = "PASS" if got == want else "FAIL"
        if absent and any(absent in p for p in problems):
            status = "FAIL"
        if need and not any(need in msg for msg in problems + warns):
            status = "FAIL"
        if status == "FAIL":
            failed += 1
        print(f"selftest {name}: {status} (want={want}, got={got})")
    # --rows-only：只查结构化行——无 flow-viz 块的 digest 通过；默认模式下同一份产物因零块判负
    p, w = check_md_text(digest(block_ok, with_block=False), "selftest", rows_only=True)
    status = "PASS" if not p and not w else "FAIL"
    failed += status == "FAIL"
    print(f"selftest rows-only: {status} (want=clean, got={'fail' if p else ('warn' if w else 'clean')})")
    p, _ = check_md_text(digest(block_ok, with_block=False), "selftest")
    status = "PASS" if any("未找到任何 flow-viz 块" in x for x in p) else "FAIL"
    failed += status == "FAIL"
    print(f"selftest rows-only-still-needs-block-by-default: {status}")
    # 跨文件围栏正则一致软断言:check_standard_doc.py 内嵌同款 FV_BLOCK 定义,漂移即 FAIL。
    # 候选按部署形态探测(skill 树内 / 仓根 skills 树),均不存在(单装环境)则跳过。
    fence_def = 'FV_BLOCK = re.compile(r"```flow-viz[ \\t]*\\n(.*?)```", re.DOTALL)'
    here = Path(__file__).resolve().parent
    for cand in (here.parent / "skills" / "sdlc-sync" / "scripts" / "check_standard_doc.py",
                 here.parent.parent / "sdlc-sync" / "scripts" / "check_standard_doc.py"):
        if cand.is_file():
            ok = fence_def in cand.read_text(encoding="utf-8")
            print(f"selftest fv-fence-drift({cand.parents[2].name}/sdlc-sync): {'PASS' if ok else 'FAIL'}")
            if not ok:
                failed += 1
    return 1 if failed else 0


def main() -> None:
    ap = argparse.ArgumentParser(description="digest 机检：flow-viz 图协议 + 区块 1/3 结构化行")
    ap.add_argument("files", nargs="*", help="产物 markdown 文件")
    ap.add_argument("--rows-only", action="store_true",
                    help="只查 digest 区块 1/3 结构化行，不查 flow-viz 块")
    ap.add_argument("--selftest", action="store_true", help="内置自测")
    args = ap.parse_args()
    if args.selftest:
        sys.exit(_selftest())
    if not args.files:
        ap.error("至少给一个 md 文件（或 --selftest）")

    total_blocks = 0
    problems: list[str] = []
    warns: list[str] = []
    for f in args.files:
        p = Path(f)
        if not p.exists():
            sys.exit(f"FLOWVIZ_FAIL: 文件不存在 {f}")
        text = p.read_text(encoding="utf-8")
        total_blocks += len(FLOW_RE.findall(text))
        block_problems, block_warns = check_md_text(text, p.name, rows_only=args.rows_only)
        problems += block_problems
        warns += block_warns

    # WARN 只进 stdout（agent 按 stderr+exit 码驱动修复循环，exit-0 输出混入 stderr 会被误读）
    for msg in warns:
        print(f"FLOWVIZ_WARN: {msg}")
    if problems:
        print("FLOWVIZ_FAIL: 产物未过机检（flow-viz 块 / digest 结构化行），逐条修复后重跑：", file=sys.stderr)
        for msg in problems:
            print(f"  - {msg}", file=sys.stderr)
        sys.exit(1)
    print(f"FLOWVIZ {json.dumps({'files': len(args.files), 'blocks': total_blocks, 'problems': 0, 'warns': len(warns)}, ensure_ascii=False)}")


if __name__ == "__main__":
    main()
