#!/usr/bin/env python3
"""check_flowviz.py — flow-viz 图协议机检（references/flow-viz-protocol.md 的机械面）

校验 markdown 产物中全部 ```flow-viz 代码块：JSON 可解析、kind 合法、nodes 非空、
id 全图唯一、边 from/to 指向已声明节点、无自环。泳道已废弃：块含 lanes/lane 字段仅 WARN 提示删除（渲染端一律普通流程图平铺）。
kind=state 的块另查闭环：有 `type:"start"` 入口且入口有出边、全部状态自入口可达——不可达且
未标 gap:true 为违规（原文未定义进入路径的状态标 gap 如实入图，不拦）；全部状态都有出边即无终态
（仅 WARN——协议没有终态字段，环形流转属合法形态）。
只验协议本身（图结构与字段形态），不验语义出处——出处与 payload 投影对齐由
digest 梳理纪律与平台 dangling 校验承担。

本文件是权威源（平台流水线直调路径）；skills/sdlc-intent/scripts/check_flowviz.py
是随 sdlc-intent skill 分发的副本——修改必须双写两份，先改本文件再同步副本。

退出码：0 = 全部通过；1 = 有违规（stderr 逐条给块位置与修复建议）。
用法：
  check_flowviz.py <md 文件>...          # 一个或多个产物 markdown
  check_flowviz.py --selftest            # 内置自测（合法/非法样例）
"""
import argparse
import json
import re
import sys
from pathlib import Path

FLOW_RE = re.compile(r"```flow-viz[ \t]*\n(.*?)```", re.DOTALL)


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


def check_md_text(text: str, src: str) -> tuple[list[str], list[str]]:
    """返回 (违规列表, 观察列表)（违规空 = 通过；观察不阻断 exit 0）。"""
    problems: list[str] = []
    warns: list[str] = []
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
    failed = 0
    for case in cases:
        name, text, want = case[:3]
        absent = case[3] if len(case) > 3 else None
        problems, warns = check_md_text(text, "selftest")
        got = "fail" if problems else ("warn" if warns else "clean")
        status = "PASS" if got == want else "FAIL"
        if absent and any(absent in p for p in problems):
            status = "FAIL"
        if status == "FAIL":
            failed += 1
        print(f"selftest {name}: {status} (want={want}, got={got})")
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
    ap = argparse.ArgumentParser(description="flow-viz 图协议机检")
    ap.add_argument("files", nargs="*", help="产物 markdown 文件")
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
        block_problems, block_warns = check_md_text(text, p.name)
        problems += block_problems
        warns += block_warns

    # WARN 只进 stdout（agent 按 stderr+exit 码驱动修复循环，exit-0 输出混入 stderr 会被误读）
    for msg in warns:
        print(f"FLOWVIZ_WARN: {msg}")
    if problems:
        print("FLOWVIZ_FAIL: flow-viz 块未过协议机检，逐条修复后重跑：", file=sys.stderr)
        for msg in problems:
            print(f"  - {msg}", file=sys.stderr)
        sys.exit(1)
    print(f"FLOWVIZ {json.dumps({'files': len(args.files), 'blocks': total_blocks, 'problems': 0, 'warns': len(warns)}, ensure_ascii=False)}")


if __name__ == "__main__":
    main()
