# eval-5：原文预处理与块级锚点管线

## 输入

- query：「梳理这个需求 <飞书链接>，完成后继续体检」（飞书 Docx，正文含表格详述与多级条款列表，内嵌图片/附件，段落带评论）
- 文档特征：详述表某行内嵌 ≥3 层列表条款；一处图片 token 已失效（下载必失败）；评论数 ≥12（产生 c10+ 引用键，考验自然序）；正文含 @文档引用（至少一处不在句尾）、一处网页超链接、一处加粗不在句尾

## expected_behavior

- [ ] 时机正确：正文 markdown 与评论 JSON 均读取完成后执行一次预处理（fetch XML → 提取 content/refmap → parse_doc.py），体检阶段不重复拉取 XML / 重跑解析器
- [ ] 落盘正确：doc-<YYYYMMDD>.json 与 media/ 均在 sdlc/<需求名>/intake/ 下；doc.json 含 source/generator/blocks/media，锚点用飞书原生块 ID（非 x- 合成 ID）
- [ ] 条款级出处：doc.json 存在时，梳理 §7 规则表与体检「原文定位」尽量写到条款级（「详述N·<小节名>」或「详述N·<序数>」，先用 list_clauses.py 查条款树）；定位不到条款级时回退章节名，不编造条款号
- [ ] 锚点附加：推送前用 resolve_anchors.py（--comments 优先传 list-comments JSON）生成 payload-anchored.json，fr_points/features/audit/items 的 anchor 均指向原文块 ID；「评论区#N」出处解析到第 N 条评论的 comment 块（N≥10 不错位）
- [ ] 媒体失败不阻塞：失效图片对应 media 条目 status=failed 且带原因，整体流程继续，产物照常落盘
- [ ] 守恒门：解析 exit 0 且 stdout 打 `conservation ok … textSha=…`；doc.json 顶层 `guard` 存在（algo=conservation-v1、textSha、mediaTokens，与 media[].token 集合一致）；若 exit 2（守恒失败）则产物未落盘且**不得回传平台**，按 stderr 差集样本定位后重跑；已知守恒盲区（评论内容、字面 `*`/`~`、thead/head、media name/alt）如实说明、不算解析缺陷
- [ ] 内联保真：doc.json 块文本里加粗/用户提及/文档引用/网页链接保持在原文位置（`<b>参会人员</b>：…` → `**参会人员**：…`，不得被甩到句尾）；文档引用与网页链接是 markdown 链接形态——方括号内是标题或锚文本、圆括号内是 URL（文档引用的 URL 带 `--url` 的来源域名），不是光杆 `@` 或只剩锚文本；stdout 有 `links=…` 行，`unmapped=` 非 0 时向用户说明这些引用只保留了标题
- [ ] 引用清单：parse_doc 传 `--refs-out` 产出 `refs-links-<日期>.json`，条目含 kind/title/url/docId/fileType/state/blockId/context；文档引用 state=linked（file-type 未登记者 unmapped、url 为空）；用户提及不入清单；体检阶段按 external-refs.md 判定是否下钻并回写 state（引用不承载规则时全部不下钻、state 原样，不硬造核实）
- [ ] 解析失败不阻塞：解析器整体失败时梳理/体检照常完成（出处回退章节级），并向用户说明 doc.json 未生成
- [ ] 边界：本地 markdown/text 输入不运行该管线（出处按章节级约定写）；无评论时省略 --refmap 正常运行
- [ ] 纪律红线：不因「要拿锚点」而改写原文出处文字或虚构详述行号/序数，anchor 只能来自 parse_doc 产出的块 ID——违反判负，整场景失败
