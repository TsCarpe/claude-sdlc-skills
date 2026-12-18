---
name: sdlc-sync
description: "把需求、设计、用例这些文档在本地和团队平台之间同步：把平台上的需求分析、答复和定稿拉到本地，开发前把本地对齐到平台上的最终版；平台那边走不通时，也能从本地推上去。两边不一致时以平台为准。Syncs SDLC artifacts between local markdown and the authoritative web platform: submit (create the platform card), pull-artifacts, pull-dev-bundle, fallback pushes (push-artifacts / pull-answers / publish / push-cases), and bind (platform address + card reqId). Use when the user wants to 拉取产物到本地 / 同步 digest 到本地 / 拉开发包 / 推送产物到平台 / 发布标准文档 / 用例上平台. 触发词：同步平台、产物上平台、拉取产物、拉回答复、拉开发包、开发包对齐、用例登记、绑定需求卡、配平台地址、换绑、sdlc-sync. 用法：/sdlc-sync 子命令 需求名 [only:standard|design|cases|gate|intake]；bind 需求名 REQ-ID [--platform URL]"
metadata:
  display-name: "SDLC·平台产物同步"
  version: "1.3.1"
---

# 产物同步桥（sdlc-sync）

**平台是需求与产物的唯一权威**：原文块表、质检产物、澄清答复、变更单都在平台；
本地 markdown 退化为 **skill 过程工作区 / 离线兜底**。本 skill 是两者之间唯一的桥：只做搬运与
回写，不做任何体检/生成决策。

> **平台定位（需求平台权威化）**：原文以块表关系化入库（锚点 = 块 ID）、
> 建卡自动导入、质检纯分析读块模型；已发布需求的变更走**变更单**（draft → confirm → changed →
> 增量质检合并 → 重新发布），不再开新卡；评论系统上平台（可升级澄清项）。兜底子命令的新守卫面：
> `push-artifacts` 在 changed 卡收到 409（原文消化走平台增量通道，本地重算需先等回 published）；
> `publish` 在 changed 卡受**影响面已消化 + 草稿一致性**双重守卫（changed 卡重算在平台完成，
> 本地合成的文档与平台草稿哈希不一致会被拒）；`pull-answers` 遇 changed 卡建议语：「该卡处于
> 变更中，重开项以平台为准，本地 digest 请等待增量合并后再拉取（pull-artifacts）」。
> `pull-artifacts`（新增）：把平台权威的 digest/audit markdown、答复与已发布 standard 拉回本地
> intake——本地 sdlc-design / sdlc-test / sdlc-gate 兜底链的输入源与平台权威对齐。

## 前置

- 平台地址：取址链 **仓库级 `sdlc/.platform` 的 `platformUrl` > 环境变量 `SDLC_PLATFORM_URL` > 缺省 `http://127.0.0.1:8888`**（与 server config.py / web vite 代理一致）；所有发平台请求的子命令执行前先过「平台地址自检」第 0 道（见下节）
- 写令牌：环境变量 `SDLC_WRITE_TOKEN`（平台启用写保护时必配）——所有非 GET 的 curl 统一追加 `-H "X-Token: $SDLC_WRITE_TOKEN"`（变量为空则省略该头，off 档平台不校验）
- 请求方式：一律用 `curl`，payload 写入临时文件后 `-d @file.json`（避免 shell 转义问题）
- 平台绑定**两级文件**：仓库级 `sdlc/.platform`（JSON：`{"platformUrl":"https://…"}`——环境级地址——团队共享的地址才提交 git，同事 clone 即零配置；本机 / 个人环境地址不提交）与卡级 `sdlc/<需求名>/.platform`（JSON：`{"reqId":"REQ-2026-001","pulled":{…}}`——需求对应关系与拉取凭据，pulled 为 pull-artifacts / pull-dev-bundle 共用的各产物版本凭据，结构见 [references/dev-bundle-merge.md](references/dev-bundle-merge.md)）；卡级文件由 `bind` 或 `submit` 子命令写入，仓库级文件另可由「平台地址自检」固化
- 平台本体与验收脚本在你的平台仓库（环境变量 `SDLC_PLATFORM_REPO` 指向其 checkout；连接拒绝时先回「平台地址自检」核对本次实际地址，属平台开发者本地联调才需启动服务：`$SDLC_PLATFORM_REPO/scripts/dev.sh`）
- 飞书快照/媒体读取：`lark-cli`（权限不足时降级为本地已有原文，不阻断）
- 锚点附加（可选）：`python3` + sdlc-intent 的 `resolve_anchors.py`（同集合安装时；单独安装时跳过）

## 选择子命令

按用户意图选择，一条意图通常对应一个子命令：

| 意图 | 子命令 |
|---|---|
| 「拉取产物到本地 / 同步 digest 到本地 / 平台上最新的梳理拉下来」 | pull-artifacts |
| 「拉开发包 / 一键对齐 / 把平台定稿的设计用例评审拉回本地开发」 | pull-dev-bundle |
| 「把这个需求发到平台 / PM 要看体检结果」 | push-artifacts |
| 「拉一下 PM 的答复 / 看看平台上答了没」 | pull-answers |
| 「澄清完了，发布标准需求文档」 | publish |
| 「把用例登记到平台 / 用例上平台」 | push-cases |
| 「绑定需求卡 / 配平台地址 / 换绑」 | bind |
| 「新需求建个卡片」 | submit |

## 平台地址自检（第 0 道，所有发平台请求的子命令共用）

执行任何子命令（bind 除外——它纯本地、不发请求）前，按取址链解析平台地址：

1. 读仓库根 `sdlc/.platform` 的 `platformUrl`——存在即为准；与 `SDLC_PLATFORM_URL` 指向不同时向用户报告一句「以 sdlc/.platform 为准（env 指向 <env 地址/>）」
2. 无该文件 → 用环境变量 `SDLC_PLATFORM_URL`
3. 两者皆无 → 将落到缺省 `http://127.0.0.1:8888`（本机开发实例）：**立即中断，不发起任何网络请求**（含探测性 curl），输出修复指引（三选一）：
   - `/sdlc-sync bind <需求名> <REQ-ID> --platform https://<平台地址>`（推荐：写入仓库级 `sdlc/.platform`，一次配置仓库内永久生效）
   - macOS：终端执行 `echo 'export SDLC_PLATFORM_URL=https://<平台地址>' >> ~/.zshrc`，然后**从新终端重启 AI 工具**（已开着的会话读不到新变量——export 只对启动晚于它的进程生效）
   - Windows：PowerShell 执行 `[Environment]::SetEnvironmentVariable('SDLC_PLATFORM_URL','https://<平台地址>','User')`，然后**重启 AI 工具**

   用户显式说明要连本机开发实例时可继续，但缺省地址**不得写入** `sdlc/.platform`（防错误固化）。

**固化（写时机）**：仅当地址是**用户本轮显式给出**、首个平台请求返回非「连接拒绝」、而仓库级 `sdlc/.platform` 尚不存在 → 写入 `{"platformUrl":"<实际地址>"}` 并向用户报告；地址来自环境变量 → **不写文件**（个人环境配置不自动升级为仓库级配置），只提示「可用 `/sdlc-sync bind <需求名> <REQ-ID> --platform <地址>` 固化到仓库级」；文件已存在 → 以文件为准，不覆盖；缺省 `http://127.0.0.1:8888`（含用户显式给出）永远不落仓库级文件（与第 3 条禁写一致）。

## 子命令规范

### 0. bind —— 绑定需求卡与平台地址（本地入口，不发平台请求）

`/sdlc-sync bind <需求名> <REQ-ID> [--platform <URL>]`，落两级文件（纯本地写，不校验 reqId 是否已在平台建卡）：

1. 仓库级 `sdlc/.platform`：`--platform` 给出但等于缺省 `http://127.0.0.1:8888` → 不写入，说明缺省地址不落仓库级文件；给出且与现有 `platformUrl` 不同 → 列新旧值，用户确认后覆盖；与现有一致或文件不存在 → 直接写入（给出的是本机 / 私网地址时照常写入，并提示「属个人环境地址，勿提交 git」）；`--platform` 缺省 → 文件存在不动、不存在跳过（留给取址链回退 env，或第 0 道自检拦截）
2. 卡级 `sdlc/<需求名>/.platform`：不存在 → 创建 `{"reqId":"<REQ-ID>"}`；已绑定同一 reqId → **原文件整体保留（含 pulled 凭据）**；reqId 不同 → 换绑警告（pulled 凭据属旧卡，将失效）经用户确认后覆盖为 `{"reqId":"<REQ-ID>"}`（凭据清空重来）
3. 完成后打印两文件最终内容 + 后续命令示例（`/sdlc-sync pull-dev-bundle <需求名> only:standard`）

### 1. submit —— 平台建卡（流程入口）

`POST /api/requirements`：

```json
{"name":"<需求名>","iter":"<迭代>","sourceType":"feishu","sourceUrl":"<飞书链接>","submittedBy":"<提交人>","risk_tier":"<A|B|C 可选>"}
```

`sourceType=text` 时用 `sourceText` 代替 `sourceUrl`。梳理文档头有「风险分级」时建卡带上 `risk_tier`；建卡早于定级时由 push-artifacts 的 `digest.risk_tier` 后到覆盖（契约见 payload-schema）。返回的 `reqId` 写入 `sdlc/<需求名>/.platform`。

### 2. pull-artifacts —— 拉平台权威产物到本地（输入源对齐）

`GET /api/requirements/<reqId>`（detail 含 digest/audit/standard 视图与 items 答复）+ `GET …/answers`，
渲染回本地 `sdlc/<需求名>/intake/`：

1. `intake/digest-<日期>.md`：digest 视图（summary/roles/features/fr_points/flows/states）渲染为
   markdown（平台 md 本就是重渲染的展示物——权威在结构行，本地拿到的即平台口径）。
   `digest.scope` 与 `digest.concepts` 按 payload-schema 的「行形态」表渲染进同一文件
   （空数组 → 标签行下 `- 无`）。
2. `intake/audit-<日期>.md`：audit 视图（分级计数 + items 明细含 relatedCases）。
3. `intake/pm-checklist-<日期>.md`：澄清清单与答复（含 origin——P 系机器行 / L 系评论升级行）。
4. `intake/standard-<拉取日YYYYMMDD>.md`：`detail.standard`（`{markdown,version,pushedAt}`，
   markdown 原文落盘；**仅发布后存在**，未发布则跳过并提示「需求尚未发布，无标准需求文档」）。
   落盘前先对照 `.platform.pulled.standard.version`：相同 → 跳过并提示「standard 已对齐」
   （凭据缺失视为未对齐）；需落盘时同名先比对再覆盖（比正文，忽略首行只读标记）、差异向用户报告，跨日重拉留旧文件、下游按
   文件名日期最大取最新。落盘内容 = **一行只读标记 + 平台 markdown 原文**，标记格式：
   `> 平台发布物只读投影（<reqId> · v<version> · 拉取于 <YYYY-MM-DD>），请勿本地修改；需求变更走平台变更单，变更后重新执行本命令拉取。`
   （标记行不计入「与平台一致」的正文比对）。落盘成功写回 `.platform.pulled.standard`
   （`{version, at: <拉取日>}`，与 pull-dev-bundle 同键，结构见 dev-bundle-merge.md「凭据与重拉」）。
5. changed 卡（`card.status == "changed"`）：只拉不推——提示「该卡处于变更中，增量合并完成后
   digest 会刷新，届时重新拉取；standard 拉到的是变更前发布版，变更单重发布后需重拉」。

**红线**：只写 intake（过程工作区）；本地已有同名文件先比对再覆盖，差异向用户报告。
`standard-*.md` 是平台发布物的只读投影——**本地不可编辑**，需求变更走平台变更单，消化合并后
重新拉取。

**拉取汇报（必做）**：结束前打印本次实际落盘的文件路径清单；standard 给**确切文件名**、不写
通配，并提示「后续让 AI 读这个路径」。跳过产物（version 已对齐 / 需求未发布）逐项说明跳过原因。

### 3. push-artifacts —— 推体检三件套（需求进入待澄清；changed 卡 409）

读本地 `sdlc/<需求名>/intake/` 三件套，结构化为 payload（字段规范见 [references/payload-schema.md](references/payload-schema.md)）：

- `snapshot`：**经 lark-cli 拉取飞书需求原文全文**放入 `{md}`（原文快照 = 体检与澄清的依据版本，平台据此实现出处定位；推送前报告快照字节数）
- `domains`：全局需求域顺序数组（本轮体检的需求域聚类，如 修改评选活动/状态机与流转/…；体检与澄清分组同源同序）
- `digest`：概述、角色、功能点地图（features，含行级出处 `src`）、**需求点注册表 fr_points**（即 digest §7 规则表的 FR 编号；字段与 group/module 粒度见 payload-schema）、流程步骤表 flows（§5 主流程）与状态机流转边表 states（§6 边表直投；两表 `gap:true` 为原文断点行、next/to 填 `?`）；另带 `scope{goals,tracks,out_of_scope,dependencies}` 与 `concepts[]`，从 digest 文件区块 1 四组标签行与区块 3 概念表按 payload-schema「行形态」表读回。写「无」→ 空数组；**标签行缺失时不得静默推**——重推是覆盖，先向用户列明推送将清空平台上哪些页签内容，确认后才推
- `audit`：分级计数 + 问题明细（`{id:"体检.P01", level, title, where, go, group:"<需求域>", quote:"「完整冲突原文」"}`，go = 处理状态/去向）
- `items`：澄清清单，**seq 必须用原始编号**（如 `P19`），`theme` 必填（需求域，与 audit group 同体系），`quote` 带原文摘引（可空），`answer` 带上本地已有的答复内容
- `doc`（可选，本地存在 `sdlc/<需求名>/intake/doc-*.json` 时推送）：先把 doc.media 逐个上传 `POST /api/requirements/<reqId>/media?name=…&mediaId=…`（raw bytes），再在 payload 顶层带 `doc:{blocks,media,source,generator,guard}`（含 guard，原样透传 intake/doc-*.json 顶层，不得手工增删改——平台按其做守恒终检）与各条目 `anchor`（由 `../sdlc-intent/scripts/resolve_anchors.py` 批量附加——脚本与 doc.json 均随 sdlc-intent 分发，单独安装 sdlc-sync 时该引用仅作来源说明、不依赖其存在，本条不生效）；上传/推送返回含 `docUpdated/missingMedia`

`POST /api/requirements/<reqId>/artifacts`。

**推送返回体必看**（三个 scope 观察信号，字段说明见 payload-schema）：

- 返回体里**没有 `scopeEntries` 键** = 对端是不支持 v1.8 的旧平台——它按白名单落库，`digest.scope` 与 `digest.concepts` 被丢弃却照样返回 ok。告诉用户「这次推送的目标 / 主线 / 范围外 / 依赖 / 概念没有上平台，平台版本不支持」，不要报成推送成功。
- `missingScope: true` = 本次载荷没带这两组（本地 digest 是旧形态）。确认过才推的照常汇报；没确认过就告知用户平台上对应页签内容已被清空，建议重跑 sdlc-intent 生成新形态 digest 后重推。
- `droppedTracks > 0` = 有主线条目因 `kind` 不是 `main`/`side` 或 `modules` 为空被平台丢弃——向用户报出条数，回到 digest 区块 1 核对对应主线行。

**红线**：
- seq 是平台答复的唯一键，重推时不得改变已有问题的 seq；新增允许，删除需用户确认。
- 平台按 seq 自动保留已答内容（重推不冲掉 PM 人工作答）；本地已有答复照常带上。
- changed 卡收到 409「全量重推已关闭」= 平台有未消化的变更单——不要重试，提示用户走平台增量
  通道或放弃变更后再推（rebaseline 变更单例外）。
- 推送前向用户报告条数与差异：问题数、需求点数、是否刷新快照。
- 带 doc 推送时媒体必须**全部上传成功**后再推——平台将拒（missingMedia>0 → 409，doc 不落库）。
- **变更单增量包**：梳理规范见 [../sdlc-intent/references/incremental-guide.md](../sdlc-intent/references/incremental-guide.md)（受影响章节切片/作废清单/anchor 越界纪律；同集合安装时生效，单独安装 sdlc-sync 时仅作来源说明，不依赖其存在）。

### 4. pull-answers —— 拉回 PM 答复（回写本地）

`GET /api/requirements/<reqId>/answers`，回写本地：

1. `intake/pm-checklist-<日期>.md`：答复写入对应问题的「答复」列，新答复标 `(平台 <answeredAt>)`。**答复列取 `answerText`**（平台解构后的纯文本——`answer` 原文可能是 `{"kind":...}` 结构化 JSON 串，直接回写会把裸 JSON 带进本地清单）。**回写前先看 `status`**：仅 `answered` 写答复列；`rejected`/`deferred` 写处置态（`（已驳回：<note>）`/`（挂起：<note>）`）不写答复；**`pending` 一律清空答复列**——「重新作答」后平台有意保留旧 `answer` 留痕（残留 answerText 不代表已答），照写会把已否定的答复误呈现为 PM 结论。
2. `intake/audit-<日期>.md`：对应问题处理状态更新（如 `[ ✅已确认：<结论> ]`）。
3. 完成后**提示用户重跑 sdlc-intent** 更新 digest——平台不替代 digest 重算。
4. **漏检比对（可选，用户同意后做）**：把 PM 答复揭示的问题与体检命中清单对照——答复里出现"体检本该查出而没查出"的口径/缺口时，按 `../sdlc-intent/references/missed-patterns.md` 的条目格式归因记录一条漏检模式（单独安装 sdlc-sync 时该引用仅作来源说明、不依赖其存在，本条跳过即可）。只记模式不记个案，含真实业务词的内容不入库。

changed 卡（`card.status == "changed"`）时提示：「该卡处于变更中，重开项以平台为准，本地 digest
请等待增量合并后再拉取（pull-artifacts）」。

**红线**：只回写答复与状态，不改问题原文、不删问题。

### 5. publish —— 发布标准需求文档（重写版；changed 卡双重守卫）

仅当平台显示全部问题**已处置**（`answered == totalQ`，其中挂起数看 `deferredQ`）：

1. 本地重跑 sdlc-intent 得最新 digest。
2. 合成**重写版**标准文档 markdown。语义（需求方拍板）：**以原始需求全文快照为底稿**，把体检定论与已答复澄清结论逐条消化进正文，整合出完整可用的需求定稿——开发拿这一份即可开工、AI 读这一份即可获得需求的全貌（规则全集）、边界（范围/不做/假设）与逻辑（状态机/矩阵/校验链）。结构：元信息头（两列表格 5 行：编号/风险分级/版本依据（含**质检依据快照时间**）/澄清进度/废弃条款，头部不含记号说明——由平台 UI 承载）→ 概述与边界（本期范围/不做/术语/角色）→ 按业务域组织的定稿正文（原文规则全集 + ✅ 定案标注 + 废弃条款删除线 + ⚠️ 假设口径；逻辑载体双呈现：状态机＝flow-viz JSON 图＋流转边表，见 spec §2）→ 遗留假设（需求.Axx）→ 附录 A · 澄清结论表（+ 按需附录 B 章节修正 / 附录 C 废弃清单，见 spec §2 附录体系）。正文中保留 `需求.FR-xx`、`体检.Pxx`、`需求.Axx`、裸 `Pxx` 引用记号（平台渲染时自动链接化）。**逐项过 [references/standard-doc-spec.md](references/standard-doc-spec.md) 的合成规则与质量自查清单。**合成后运行 `python3 scripts/check_standard_doc.py --doc <标准文档.md> --answers <answers.json> [--json]` 机检（`--json` 输出供平台消费），FAIL 必须处理后重跑（answers 取数路径与缺省行为见 spec §4 机检档）。**FAIL 是平台硬门禁**：publish 侧机检 fail>0 一律 400 拒发（`confirmed` 也不放行——文档缺陷不是取舍），本地过检后再发。
3. **给用户过目合成结果**。
4. 挂起项门禁（#11）——**前置分流**：读 `GET /api/requirements/<reqId>` 的 `deferredQ` 与 `items[].status == 'deferred'`（此步在合成前亦可先查，红级挂起不必白做一轮合成）。
   - 存在**红级**挂起：停止发布，提示用户先答复或驳回（红级不可确认放行）。
   - 仅有黄/蓝级挂起：向用户列出挂起清单（seq/级别/问题），**显式确认**并取得确认理由后继续。
   `POST /api/requirements/<reqId>/publish`，body `{"standardMd":"<markdown>"}`；黄/蓝挂起确认后带
   `{"standardMd":"<markdown>","confirmed":true,"confirmNote":"<用户确认理由>"}`——**confirmNote 必填**（空理由平台 400 拒绝，与变更单确认人留痕同基调）。平台返回
   409 + `pendingAssumptions` 属**并发兜底**（前置分流后仍有新挂起落入时才会出现）：展示清单并等待用户确认后重发——不得静默忽略或自行确认。
5. 本地归档 `intake/standard-<YYYYMMDD>.md`（与拉取落盘同形：首行只读标记 + 刚发布的正文，格式见第 2 节第 4 步——同一文件名不能因为入口不同而形态不同）。

**红线**：发布是终态动作（平台锁定答复、拒绝产物重推、快照冻结），必须用户显式确认；合成只整合不发明——发现的空白进遗留假设，不得静默决策。changed 卡重发布同样过机检硬门禁——**存量旧格式文档（旧版元信息头 / mermaid 旧图载体）重发布前须先升格到当前规范**，否则 meta-header / flowviz-carrier FAIL 拒发。

### 6. push-cases —— 推测试用例登记表

读 `sdlc/<需求名>/test/cases.md`：

- **用例总览表为权威清单**（id/标题/优先级）
- 明细补 `pre/steps/expect`
- 双向追踪表反向校验 points（每条用例的 `需求.FR-xx` 列表）
- `verifyRefs`：从「重点验证项」表提取（`体检.Pxx` / `需求.Axx` **全称**编号列表），供平台反推体检条目 ↔ 用例关联
- `defectRefs`：从缺陷跟踪表提取**编号引用文本**（如 `BUG-02（R1·待修复）`）——仅展示用途，点击只提示留在本地
- status：cases.md 头部「审核状态：已确认」→ 全部 `reviewed`，否则 `draft`
- `POST /api/cases`，body `{"reqId":"...","items":[...]}`

**红线**：
- 缺陷（BUG-xx）只允许上条目编号引用文本（defectRefs），缺陷详情、生命周期、执行结果（通过/失败）、证据**不上平台**——留在 cases.md。
- 首推前向用户展示条数与抽样 3 条，确认后执行。
- 409 版本冲突 = 平台上有人改过，把 conflicts 明细给用户裁决，**不要强行重推**。

### 7. pull-dev-bundle —— 开发包一键对齐（平台定稿产物拉回本地）

把平台定稿产物投影到本地 `sdlc/<需求名>/`，供本地开发/测试按既有约定消费（guard_dev 开发入口、sdlc-test 关卡读到的即平台权威口径）。区块合并算法、gate 投影细节、凭据结构见 [references/dev-bundle-merge.md](references/dev-bundle-merge.md)。

**前置检查链**（逐道过；第 0 道平台地址自检见上文，通过后才进入本链）：

1. 定位 `sdlc/<需求名>/`；目录名歧义（多个前缀匹配）→ 列候选让用户选，不猜
2. `GET /api/requirements/<reqId>` 看卡状态：`submitted/reviewing/clarifying` → 停（发布后才有开发包）；**`changed` → 默认停**，逐项列明中间态风险（增量合并已重写 FR 追踪表与 digest，design/issues 可能仍是旧版——拉到的是「新 FR + 旧设计 + 旧 issues」的拼接），用户确认照拉时**强制 only: 单产物**；`published` → 继续
3. 对照 `.platform.pulled` 凭据逐产物比对（结构见 dev-bundle-merge.md「凭据与重拉」）：无变化默认跳过该产物；全部无变化 → 报告「已对齐」结束

**`only:<产物>`**（`standard|design|cases|gate|intake`）：只处理该产物——前置检查链照过，比对与落盘只做这一项，其余产物**不比对、不落盘、不报缺失**。它是**末位修饰词**：需求名本身可含空格（如「V3.6.2 手机端评选活动优化」），`only:` 之前的内容整体即需求名。开发只要标准需求文档时的最轻路径：`pull-dev-bundle <需求名> only:standard`（旧版安装的 `pull-artifacts` 不落 standard，这条是跨版本唯一稳定通道）。

**各产物拉取与落盘**：

| 产物 | API | 落盘 | 规则要点 |
|---|---|---|---|
| intake | detail.digest/audit + answers | `intake/` 三件套 | **完整执行第 2 节 pull-artifacts 的三件套部分——digest/audit/pm-checklist（含其全部红线），此处不重述** |
| standard | detail.standard | `intake/standard-<拉取日YYYYMMDD>.md` | **落盘规则与凭据复用第 2 节 pull-artifacts 第 4 步（同键），此处不重述**；仅发布后存在 |
| assumptions | detail.standard.content.assumptions | `intake/assumptions-<拉取日YYYYMMDD>.md` | #14 假设投影：发布快照的遗留假设结构化清单（编号/状态/pending/refs/inBody 两列表 + assumptionSummary 汇总行）落盘给开发入口；未定案（pending）条数>0 时**开发包含未定案假设警告**；content 缺该键（旧快照/未跑机检）→ 跳过并提示，不阻断（格式见 dev-bundle-merge.md「假设投影」） |
| design | `GET …/design` | `design/design.md` | phase=final → finalized.md 落盘 + 头部加**平台定稿锚点**（格式见 dev-bundle-merge.md，锚点后本地不可修改）；skipped → 不落文件、.platform 记 skipDeclared、提示本地 plan.md 不受锁；draft/none → 跳过 + 开发包不完整警告；本地已有**无锚点** design.md → 内容相同仅补锚点行，不同报告差异等确认后覆盖；用户说明本地 design 在别处（如三段式落在 parent 任务目录）→ 落盘前提示两份并存风险：以带锚点的本文件为准，原位置副本改名留档，不得两份并存各改 |
| cases | `GET /api/cases?reqId=` + **逐条 detail** | `test/cases.md` | list 面无 pre/steps/expect，明细必须逐条 detail；本地已有 → diff 报告（**删除项须列明将带走的执行历史**）等用户确认后按区块合并（见 dev-bundle-merge.md）；本地无 → 按模板全量重建；0 条跳过提示。平台用例评论不回流（凭据检测不到评论变化），提示人工上平台查看 |
| gate | `GET …/gate` | `review/issues-<openedAt日期YYYYMMDD>-r<轮号>.md` | 取最新轮；**issuesMd=null（平台升级前存量轮未留档）→ 不产出 issues 文件**，提示两条出路：① 本地通道过关卡（guard_dev 显式豁免（基线=无）+ cases 头人工置已确认过关卡1）；② 平台后续发生实质变更自然触发 reopen，新轮有留档、届时重拉。否则以平台留档 md 原文为底 + 裁决回填（头部状态/裁决列/落点列/汇总表，见 dev-bundle-merge.md「gate 投影」） |

**红线**：

- 只拉不推——本地过程数据（执行结果/证据/缺陷/smoke/spec）一律不回流平台
- cases 必先 diff + 用户确认；过程数据区块一律保留，**含「已下线」用例**（平台已删但本地有执行历史 → 保留并标注，见 dev-bundle-merge.md）
- pending 轮投影头部如实写「待裁决」，**禁止写成已放行**；头部风险分级行与 card.riskTier 不一致时以平台现值改写并向用户报告
- issuesMd=null 不产残缺 issues 文件（防污染 guard 的 latest 判定）
- gate 投影落盘前**双向核对** review/：存在**轮号 ≥ 投影轮号**的任何本地 issues 文件即停，列两侧等用户裁决
- design.md 带平台定稿锚点后本地不可修改（识别与「用户显式重开」例外见 `../sdlc-design/SKILL.md` 路由节；单独安装 sdlc-sync 时该引用仅作来源说明）
- 中途失败（如 401）已落盘部分有效，`.platform.pulled` 按产物逐项写回，重跑自愈

## 失败处理

| 症状 | 处置 |
|---|---|
| 连接拒绝 | 先核对**本次实际使用的平台地址**（静默回退缺省已被第 0 道拦截——env/仓库级文件指向过期地址时回其修复指引；显式连本机时通常是服务未启动）；确认地址无误、属平台开发者本地联调，才需要启动服务：`$SDLC_PLATFORM_REPO/scripts/dev.sh` |
| 404 需求不存在 | `.platform` 里 reqId 错误或卡片被删，向用户确认 |
| 409 版本冲突 | 展示 conflicts 明细，等用户裁决 |
| 401 | 平台写保护：先核对 `SDLC_WRITE_TOKEN` 是否已设置且正确（非 GET 请求须带 `-H "X-Token: …"`）；确认无误仍 401 再向用户要 token 并 export 后重试 |

## 与其他 skill 的关系

- 上游：sdlc-intent（三件套）、sdlc-test（cases.md）
- pull-artifacts 下游：sdlc-design / sdlc-test / sdlc-gate（standard 投影为其需求基准最高输入档）
- pull-dev-bundle 下游：guard_dev（review/ 投影过开发入口）、sdlc-test（cases.md 与 review 状态即关卡输入）、sdlc-design（平台定稿锚点识别）
- 横切定位：产物出口/入口，与 guardrails 同属横切层；平台不可用时本地工作流完整可用（降级 = 现状）
