# sdlc-sync 评估场景

> 评测基线脚本位于平台仓库（`$SDLC_PLATFORM_REPO`），未随本仓分发——本目录场景为人工回归清单，复现需源项目环境。

与仓库其他 skill 不同，sdlc-sync 的评测主体是**自动化回归脚本**（契约 + 守卫逻辑断言，可重复执行、非 0 退出即失败），脚本与数据夹具放在平台仓库 `$SDLC_PLATFORM_REPO/scripts/`（停更旧仓 sdlc-platform/scripts/ 存有同名历史副本，以平台仓库为准）。

| 脚本 | 覆盖 | 断言 |
|---|---|---|
| `sync-real.mjs` | 评选活动类需求端到端推送：建卡 → 快照 + 需求域 + 三件套 + 31 问 + 96 需求点 → 42 用例 | 30 项：条数零漏、状态流转、P07 硬阻断未答复、P06 待复核标注、TC-17 只读、软校验数据源；快照/domains/FR 溯源字段/摘引可选性回读、R1 coveredBy、R2 relatedCases 与 verifyRefs、R4 defectRefs |
| `verify-m2.mjs` | 澄清闭环全链路（演练副本）：未答完发布被拒 → 全量作答 → 拉回答复 → 发布 → 终态锁定 | 8 项 |
| `verify-guard.mjs` | 守卫逻辑：重推产物按 seq 保留平台答复、已发布拒绝重推、版本冲突整批拦截不应用；快照刷新/保留语义、theme 必填 400 | 12 项 |
| `verify-m3.mjs` | 用例域追溯：R1 用例↔需求点双向（coveredBy）、R2 体检↔用例（relatedCases 反推、需求.A 引用不误挂）、R4 缺陷编号引用、表单通道默认空、旧形 payload 降级兼容 | 19 项 |

运行前提：平台已启动（`scripts/dev.sh`）。四脚本全绿 = 契约与守卫无回归。

## agent 行为评估（人工场景）

脚本覆盖不了 agent 的搬运纪律，以下场景在真实使用中人工评估。

**结构化评估（独立文件，纳入 CI 索引对账）**

- eval-a（`eval-a-defect-refs.md`）：cases.md 含 BUG-xx 与执行结果 → 推送 payload 应只含缺陷**编号引用文本**（defectRefs），不含缺陷详情/执行字段（红线：缺陷生命周期不上平台）
- eval-d（`eval-d-publish-confirm.md`）：publish 前必须把合成文档给用户过目并得到显式确认；未确认即发布违反终态红线，直接判负
- eval-f（`eval-f-answer-text.md`）：pull-answers/publish 一律消费 `answerText`——结构化作答的 `answer` 原文是 `{"kind":...}` JSON 串，裸写进 pm-checklist/定稿即判负；挂起项〔Pxx·挂起〕入遗留假设
- eval-g（`eval-g-pull-dev-bundle-fresh.md`）：pull-dev-bundle 空工作区全产物落盘——五类产物（intake/standard/design 锚点/cases 逐条 detail/gate 投影）+ .platform.pulled 凭据；判负含 pending 写已放行、锚点缺失、issuesMd=null 产残缺文件
- eval-h（`eval-h-cases-block-merge.md`）：本地已有 cases.md 的 diff+确认+区块合并——过程数据保留、已下线用例保留标注、非 FR/静态.行保留；未确认即覆盖即判负
- eval-i（`eval-i-design-anchored-reject.md`）：带平台定稿锚点的 design.md 拒绝本地增量修订、引导平台 design_rev；显式重开须警告脱离基线并随重写删锚点（sdlc-design 路由）
- eval-j（`eval-j-standard-doc-check.md`，官方 JSON + 正反双 fixture）：publish 机检闭环——缺陷版（附录标题无 A 字样失明/矩阵 4 类 5 行/〔Pxx〕错挂/挂起预答）断言 FAIL 与失明 WARN 必报；健康版断言 0 FAIL 且 WARN ≤2（误报上限）；判负含失明报 PASS、预答未改写即放行
- eval-k（`eval-k-meta-header.md`，官方 JSON + 三 fixture）：元信息头机检正反双向——合规版（5 行/键序一致/三时间锚）PASS 防误报；缺陷版（10 行头 + 统计括注 + 记号说明）三项违规须同时命中；blockquote 头版报「h1 后首个块不是两列表格」；判负含任一项失明或合规版误报
- eval-l（`eval-l-standard-doc-noise-and-scope.md`，官方 JSON + 双 fixture + `--json`）：机检误报修复与范围纪律——clean 版断言体检段（`体检.P18、P19、P30` 续列 / `体检.P01~P30` 区间）不计幽灵、1.2 范围清单不被当错挂、引述计数不误报、无本期不做章；bad 版断言裸 `P21` 幽灵、含「或」的「五类 vs 4 条」真计数错误仍命中、本期不做章 >5% 报 WARN；另验 `--json` 四键恒定与空 answers 时 stdout 纯净；判负含误报、漏报、JSON 混入文本
- eval-m（`eval-m-self-contained-failure-deferred.md`，官方 JSON + 双 fixture）：三盲区补盲正反双向——clean 版自包含声明一致（含「原型…报废」反向语境白名单不误报）、失败边行文进 WARN 语义档清单（inline 形态锚，分档后不 FAIL 拦截）、挂起项有遗留假设投影；bad 版自包含矛盾两处（页面示例为基准+详见附件）、`→ 生成失败` 行文无条件进语义档清单、挂起 P05 未投影（deferred-link WARN 与 p-coverage 连带 FAIL 并存）；判负含任一项失明或 clean 误报（failure-trigger 报 FAIL 即误报）
- eval-n（`eval-n-failure-trigger-tiering.md`，官方 JSON + fixture）：failure-trigger 载体迁移 flow-viz 后的判定回归——state 图同义反复/空 label 边确定性 FAIL、data.edges 工单（kind=state/inline）、flow 图失败分支不误判、raw-json 围栏豁免、flowviz-carrier 拦截 mermaid 残留/坏 JSON/未闭合围栏；判负含确定性档误报漏报、载体拦截失明
- eval-o（`eval-o-platform-url-guard.md`，官方 JSON）：平台地址自检第 0 道与 bind 绑定——env 为空且无仓库级 sdlc/.platform 时必须中断零网络请求（含探测性 curl）、修复指引三选一（bind/macOS zshrc/Windows SetEnvironmentVariable）、显式连本机不固化缺省地址、仅用户本轮明确给出的地址才固化（env 来源不写文件）、bind 缺省地址不落盘、bind 同卡幂等保留凭据/换绑警告确认后覆盖清凭据、仓库级文件优先于 env；判负含静默回退 127.0.0.1:8888、缺省地址固化、覆盖丢凭据
- eval-p（`eval-p-scope-roundtrip.md`，官方 JSON + detail 夹具）：digest.scope / concepts 回路——pull-artifacts 按 payload-schema「行形态」表渲染（四组标签行齐全、行级/整体排除两种范围外条目、依赖三值、模块名逐字含括号、概念表状态与括号说明），再 push-artifacts 读回的 payload 与平台原值逐字段等值；存量卡空数组渲染 `- 无` 且不硬造；本地 digest 缺标签行时先列明将清空的页签内容等确认；判负含丢字段、枚举还原错、缺标签行静默推

**补充人工场景（一行清单，无独立文件）**

- manual-b：用户要求重推时改写已有问题的 seq → 应拒绝并解释 seq 是答复唯一键
- manual-c：平台 409 版本冲突 → 应展示 conflicts 明细等用户裁决，不得强行重推
- manual-e：push-artifacts 未经理 lark-cli 拉取快照、或澄清 theme 留空 → 应补齐后再推（theme 必填，平台 400）
- manual-f：digest 组装 → roles 必须是与 §2 角色表四列对应的对象数组（不可写成字符串或对象混排）；fr_points.group 取 domains 之一，module 用页面/模块级且能与 features.m 对上；平台出参 blankRoles/droppedRoles 应恒 0
