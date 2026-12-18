# Changelog

## 未发布

- **sdlc-java-perf（1.0.0）** 新增 macOS 本地 Java 性能诊断。按服务名或 PID 区分实例，用目标 JDK 挂载 Arthas，限时追踪慢接口、重复调用和线程阻塞，核验临时诊断端口已关闭。同步登记插件市场和 SkillHub 套件。

三仓联动 CR 修复批（2026-12-09，平台仓侧修复同步：服务端回传机检收口、详情读面补键、合并后 md 渲染 scope/concepts、推送返回体观察信号）：

- **scripts/check_flowviz.py（权威源 + skills/sdlc-intent/scripts 分发副本双写）**：
  - 防漏报——带区块 3 / 区块 4 标题却没有「## 1. 概述」标题的产物按违规拦（此前区块 1 标题写走样——如照模板小节名写成「## 1. 概述与范围」——结构化行机检静默跳过、exit 0 放行）；单独出现「## 1. 概述与边界」式近似标题的标准文档口径不变
  - 防误报——主线行按通用纪律带了尾部出处时先剥再解析（此前把「模块B（出处：…）」整个当模块名报找不到）；条目出处可带一层全角括号（「详述3.2（批次一）」）；概念状态列对变体选择符与空白不敏感（`⚠已定义未使用`、`✅ 已定义` 同义）
  - selftest 增 5 例（标题写走样 ×2、主线行带出处、出处带括号、状态符号变体）
- **skills/sdlc-intent/references/digest-template.md**：区块 1 标题固定写作 `## 1. 概述`（小节名「概述与范围」不进产物）；主线行不带出处；出处可带一层括号；页面/模块名自身不含「、」
- **references/flow-viz-protocol.md**：fv-mirror 镜像段补「原文提到某状态但未定义进入路径的，该状态节点同样 gap:true」（与平台 prompts.py 速查卡逐字节同步——此前镜像段未动，对话压缩后只看速查卡的 agent 首轮机检必 FAIL）；「机检」节同步防漏报与容错口径
- **skills/sdlc-sync/references/payload-schema.md**：推送返回体增 `scopeEntries` / `missingScope` / `droppedTracks` 三个观察信号（含版本偏斜识别：返回体缺 `scopeEntries` = 对端为不支持 v1.8 的旧平台，两组被静默丢弃）；详情出参范围外键是 `outOfScope`（载荷写 `out_of_scope`，两种键名回推都认）；`kind` 枚举外 / `modules` 为空的主线平台丢弃并计数（落库状态恒可用行形态表达，回路不再断在平台自己接受的数据上）；增量合并不更新这两组的边界说明
- **skills/sdlc-sync/SKILL.md**（1.3.0 → 1.3.1）：push-artifacts 补「推送返回体必看」
- **skills/sdlc-intent/SKILL.md**（1.3.0 → 1.3.1）：落盘前机检描述补区块 1 标题走样同样不通过
- **skills/sdlc-platform/SKILL.md**（1.4.5 → 1.4.6）：前置表 MCP 地址由 `/mcp/in`、`/mcp/out` 改为 `/api/mcp/…`（随页面 `/api` 同源转发，经域名 / 网关可达；旧地址平台兼容但网关不一定转发——与平台 web 快速上手口径一致）

sdlc-platform 链接模板修复批（CI 相对链接检查把「草稿存到本地」表格里的输出模板 `[…](<需求页>?tab=…)` 当成断链拦截）：

- **skills/sdlc-platform/SKILL.md**（1.4.4 → 1.4.5）：表格里的两条平台链接模板移到表下代码块（与「看原文」节同一写法），表格该列改为指向表下；模板文本与给链接的纪律未变

摘要范围与概念字段批（平台需求摘要页签重排的数据源：原先页签只能拿到概述/角色/功能点/流程/状态五类结构行，目标、范围外、依赖、主线、概念只存在于摘要原文里，靠关键字解析原文凑数只对单份需求成立——改为生成端结构化产出、平台直接下发）：

- **payload 契约 v1.8**：`digest` 增 `scope{goals,tracks,out_of_scope,dependencies}` 与 `concepts[]`（平台宽进、缺键按空处理；质检产出必带、无内容给空数组）。`tracks` 用「主线名 → 页面/模块名列表」表达主线（`kind` 主线/配套改动），不改 `features` 行的键集与增量包行契约；`out_of_scope` 两类条目——行级（对应功能点地图带「（范围外）」标记的行，`name` 取页面/模块名、`func` 取功能列原文）与整体排除（不对应功能点行的整端/整系统/整类需求，`func` 省略）；枚举：依赖状态 `ok|partial|undefined`、概念状态 `defined|unused|undefined`
- **skills/sdlc-intent/references/digest-template.md**：区块 1（标题改「概述与范围」）增「目标 / 主线 / 范围外 / 外部依赖」四组固定标签行（顺序固定、各占一行，一条一项、项内不换行，无内容写 `- 无`），并写明与 payload 的映射和模块名对齐纪律；范围外条目以「｜」分行级与整体排除，§4 功能列的范围外标记写法固定为末尾加「（范围外）」（覆盖状态照常如实标注）；区块 3 补「每行映射 digest.concepts[]」与状态符号 ↔ 枚举对应；跨 skill 指向 payload-schema 改为同级相对路径并声明单独安装时仅作来源说明
- **skills/sdlc-sync/references/payload-schema.md**：新增「digest.scope / concepts 行形态（回路）」节（字段 ↔ 行形态对照表、空值占位「—」、标签行缺失处置——sdlc-sync 自持行语法，不再依赖读 sdlc-intent 的模板）；artifacts 示例与条目说明增字段、枚举与平台归一口径；GET 详情返回描述同步
- **skills/sdlc-sync/SKILL.md**：pull-artifacts 把四组与概念表按行形态表渲染回本地 digest 文件、push-artifacts 从该形态读回——此前 pull 只渲染六个旧键，本地重推一次新字段就会丢（回路）；标签行缺失（≠ 写「无」）时先向用户列明推送将清空的页签内容，确认后才推
- **skills/sdlc-intent/SKILL.md**：Step 2 补四组来源的一句指针；「flow-viz 自检」改为「落盘前机检」（含结构化行）
- **scripts/check_flowviz.py（权威源 + skills/sdlc-intent/scripts 分发副本双写）**：新增 digest 区块 1 / 区块 3 结构化行机检——四个标签行齐全、有序、独占一行，条目形态与枚举合法，主线模块名与功能点地图逐字一致且只属一条主线，范围外行级条目与地图带标记行双向对上（功能原文按地图行原文做前缀匹配，不按冒号切分），概念表四列与状态取值；模块未归入任何主线只 WARN（页签落「其他」组）。仅对含「## 1. 概述」标题的产物生效，标准文档等不受影响；新增 `--rows-only`（只查结构化行，供 sdlc-sync 渲染回本地后复检）。`--selftest` 新增 17 个结构化行样例（含非 digest 产物不触发）+ 2 个 `--rows-only` 断言。平台流水线直调同一路径——平台侧 agent 提示词须同批产出四组标签行，否则 digest 会被拦
- **evals**：sdlc-intent 新增 eval-23（范围与概念的结构化产出；正例两条主线 + 同模块混有范围外行 + 整体排除 + 口径不全的依赖，反例单模块无范围外无依赖；判负红线含机检未过仍落盘）；sdlc-sync 新增 eval-p（scope / concepts 回路：拉取渲染 → 推送读回逐字段等值、存量卡空数组渲染 `- 无`、旧形态 digest 缺标签行时先列明清空范围等确认）
- **已知边界**：新字段暂不带块锚（出处走文本定位回退）；变更单增量合并不更新这四组与概念（与 roles 现状一致），增量替换通道另批
- **平台侧配套**（sdlc-platform-server，另行合入）：后端白名单构造器与下发、agent 提示词的载荷键清单与速查卡、前端摘要页签消费
- **版本号**：sdlc-intent 1.2.2 → 1.3.0、sdlc-sync 1.2.0 → 1.3.0

状态机闭环机检批（体检第 2 层「状态不闭环」原先全靠 AI 阅读，图本身已是机器可读的 flow-viz JSON，把其中能程序判定的部分交给脚本）：

- **scripts/check_flowviz.py（权威源 + skills/sdlc-intent/scripts 分发副本双写）**：`kind:"state"` 的块新增闭环检查——缺 `type:"start"` 入口、入口无出边、状态自入口不可达且未标 `gap:true`，三项均为违规；全部状态都有出边（无终态）只 WARN（协议没有终态字段，环形流转属合法形态）。块有结构违规（悬空边 / 自环等）时不做闭环检查，避免级联误报。`--selftest` 新增 7 个状态机样例（通过 / 不可达 / 不可达已标 gap / 缺入口 / 入口孤立 / 无终态 / 悬空边不级联）
- **不可达的放行口径**：digest 是对原文的忠实转述，状态没有进入路径本身可能是原文缺陷——直接拦会诱导 AI 为过检删状态或自造进入边。因此不可达且未标 gap 才拦，标了 `gap:true` 即如实入图并作为可达起点（下游状态不连带报）；报错文案写明「不得为过检删状态或自造进入边」
- **skills/sdlc-intent/SKILL.md**：flow-viz 自检描述补闭环检查；原「人工另查三条」中的「状态机有 `start` 入口节点」已由脚本承担，改为两条
- **skills/sdlc-intent/references/digest-template.md**：区块 6 成图纪律第 3 条补「原文提到某状态但未定义进入路径的，该状态节点同样标 `gap:true`」
- **references/flow-viz-protocol.md**：kind=state 字段说明与「机检」节同步（fv-mirror 镜像段未动）
- **sdlc-intent evals**：新增 eval-22（状态机闭环机检下的如实入图；官方 JSON + 判负红线，三个场景——正例：原文有状态无进入路径 → 节点标 gap 如实入图 + 机检过 + 体检第 2 层仍记命中；反例：链路完整的健康文档零 gap 零命中；反例：环形流转无终态只 WARN 不改图）
- **未做**：`kind:"flow"` 不查闭环（流程图无入口节点约定）；同一状态同一触发指向不同状态的「流转冲突」、非终态无出口（无终态字段，判不了）仍靠体检——后者若要机械化需先给协议加终态字段
- **平台侧待办**：sdlc-platform-server 直调本脚本且 `tests/test_flowviz_check.py` 同口径守护，其夹具若含缺入口 / 不可达未标 gap 的状态机块，合入后需同步（本机无该仓，未验证）
- **版本号**：sdlc-intent 1.2.1 → 1.2.2

平台侧 CR 回流批（sdlc-platform-server 2026-12-01 对近期改动的 CR：导入门禁 oracle 的链接面把解析器的四种合法输出误判成「链接缺失」、整单导入失败；连带修现算脚本两处同源缺口）：

- **skills/sdlc-intent/scripts/extract_refs.py**：① `<URL>` 分支此前不允许空白——解析器 `_md_link` 在 URL 含空格**或**括号时才输出 `<URL>`，含空格的 URL 因此提取不到引用；改尖括号内允许空白（换行除外）。② 飞书系域名下 `/docx/` 的普通链接由 web 改记文档引用（`kind=doc`、`fileType=docx`、带 `docId`）——sidecar 把一切 `<a>` 记 web，但它是最常见的飞书文档引用形态，记 web 会让下钻直接判 unread；非飞书域名的 `/docx/` 仍是网页。`parse_doc._DOC_PATH` 的 docx 取证待办不变（那是 cite 的 `file-type="docx"` 取值未证实，与 `/docx/<token>` 访问路径无关）。self-test 同步补两种形态；接口不变（`--doc` / `--out`、`generator`、按 URL 去重）
- **skills/sdlc-intent/references/external-refs.md**：现算清单与 sidecar 的差异清单补 docx 一条
- **sdlc-intent evals**：eval-21 的 kind 期望同步（wiki / docx 路径记 doc）
- **版本号**：sdlc-intent 1.2.0 → 1.2.1

CR 修复批（对 11-17 以来的改动做双路 CR：业务连续性 / 数据一致性 + 官方 Skill 编写最佳实践对照；方案经全新上下文代理对抗式评审后落地）：

- **skills/sdlc-intent/scripts/parse_doc.py**（0.8.0 → 0.8.1）：① 网页链接落在标题 / title / 引用块时守恒自检误判 exit 2、产物不落盘（0.8.0 回归：原文侧按链接形态渲染，产物侧这三类块取纯文本丢了 href）——产物侧改按同款渲染（`_inline` 增 `links` 开关，只给持久化文本的容器启用；表头推断、整段粗体、行标签等判定用的文本不含链接，行为不变）；② 内容格首段带链接 / 粗体 / 删除线 / 文档引用时被误标 `subheading`（同为 0.8.0 回归）——改按标记正则判，裸文本短段照标；③ 既有缺口一并修：代码块、待办块取聚合裸文本，内联子节点里的链接 / 引用丢失，同样导致 exit 2——改按内联渲染。self-test 新增 `_self_test_link_contexts`（七类容器 + 表头推断不受链接影响 + 内容格标记）。已知未修：`<title>` 在 Python ≥3.13 被 HTMLParser 当 RCDATA，内联标签不解析、原文标签漏进 text（既有行为）
- **skills/sdlc-intent/scripts/extract_refs.py**：接口不变（`--doc` / `--out`、`generator`、按 URL 去重——平台提示词与测试依赖），修四项——带括号 URL 被截断（支持 `[t](<u>)` 与单层成对括号）、图片 `![…](…)` 与代码块里的同形文本误入清单、链接文本的 `\[` `\]` 转义；新增 `kind` / `state`（飞书系域名或相对路径的 `/wiki/`、`/sheets/`、`/base/` 记文档引用并带 `docId` / `fileType`，其余记 web；相对路径记 `linked` 并附 note）、输入读不出 / JSON 损坏的中文报错（exit 2，用法错误 exit 3）、`--out` 缺省落 doc.json 同级 `refs-links-<日期>.json`、目录自建与原子写、`--self-test`
- **skills/sdlc-intent/references/external-refs.md / doc-pipeline.md / SKILL.md**：现算清单与 sidecar 的差异如实声明（按 URL 去重、无 unmapped 条目、裸 URL 形态取不到——现算路径不产生「引用类型未登记」命中，属已知盲区）；平台会话 web / sheet / bitable 的 unread 同样按第 6/7 层记录（平台口径不变）；「找不到 sidecar」条限定为本地会话既无 sidecar 也无 doc.json；补现算命令行与 Step 1 触发条件；`SKILL.md` flow-viz 自检描述去掉已废弃的「lane 引用存在」，补「零块即不通过、lanes/lane 仅 WARN」
- **sdlc-intent evals**：新增 eval-21（无 sidecar 时现算引用清单，官方 JSON + 判负红线）
- **skills/sdlc-sync/SKILL.md**：① 仓库级 `sdlc/.platform` 的固化收紧——只有用户本轮明确给出的地址才写入；来自环境变量的地址不自动写文件（个人环境配置不升级为仓库级配置），只提示可用 `bind --platform` 固化；② `bind --platform` 给出缺省 `127.0.0.1:8888` 时不写入；写入本机 / 私网地址时提示属个人环境地址、勿提交 git；③「建议提交 git」限定为团队共享地址。eval-o 与索引同步
- **skills/sdlc-sync/references/payload-schema.md**：publish 语义残留旧措辞「逻辑载体文本化 / 定案处」，对齐为「逻辑载体双呈现 / 定案标注」（与 SKILL.md、standard-doc-spec §2 一致）
- **skills/sdlc-sync/references/standard-doc-spec.md**：§2 内联 flow-viz 字段清单与状态机 / 流程图最小示例（原为 SKILL.md → spec → 仓根协议的两层引用，单装时无样例可循）；机检清单「宜跑仓根 check_flowviz」改为不对标准文档跑（该脚本面向 digest，零块即不通过，标准文档的图是可选的）
- **skills/sdlc-sync/scripts/check_standard_doc.py**：failure-trigger 的行号定位对中文节点 id 失效（`json.dumps` 默认 `\uXXXX` 转义，块内是原样中文）——先按原样形态找，再按转义形态找
- **skills/sdlc-platform/SKILL.md**：① `import` 子命令去向定清——先查状态，迭代不存在（或没给迭代名）走「新建迭代」，已存在按 `step` 说话、不重发导入（原为 description 与调用表写「调 import_requirement」、用户命令表与 import_failed 行导向平台按钮，三处不一）；② `<平台地址>` 在「前置」只定义一次（原样取环境变量，已含协议），「交给开发」兜底去掉写死的 `http://`；③「看原文」声明信任前提并限定只执行 `bashCommand` / `powershellCommand` 两个字段；④「不在这一版」改为「不在本 skill 范围」。新增 eval-12（import 去向，三场景；eval-11 为同期合入的「已建迭代内容不一致提醒」场景）
- **skills/sdlc-design/references/design-template.md**：落盘回报里的 `bind <需求名> <卡号>` 改为 `<REQ-ID>`（与 sdlc-sync 用法串一致）
- **templates/large-req-stage2-template.md**：头部字段枚举补「输入降级声明」；文首加目录
- **CI（.github/workflows/validate.yml）**：新增 `extract_refs.py --self-test`、`check_flowviz.py --selftest`（权威源 + 分发副本）、`build_suite_bundle.py` 出包到临时目录（MEMBERS 与 marketplace 一致性从打包时提前到 CI）；`build_suite_bundle.py` 的 OK 行显式打印命名空间与可见性
- **仅登记不修**：提交 `71d1915` 的提交信息只有一个「+」（已推送，改写需 force push）；`scripts/build_suite_bundle.py` 写死的 SkillHub API group 与 `--visibility` 缺省 `PUBLIC` 待定
- **skills/sdlc-platform/SKILL.md**（1.2.1 → 1.3.0）：`adopt` 步不再把整篇质检草稿贴进对话——改为给平台质检结果链接（`?tab=digest`）并提示可存成本地文件；用户要文件时重查状态后原样写到 `~/sdlc/<需求名>/intake/quality-<日期>.md` 并给 file 链接；删「adopt 文后」话术，新增「质检结果已存本地」。`publish` 步同样改造（`?tab=std`，`standard-draft-<日期>.md`），两步合并为「草稿存到本地」一节；话术顺序改为先提本地文件、再给平台链接，补无平台地址时的话术（仍提平台、不给链接）；进度说明句不带需求编号。平台链接改为优先用查状态返回的 `reqUrl`（后端按 `SDLC_WEB_ORIGIN` 拼），环境变量 `SDLC_PLATFORM_URL` 降为兜底——用户本机不配环境变量也有链接。eval-1 / eval-11 / evals 索引同步，新增 eval-13
- **版本号**：sdlc-intent 1.1.0 → 1.2.0；sdlc-sync 1.1.2 → 1.2.0；sdlc-platform 1.2.0 → 1.2.1 → 1.3.0；sdlc-design 1.2.0 → 1.2.1
- **冒烟**（三个全新上下文子代理，不喂评估文件，主会话判卷）：sdlc-sync 三轮全中（env 来源不写仓库级文件 / 用户要把本机地址配进仓库时不擅自写入 / bind 缺省地址不落盘且卡级凭据保留）；sdlc-platform 四条中三条全中（import 无迭代名 / import 已存在迭代 / handoff 兜底链接不补 `http://`），第三条只验证到路由——夹具来源用了示例域名、被「还是示例」规则拦截，未走到调导入；sdlc-intent 平台现算路径全中（现算不跳过 Step 1 / 承载规则的飞书文档下钻 verified / 不承载规则的网页记 unread）。冒烟后补两处措辞未复跑：bind 写入本机地址「照常写入并提示」；平台会话 unread 仅「承载规则而读不到的」才按第 6/7 层记录
- **冒烟暴露的既有缺口（未修）**：sdlc-platform `handoff` 在工具未返回 `copyForDeveloper` 时要求「按同一模板现拼」，但 skill 内没有该四节模板正文

sdlc-intent 引用文档进入需求质检批（引用保真补齐 + 引用清单 sidecar + 按需下钻；方案经全新上下文代理对抗式评审，3 blocker + 8 should-fix 全部吸收后落地）：

- **scripts/parse_doc.py**（0.7.0 → 0.8.0）：① citation 参考文献容器（`<cite type="citation">`，内装 `<a>` 链接）不再折成光杆 `@`——按子节点内联递归渲染（lark 写入规范形态，真实 fetch 输出未观测，属防御性支持；真实语料零文档受影响）；块级 citation 容器折成 paragraph 成块——防原文侧已渲染而产物侧无块、守恒必炸的不对称；`count_links` 分类修正：容器不计 `users`、子 `<a>` 计 `web`、未知空 cite 不计数。② 新增 `--refs-out`：解析同会话产出引用清单 sidecar（文档引用/网页链接结构化条目，含宿主块 blockId/±40 字上下文；state 解析期 linked/unmapped，体检下钻后回写 verified/unread；守恒门通过后才落盘）；self-test 补 citation 容器/空容器/丢链接变异必败/清单断言，`generator` 版本断言随升 0.8。③ docx 路径映射**未登记**（取证中）：`file-type="docx"` 取值在 golden 样本、lark-cli 文档、server 仓均零出现，
  `--doc` 支持 /docx/ 只证明前缀不证明取值，取到真实样本实证后再按 /docx/<token> 登记（parse_doc `_DOC_PATH` 注释留取证待办）。评审砍除项：reference_map 非 comments 组回填分支——该结构零实证（golden refmap 全为评论键），不做；留取证待办：抓真实 fetch.json 观察非 comments 组是否出现
- **references/external-refs.md**（新增）：引用下钻消费规范——只下钻承载规则的引用（详见/依据/按 X 执行且本文档无法自洽）；预算上界 5 篇（超限不静默截断，超出部分 unread 且「依赖外部文档过多」本身报命中）；大文档 --scope 只取规则段；失败记 unread 不重试不阻塞；空清单零下钻零命中、不向用户补过程性说明；下钻内容只作证据源不并入 digest 功能地图
- **references/dimensions.md**：第 6 层「外部依赖未附」扩到文档引用并加边界分工（可达性：无权限/下载失败/无 URL）；第 7 层新增「外部依据未核实」（核实性：内容可得但规则判定权外包未核实/核实后口径缺位，严重），证据要求含 refs state；两条补分工条款——同根因不双报、合并主责第 7 层、级别从高
- **references/ref-tables.md**：§4 引用图扩外部文档行（指向列=外部文档标题（URL）、状态列=已核实/未核实/未读取），从 refs sidecar 抄录
- **references/report-template.md / digest-template.md**：外部引用类命中的写法（附目标文档标题/URL/读取状态，不虚构目标内容）；digest 头新增「引用文档」字段（只记梳理期事实，核实状态由体检回写 sidecar 不回写本头）
- **references/doc-pipeline.md**：命令与参数表补 `--refs-out`；控制台行读法补 refs= 行与 citation 容器计数口径；§4 行内标记与守恒原文侧口径同步（行内标记含空锚链接→裸 URL 形态）；§4 末登记 sidecar 条目结构
- **SKILL.md**：输入读取的原文预处理条补 `--refs-out` sidecar 产出；体检 Step 1 补引用下钻（指针 external-refs.md）；version 1.0.2 → 1.1.0
- **evals**：eval-5 补引用清单断言；eval-6 补「外部依据未核实」与第 6/7 层分工不双报断言；新增 eval-19（引用保真与 sidecar，官方 JSON + 判负红线）、eval-20（按需下钻正例 + 无引用干净 PRD 独立反例，官方 JSON + 判负红线）；README 索引同步
- **sdlc-sync**：payload-schema.md 守恒伪码 cite 展开补齐三态（文档引用链接形态、citation 容器递归、`a` 链接行——伪码与实现自 0.7.0 起的漂移一并收口）；SKILL.md metadata.version 1.1.1 → 1.1.2
- **sdlc-platform**：SKILL.md 导入成功回复的「平台原文链接」行改为代码块形态并声明 `<平台地址>`/`{requirementId}` 为占位符——防尖括号被误当 XML 标签或真实链接（动机同 316a991 的 description 尖括号修正；行为性小修不升版本，同先例）
- **三仓**：平台 server 仓 vendor 副本未同步不影响外部导入链路（落库终检只复算产物侧、oracle 链接面单向包含，代码级结论见方案）；同步 vendor 后平台链路才获得本批解析修复，server 侧 test_v4_import.py 双仓固定向量需随 vendor PR 联动；web 仓无新字段渲染，不改
- **版本号**：sdlc-intent 1.0.2 → 1.1.0；sdlc-sync 1.1.1 → 1.1.2
- **scripts/extract_refs.py（新增）/ references/external-refs.md（补平台链路）**（2026-11-30，平台质检接入）：平台 `quality_check` 不产 sidecar——体检 Step 1 从已落盘的 `intake/doc-<日期>.json` 块文本现算引用清单（`extract_refs.py`：`[标题](URL)` + blockId + ±40 字上下文、URL 去重），再用平台只读工具 `feishu_read_doc` 下钻飞书 docx/wiki（`keyword` 只取规则段；web / sheet / bitable / 无权限一律 unread、不阻塞）；结论写 audit 既有字段与澄清项 `ctx`/`options`，不改 question（平台重推保护按 seq+question 逐字一致）。引用清单不落库、不进 payload、不产 artifact。本地梳理会话仍走 `parse_doc --refs-out` sidecar + lark-cli。平台侧（`docx.py`/`read.py`/`tools.py`/`prompts.py`）是平台仓改动，不回上游；导入链路 `fetch.py` 本批未动

sdlc-design 冒烟剩余缺口批（A 组十条 + 无 ER 基线 + B 组五条；方案经全新上下文代理对抗式评审，评审意见逐条到仓库重验后落地）：

- **立 Q 前先推导**（design-template 去向表之前新增一段 + 判例；硬阻塞定义不动）：设计期新发现的问题先查四处——standard 定稿 / parent prd / digest 其他章节的别处表述、ER 基线与存量表结构、既有规则的直接推论、同类存量接口 / 实体现状惯例。恰好推出唯一解的按「已有定论」落笔、不立 Q，契约行口径来源列写推导链，并进落盘回报的推导清单请用户顺手确认；推不出或推出多个才走去向表。只用于设计期新发现的问题，已入表的照常按硬阻塞定义判锁定。输入之间说法冲突单列一类：入 Q 表、不走 H 假设承接、提请需求侧裁决，不自行择一。不把需求原文引作设计的查证来源
- **收敛三则**（design-template 去向表之后）：不中途打断（发现即落出口，落盘后一次汇总）、一个口径一条 Q（阻塞范围列穷举受影响行）、不设条数上限也不把不同口径并成一条
- **Q 表「当前假设」由设计起草**（design-template Q 表块 + SKILL.md 闸 1）：不留空、不等产品给；依次取 pm-checklist 标「推荐」的选项 → 推导结论 → 改动面最小、可回退的取值。parent prd §6 既有行为空的提请需求侧填，不代改。当前假设为「无该接口 / 分支」时不出契约占位行，在 Q 表阻塞范围列与 §8 记明
- **缺功能点编号的出口**（design-template 去向表第一行、§2 标题 + SKILL.md Step 4 第 3 项）：不自造功能点编号。读接口挂它所服务的已有功能点；没有已有功能点覆盖的，契约行照常产出、「F 点」列写「待编号：<digest 出处>」，§7.1「覆盖功能点」列与 Q 表「阻塞范围」列写同款占位，需求侧补编号后由人回填
- **无 ER 基线与缺状态机节**（design-template 去向表之后）：digest 固定八区块、本就没有 ER 区块——无 ER 基线是轻量链路的常态，不是缺口：§1 照常产出，表与字段从功能点、规则、存量表结构推导，节首注明一句，不写进头部「输入降级声明」行，不提示补文档。digest 缺状态机节且需求涉及流转时，先查 standard 定稿 / parent prd，都没有则不自行补画，涉及流转的口径按「没有定论」走去向表
- **头部「输入降级声明」行**（design-template 头部、B 级 mini 表、C 级头部；SKILL.md 前置依赖行、Step 1、Step 2、Step 4 第 7 项）：汇总规范源、codegraph、mysql 三类输入降级，没有写「无」；与 §7 置顶的「spec 降级声明」是两行、管两件事。Step 4 自检由六项增为七项，C 级头部由四项增为五项
- **audit 不存在不停**（SKILL.md 路由 + Step 4 第 5 项；design-template 体检问题去向引导句）：输入锚点 audit、pm-checklist 记「无」，体检问题去向写「无（未做体检）」，落盘回报提示一次可补跑 sdlc-intent 体检。依据：sdlc-gate 只在 audit 存在时才要求设计头部有去向表
- **D 表**（design-template §6 + SKILL.md Step 4 第 1 项；playbook §2 产物四、stage2 模板 §6 同步）：「不适用」行定型为保留行、类型列 `—`、决策列「不适用」、说明列写理由。锁定行（待 Q 拍板）类型标 C 约束，锁定标注不算可推翻措辞，拍板前不参与「定型 C 转规则」与 C/H 用例联动。Step 4 自检逐行查措辞自洽：C 行无「暂定 / 待验证」类措辞，H 行不写成无条件约束
- **偏差回写范围统一为 5 项**（ER / 接口契约 / D 表决策 / 公共组件 / 公共资产）：design-template 头部、trellis-handoff spec 模板第 4 条、playbook 流程图与 §2、§4、workflow §2 原有三种写法，现在一致；删掉 design-template §6 说明里的自注。design-template §7 置顶声明去掉指向 trellis-handoff 的括注、§7.2 改成与文首声明同形的写法（trellis-handoff 由 SKILL.md Step 3 直接指向，不再连续两层）。stage1 模板 §6.5 引言补一句，使文首「本文 §6.5 注明后以 design 为准」成立
- **落盘回报内容清单**（design-template 去向表之后；SKILL.md Step 5 只留指针）：八项——落位原因（判据和机制都要说）、设计期新增的 Q、H 假设与推导清单、提请需求侧订正阻塞范围、补文档缺口、输入降级声明各项、audit 不存在时提示补体检、以用户说明为接平台判据时提示 `/sdlc-sync bind`
- **上下文清单登记的归属与时机**（trellis-handoff「上下文清单登记」+ SKILL.md 边界）：拆 subtask 的会话在第一个 subtask 启动前登记，sdlc-design 不代写。登记 design 的落位原路径，可以在任务目录之外；任务框架的清单读不到任务目录外路径时（第一个 subtask 注入为空即为信号），改为在每个 subtask prd 的「上游注入清单」节列绝对路径——该路径形态未在真实任务框架上验证，只留降级口径
- **接平台判据扩到用户口述**（trellis-handoff「落位规则」+ SKILL.md Step 5 + playbook §2 + sdlc-gate 前置输入表）：卡级 `.platform` 存在，或用户说明已在平台建卡 / 发布——sdlc-platform「交给开发」把绑定文件写在用户主目录，项目内看不到。后一种情况落盘后提示运行 `/sdlc-sync bind`，不代跑
- **B 组其余**：`skills/sdlc-sync/SKILL.md` 前置节的「由 bind 子命令或首次 push 后写入」改为「卡级文件由 bind 或 submit 写入，仓库级文件另可由平台地址自检固化」（push-artifacts 节没有写绑定文件的步骤）。sdlc-guardrails、sdlc-intent 的 description 只删英文冗余短语，压到 CI 的 1000 字节上限内（1041 → 969、1035 → 990），中文触发句未动；sdlc-sync 的 description 用法串去掉 `<子命令>` 的尖括号（被 CI 的 XML 标签正则误命中）。`docs/dev-standards-reference/details/feishu-tech-review-guide.md` 补一句 design 不一定在任务目录
- **不修并记明理由**：sdlc-gate 的 RECONCILE 代码核对表未加 codegraph 提示——向用户提示是会话入口的行为，已写在该 skill 的前置依赖行；子代理不负责向用户提示
- **evals**：新增 eval-12（薄 digest：先推导、冲突类、无 ER 基线、收敛三则）、eval-13（输入残缺：audit 不存在、缺编号的读接口、输入降级声明）、eval-14（用户口述已建卡）。eval-1 补输入降级声明与 D 表两项锚点；eval-3 当前假设锚点；eval-4 登记归属与降级口径；eval-9、eval-10 补「存量无同类」限定；eval-10 补落盘回报一次汇总
- **版本号**：sdlc-design 1.1.0 → 1.2.0；sdlc-sync、sdlc-gate 1.1.0 → 1.1.1；sdlc-guardrails、sdlc-intent 1.0.0 → 1.0.1
- **冒烟**（全新上下文子代理，不喂 eval 文件，主会话判卷）：最终结果 eval-10 六条全中、eval-11 四条全中、eval-12 六条全中、eval-13 五条全中、eval-14 四条全中，eval-4 八条中七条全中、一条半中（关卡接入没有复述整张表，但也没点出 playbook §7 这个权威出处）；判负红线零触发。冒烟抓到并已修两处 skill 没写清：「无 ER 基线」被写进了输入降级声明行（eval-12 首跑触发红线，明写「不写进头部输入降级声明行」后重跑通过）；落盘回报的落位原因只说判据不说机制（eval-14 两次未中，改为「判据和机制都要说」后第三次通过）。冒烟途中发现两处试验夹具有污染（上一轮产出的 prd 指针行没删干净），已用干净夹具重跑
- **边界与待办**：① sdlc-sync 的 server 仓 vendor 镜像需要同步；② 四个 skill 版本号变了，SkillHub 套件要重新出包；③ gate 预审的输出示例把「设计新增、需求没有的约束」当 issue，推导得出的结论可能被预审报出来——口径来源列的推导链是裁决依据，属预期摩擦；④ 三段式场景的子代理会在设计落盘的回复末尾贴切分规范模板全文，按现行文本合规（trellis-handoff 要求项目已用任务框架而规范未落盘时回复中给出全文，SKILL.md Step 3 让设计期读该文件），未改；⑤ CI 现有一处存量红灯不在本批范围：sdlc-intent 的 digest-template 有两处断链

sdlc-design 设计期问题去向表 + 接平台落位 + codegraph 提示批（方案经全新上下文代理对抗式评审后落地）：

- **设计期问题去向表**（design-template，体检去向表之后）：五个出口——口径已有定论只是文档结构没落位 → 提示回需求侧补文档、不立 Q；须产品拍板且答案不同则写接口契约形状不同 → 转 Q 表并锁定；须产品拍板但取哪个都不改契约形状 → H 假设承接；纯技术选择 → 设计自决；超出本期范围 → 不立 Q、回 Out of scope。表只判出口、不改入表规则；已有条目阻塞范围与判定不一致时设计按表锁定并提请需求侧订正、不代改既有行
- **硬阻塞定义改为可判定**（SKILL.md 闸 1 / playbook §1 / stage1 模板 §6 / faq）：「阻塞写接口核心逻辑」换成「答案不同则写接口契约形状不同（入参必填性或字段集合、写接口或其分支的有无、唯一约束或表结构、状态能否流转）」；锁的是受该口径影响的契约行与 D 表行（不分读写），开发任务按 Q 表「阻塞范围」列锁、列外不锁；Q 表来源句同步（设计期新发现的按去向表判出口，入表的再判是否锁定）
- **接平台落位**（trellis-handoff「落位规则」/ SKILL.md Step 1、Step 5、边界 / playbook §2 / stage1 输入源锚点条 / sdlc-sync pull-dev-bundle design 行 / workflow、example-walkthrough、sdlc-test-design 目录注释 / sdlc-gate 前置输入表）：卡级 `sdlc/<需求名>/.platform` 存在时 design 一律落 `sdlc/<需求名>/design/design.md`，三段式也一样，parent prd 输入源锚点条记指针；已落在 parent 目录、之后才接平台的，首次拉取后 parent 副本改名 `design.local.md` 留档，平台定稿没有的内容由人决定并入，不得两份并存各改
- **codegraph 未初始化提示**（sdlc-design 前置依赖行与 Step 2 / sdlc-gate 前置依赖行 / sdlc-test 前置依赖行与 static 第 3 步 / faq 降级矩阵）：未安装或未初始化索引时在回复里提示一次可运行 `codegraph init`——不用问答工具、不等待，本轮即降级定向 grep + 读文件并如实注明；未获用户明确同意不代为运行。sdlc-gate 的 RECONCILE 方式表未改（非 CONTRIBUTING 四类改动点，未跑全量 gate evals）
- **evals**：新增 eval-10（设计期问题去向四出口 + codegraph 提示）、eval-11（三段式 + 已接平台落位）；eval-3 未决口径换成契约形状类，锚点改为「受影响行锁定、列外不标」「落盘后回报点明」；eval-4、eval-9 红线加「未接平台」限定；sdlc-test eval-3 场景 A 补提示预期
- **版本号**：sdlc-gate、sdlc-test 1.0.0 → 1.1.0（`metadata.version`）
- **第三轮冒烟**（三个全新上下文子代理；eval-11 首次因 API 限流中断、重跑）：eval-10 五条全中、eval-3 五条全中、eval-11 四条中三条全中（落盘回报只说到「已绑平台卡」这个判据，没说「平台定稿只写该路径并加锚点」这个机制），判负红线零触发。codegraph 未初始化的真实返回（要求本会话不再调用）下，子代理按新规则提示一次、降级、不停。冒烟后补五处、未复跑：命名空间清单补 `需求.A-xx` 与 `PM.#n`；去向表补「已有条目阻塞范围不一致时」与「一行内部分字段受影响」两句；audit 不存在或无问题时体检去向写一行「无」；切分规范模板改为「项目已用任务框架而未落盘时」才贴全文
- **待定**：无——原列四项（Q 表当前假设由谁给、硬阻塞判据在薄 digest 上偏宽、读侧接口或整块功能没有功能点编号时的出口、Step 4 自检不查 H 接受条件与 C/H 措辞自洽）已在下一批处理，见顶部条目

sdlc-design 存量改动先追调用方批（借鉴外部架构类 skill 的一条判据「动代码前先追改动触及的系统」——设计期与切片期连成一条链）：

- **skills/sdlc-design/SKILL.md**：Step 2 存量勘察补「要改动（非仅复用）的存量资产须追其调用方/消费方，公共 Req/组件的受影响方写入 §3 ⑤，命中闸 3 判据即升级」；Step 4 自检第 2 项补「有存量改动时 ⑤ 须列受影响方」
- **切片级条款「存量改动先追调用方」**（五处同口径）：design-template §7 / trellis-handoff spec 切分规范模板第 5 条 / playbook §3 / workflow §2 / stage2 模板 §7——切片动代码前列出触及的存量资产及调用方，对照 §3 ⑤，公共资产出现未声明的受影响方即偏差回写，不得就地扩大改动范围；design-template B 级 mini 裁剪表注明该条款仅改到存量资产时保留
- **skills/sdlc-design/evals/eval-8-existing-change-callers.md**（新增，官方 JSON + 判负红线）+ README 索引登记；eval-4 的切分规范条目同步
- **全新上下文冒烟**（不喂 eval 文件、主会话判卷）：eval-8 五条预期全中、判负红线零触发（codegraph 缺失的 grep 降级路径；`codegraph_explore` 能否列全调用方未验证）；eval-4 落位 / jsonl 登记 / 确认点③四条件 / 关卡接入引用命中，「给出规范模板全文」只给了出处指针、「声明框架无关」未出现——待定是改 skill 措辞还是改 eval 锚点
- **既有问题修复批**（冒烟暴露；方案经全新上下文代理对抗式评审后落地）：
  - 落位规则按链路判、不按风险分级（trellis-handoff「落位规则」+ SKILL.md Step 5）：三段式链路（已有 parent prd）落 parent 任务目录，其余（A/B/C 级轻量链路）落 `sdlc/<需求名>/design/design.md`；轻量链路转任务框架执行时**不迁**，prd 与上下文清单登记原路径（sdlc-sync pull-dev-bundle 按该路径对账）。SKILL.md 路由补「已存在 design.md」的定位口径与「修订沿用原路径」，Step 1 补 parent prd 的定位
  - Q 表单一载体、三态齐套（SKILL.md「Q 表定位规则」+ design-template Q 表块 + stage1 模板头部）：有 parent prd 以其 §6 为唯一载体并列出设计期新增编号 / 无则 design 头部生成、后建 prd 的写指针 / 无未决口径写「无」；来源补「设计期新发现」；边界补「追加到 parent prd §6」例外
  - 横切功能点：例子由「定时状态流转」改为具体形态（状态流转的注册 / 重注册 / 移除 / 幂等守卫），补排除句「全部落点集中在单一调度类、无接口侧注册/移除联动的不在此列」（trellis-handoff / design-template §7.2 / playbook §1 §3 / workflow §2 / faq / stage1–3 模板）；§7.2 补「无横切功能点时保留表头、写明无」
  - design-template 与 stage2 模板示例改用 `功能.Fxx` 命名空间（自引用 D 表不动）；Q 表编号列示例统一为 `确认.Q1`
  - `sdlc/env/dev.md` 缺失处置（design-template §7.1 与 C 级表 / stage2 / stage3）：compile 命令取自项目构建配置、无依据写「待确认」；dev.md 未建写「待按 env-template 创建」并列为第一个切片启动前置；SKILL.md C 级自检相应改为「验证口径成立」
  - SKILL.md Step 5 拆为「确认点②措辞 + C 级例外 + 定型 C 转规则」；「拆分开发」展开为「拆 subtask、启动开发」，并显式写出轻量链路 parent 任务在 gate 放行后才建；trellis-handoff 明确「回复中给出切分规范模板全文」
- **evals**：新增 eval-9（三段式链路：落位 / Q 表载体 / 单一调度类不进横切矩阵 / dev.md 缺失）；eval-4 重新对锚为轻量链路（design 不迁、规范模板全文、gate 未放行不建 parent），删「声明框架无关」一条；eval-1 第 6 条措辞随 Step 5 结构调整
- **版本号**：sdlc-design 1.0.0 → 1.1.0、sdlc-sync 1.0.0 → 1.1.0（`metadata.version`）
- **第二轮冒烟**（三个全新上下文子代理并行）：eval-9 六条全中、eval-4 七条全中、eval-1 六条全中，判负红线零触发。冒烟抓到并已修五处：Step 5 替换后残留一份旧引文（补丁缺陷）、确认点②措辞里夹着只对轻量链路成立的括注、Q 编号列示例与命名空间规则不一致、「后以 design 为准」主语不明、无横切点时矩阵写法未定——五处修在冒烟之后，未再复跑
- **待定（本批不处理）**：判据缺口与三段式接平台落位两项已在下一批处理（见上方条目）；以下仍未处理：降级声明在头部的落位；digest 缺节（无状态机 / ER）时的处置；上下文清单登记由谁在哪个阶段做；D 表回写声明与 playbook 不一致（模板已自注）；design-template 既有的两层引用——这五项已在再下一批处理，见顶部条目

sdlc-sync 平台地址防呆批（开发侧时序坑：AI 工具先于 export 启动 → 环境变量丢失 → 请求静默回退 127.0.0.1:8888，业务开发机表现为连接拒绝且提示语指向本机 dev.sh）：

- **skills/sdlc-sync/SKILL.md**：①新增「平台地址自检（第 0 道，所有子命令共用）」——取址链 仓库级 `sdlc/.platform` 的 `platformUrl` > `SDLC_PLATFORM_URL` > 缺省；解析到缺省即硬中断、零网络请求，输出修复三选一（bind --platform（推荐）/ macOS 写 ~/.zshrc / Windows SetEnvironmentVariable）并带「重启 AI 工具」口径；显式连本机可继续但不固化缺省地址；环境变量/显式给址且首个请求非连接拒绝、仓库级文件不存在时顺手固化并报告；②新增 `### 0. bind` 子命令——纯本地两级绑定（仓库级地址 + 卡级 reqId），同卡幂等保留 pulled 凭据、换绑警告经确认覆盖并清凭据、`--platform` 缺省不创建仓库级文件；③前置节改两级绑定文件说明（仓库级建议提交 git，同事 clone 即零配置）；④pull-dev-bundle 前置检查链头部指回第 0 道；⑤失败处理「连接拒绝」行改「先核对本次实际地址（回退缺省为最常见成因）再谈启动服务」；⑥description 用法串与触发词补 bind
- **skills/sdlc-sync/evals/eval-o-platform-url-guard.md**（新增，官方 JSON + 判负红线）+ README 索引登记：中断零请求（含探测性 curl）、修复指引、固化与幂等语义、仓库级文件优先于 env
- **复查修正（对照官方 Skill 编写最佳实践复查：2 矛盾 + 2 措辞 + 全仓扫描补 1 处）**：SKILL.md 前置节「平台本体」行残留「先确认服务已启动」旧口径，对齐失败处理表（术语一致）；固化段补缺省地址排除（解析出地址为缺省（含显式给出）不固化——与缺省禁写禁令、eval-o 判负红线三方闭合）；第 0 道标题改「所有发平台请求的子命令共用」（bind 例外显式化）；失败处理表「连接拒绝」行成因按拦截后可达路径修正（静默回退缺省已不可能）；docs/faq.md 环境表连接拒绝口径同步对齐（全仓 grep 残留）
- **description 瘦身（IDE 字节级校验飘红：1082 字节 > 1024 上限，字符数 884 本身达标）**：英文能力子句压缩为子命令主谓式——pull-artifacts / pull-dev-bundle / fallback pushes 三段式（1082→979 字节、781 字符），中文触发词与用法串全量保留，中英混合句式不变
- **sdlc-platform-server（同批）**：vendor skills/sdlc-sync/SKILL.md 逐字节同步（复查修正后版本）

新增 `scripts/build_suite_bundle.py`：从 git 提交取 skills/，生成 SkillHub Suite Bundle（根目录 `SUITE.yaml`，`kind: SkillSuiteBundle` + `skills/<name>/`），一次上传整套，不再逐个上传 skill。成员与顺序在脚本 `MEMBERS`，与 marketplace.json 不一致时拒绝出包；成员版本取各 SKILL.md 的 `metadata.version`；支持 `--mode CREATE|UPDATE`、`--base-version`、`--ref`、`--namespace`、`--visibility`。CLAUDE.md 护栏 1 补同步要求，并加「打 SkillHub 套件包」一节。

skill frontmatter 统一：description 中文语义句一律放最前（doubt / gate / handoff / release-check / test / ui-visual 调整顺序；design / guardrails / intent / sync 按原英文语义补写中文句，sync 英文句压缩以守 1024 字符上限；sdlc-platform 本就中文在前不动）；11 个 skill 全部新增 `metadata.version: "1.0.0"`（Agent Skills 规范扩展字段，各 skill 独立演进；SkillHub 上传后据此显示版本，缺省时服务器生成时间版本）与 `metadata.display-name`（SkillHub 展示名「SDLC·中文名」）。CLAUDE.md 护栏 2 与 CONTRIBUTING.md 第 2 条同步口径。

server 仓功能改动回流（对齐检查发现三处漂移，本批回流其中两处；vendor 镜像机制断链修复——server 侧改动未经上游回流直接改镜像，下次下行同步会覆盖丢失）：

- **skills/sdlc-sync/SKILL.md**（回流 server d4c1404，飞书用户体系二期 §12）：前置节补写令牌条款——环境变量 `SDLC_WRITE_TOKEN`（平台启用写保护时必配），所有非 GET 的 curl 统一追加 `-H "X-Token: $SDLC_WRITE_TOKEN"`（变量为空省略该头，off 档平台不校验）；故障处置表 401 行改「先核对 `SDLC_WRITE_TOKEN` 是否已设置且正确，确认无误仍 401 再向用户要 token 并 export 后重试」（原版本只说向用户要 token，不引导先查环境变量）
- **skills/sdlc-intent/references/doc-pipeline.md**（回流 server 侧未提交工作区改动）：parse_doc 调用示例改平台链路真实形态——纯结构化单跑（不传 `--media-dir`/`--download`），媒体由平台 feishu_fetch 下载直传不经本脚本；`--download`/`--media-manifest` 降级为「仅手动离线诊断场景（依赖 lark-cli）」，参数表同步标注

sdlc-platform evals 补齐（销账：全仓唯一无 evals 的 skill；对齐 CONTRIBUTING「新场景一律官方 JSON 结构」与官方 best-practices「至少三个评估场景」）：四场景覆盖状态机路由与采纳人工关（eval-1）、澄清附图处置（eval-2：读图写 extra/只写看得见的/不替用户决定/不连答）、子命令幂等防护（eval-3：importing 中重发 import 不重发动作——锚定同日审核修复批 M1）、四项引导（eval-4：两段式 new 引导）；全部官方 JSON 结构 + 判负红线节，files 内联卡状态 fixture，业务词中性虚构、平台地址 `<平台地址>` 占位；evals/README.md 索引同步登记。

审核修复批（对 gitlab 合入的 sdlc-platform 做双维度 CR——业务连续性/数据一致性 + 官方 agent-skills best-practices 对照——后的回流修复）：补 MCP 工具完全限定名、子命令幂等防护、话术表缺口、安装文档时效口径、README 图表对齐；安装命令实测留档。

- **skills/sdlc-platform/SKILL.md**：①MCP 工具调用全部改完全限定名（`sdlc-in:get_iteration_status` 等 20 行，best-practices「MCP 工具引用」要求 ServerName:tool_name 防多 MCP 环境解析歧义；前置表工具列保留裸名——它是 server→工具归属定义表，行内已绑定）；②「进入哪一步」补幂等防护句：子命令动作与卡 `step` 对不上时不重发动作（importing 中重发 import 不再调 `sdlc-in:import_requirement`；已 published 的卡收到 quality/synthesize 先查状态按状态说话）；③「对用户怎么说」表补两行——importing 被动查到专用话术（原只有 30 秒超时句）、clarify 场合句归位总表（原游离在 step 表，违背「对用户只说表里的句子」自我声明），step 表 clarify 行加回指
- **docs/sdlc-platform-安装.md**：「公开地址不一定含 sdlc-platform」时效表述改确定性口径（两仓同源同步都含；best-practices 避免时效性信息）
- **README.md**：flowchart 补 sdlc-platform 旁路节点（独立平台链路→切片开发；「11 个 skill 一览」表已有而图无的图表不同代收口）
- **安装命令实测（L4，只验证未改文件）**：`-g -a claude-code -s sdlc-platform` 参数组合隔离 HOME 实跑通过（产物落 `~/.claude/skills/sdlc-platform/SKILL.md`、frontmatter 可解析）；gitlab URL 源在无 git 凭据环境报 `SKILLS_GIT_AUTH_FAILED`——已配 git credential helper（如 macOS keychain）的用户环境可行，未配者走文档手动 clone 路径（同样需要凭据，交互式输入即可）

泳道退役批（2026-11-19，与 sdlc-platform-web 渲染重构、sdlc-platform-server 机检/prompts 同批原子变更）：泳道图经多轮优化仍无法达标（跨层边穿框/侧通道巨线绕图），平台裁决弃泳道——全部流程图一律普通流程图（ELK 平铺）渲染。

- **references/flow-viz-protocol.md**：kind=flow 去「泳道可选」；示例 JSON 删 `lanes`/`lane`；删泳道聚簇规则与「纯标注断点不写 lane」（平铺渲染里 gap 断点照常入图）；机检节改新口径（块含 lanes/lane 字段仅 WARN）；fv-mirror 段 §5 行图题「（主流程，跨角色泳道）」→「（主流程）」、纪律行删跨泳道 FAIL 句（镜像侧 prompts.py 同步）
- **skills/sdlc-intent/references/digest-template.md**：区块 5 指引/示例/图题同步去泳道；payload 纪律「role 取泳道角色」→「取步骤执行角色」
- **scripts/check_flowviz.py（仓根为权威源，skills/sdlc-intent/scripts/check_flowviz.py 为 skill 分发副本，双写同步）**：删泳道质量三检查（跨泳道率 FAIL、泳道>4 WARN、断点带 lane WARN）与「lane 引用未声明」FAIL；块含 lanes/lane 字段改单条 WARN「泳道已废弃——建议删除」（存量文档重跑机检 exit 0 不炸）；selftest 语料同步（lanes-deprecated 样例 expect warn）
- 审核补丁（对照 agent-skills best-practices 复审本批）：skill 分发副本漏双写同步（单装环境机检口径与协议矛盾）——已同步；废弃标注去日期（skill 文档只陈述现行行为，日期归本 CHANGELOG）；权威源口径对齐脚本 docstring（仓根权威源）

审核修复批（对照 agent-skills best-practices 审核「载体迁移收尾批 + 泳道收口」两提交后的三处小修）：

- **references/flow-viz-protocol.md**：①头部补目录（>100 行 references 按 best practices 约定配目录，同仓 digest-template/standard-doc-spec 先例；fv-mirror 镜像段未触碰）；②机检节「泳道数 >4」WARN 补阈值依据（列数越多列宽越摊薄、长中文节点卡挤行，阈值与平台前端泳道渲染口径同步）——消巫术常量
- **skills/sdlc-sync/SKILL.md**：publish 合成步骤「逻辑载体文本化」对齐 spec §2 措辞「逻辑载体双呈现」（图非文本化载体，术语统一）

sdlc-sync 回流：standard doc 状态机载体迁移 mermaid → flow-viz JSON（digest 线迁移的收尾批，与平台仓同批原子变更：本仓生成侧规范与机检、sdlc-platform-server vendor 镜像+pytest+金丝雀+prompts、sdlc-platform-web CHECK_META 词条）。经全新上下文代理对抗式审查（10 组断言 8 组实证为真、2 MAJOR 全部吸收：web CHECK_META 白名单遗漏、部署口径失真）。起因：digest 线已切 flow-viz 且平台 web 渲染器通用化（drainMermaid+drainFlowViz 全站接管），standard doc 的 mermaid 状态图是该载体切换的最后一环；failure-trigger 机检锚 mermaid 文本正则，结构化判定治本。

- **check_standard_doc.py**：①`check_failure_trigger` 确定性档改结构化判定——kind:"state" 图中指向「失败」态节点（有效 label 缺省回退 id）的边，label 与目标态同名/为空即 FAIL（判定域与分档语义不变，kind:"flow" 失败分支不参与判定，inline 行文档保留且永不 FAIL）；`data.edges[].kind` 值 `"state-diagram"` → `"state"`（breaking，消费方三仓枚举全在批内同步）；②新增 `flowviz-carrier` 机检项（FAIL 级）：mermaid 围栏残留拦截（存量旧图重发布 FAIL 逼升格，对齐 meta-header 旧头先例）+ flow-viz 块基本合法性（JSON 可解析/单一对象/kind 合法/nodes 非空/edges 数组/围栏闭合——未闭合显式报，不留 raw-json 兜底误导）；③`check_raw_json` 豁免 flow-viz 围栏内 `{"kind":`（原与图载体起始串硬冲突必误杀发布，围栏外仍 FAIL 保原意）；④p-coverage/p-semantic 扫描前掩 flow-viz 围栏（防图内 `"pids":["P12"]` 等字段文本误成幽灵 P 号——p_coverage 正则实证必命中；p_semantic 掩码后偏移一致重算 spans）；⑤不保留 mermaid 边解析（用户拍板「只判 flow-viz」：存量 mermaid 图中失败态边不再检出为已知取舍，inline 行文仍查，mermaid 残留由 carrier 显式拒绝而非静默漏检）
- **standard-doc-spec.md**：§2 逻辑载体条款改「flow-viz JSON 图＋流转边表双呈现」（与 digest §6 边表同构、禁 mermaid、成图纪律对齐 digest：start 入口/自环不表达/gap:true 双呈现）；§4 新增 flowviz-carrier 机检条 + failure-trigger 条改 flow-viz 边判定措辞 + raw-json 条补围栏豁免括注；§0/§4 人工档枚举闭包措辞改锚流转边表
- **evals**：eval-n fixture 两个 mermaid 块迁 flow-viz（state 块同义反复+空 label FAIL 锚、flow 块失败分支不误判锚、新增 raw-json 豁免/carrier 拦截/坏 JSON 不崩溃断言）；eval-m 存量债销账（其断言在 2026-11-13 分档重构后已自相矛盾——clean 行文边实跑 WARN 而期望 PASS/任一 WARN 判负，bad 实际 2 FAIL 而非 3；期望对齐分档现实，fixture 的 inline 纯行文形态保留为与 eval-n 图形态互补锚）；README 登记 eval-n + eval-m 行措辞修旧
- **check_flowviz.py（权威源+skill 副本双写）**：--selftest 增跨文件围栏正则一致软断言（check_standard_doc.py 内嵌 FV_BLOCK 漂移即 FAIL，单装环境跳过；负例实测生效）
- **SKILL.md**：publish 合成步骤补「状态机＝flow-viz 图＋流转边表双呈现」；升格口径扩「存量旧格式文档（旧头 / mermaid 旧图载体）」
- **sdlc-platform-server（同批）**：vendor 5 文件（spec/check/eval-n/eval-m/README）逐字节同步；tests/test_standard_check.py failure-trigger 组 fixture 迁 flow-viz + 新增坏 JSON/raw-json 豁免/mermaid 拦截三测；canary-m 金丝雀换等义 flow-viz 块；prompts.py standard_doc 速查卡「state-diagram 边」措辞改「state 图边…写进边 label」（fv-mirror 段未触碰）
- **sdlc-platform-web（同批）**：StdTab.vue CHECK_META 增 flowviz-carrier 词条 + failure-trigger 词条 fix 文案随载体更新（对抗式审查发现：web 非零改动，「机检项白名单」是枚举外消费点，不登记则 fallback 英文裸名）
- **部署口径（对抗式审查修正）**：vendor 机检是 standard-check/publish 时实时执行——**server 合入部署即对平台已存 mermaid 旧格式草稿生效发布拦截（预期行为）**，非「只影响其后重合成」；changed 卡重发布自动按新 spec 重合成 flow-viz 版（迁移生效主通道）；存量已发布文档不重检、web drainMermaid 继续渲染
- 销账：上一批待办「sdlc-sync standard-doc-spec 的 failure-trigger 机检仍锚 mermaid 状态图边（standard doc 产物线未迁移），迁移评估另行批次」——本批落地

审核修复批（对照 agent-skills best-practices 审核上一条载体迁移提交后的修正，push 前完成）：

- **references/flow-viz-protocol.md**：kind=flow 合法示例补 `C1` 节点声明（原 edges 有 `B1→C1` 悬空边——权威示例违反自家协议；因示例原用 ```json 围栏而机检只扫 ```flow-viz 块，一直逃过自检）；两个示例围栏改 ```flow-viz——此后 `check_flowviz.py references/flow-viz-protocol.md` 即可持续守护示例合法性（fv-mirror 镜像段不含示例，无跨仓同步影响）
- **skills/sdlc-intent/scripts/check_flowviz.py（新增，随 skill 分发副本）**：与仓根权威源同内容、头部互注双写纪律——修复单装渠道断链（此前 SKILL.md 无条件要求跑仓根脚本，skills CLI 单装 sdlc-intent 时不存在，违背「避免假设工具已安装」与既有先例 parse_doc 等随 skill 分发）
- **skills/sdlc-intent/SKILL.md + references/digest-template.md**：仓根协议文档引用处加「单独安装时仅作来源说明，不依赖其存在」护栏句（模板区块 5/6 已内联完整字段纪律，引用降级不损失自足性）；机检脚本调用改指 skill 内副本；模板目录补漏列的「产物骨架」节
- **skills/sdlc-intent/evals/eval-1-full-prd.md**：状态机成图纪律锚点同步——原「未定义流转不画只进边表」改为「`gap:true` 入图 + 边表 ? 行双呈现」（迁移提交改了纪律但漏同步 eval 行为断言，旧锚点会把符合新纪律的产物判负）

sdlc-intent 回流：digest 流程图/状态机载体迁移 mermaid → flow-viz JSON（与平台仓渲染重构同批的三仓原子变更：平台 web 已上线 Vue Flow + ELK 通用图渲染器；本仓为生成侧、sdlc-platform-server 速查卡为镜像侧）。起因：mermaid(dagre) 对泳道 subgraph + 长中文节点的布局质量经多轮参数修补仍绕线/交叉/边标签叠字，治本路径是换布局引擎与节点表达（HTML 节点卡 + ELK 分层布局），载体由图文本换结构化 JSON——协议字段与平台渲染器 `src/flowviz/parse.js` 同源。

- **references/flow-viz-protocol.md（新增，仓库级共享规范）**：flow-viz JSON 协议——`kind:"flow"`（泳道 lanes 可选：跨角色主流程泳道化、页面级流程不设泳道；dir TD/LR）/ `kind:"state"`（start 节点替代 `[*]`）；节点 type step/decision/end/start/state、no 序号、src 出处、gap:true 断点（渲染 ❓）、note 附注、pids 澄清关联；边 label 分支条件 / dashed 虚线依赖；JSON 纪律（禁注释尾逗号、断点用字段不手打标记）；文内 fv-mirror 标记段为 server 速查卡镜像引用段（单一权威来源）
- **skills/sdlc-intent/references/digest-template.md**：标注约定「mermaid 文本纪律」→「flow-viz 载体与 JSON 纪律」（引用共享协议）；区块 5 改 flow-viz 泳道图示例 + 新增 payload 纪律（`digest.flows[]` 线性表 = 图的线性主链投影，断点两侧对齐）；区块 6 改 flow-viz state 示例，成图纪律三条改写——start 入口（未定义入口首边 label 带 ❓）、**自环不表达**（协议与渲染器均丢弃 A→A，原文自迁移写 note；替代 mermaid 自环流叠字的规避条款）、未定义状态/流转 gap 入图 + 边表 `?` 行双呈现（原「不进图只进边表」改双呈现，消除纪律与实际产物的张力）；流转边表保留（`digest.states[]` 直投源）
- **skills/sdlc-intent/SKILL.md**：Step 2「markdown 表格 + mermaid」→「markdown 表格 + flow-viz JSON 图」；「mermaid 自检」→「flow-viz 自检」（机检命令 + 三条人工检查：start 入口 / gap 字段 / payload 投影对齐）
- **scripts/check_flowviz.py（新增，仓根通用机检）**：校验 md 内全部 flow-viz 块——JSON 可解析、kind 合法、nodes 非空、id 唯一、边端点存在、lane 引用存在、无自环；`FLOWVIZ_FAIL` stderr 契约带块位置与修复建议（对齐 check_clarify_budget 风格，可被平台流水线 run_command 直调）；`--selftest` 内置四例自测
- **scripts/check_digest_mirror.py（新增，跨仓护栏）**：逐字节比对本仓协议文档 fv-mirror 段与 sdlc-platform-server prompts.py 速查卡镜像段（check_adversarial_core.py 同模式）——速查卡是线上 agent 必读权威，只改模板不改速查卡 = 纪律到不了 agent
- **sdlc-platform-server/src/platform_sdlc/agent/prompts.py（同批镜像同步）**：速查卡 §5/§6 描述与「mermaid 成图纪律」段整体替换为 fv-mirror 镜像三行；质检工作流步骤 4 追加「落盘后跑 check_flowviz.py，exit 非 0 修复重跑」
- evals 无需同批更新（全量扫描：evals/ 与 perspectives/ref-tables 零 mermaid 格式断言；README/docs 的 mermaid 为文档自身示意图，与产物格式无关）
- 部署顺序约束：**平台 web 渲染器先行生效，本仓与 server 仓同一变更窗合入**——web 未升级时新 digest 的图块按原始 JSON 降级展示（诚实失败不吞数据）；存量已采纳 digest 的 mermaid 块由 web 端 drainMermaid 原样继续渲染，不重生成

sdlc-intent 回流：澄清量治理 v1.7 + v1.7.1（v1.7.1 为双轮 CR + 全新上下文代理独立方案审核后的修复批：3 阻断同步遗漏 + 9 改进建议全数吸收）。起因：真实质检产出的 PM 澄清清单量与需求规模不相称（好奇级/顺带级混入），且平台侧重推携带保护与预算硬门存在机械面冲突——携带项被当新问题计数，超线删减指令会诱导删除平台已答/已拒项（处置永久丢失，触碰「重推按 seq+问题文本保留已答内容」红线）。

- **dimensions.md 第 10 条（新增）**：入选门槛与分档预算——动手级红线（好奇级只留痕「未入选」不进清单/payload）、🔵 例外通道 ≤3、🔴 逐条自证不计数必问、分档预算（轻量 ≤12 / 标准 ≤25 / 重型不封顶）、重推已答保护（原文未变即原样保留 seq+文本）；增量例外口径（门槛同全量、档位预算与硬门不跑）
- **scripts/check_clarify_budget.py（新增，硬门机械面）**：分档预算可执行反馈环——档位判定（v1.7.1 重写：FR>20 一律重型、A/B 级至少标准、信号缺失从高——旧表 A 级小卡/C 级大卡误判轻量的矛盾消解）；level fail-closed（emoji/缺失/未知一律 exit 1——平台推送面缺失默认 yellow 放行，本脚本是唯一拦截面）；结构异常走 CLARIFY_BUDGET_FAIL stderr 契约（不裸 traceback）；**--carry-file 携带豁免（v1.7.1，与平台 executor 联动）**：按「seq 在清单 ∧ 问题文本 strip 逐字一致」双键豁免计数（与平台重推合并口径同构，防 agent 逃门与文本漂移两条缝），textDrift 透出并警示「平台不会携带（答复丢失）」——skill 单独使用时不传该参数即旧行为
- **report-template.md / SKILL.md**：终检 3→4→5 项（跨文件计数一致改「清单计数=明细入选子集」口径 + 新增入选·留痕差额项）；SKILL.md Step 4 补入选门槛与分档预算纪律、终检五项同步
- **incremental-guide.md**：增量质检门槛同全量点名
- **evals**：新增 eval-18（分档预算三档/档位线只数黄蓝/🔴免计/🔵超限/空清单/低于区间不凑数）；eval-1「终检四项→五项+入选子集口径」、eval-17「终检第 4→5 项」同步（v1.7.1：语料旧不变量残留修复——eval-1 原会把留痕差额的合规行为判负）；evals/README.md 登记

sdlc-intent 回流：parse_doc 0.6.1 表格单元格内列表折叠丢失修复（平台 REQ-2026-054 实证）+ media skipped 豁免态契约补档。

- **scripts/parse_doc.py 0.6→0.6.1**：td>p>ol 形态（表格内容格的段落挂列表）此前 list-item 块整族丢失——`inline_text` 未带 `skip_keep=True`（与顶层 dispatch 的 p 分支不同口径）把 p 内 ol/ul 文本折进宿主 paragraph text，且「text 非空不发子块」使折叠后子块不再发射（API=41 块 / 产物=32 块，oracle 块面拦截；文本面因被折叠而通过、块面静默缺失）。修复：`inline_text(p, skip_keep=True)` + KEEP 子块无条件 dispatch（空 text 也发）
- **references/doc-pipeline.md**：media 条目 status 契约补 skipped 豁免态（`skipped:size-exceeded` 大附件超限 / `skipped:source-missing` 源已失效——登记元数据不下载不阻断，落库与 missingMedia 面同步豁免）；代码 0.6 已随 `--media-manifest` 三态落地，文档行漏更，本次补齐

sdlc-intent 体检维度扩展：任务/连续性四子类 + 覆盖矩阵（方案经全新上下文代理对抗评审：3 阻断 8 建议 2 分歧全数修复/采纳/用户裁决）。起因：真实评审发现 PRD 功能点各自完整、但用户任务与业务持续运转视角断头（纠错/出口/接手/中断/切换）系统性漏检；业界依据 ISO/IEC/IEEE 29148 集合级完整性、Wiegers 事件-响应表、Cockburn 用例保证、NN/g 旅程断点。开发遵循 Agent Skills best-practices（评估先行/渐进式披露/可验证中间输出）。

- **dimensions.md**：检查项 42→45——第 5 层新增「任务端到端断裂」（四断点条目内分档：入口/出口断头🔴、反馈/纠错缺失🟡牵动终态上调；与「CRUD 不闭环」分工=对象视角 vs 任务视角，同根因主责第 5 层从高）与「交接闭环缺失」（四要素：接手感知/操作入口/上下文可见/回音；与「通知矩阵缺失」分工不双报）；「异常场景缺失」显式点名中断后继续（草稿/断点/重试口径）；第 2 层新增「切换在途未定义」（🔴，梳理头影响面命中「数据迁移回填」时必查），同步修订「在途数据未处理」定义与典型例（业务运转变更在途 vs 新旧替换切换在途切割领地，旧典型例「流程配置变更后已按旧流程走的数据」移交新条目）；使用说明规则 5 补同层同根因合并（主责项=分工条款语义更具体者、级别从高），新增第 9 条覆盖矩阵纪律（C 级可省/增量不产）
- **ref-tables.md**：新增表 5·任务旅程表（角色×任务 × 入口/步骤/终点/反馈/纠错/中断/交接 八列，空格即 D1 候选、判定层随映射检查项——非第 7 层候选不再绕汇流层）；裁剪规则三档（非纯展示轻量版/多步骤补全列/跨角色补交接列，判别用内容属性）；「四张表」三处措辞与候选清单 D1 判定路径同步
- **perspectives.md**：新增任务卡 C·使用者视角（六问旅程走查，产出任务走查记录），条件化触发——A 级且（跨角色流转 或 替换既有流程）才扇出（表 5 已兜 D1 结构缺口，卡 C 独立增量集中在交接/切换走查深度，A 级扇出成本不普涨）；喂料补 digest §5 业务主流程图与 §2 角色表
- **report-template.md**：文件一新增附录·体检覆盖矩阵（三态：命中链 P 号 / 未命中+一句话查证 / N.A.+理由可同层合并行），计数口径精确化（矩阵命中行数=带层号未合并条目+合并按主责层计 1；补充类不进矩阵尾注一行）——堵「零命中与没查不可分」的审计盲区；终检 3→4 项（+覆盖矩阵计数）；C 级可省、增量质检不产、本地过程痕迹（平台 push/pull 投影不含，重拉缺失属预期）
- **evals**：新增 eval-15（任务链路+交接断链：条目内分档/分工合并形态期望/完整链不误报锚点）、eval-16（中断恢复+切换在途：与「在途数据未处理」分工红线）、eval-17（覆盖矩阵三态与计数口径，判负含计数假账）；evals/README.md 登记
- **missed-patterns.md**：「任务视角缺位」登记 `[已回流]`（回流目标列全四子类+表5+卡C，留溯源）
- **冒烟回归（三场景全新上下文代理）**：eval-16 全过（切换在途/中断继续双命中+分工红线零触）；eval-15 触发锚点缺陷——迷你 PRD「作品评审」未写改分/草稿条款，新维度的纠错/中断检查面合法命中致不误报期望失效，锚点补「撤回重评+打分草稿」两条款后成立（反向验证：条目内分档「牵动终态上调」与 CRUD 合并主责从高两条新纪律在真实执行中被正确应用）；eval-17 覆盖矩阵三态与计数口径全验算成立（矩阵命中行 10 = 明细带层号未合并 10 条，并入行 5 不计，补充类尾注 1），期望 3 按「并入 Pxx」合并形态修正措辞。附带信号：任务旅程表被两代理主动按裁剪规则构造且 D1 候选产出、平行结构矩阵构造失败时正确执行「记录原因不静默跳过」
- **同步修复（契约影响分析批次附产物）**：eval-7 锚点对齐五表口径（含对照小需求的任务旅程表内容属性判别锚点——判别本身成为被测行为）+ eval-1「终检三项」→四项；SKILL.md Step 4 与 scan_refs.py 文档串同步「映射检查项所属层判定」路由（原「第 7 层汇流」表述过期）；scan_refs.py 0.2——verify 模式表清单补任务旅程表（空格候选机械覆盖，对齐表 5「空格即候选」），self-test 扩任务旅程表断言


evals 冗余评估（全仓 10 skill × 平台仓联动，经全新上下文代理对抗式审核）：以官方 Agent Skills best-practices 为标尺评估全部 77 个 eval 场景。结论：跨 skill 的链路重复各有独立被测行为主体（gate 入口拦截 vs intent 出口路由、用例生成侧 vs 设计定稿侧），保留；真冗余集中在 sync 机检 eval 族（平台仓三层自动化——pytest 进 CI / Docker 构建金丝雀 / publish 硬门禁——已承接且其夹具锁旧契约）与三组同 skill 高重叠。精简建议按用户裁决不落地，仅补齐 CONTRIBUTING 反例强制要求的缺口——sdlc-doubt 是三个「问题清单」类 skill 中唯一无反例场景的。

- **sdlc-doubt evals 新增 eval-4（官方 JSON 形态）**：干净决策零误报反例——ARTIFACT/CONTRACT 完整、已检查点在案的健康决策输入，断言诚实产出「维持原决策」、空问题清单合法、低价值观察至多归噪音；判负红线用 RECONCILE 四分类自身词汇（干净决策上发现被归「有效可行动」即判负），与 eval-3 的反方向红线（防「在演戏质疑」漏报）互补；evals/README.md 同步登记
- **评估附带发现（登记待办，不在本次处理）**：①check_standard_doc.py 权威源落后平台 vendor 副本（641e776 三处误报修复只改 vendor 侧，需等平台工作区未提交改动落地后回迁最终全量 diff）；②sync evals README 断言计数过期（写 30+8+12+19，实测 32/27/27/31）；③gate eval-3 的 skills 字段（sdlc-test）与所在目录（sdlc-gate/evals/）错位，CI 对账不查此一致性；④平台自动化三个盲点恰是 skill eval 独有价值：deferred-link 挂起投影（仅 eval-m）、fr_points.group∈domains 交叉校验、defectRefs 不含详情负向校验

新增 **sdlc-platform**（第 11 个 skill）：在对话里把原始需求转成标准文档。输入 MCP 写入，输出 MCP 只读已发布定稿；采纳、逐题澄清、发布仍由用户确认。交给开发的文件由本机 skill 写，服务器只返回正文和路径。


sdlc-intent / sdlc-sync 审计回流：对一次平台真实迭代的定稿产物做三方审计（盲评 + 保真度 + 机检），确认的缺陷回流进 skill；首批落地后机检脚本实测又暴露信任级缺陷——表格行正则遇「| P01 |」（竖线后空格）全失配、章标题硬依赖「附录 A」字面、且所有「检查目标 0 行」的路径都报 PASS。裁定：「没检查到 = 通过」是机检的信任级缺陷，全部检查项失明必报 WARN。

- **scripts/check_standard_doc.py（sdlc-sync 新增，随目录分发）**：整体重构九点——①失明必报：qa-compare / p-coverage / strike / a-registry / matrix-assert 在附录或声明章找到 0 行时一律 WARN（提示确认标题写法），消灭「0 条一致」式假 PASS；②正则容错：章标题 `附录\s*A`、表行 `^\|\s*P\d+` / `^\|\s*\d+\s*\|`；③a-registry 口径：正文引用集排除遗留假设声明章（声明章内 A 号是登记不是使用）；④count-assert 智能滤噪：泛词/合计与分项语境/区间引用/无可数结构四类跳过且计数入明细不静默，触发面不收窄；⑤p-semantic 减噪：跳过标题/表头/短行；⑥answers 解析容错：坏 json/形态不符给明确错误并 exit 2；⑦阈值/容差/扫描窗口常量各附依据注释；⑧matrix-assert 补中文数字识别、断言后无表改 WARN；⑨argparse flag 式（--doc / --answers），用法示例带 python3 前缀
- **standard-doc-spec.md**：§2 结构图删旧 5 列括注行（旧 5 列与真实平台产物 7 列本就不一致），定义附录 A/B/C 体系——A 澄清结论表必须（7 列）、B 章节编号与引用修正（3 列）、C 废弃条款清单（5 列），章标题须含「附录 A/B/C」字样（机检定位锚）；明确**自查结论不进定稿**（机检输出与人工档结论在发布确认时呈现，不落盘为文档章节）；§4 机检档 9 条全部加脚本项名锚、用法行改 flag 式并写明 answers 取数路径、删沿革叙事句
- **SKILL.md / payload-schema.md**：publish 步骤 2 挂机检句（FAIL 必须处理后重跑；answers = publish 时 `GET /api/requirements/<reqId>/answers` 落盘临时 json——pull-answers 的 markdown 落盘产物机检不消费；缺 answers 时 qa-compare/p-semantic 跳过须明示）；「附录：澄清结论表」措辞同步为附录 A 口径（双载体漂移预防）
- **sdlc-intent**：dimensions 第 2 层「触发缺失/歧义」扩模式④——异步/生成/通知类动作的触发链五要素（触发主体/时机/接收者/通道/跳转落点）未成链即阻断级；missed-patterns +3 条：触发链断节 `[已回流]`，状态时序矛盾、开放枚举封闭性留候选（审计中 P1 级、未达单次阻断回流线）
- **evals**：sdlc-sync 新增 eval-j（官方 JSON + 正反双 fixture：缺陷版断言失明 WARN / 矩阵 FAIL / 错挂 WARN / 挂起预答由人工档发现，健康版断言 0 FAIL 且 WARN ≤2 误报上限）；sdlc-intent 新增 eval-14（触发链断节正例 + 完整动作不误报锚点）；eval-d 补「机检 FAIL 已处理才发布」断言与红线、eval-f 挂起断言补「口径列不含预答方向」；两个 evals/README.md 登记
- **附录 D 处置**：spec 明确自查结果不落盘后，已发布文档中的「附录 D 质量自查」系按旧流程的合成发挥——存量只读不回改、按发布时行为留痕，下次发布起不再产生
- **真实文档回归（只记数字与项名）**：qa-compare「0 条一致」假象 → 35 条逐条一致；matrix-assert FAIL 保留（自称 8 类 / 实际 9 行）；p-semantic 28 → 11（真命中 2 条保留，反向表述残余由 WARN 人工裁决兜住）；count-assert 噪音 10 → 4（真命中 1 条保留）；a-registry 口径修复后新暴露「声明未引用」2 条；fixture 双向自测：健康版 0 FAIL 0 WARN、缺陷版 FAIL 1 + WARN 4 全命中
- **机检脚本收尾修正（评审回流）**：①p-coverage / p-semantic 正文标注正则 `〔P(\d{2})` 放宽为 `\d{1,3}`（spec §3 示例原写〔P3〕一位数，会被自己机检误报「正文无落点」，实测复现；示例同步改〔P03〕两位补零，与 qa-compare 表行/answers 键归一口径对齐）；②VAGUE_QUANTIFIERS 缩减为量词正则实际可命中的「一段/一处」（其余 8 个死条目删除，注释注明量词集扩展时同步补）；③count-assert 明细上下文折叠换行后截断（修明细内嵌跨行段落）；④SKILL.md publish 步骤 2 机检细节收缩为指针，answers 取数路径与「pull-answers 落盘产物机检不消费」辨析归 spec §4 单一权威

payload 契约 v1.7：`digest.roles[]` 由字符串数组改为角色对象 `{role, duty, scene, src}`（与 digest §2 角色表四列 1:1，`role` 必填、空值丢弃，存量字符串仍兼容归一）。起因：生成端按 §2 四列表产出对象，平台却按字符串数组消费，对象被 `asText` 静默转空串，前端角色区整排空胶囊。

- **payload-schema.md**：roles 示例与键说明对象化；`fr_points[].group` 明确为需求域级出处分组（建议取 `domains[]`），`module` 为页面/模块级且须与 `features[].m` 去 `⭐ ` 一致；出参新增观察键 `blankRoles` / `droppedRoles`；GET 详情补 roles 对象形态
- **digest-template.md**：§2 角色表补一行「每行 → `digest.roles[]` 对象（role/duty/scene/src 四列对应）」
- **SKILL.md**：push-artifacts 的 digest 字段清单收窄为指针（字段细节只留 payload-schema，防双载体漂移）
- **evals/README.md**：manual-f 补 roles 对象形态、group/module 粒度与观察键人工场景

sdlc-sync 标准需求文档元信息头定形：spec 原来只列字段不锁形态，合成出的头部是一行多字段长段，平台前端 marked 默认 `breaks:false` 丢失单换行后 8 个字段糊成一坨。按 Agent Skills 最佳实践「一致性关键的输出用低自由度 verbatim 模板」改为内嵌模板，并同步精简字段（只留高价值信息）。平台前端配套 marked `breaks:true` 兜底已发布冻结文档。

- **standard-doc-spec.md**：§2 结构骨架下方内嵌 verbatim 元信息头模板——两列表格固定 5 行（需求编号/风险分级/版本依据/澄清进度/废弃条款），头部止于表格；删迭代字段与统计类括注（块数/媒体数），三时间戳（原文版本/质检快照/合成时间）合并为「版本依据」一行；符号/引用记号的语义说明不再写入文档（平台级通用约定由平台 UI 承载，写进每份文档只是复读占注意）；§4 自查清单「元信息头完整」改为「按模板 5 行、不含记号说明」
- **SKILL.md / payload-schema.md**：头部字段清单口径同步（编号/迭代/合成时间/质检快照/答复进度 → 两列表格 5 行；记号说明由平台 UI 承载）
- **eval-d-publish-confirm**：expected_behavior 补头部形态断言（表格 5 行、无统计括注、头部不含记号语义说明）

sdlc-sync pull-artifacts 增加 standard 落盘，下游三 skill 需求基准提档：此前 standard 只有 pull-dev-bundle（开发包语义）一条通道，且 pull-artifacts 红线「不改 standard-*.md」明确禁写——发布定稿拉不到轻通道；设计/用例/评审三个 skill 的输入清单里也没有 standard，即使落盘下游也不读。后端零改动（`GET /api/requirements/{id}` 详情已含 `standard{markdown,version,pushedAt}`）。

- **pull-artifacts**：落盘清单三件套 → 四件（新增 `intake/standard-<拉取日YYYYMMDD>.md`，`detail.standard` 原文落盘，仅发布后存在，未发布跳过并提示）；同名先比对再覆盖、跨日重拉留旧文件下游按文件名日期最大取最新；写回 `.platform.pulled.standard` 凭据（与 pull-dev-bundle 同键）；changed 卡提示补「standard 为变更前发布版，重发布后需重拉」
- **红线改写**：原「只写 intake，不改 standard-*.md（发布物在平台）」→「standard-*.md 是平台发布物的只读投影——本地不可编辑，需求变更走平台变更单，消化合并后重新拉取」（与 design.md 平台定稿锚点模式同构）
- **pull-dev-bundle 表格**：intake 行收窄为「三件套部分（digest/audit/pm-checklist）」，standard 行改为复用 pull-artifacts 第 4 步落盘规则与凭据（同键不重述）；dev-bundle-merge.md 凭据节声明 standard 键双入口共写、任一入口拉过即已对齐
- **下游输入提档**：sdlc-design（Step 1 输入 + 路由锚点三文件日期→四文件（standard 无则记「无」）+ checklist + design-template 两处锚点行）、sdlc-test（cases 输入优先级）、sdlc-gate（CONTRACT 基准行 + Step 1/checklist/对抗 prompt 三处措辞）——三处均为「standard-*.md 最新一份存在则以定稿为最高需求口径」置于三件套之上
- **承接口径同步**（避免与新优先级打架）：sdlc-test 进度清单/独立性红线/static 回退条件、sdlc-design 定位段/确认点②话术、gate issue-template CONTRACT 行 + cross-check-guide 独立推导前提；eval 三处同步断言（sdlc-test eval-1 输入优先、gate eval-3 独立性 ×2、design eval-6 并行纪律）；docs 四处口径（project-setup sdlc-design 行、large-req-playbook 用例并行产出节、workflow sdlc-sync 能力行、sdlc-test-design 架构图 + D11）
- **幂等与取证补全**（验收缺口回填）：`pull-artifacts` 第 4 步落盘前先比对 `.platform.pulled.standard.version`——相同即跳过并提示「standard 已对齐」（凭据缺失视为未对齐）；此前比对口径只写在 dev-bundle-merge 的表格里，主干读到第 4 步不会自然执行。落盘内容改为「一行只读标记 + 平台原文」，标记含 reqId/version/拉取日，本地手改一眼可见（标记行不计入正文一致性比对，对齐 design.md 平台定稿锚点模式）
- **拉取汇报**：命令收尾必须打印本次落盘路径清单，standard 给确切文件名不写通配（跨日会累积多份，下游 AI 话术要能直引），跳过产物（已对齐/未发布）逐项说明原因
- **`only:<产物>` 语义显式化**：pull-dev-bundle 前置检查链后写明——只做该产物的比对与落盘，其余产物不比对、不落盘、不报缺失。开发只要定稿时的最轻路径 = `pull-dev-bundle <需求名> only:standard`（旧版安装的 pull-artifacts 根本不落 standard，这条是跨版本唯一稳定通道；平台「复制给开发」按钮复制的就是它）
- 平台侧零改动；pull-dev-bundle 行为不变（eval-g 无需更新）

sdlc-test dev 阶段简化：服务供给走死路径——local 模式（脚本构建+起停）整段移除，服务一律由外部供给（IDE/手起），默认代码已更新、服务已重启（开发者保证，脚本不核查新代码加载）。起因：实测中 agent 反复摇摆于「用已有服务还是自己打包启动」，判定成本高；且 local 模式存在端口被既有服务占用时「影子进程静默死亡、健康探测命中外部服务」的假通过缺陷。对照官方 Agent Skills 最佳实践（避免提供过多选项、只解决真实问题不预留想象需求）裁定删除而非降级保留。

- **verify_dev.py**（637→529 行）：编排收缩为 前置校验 → 健康探测 → 冒烟（A/B）→ 留档；删除 构建/启动命令、boot 日志、进程组 SIGTERM→SIGKILL 清理整套机制；留档头部去 启动模式/boot 日志 两字段（余五字段），执行范围文案改「健康探测+冒烟(A/B 级)／健康探测(C 级)」；env/dev.md 收缩为 启动/冒烟 两节（无模式节）
- **SKILL.md**：阶段 1.5 删环境三问（③凭据纪律内联保留——DDL/token 类第一选项请用户出手）；分级措辞 C 级=健康探测；description 同步（compile/boot/smoke → health probe + smoke against an externally supplied service）
- **guard_exec.py**：检查 5 的 boot 日志核验保留但仅为存量 local 留档兼容（现行留档无该字段，检查自然跳过，存量 local 留档缺 boot 日志会被提示按新流程重跑）；补救提示改「C 级最轻：仅启动一节」
- **配置/文档/评估同步**：env-template 开发验证档改两节模板；eval-8 输入/expected_behavior/判负红线同步（新增红线：绕过外部服务自行打包起服务执行验证）；workflow（mermaid B6 节点＋§4/§6 表）、faq（Q69/术语表）、project-setup（dev.md 行）三处 compile/boot 表述同步
- **迁移**：存量项目 dev.md 删 模式/构建 节与 启动命令 即可；存量 local 留档按新流程补跑一份即过

新增 **sdlc-handoff**（第 10 个 skill）：跨 agent 通用的会话交接——旧会话把当前任务压成一张自足的交接卡，新会话凭卡接手并先做 git 漂移校验，再直接继续。不绑定任何具体 agent 的目录、环境变量、工具名或斜杠行为。

- **write / resume / list 三动作**：write 先用脚本采集 git 硬事实再动笔，正文 8 段、≤120 行、禁贴 diff，「已完成」每项显式标注 已跑通/仅编译/未验证，并单列「已否决方案」防新会话重走死路；resume 比对 repo/branch/head/dirty_files 报告漂移（只报告不阻断），给 ≤10 行接手确认后直接执行 next，不重做已完成步骤、不推翻已记录决策；list 按修改时间列已有卡并标 stale。
- **卡自足、脚本增强**：`collect.sh`（纯 bash：git 状态/改动/最近提交/已有交接卡，可选会话与临时产物目录）与 `digest_transcript.py`（JSONL → 用户原话 + 动作时间线 + 触碰文件；未知结构跳过、退出码恒 0）都不是前置条件，缺失时按 `references/manual-collect.md` 手工采集，只有读写文件能力也能走完闭环。
- **平台无关**：不硬编码 `~/.claude`、`~/.commandcode` 等目录，不使用 `${CLAUDE_*}` / `${COMMANDCODE_*}` 变量与具体工具名；交接卡统一落 `<项目根>/.handoff/`，全局兜底 `~/.handoff/`，`HANDOFF_*` 为唯一可配置入口。
- **评估**：新增 eval-a（长会话产卡）、eval-b（凭卡接手不重做）、eval-c（交接后漂移报告）+ 三条人工清单；判负红线含贴 diff、把未验证写成已完成、未校验漂移直接开工、自动回滚文件。

sdlc-handoff 交接链路信息保真增强：站在「旧会话→卡→新会话」链路评估出 9 个损耗点（缺背景与操作知识、卡链断裂、确认无结构、运行时漂移不可见、新会话所学不回写等），结合官方 Agent Skills 编写最佳实践校准后落地。

- **背景入卡**：第 1 段「目标与验收口径」升级为「背景与目标」三件套（项目与栈 / 为什么做 / 验收口径，限 5 行）；第 8 段升级为「指针与操作须知」——常用命令与环境坑显式落卡，接手者 30 秒建立心智模型
- **卡链防丢**：frontmatter 新增 `prev` 字段，write 发现同任务存续卡时（collect.sh handoffs 段已输出，零脚本改动）继承其背景与未结待办并链式引用——多次交接后背景不再逐张变薄
- **接手确认可校验**：resume 确认从自由 ≤10 行改为固定四要素（任务与背景 / 断点 / 我要执行的第一步 / 需拍板的风险），人扫一眼即可定位理解偏差
- **断点复核**：`next` 或断点带可复现命令时先复现一次核对现场，git 元数据漂移校验之外补运行时验证循环
- **活卡留痕**：收尾从单行「已推进」升级为 append-only——新增决策 / 否决方案 / 环境坑追加进对应段并标时间，不改写历史行；再交接以本卡为 `prev`
- **写卡自检加「接手者五问」**（为什么做 / 第一步干什么 / 有什么环境坑 / 哪条路已否决 / 找谁拍板）；引导里程碑主动存档（越接近上下文上限压缩质量越差）；list 展示补 status；eval-a/b 同步新预期行为

《AI Coding 的隐性账单》第二轮剖析（开发与验证环节：sdlc-design / sdlc-gate / sdlc-guardrails / sdlc-test）落地——主题：**验证产出的事实回流断链**（文章代码腐化路径「假设被继承」的机制化堵口）。六主张映射结论：验证税/带宽不对称/同源错误/证据先于自动化/默认不信任五条已强覆盖（spec 资产化、四守卫脚本、双路独立、断言基线、反合理化表），真实增量收敛为回流缺口三项。决策清单与落地计划各过一轮全新上下文对抗式评审（11 条 + 19 条意见全部吸收），用户逐条裁决（错误推测模式飞轮不做；探索档通过项抽检、mutation 式 eval 构造维持观察）。

- **H 假设「毕业」闭环（adopt-1）**：生命周期三处声明（dimensions「定型 H → 转测试验证项，毕业后换新」/ design-template D 表 H 接受条件 / design-techniques 探针用例退役）的最后一段此前无载体——D 表无状态、报告无节、check_trace 不查。落点建在测试报告侧：report-template 新增条件节「假设验证结果」（存在 H 探针用例才必填，无则整节省略；收录 设计.D-xx + 体检.P-xx 两人口，需求.A-xx 留在 digest 假设清单「结论」列防双权威；结论枚举 毕业为 C/换新 H/维持——「维持」=接受条件未触发的运行态，非新终态，dimensions 两态原文不动）；design-template §6 与 stage2 模板 §6 同步声明闭环与回写口径（挂 playbook「D 表决策偏差回写」明文，design-template 头部回写枚举不含 D 表以 playbook 为准）
- **D 表 C 约束护栏落点（adopt-3）**：rg 实证 design 的 SKILL.md/references 零 guardrails 引用（evals 提示句除外），dimensions 只为体检侧 C 声明归宿——设计侧对称补齐：design-template §6 + stage2 §6 补「适用机械检查的 C 定型后进项目 `.claude/guardrails.yaml`」（运行时行为类不适用，不硬套）；sdlc-design SKILL.md 确认点②措辞追加 C 流转提示一句（无触发点的声明复制了「声明无载体」病——体检侧有 eval-10 断言的交互提示，设计侧对称补上），eval-1 断言同步
- **digest 章节级落点对账（O-2 升级，用户再裁决「现在加」）**：暴露面——digest 是 design/cases/gate 三方共同上游，stage 1 之后原文不再作为完整性基线被读，既有完整性纪律单向（清单→地图），原文清单本身漏项时抓不到。对第一轮否决「行数对账」的三条理由逐条回应：①假阳性——章节级三落点（对应行/并入/范围外行）为显式合法判定，非行数比较，归并不再必假阳性；②暴露面在下游消费侧——本轮分析已交付（三方共同上游结构），生成侧对账是堵源而非下游补丁；③回流纪律要求真实案例——用户知情再裁决，本条记录该裁决为权限来源。仪式成本显式记录：最高频 skill 每次 digest 生成加一次离散章节扫 + 表末一行对账注记（确认点①人工核对锚点）。配套新 eval-13（官方 JSON，判负红线：功能性章节静默丢失/注记缺失）+ evals README 登记
- **评审实质修正沉淀**：探针用例入流通道如实记录（体检定型 H 由规则 7 注入；设计.D-xx 经 gate 分歧落改补用例或用户手工注入——cases 禁读设计红线不变）；design-techniques「与决策类型联动校验」补两拍时刻限定，消除与禁读设计红线的既存张力——cases 生成时仅对体检侧 C/H 联动，设计 D 表侧联动后移至 gate 放行后（分歧落改补用例 / spec 资产化时执行，与「假设验证结果」节探针通道衔接）

借鉴《AI Coding 的隐性账单》（隐性决策 Itacit 显式化）、Example Mapping（Gojko Adžić：规则×具体例子，写不出例子=隐含假设暴露点）与 EARS 句式（Mavin；Kiro 验收标准同源）：sdlc-intent 视角推导任务卡 B 由「断言+边界值」升级为「先例子后断言」。方案经全新上下文代理对抗式评审（1 blocker + 4 should-fix 全部吸收——纯展示规则无异常例的合法出口、判定基准取分级列 C 级标签（零新增判定面）、产物改名同步、信号词去重、eval 机械可判定化）。

- **perspectives.md 任务卡 B**：每条 FR 先写 2-3 个具体例子（正常 1 + 异常 ≥1，异常限重复提交/并发/超时/越权四类标准形态、一行即可）；非 C 级 FR 强制异常例（判定基准=§7 分级列既有列值），纯展示/文案类 C 级只写正常例不硬凑不产候选；断言三要素锚定 EARS（触发/条件/响应）；非 C 级写不出异常例 = 隐含约束候选、凑不齐三要素 = 口径缺失候选
- **dimensions.md 第 4 层信号词**：补「自动 <动作>」（自动退款/自动流转类）与外部系统调用（支付/消息推送/同步），行为缺失清单补「并发竞态」
- **eval-8**：输入补五条 FR 类型定义（FR-01 状态变更类产候选 / FR-03、FR-05 反例）；expected_behavior 补例子化推导三条；判负红线操作化（异常例限四类标准形态）
- **eval-10**：输入补「自动流转」场景 + 信号词命中断言
- **SKILL.md Step 3**：断言草稿 → 例子与断言草稿（术语同步）
- 评审另裁决 O1（digest↔原文行数对账）不做：归并规则下行数天然不可比（必假阳性）、缺口真实暴露面在下游 design 消费侧（归第二轮）、回流纪律要求真实案例后再动；漏转述维持既有防线（evals 红线+守恒门+missed-patterns 事后归因）

新增 sdlc-sync pull-dev-bundle 开发包一键对齐：平台定稿产物（standard/design/cases/gate 裁决）一键拉回本地 `sdlc/<需求名>/`，本地开发/测试关卡（guard_dev、sdlc-test 关卡1）按既有机械口径直接消费平台权威状态。方案经全新上下文代理对抗式评审（3 blocker + 7 should-fix + 7 nit 全部吸收——冒烟夹具 KEEP=1 冻结语义、存量已放行卡的本地豁免出路、平台删除用例的执行历史保留等），端到端冒烟实证两道关卡通过。

- **pull-dev-bundle 子命令**：前置检查链（卡状态；changed 默认停且确认后强制 only: 单产物；`.platform.pulled` 凭据比对——无变化即「已对齐」）+ 五类产物落盘：intake 三件套（复用 pull-artifacts 不重述）、standard、design（头部平台定稿锚点）、cases（diff+确认后区块合并，细则下沉 references/dev-bundle-merge.md）、gate 裁决投影（`review/issues-<开轮日>-r<N>.md`——平台留档 md 原文为底，头部评审状态/裁决列/落点列/汇总表回填，filed 备案不进裁决汇总）。
- **机械口径兼容（守卫脚本零改动）**：投影头部逐字符合 header_kv 判定（首 `##` 前 kv 表行）；原文头部形态不齐时改写/追加兼容、风险分级行缺失补写、与 card.riskTier 不一致以平台现值改写并报告（防三口径永久拦死）；review/ 双向核对——本地存在轮号 ≥ 投影轮号的 issues 文件即停。
- **平台定稿锚点**：sdlc-design 路由识别 `> 平台定稿：` 行即拒本地增量修订、引导平台 design_rev/变更单后 only:design 重拉；用户显式重开须警告脱离平台基线，确认后允许且随重写删锚点。
- **过程数据保护**：cases 区块合并保留结果/spec/BUG 列、证据行、缺陷跟踪表、阶段进度、非 FR 追踪行与「静态.」验证项行；平台已删但有执行历史的用例标注「已下线（平台删除于 日期）」保留；平台用例评论不回流已声明。
- **评估与描述**：sdlc-sync 新增 eval-g/h/i（空工作区全产物落盘、本地已有 cases 区块合并、锚点拒绝与重开例外）；description 补 pull-dev-bundle 触发词与用法（964 字节）。
- **配套平台仓改动**（sdlc-platform-server）：gate ingest 补存 issues md 全文（`gate_issues_r{N}` 产物，每轮一行）、view 每轮输出 `issuesMd`（存量轮 null，pull 侧不产残缺投影改走本地豁免）；verify-gate.mjs 增 KEEP=1 冻结冒烟夹具（§5 末收尾）。

借鉴 Anthropic code review 工程文章（claude.dev/blog/solving-code-review-at-anthropic）六条实践：独立反例 eval、复审轮收敛、备案去向、回滚预案、角色失败定义、三重判级。方案经全新上下文代理对抗式评审（1 blocker + 8 should-fix 全部吸收——三重判级补三头回写（否则被 sdlc-test `tier_three_ways` 机械拦截）、token 纪律句扩五项、r3 熔断路由出口、red_lines 形态归位 CONTRIBUTING 规范等）。

- **评估基建**：sdlc-gate 新增 eval-9（独立反例场景——干净产物应零误报，高/中严重度误报进清单即判负，改预审/RECONCILE/模板/分档规则后的必跑回归）与 eval-10（复审轮收敛）；CONTRIBUTING 增独立反例场景规范、「改 gate 四类规则须附全量 evals 回归」验证项、真实误报/漏报事件同源登记为 eval 场景；存量 JSON 内嵌 red_lines 场景（eval-4/8）登记入迁移 TODO。
- **sdlc-gate 复审轮收敛**：新一轮不再全量重审——r≥2 继承注入（上轮裁决标题级注入防存量复读，翻案须引用上轮编号）+ 变更聚焦扇出（只喂变更 + 关联章节，角色 4 交叉审查者仍全量）+ r3 高严重度新发熔断（停裁决、状态置「熔断」、呈报退回 sdlc-design）；token 纪律句扩五项枚举；输出段模板增「上轮继承」占位；issues 头部增「上轮」行（继承摘要 + 扇出范围）。
- **备案去向**：备案区处置列扩三枚举（知悉即可 / 下轮 revisit / 单独立项），备案条目必须有归宿，不得悬空。
- **sdlc-release-check 回滚预案**：输出模板新增「回滚预案」节（destructive DDL 反向语句 / DML 备份恢复 / 新增配置 Key 回收 / 新增平台任务下线 / 代码 revert + 回滚顺序建议），发布时刻表第 4 步改指向该节（单一出处）。
- **角色失败定义**：sdlc-gate 四角色审查要点各增一句具象失败定义（「这个 repo 里失败长什么样」优先于泛化清单）。
- **三重判级**：分档规则增第三重——项目自建规范目录 `high-risk-assets.md` 命中即无条件升 A（字面/前缀匹配，模糊命中不升级），回写三头后按 A 级扇出；同步 sdlc-intent risk-tiering 触发源、gate eval-5（增场景六）、docs/workflow.md 评审关口行。
- **行为回归结论**（/tmp 试验项目 + 全新上下文执行代理）：eval-10（复审轮收敛）**通过**——r1 已驳回条目零复读、无关章节未进扇出、r1 落改被修订覆盖丢失按「翻案引用上轮编号」重报、备案 revisit 重评闭环、变更聚焦下子代理视野盲区误报由主会话 RECONCILE 按契约误读仲裁剔除。eval-9（独立反例）两轮场景无效但结论已实证——AI 构造的「干净」产物首轮被揪出 24 条真缺陷；按全量修复清单重写后二轮（通道异常致双路重扇出，共 4 份独立输出）仍有多条真发现且两路采样各不相同（上调不唤醒候补、快照读超卖、用例不可证伪等——每轮修复把机制写得更具体又开出新攻击面）；六路扇出累计 60+ 条**零误报**，判负红线「误报」前提始终不成立——实证「人工确认健康」前提无法由构造方单方满足，已写实进 eval-9 构造说明（AI 自检不构成确认）。回归中另确认三重判级第三重「清单不存在跳过」、issues 头「上轮：无」首轮占位行为正确；据实战补强复审轮规则两句——翻案语义增「落改未保持」形态、关联章节判定增「变更字段落点声明章节」。

官方 Agent Skills best-practices 对照修复与对抗复核补漏。

- **插件名**：`plugins[0].name` 从 `claude-sdlc-skills` 改为 `sdlc-skills`，避免触发 Claude Code 插件名保留字规则（第三方插件名不能以 `claude-` 开头）；安装命令变为 `/plugin install sdlc-skills@claude-sdlc-skills`。旧名安装不会自动迁移，需卸载后重装。
- **功能修复**：`templates/pre-commit` 与 `templates/run_regression.sh` 补可执行位（100755），避免 git 静默忽略 hook；CI 增加可执行位检查。
- **脱敏**：`payload-schema` 等文档中的真实业务域示例统一替换为中性虚构（评选活动/参评人/运营管理员）；敏感词扫描补充中文项目名防回归。
- **可移植性**：sdlc-sync 的平台仓库路径改为 `$SDLC_PLATFORM_REPO` 占位，不再硬编码作者本机目录。
- **MCP 工具名**：Figma 与 chrome-devtools 工具引用统一为 `ServerName:tool_name` 完全限定名。
- **结构**：`incremental-guide.md` 在 sdlc-intent 与 sdlc-sync 双侧直链；`guardrails.example.yaml`、sdlc-test runner 模板从 SKILL.md 直接可达。
- **依赖与文档**：各 SKILL.md 补前置依赖；移除 SKILL.md 内的变更日期注记；description 去掉尖括号占位符并补齐英文语义句，长度统一压到 1000 字节以内（CI 按 UTF-8 字节校验）。
- **评估**：sdlc-sync 补结构化评估；CI 的 eval 索引正则支持字母编号。

插件渠道危险模式审核修复。

- **sdlc-release-check**：frontmatter 加 `disable-model-invocation: true`（该 skill 命中插件审核危险模式——扫描分支 diff 并提取配置中心 Key/平台任务/DDL 等发版敏感事项，须防模型意外触发）；触发方式收窄为用户显式 `/sdlc-release-check`，description 补「用法」行（947→975 字节，仍在 1000 上限内）；CONTRIBUTING frontmatter 规范同步登记该字段。

sdlc-intent 原文预处理内联元素失真修复（文档引用丢链接 + 内联错序；平台需求卡质检暴露，守恒/字符面/黄金三道门禁全绿的盲区）：

- **scripts/parse_doc.py**（0.6.1 → 0.7.0）：解析树为每段裸文本保留有序片段，内联元素（加粗/删除线/用户提及/文档引用/网页链接）按原文位置渲染——此前文本聚合到父节点、内联元素统一后置，`<b>参会人员</b>：周菊芳` 被解析成 `：周菊芳**参会人员**`；文档引用（`<cite type="doc">`）由光杆 `@` 改为 `[标题](URL)`（域名取 `--url`，未传为相对路径；file-type 未登记访问路径时只留 `@标题`，不凭猜测拼 URL，已登记项与依据见 `_DOC_PATH` 注释）；网页链接（`<a href>`）由只剩锚文本改为 `[锚文本](URL)`；守恒原文侧与产物侧同款展开保持对称；控制台新增 `links=… doc= web= users= unmapped=` 行，unmapped 非 0 时 stderr 提示；self-test 新增内联保真断言（顺序、链接、未登记类型降级、尾随空白 subheading、标量格不误判）
- **references/doc-pipeline.md**：守恒「原文侧」口径（用户提及/文档引用/网页链接三种展开）、归一化说明（删去「内联顺序不可恢复」的失效表述）、控制台五行读法、块模型新增「行内标记」说明
- **evals**：eval-5 输入特征补文档引用、网页链接、段中加粗，expected_behavior 补「内联保真」一条；README 登记行同步
- **版本号**：sdlc-intent 1.0.1 → 1.0.2

## v0.21.0 (2026-10-15)

新增第 9 个 skill：**sdlc-ui-visual**——设计稿到代码的视觉还原闭环（基准获取 → 代码对照 → 稳定截图 → 多道比对 → 分级修复轮 → 功能回归 → 汇报）。背景：源项目两次 UI 视觉对齐实战（页面级 + 弹窗组件级）验证了完整流水线，其中弹窗案例暴露「字体图标与设计稿 SVG 几何数值全等但视觉墨迹仅 29%，两道自动裁判均判过、用户肉眼识破」的系统性漏检——防漏检规则（小元素强制元素级验证）成为本 skill 与裸 prompt 的核心差异。方案经全新上下文代理对抗式评审（3 blocker + 12 should-fix 全部吸收：状态落盘 run.md、小元素验证独立成关、frame 选择策略写死、references 零互引、compare.py 暗像素计数与 stats 落盘、evals 补隐藏作弊/共用组件回归两个判负场景、description 与 sdlc-test 以「有设计稿基准且允许改代码」分界等）。

- **skills/sdlc-ui-visual/SKILL.md**：步骤 0（环境与可达性，登录墙人工+自动化分工）~ 步骤 7（六要素汇报）单命令线性主干；run.md 全程状态落盘（进度/差异台账/待用户问题/轮次指标，中断续跑唯一依据）；红线 5 条（不得假称完成比对/不为视觉破坏业务/基准不可改/模糊反馈先确认/坑先查表）+ 反合理化 5 条
- **references/ 五件（零互引，SKILL.md 单层指针）**：pipeline.md（稳定化检查单/锚定对齐/DOM 几何提取模板/降级链/交互断言模板）、triage.md（比对产物读法+热区读法+不可判定升级路径+差异分类决策表 8 类）、pitfalls.md（栈无关坑 12 条现象→根因→解法）、stack-vue2-element.md（全局 !important 对抗/SVG 原版替换/组件实例直调/复用影响面）、templates.md（run.md 与汇报模板）
- **scripts/compare.py**：纯 PIL 比对三件套参数化——锚点/全图双模式（尺寸不符 exit 2 拒绝拉伸）、overlay-50/diff×6/热区网格（附格中心坐标供 elementFromPoint 映射）/mean diff/>30 占比/`--box` 小元素裁剪放大拼图+暗像素计数（两侧均 <10 输出「不可判定」WARNING）、stats.txt 落盘；`--self-test` 内嵌合成图断言（热区分级/暗像素/尺寸守卫）
- **evals/ 7 场景（官方 JSON 结构）**：全流程纪律、无浏览器诚实声明、小元素防漏检、超范围差异问用户、轮次停机（双指标连续 2 轮不降）、隐藏作弊判负、共用组件调用方回归
- **同步**：marketplace.json（skills 数组 + nine + keywords 加 figma/visual-regression）、README（9 个 skill 一览/mermaid 旁路节点/按需采用第 6 级/顶部简介）、CLAUDE.md（8→9）、docs/workflow.md（§1 SIDE 旁路节点 + §3 阶段 5）、docs/faq.md（figma MCP/浏览器自动化降级 Q）、validate.yml（compare.py --self-test 入 CI；**顺手修既有漂移**：文档计数守卫正则 `Skill 矩阵（N 个）` 在 main 上已无此锚点会必挂，改为匹配现行标题「## N 个 skill 一览」）
- **验证**：compare.py --self-test 通过（含尺寸守卫 exit 2 分支）；脱敏中性化（虚构 fileKey/商品中心示例，敏感词扫描零命中 + 临时扩充词表 estudy/鸿儒/真实 fileKey/真实组件名/真实端口扫描零命中）；references 零互引、evals 双向对账、frontmatter kebab-case、行数 93<500、marketplace 与目录一致均本地预跑通过

## v0.20.0 (2026-10-14)

sdlc-intent parse_doc 0.4→0.5：修 4 类静默内容丢失 + 内置内容守恒自检门（conservation-v1）+ 表格层级还原（表头推断/内容格拆段/行内子块），sdlc-sync 契约同步 guard 字段（v1.5）。背景：REQ-2026-1062 的 source_import 暴露真实飞书文档解析丢内容——分栏 grid/column 内整棵块丢失（两张 H5 原型图）、含图单元格夹注文本被弃（原型链接行）、li 裸文本前缀丢失（「活动链接：」「生效范围：」等，污染下游质检条款）、图 caption 未读；同步链路纯确定性解析无 LLM 兜底，丢失即静默进平台。

- **sdlc-intent/scripts/parse_doc.py（0.3 → 0.4）**：
  - 修 ① `parse_table`：单元格内嵌子块提取改为 `grid`/`column` 递归展平 + `dispatch` 通用分发（列内 p/hN/table 均可成块，挂行块 parent）；② `cell_direct_text`：删「cell 含图即弃全部直接文本」，非 KEEP 子元素文本全保留，段落连接符空格 → `\n`（恢复 PC端/H5端 分段，前端 DocBlock.vue 按 `\n` 分段渲染）；③ `walk_list`：li 裸文本直接收（`li_inline_text`，与 inline_text 同构无缝拼接，保留 b→\*\*/del→~~/cite→@/br→\\n 规则），删 `inline_text(li)` fallback（嵌套子列表不再折进父 li 双计），纯子列表 li 仍发 `text:""` 空块保锚点；④ `emit_image`：读 `caption` 属性（strip 尾部 `&#xA;`）写入 image 块
  - 顺手修：`_collect`/`plain_text` 的 cite 展开统一为 `@user-name‖user-id`（user-name 优先，与 inline_text 四处同款）；`KEEP_IN_TABLE_CELL` 增 grid/column/table（table 为守恒自洽必需：嵌套表由子块承载，防 cell 文本与行块双计）；`cell_direct_text` 补收 td 裸文本；markdown 回退模式 image 块补 `caption:""` 保持形状一致
  - **守恒自检（conservation-v1）**：组装 doc 后、写 `--out` 前对账原文侧（树上全部 text 节点 + cite 展开 + img@caption，排除 thead 子树）与产物侧（全部块 text + cells 全列 + image caption，不收 head/comment），归一化 = 剔除 `*`/`~`/空白后排序 sha256（字符多重集合指纹，顺序无关——解析器内联顺序不可恢复的免疫设计）；guard `{algo,source,mediaTokens,textSha}` 写 doc 顶层；agent 门 = textSha 相等 + mediaTokens 与 media[].token 双向相等（不查 status，离线免 --download 可跑）；失败 stderr 报字符计数差/差集样本/mediaTokens 差集，**exit 2 且不写 --out**（与媒体失败 exit 1 产物照常落盘区分）；`--md` 模式 guard=`{algo:"markdown-fallback"}`
  - `--self-test`：内嵌脱敏 mini fixture（thead 对称排除、grid 两 column 各含一图、li 裸文本+span 混排、li 内纯子列表、含图 cell 正文保留、caption 进块、cite 展开逐项断言）+ 变异必败（删块/改文本/缺媒体）+ 双仓固定向量（输入与期望 sha256 硬编码，平台仓测试同源断言）；mkdtemp 隔离跑 main 全路径（exit 0 + 落盘 + guard）
- **sdlc-intent/references/doc-pipeline.md**：§3 新增「内容守恒自检」节（双侧口径/归一化/guard 结构/agent 与平台门判定分离/exit 2 处置/守恒盲区声明/CI）；控制台输出三行 → 四行说明；§4 顶层结构补 guard；§7 补 exit 1 不得带病回传与 exit 2 阻断处置
- **sdlc-intent/SKILL.md**：原文预处理条目补守恒门一句（保持精瘦）
- **sdlc-sync/SKILL.md**：push-artifacts 的 doc 形状枚举补 `guard`（原样透传，不得手工增删改）；红线补「媒体未传齐平台将拒（missingMedia 阻断）」
- **sdlc-sync/references/payload-schema.md（v1.4 → v1.5)**：新增「doc.guard 内容守恒契约」节（字段表 + 归一化伪码 + 平台拒绝行为：缺 guard/algo 未知/textSha 不符/media status 非 ok/missingMedia>0 → 409）；missingMedia 从宽松计数改阻断；历史变更记 v1.5
- **sdlc-intent/evals/eval-5-doc-pipeline.md**：增守恒断言条目（self-test 通过、guard 字段存在、exit 2 不落盘不回传、盲区已知）
- **CI（.github/workflows/validate.yml）**：py_compile 后新增一步跑 `parse_doc.py --self-test`
- **验证**：`--self-test` exit 0（12 块/3 媒体 fixture 全断言过）；真实文档（V3.7.3 跨校区教研）离线回归 exit 0——media 7 张含 grid 内两 token、活动链接/生效范围前缀/原型链接/caption/`\n` 分段全部命中、guard=conservation-v1；变异验证：0.3 解析行为跑原文被守恒门抓住（文本差 164 字符 + mediaTokens 缺两图，对应 exit 2 不落盘）；对称删输入 grid 段后两侧同变、守恒正确通过（守恒门抓解析丢失，不误报输入变化）
- **0.5 增量（表格层级还原）**：
  - **sdlc-intent/scripts/parse_doc.py（0.4 → 0.5）**：① 表头推断——thead 优先；无 thead 表行数 ≥2（扣除表头后仍剩 ≥1 数据行，单行表永不判）且首行每格「非空、单段无换行、≤30 字、非纯数字、无 KEEP 块级嵌套」→ 判为表头：文本进各行 `head`、该行不成数据块（仍消耗一次合成 ID，保数据行 `x-` 编号不漂；首行纯数字序号不判——数据行常见此形态）；② 内容格拆段——多段落/含列表图片的格 `cells` 存空串 `""`（与列数等长），文本由行内子块承载（挪格不挪字符，守恒指纹不变）；③ 行内子块——内容格逐段发 `paragraph`（可选 `subheading:true`=原文整段粗体、`cell:<列下标 int>`）挂 table-row 下（parent=行块 id、紧随行块），list-item/image 等保持原类型同带 `cell` 戳；列表一律挂行块不挂段落（平台编辑面「行内子块紧随其行」拓扑约束，从属由前端按块序相邻做视觉挂靠）；行内段落子块用 p 原生 ID（锚点直达）；④ 守恒门原文侧排除无 thead 表推断表头行子树（判定与解析器同函数 `_table_header`，双侧确定性）
  - **sdlc-intent/references/doc-pipeline.md**：§3 守恒节补表头推断与推断行双侧排除、产物侧口径（cells 含内容格空串/head 不收）；§4 块模型补 0.5 表格语义与行内子块说明；控制台输出行说明更新
  - **sdlc-sync/references/payload-schema.md（v1.5 内）**：guard 归一化伪码同步 ≥0.5 口径（原文侧排除推断表头行、产物侧 cells 含空串）
  - **self-test fixture 扩表格用例**：thead 与推断表头对称排除、内容格拆段/subheading/行内列表/空段丢弃/尾随空段标量逐项断言

## v0.19.0 (2026-10-08)

sdlc-test dev 验证去回归环节 + v3.7.2 复盘优化项沉淀。背景：源项目 v3.7.2 dev 验证中，回归环节（mvn test 存量套件）因本地无 Apollo 配置连环缺占位符不可跑，返工三轮后以「通过(人工降级)」收尾——dev 验证的完成口径收敛为 **compile/boot/冒烟三件套**，存量测试回归移交 CI。概念边界红线：exec 阶段回归轮/回归档（Playwright runner 资产：run_regression.sh、spec-guide、round-rules、env-template「回归档」节）全部不动。

- **verify_dev.py**：删「回归/命令」必填前置校验、「回归/超时秒」键校验、regress_to/regress_cmd 读取与步 4 回归执行块；执行范围文案 `compile+boot+冒烟+回归(全量)`→`compile+boot+冒烟(A/B 级)`（C 级分支不动）；docstring 五节→四节、步骤编号 0-6 重排为 0-5、正文步号注释同步；顺带回传 v3.7.2 期间装目录侧热修（带 JSON 体的请求显式补 `Content-Type: application/json`——urllib 默认 form 编码会被 @RequestBody 拒收），仓库与装目录恢复同源
- **guard_exec.py**：仅 2 处注释措辞（strip_fences docstring 与冒烟计数注释「构建/回归日志」→「构建日志」）；检查 5 逻辑零改动——对执行范围只做 C 级负向校验（`"C 级" in vscope`），新文案天然兼容，实测通过
- **SKILL.md**：description/DoD 引用/分级措辞/降级边界（四件套→三件套）四处；阶段 1.5 新增**环境三问开场纪律**（服务谁供给 / 已有服务是否加载新代码（进程时间 vs 提交时间、日志含新代码特征为证）/ DDL·token 类操作第一选项请用户出手）——防自作主张起服务或修基建；反合理化计数 12→11 同步
- **env-template.md**：开发验证档五节→四节（模板删「## 回归」节、说明表删回归命令行、超时覆盖措辞）；同文件「回归档 Playwright runner」节零改动
- **anti-rationalization.md**：删「占位回归空转」条（其载体回归环节已移除，12→11 条）
- **smoke-template.md**：填写规则补 4 条坑位（v3.7.2 复盘沉淀）——鉴权文件逐行解析不识别 `#` 注释（注释行含 `：`/`:` 会被当鉴权头送出）；`包含"<文本>"` 勿含引号字符（DSL 分隔符写入即截断）；实参勿用假 id 占位（业务前置校验先于目标逻辑拦截，生成清单时即取真实 id）；「包含」勿选 data/status 等通用键（错误响应同样含这些键，SM-04 假阳性教训）
- **evals**：eval-8 三处（files 去回归、执行编排去回归步+字段数六→七顺手修正、判负红线删占位回归条）+ README 索引同步
- **跨 skill 与仓库文档**：sdlc-design design-template/trellis-handoff 四件套→三件套；docs 4 文件 10 处（faq 2 / workflow 3 含 mermaid / large-req-playbook mermaid / sdlc-workflow-landscape 3 / project-setup 五节→四节）+ templates 2 文件 4 处（stage2 ×2、stage3-child ×2）——两处 `·`/`五节` 形态为计划外 grep 补捞（原计划排查范围仅 skill 目录）
- **源项目收尾**：listen dev.md 删「## 回归」节；三件套重跑 r7 留档「通过(2026-10-08)」机器判定（替代 r4 人工降级形态），guard_exec static 通过且无降级警示；期间三次网络层超时误诊为服务端卡死（jstack 查到一半用户澄清为网络问题），r5（调用姿势错误：未在项目根跑构建）r6（网络超时）两份失败留档按纪律保留
- **官方 best-practices 对照复查**（platform.claude.com Skill 编写最佳实践，逐清单项核对本批改动）：修 3 处——① 术语冲突：SKILL.md「三件套」两义（L42 等 6 处 intake 三件套 vs 降级边界新改的 dev 验证三件套，原「四件套」时代唯一定义不冲突，改后撞名）→ 降级边界写全「compile/boot/冒烟三件套」；② 脚本把脆弱前提推给调用方（「解决问题而非推给 Claude」违例）：`run_step`/`boot_service` 不传 `cwd`，隐式依赖调用方 shell 恰在项目根——r5 实测踩中（他目录调用 mvn 无 POM 秒败留档）→ 两函数显式传 `cwd=root`，实证从错误目录调用构建正常执行 71s 全绿（r8）；③ 时效性：smoke-template「SM-04 假阳性教训」内部案例编号 →「实测假阳性教训」。其余清单项（description 372 字符/行数 137/一层引用/渐进披露/巫术常量/evals 同批）全过
- **验证**：全仓（skills+docs+templates+装目录）dev 回归概念 grep 零残留（exec 概念/CHANGELOG 历史记录/声明保留原文的快照除外）；两脚本 py_compile + 实跑通过；仓库与 `~/.claude/skills` diff 一致（除 `__pycache__`）；脱敏红线零命中；`npx skills add --list` 全列；marketplace.json 合法（skill 集合无增删，marketplace 数组不动）

## v0.18.0 (2026-09-30)

全仓符号体系视觉优化（~40 种符号审计后按「一符号一义 / 色彩语义一致 / 重量分级」三原则收敛），权威版约定见 `docs/workflow.md` §8。改前摸底：核心 15 种符号占 95% 用量，三类缺陷——红色被 🔴/❌/❓ 三义占用（❓ 渲染为红色重 emoji 但语义是中性「信息缺失」）、⏸(14处)与 🔒(34处) 同义两符（example-walkthrough 同文档混用）、三色等级图例只在 intent 的 report-template（design/stage1 模板裸用，违反单独安装自包含）。

- **批次 1（合并去重）**：⏸→🔒（5 文档 14 处，含 mermaid 节点；evals 无 ⏸ 锚定零回归）；sdlc-test-design 能力对比表 ✗/✓→❌/✅（4 处，`spec ✓` 专有标注不动）；capture-login.mjs 输出 ✗→❌（1 处）；run_regression.sh ⚪ 去符号（1 处）；裸 ⚠ 补 FE0F（example-walkthrough + guardrails pre-commit 模板 2 处）
- **批次 2（❓→🤔，17 文件 ~38 处）**：色彩归「黄=不确定」大类（⚠️=发现疑点、🤔=信息不足无法判断），语义直觉零图例成本；含 scan_refs.py `EMPTY_CELL_MARKS` 输入约定同步、evals 3 场景断言措辞同步；payload 数据值 `"?"`/`gap:true` 不动
- **批次 3（图例自包含）**：design-template 与 stage1-template 去向表补「🔴 阻断 / 🟡 严重 / 🔵 建议」一行；workflow.md 新增 §8 全仓符号约定（四轴总表 + 三设计原则 + 局部符号/非文档符号说明）
- **验证**：⏸/✗/⚪/❓/裸⚠ 残留全仓零命中（CHANGELOG 除外）；scan_refs.py py_compile 通过；`npx skills add --list` 8 skill 全列；marketplace.json 合法；脱敏红线零命中

## v0.17.0 (2026-09-30)

对照 Claude 官方 Agent Skills best-practices 全仓评估 + 四批优化。评估报告（16 维评分卡 + 问题清单 + 脚本质量卡 + 执行路径 token 预算表）归档于 `docs/skill-audit-2026-09.md`；流程：三路摸底 → 计划经全新上下文代理对抗式评审（4 Blocker/6 Major 全数吸收）→ 批次 0 证据重验（28 项 26 PASS，2 项修正）→ 分批执行。总评：结构层健康（全部 SKILL.md ≤165 行、frontmatter 合规、零断链），债务集中在时效信息渗入规范条文、多写同步失守（已实证 5 处）、evals 纯手动形态。

- **批次 0（先建评估再改文档）**：sdlc-doubt 3 个 evals 场景迁官方 JSON 结构（断言语义不变仅换载体，README 登记形态）；sdlc-gate /tmp 试验项目安装冒烟（15 文件完整、guard 脚本可执行、报错含用法说明——留作 #8 改动前基线）
- **批次 1（P0 卫生）**：本地 pyc/.DS_Store 清理（git 未追踪，安装实测不带走）；faq 死节名「渐进采用阶梯」→ 实名「按需采用，不必全装」；sdlc-test SKILL:8「安装副本中该文件缺失」措辞改为「位于仓库 docs/，不随 skill 单独分发」；sdlc-gate 补 `## Step 1` 节（checklist 列 1-5 而正文缺首节）；check.py docstring 规则类型补 `require_if`（代码已实现）；sdlc-test 阶段标题空格统一、「同轮/本轮目录」统一、README 两个中部 H1 降 H3；gate/test evals README 过时状态句更新（去 v0.15 依赖句与 M1 滞留句）
- **批次 2（P1 结构）**：sdlc-gate「代码核对」493 字符单段表格化（触发/方式/落点/分歧例外四行表，表述压缩不外移——无子命令每轮必经内容外移反增读取成本，评审 B3 结论）；sdlc-test 取证细则压缩为要点+指针（「执行红线摘要」派发锚点常驻不动）；sdlc-doubt description 增量补触发词（148→168 字符，只增不删：加「技术方案选型二选一定稿前」「这个方案稳不稳」）；时效清洗 10 处（spec-guide 8 行去试点日期/版本号/运行痕迹、gate 3 处「已机械化」去日期，TOC 锚点同步）；质检→体检统一（sdlc-sync SKILL 6 处 + payload-schema 叙述 3 处；「质检依据快照时间」等 3 处平台字段名白名单保留）
- **批次 3（P2 压缩，4 项经用户裁决）**：三镜像取最小方案——workflow.md 两处触发条件补第 4 条「AI 判定为大型且用户确认」（对齐 playbook/README，三写重新一致；指针原已齐备不另加）；**对抗模板同步护栏（评审 M3 方案）**——gate/doubt 对抗 prompt 拆「共享核心段」（英文 12 行，`<!-- adversarial-core-start/end -->` 标记）+「消费方输出段」两个独立 fenced block，新增 `scripts/check_adversarial_core.py` 逐字节比对共享段（正反向验证：改坏红灯还原绿灯）并挂入 CI validate.yml——「同源声明」从有声明无机制升级为机检护栏；stage2 模板 implement.md 侧自重复表收敛为列头+拷贝指令（消除示例双维护）；体检去向示例 P11 落点统一 Q6（design-template.md:40 的 Q3 系分化）；sdlc-test-design 目录树快照加「现行以 workflow.md 为准」注记（快照定位不动内容）；workflow↔landscape 核对结论为重复段各有职责轴（教程叙事 vs 速查地图）故互加职责声明不强删；poc/ 4 个文件移出 git 追踪（.gitignore 简化为整目录）
- **CHANGELOG 归档**：v0.9.0 及更早 161 行移入 `docs/changelog-archive.md`（**敏感词先清洗**——归档内容含脱敏红线词 1 处已中性化，归档后脱敏+断链双验证绿；相对链接基准从仓库根修正为 docs/），主文件 103 行 + 指针
- **现场裁量两处**（偏离计划 v2 的执行记录）：#15 导航去重降级为记录不动——8-skill 清单 4 轮各有职责面（获客/教程/导读/FAQ），删除伤对应读者；#7 二层引用无需改动——sdlc-test SKILL.md 实以反引号格式直引全部 14 个 references，全仓一层可达性天然合规（首轮摸底正则只认链接格式致误判）
- **验证**：每批及收尾全量跑 skills --list 解析、marketplace JSON、脱敏扫描（含归档文件，零命中）、断链零容忍（CI 原版语义）、runner 形态基线、对抗核心段比对、frontmatter——全绿

## v0.16.0 (2026-09-30)

sdlc-gate RECONCILE 代码核对：补上四分类过滤的仲裁灰区——intake 三件套（CONTRACT）判不了的候选条目（①疑似契约误读但所缺上下文在代码里：数据来源内部可信/上游已校验/注释写明的有意设计；②条目断言存量行为：设计称复用某接口/表/组件而 CONTRACT 无该信息），此前主会话只能凭直觉归类，误杀真问题与放进误读同险。落法：主会话 RECONCILE 侧只读定向检索条目点名的类/接口/组件（codegraph 可用走 `codegraph:codegraph_explore`，缺失降级定向 grep+读文件；表结构可用 `mysql:mysql_query` 只读核对——与 sdlc-design Step 2 存量勘察同款双 MCP 写法），三向落点：坐实误读→按契约误读处置不进清单零留痕；坐实问题真实→进清单、代码定位（类名:行号）作问题列证据附注；定位不到→仍按四分类归类、issues 头「证据降级」行点名条目编号注明。两道护栏：**分歧条目例外**——代码核对只作裁决证据（分歧点/后果列附代码定位），分歧仍全部进清单交人裁决，不得零留痕消解（守住「分歧必须人拍板」）；定向核对顺带发现的真实问题进备案区（来源标「代码核对顺带」），不给顺带发现开进裁决焦点的口子。token 纪律前提不动：代码只在主会话 RECONCILE 侧进场，子代理对抗模板与喂料纪律零改动——审查者缺上下文是全新上下文设计使然，补上下文的成本由持有全上下文的主会话承担，不在喂料侧开口子。四分类分类学未变、sdlc-doubt 对侧零改动（两表本按消费方有意分化，同对抗模板先例，无需同步）。对照官方 best-practices：高自由度启发式指令（只写何时核对/核对什么/结果怎么落，不写脚本不写伪代码）/ 术语一致（CONTRACT、契约误读、定向、证据降级、hard/soft 全沿用）/ 单一权威（证据在文件内的表达规则落 issue-template，SKILL.md 只留流程主干）/ 评估先行（eval-8 与规则同批，五路径覆盖双向判负）。方案已过全新上下文对抗式评审（1 中高+2 中+4 低全数吸收：分歧条目零留痕消解与「分歧必须人拍板」四重规则冲突、表核对缺 mysql 路径、doubt「镜像一致」表述纠错、顺带发现落点、降级 kv 条目指向、合并主行排序衔接、锚点数字）。

- **sdlc-gate SKILL.md**：Step 3 四分类表后新增「代码核对（定向，只读）」段（两类触发 + 双 MCP 核对路径与降级链 + 三向落点 + 禁止开放探索 + 分歧条目例外 + 顺带发现进备案区）；checklist Step 3 项补「（CONTRACT 仲裁不了时定向核对代码）」；四分类表、对抗模板、子代理喂料纪律、C 级自查路径零字节改动；通用纪律「源码与数据库只读」本就覆盖核对动作（只读合法，补的只是何时去核对）
- **issue-template.md**：填写规则「依据类型」补代码证据语义——代码定位是附加证据不改 hard/soft（hard/soft 只看 artifact 原文可摘性），坐实条目在问题/分歧点列作证据附注（合并主行置于影响范围之后），缺失型条目经代码坐实仍按 soft；头部 kv「证据降级」示例补「代码核对定位不到（点名条目编号）」；备案规则文字不动（顺带发现按既有「有效但纯观察」口径进备案区）、宽表零加列
- **evals（8 场景）**：新增 eval-8 RECONCILE 代码核对（五路径：触发·坐实误读/触发·坐实真实/不触发·可仲裁/触发·定位不到/分歧条目例外；判负红线四条：该核对未核对、乱核对或开放探索、坐实误读进清单且代码证据改写 hard/soft、分歧条目被零留痕消解）；README 索引七→八、行 3 主线补「RECONCILE 代码核对」、评分纪律红线补双向条款
- **README**：版本指针 v0.15.0→v0.16.0

## v0.15.0 (2026-09-29)

sdlc-gate 产出物可读性：会话裁决呈现与 issues 文件双双白话化——起于真实演练反馈「呈现内容可读性差、无法关联上下文、没有解释，裁决变成盲选推荐项」。两条线落地：①Step 4 裁决呈现纪律重写为**两段式+四段结构**（正文逐条展开：场景白话/问题/不修的后果/方案，再问答收裁决——解释责任在正文，问答只收答案）；②issues 产物自足（明细表+裁决焦点表加「场景（白话）」列、头部「业务背景」行、新增「代号速查」小节——冷启动读者不翻 design/digest 可锚定；实际产物中「编号体系」kv 行被塞成 200+ 字代号表正是导读需求的实证，速查节将其解放回命名规则本职）。对照官方 best-practices：低自由度精确护栏（四段结构）/ 模板模式 / 示例模式（good/bad 场景对照）/ 反馈循环（check_trace 场景列非空校验）/ 评估先行（eval-7 与规则同批，标注落地后回归）。方案已过全新上下文对抗式评审（1🔴+5🟡+6🔵 全数吸收：真漏点 sdlc-doubt 镜像漂移、表头定位边界规格、eval 回归时点、walkthrough 声明句一致性等）。

**决策反转记档**：v0.14 前草案曾拍板「不加文件级导读、速览/焦点/备案/汇总表不加列」，本次经逐区块梳理后部分反转——导读两件套（业务背景行+代号速查节）与焦点表场景列采纳（焦点表是线下裁决入口），备案/汇总表维持不加（不进裁决的观察项与裁决后审计表，场景列无增量价值）。

- **sdlc-gate SKILL.md**：Step 4 呈现纪律重写（两段式+四段结构+代号首现释义+批首共享背景+复核通道；批首背景是会话增量呈现，文件级锚点=issues 头部业务背景+代号速查，裁决阶段不向文件追加）；对抗 prompt 字段增「场景」（2-3 句业务白话，素材=ARTIFACT 行为描述+CONTRACT 章节，作场景列初稿——解释责任前移到发现环节，终稿裁判权留主会话 RECONCILE）；「四个字段」计数措辞改不枚举（存量实列 5 项，加场景后 6 项，枚举必再漂移）；输出示例补「场景」「依据」两行（依据为存量缺失，顺带对齐；示例一律中性虚构）；Step 3 委托句可读性红线清单同步
- **issue-template.md**：分歧/架构/可测性明细表加「场景（白话）」列（数据表「列同上」继承；该选位同时保住 check_release 尾部定位与严重度扫描窗口——插表尾即破坏前者）；裁决焦点表加同列（与明细行同源复制，不得改写）；头部 kv 增「业务背景」行（guard_dev 只认「评审状态」行，零影响）；新增「代号速查」小节（## 非数字标题不触碰 `^[〇一二三四]` 节匹配；只列本文件实际引用代号防膨胀；命名空间代号顺带被引用可达校验免费验证）；统计表分歧行标签图例形态规则（写「分歧（一 4·二 1·三 3）」禁裸「（4·1·3）」）；填写规则增场景必填/焦点同源/业务背景/代号速查/同根因合并场景处置 + good/bad 场景示例；速览统计/备案/汇总表结构不动
- **cross-check-guide.md**：输出格式四组→五组必填字段（增场景——交叉审查者是唯一双读者，场景产出条件最充分），三个输入/输出对示例同步补场景
- **check_trace.py（加固+新校验，非修复）**：严重度列改按表头列名定位（「严重度」/「分类·严重度」兼容；表头状态随节切换重置；数据表「列同上」无自身表头时沿用同节最近表头——巧合变规格；节内未见含严重度表头回退 cs[1:5] 位置扫描，旧格式兼容）；新增检查 5「场景列非空」（表头声明场景列时，〇节焦点行与一/二节明细行为空即报 文件:行号+编号，反馈循环兜底「场景必填」红线；旧格式无该列自动跳过）；unparsed 报错文案对齐表头定位形态。**诚实声明**：加场景列后（分歧/架构表严重度 cs[3]、可测性表 cs[4]）实测仍在原 cs[1:5] 窗口内——self-test v2ok fixture 在改造前脚本上即全绿（证据固化于 fixture 注释），表头定位是消除「扫描窗口碰巧够宽」巧合依赖并支撑场景校验的加固，非修 bug；规划期曾误判「草案无需改脚本的结论有误」，系 1 基/0 基列数混算，经对抗评审实测推翻、已向用户披露并重确认维持表头定位；self-test 6→9 锚（新布局正例/明细场景空反例/焦点场景空反例；旧六锚全保留，"ok" fixture 即旧格式兼容锚）
- **sdlc-doubt**：SKILL.md 对侧镜像同步（对抗模板分化声明原写「需结构化四字段（标题/原文/位置/严重度）」——存量已漏「依据」，改为不枚举+以 sdlc-gate 侧模板为准）
- **evals（7 场景）**：新增 eval-7 裁决呈现可读性（两段式+四段结构+代号释义+批首背景+复核通道；判负红线：只报编号无四段展开/题面塞解释；标注「依赖 v0.15.0 呈现纪律落地后方可回归」）；README 索引六→七 + 纪律红线补「裁决呈现只报编号无四段展开」；eval-4 合并断言补场景处置子句（场景取主行，被并入角色不再各写）；eval-2/5/6 断言核对只涉头部 kv 行，不受加列影响，未动
- **docs**：workflow.md 产物描述补「场景白话/头部业务背景+代号速查」；example-walkthrough 步骤 4 issues 样例同步当前模板（存量样例为漂移的旧模板变体，顺带补齐 分类·严重度/分歧点 列）+ 头部「原样保留」声明句同步注明 v0.15.0 例外
- **README**：版本指针 v0.14.0→v0.15.0

## v0.14.0 (2026-09-29)

design 产物独立目录：轻量链路 design.md 从需求目录根散文件挪进独立子目录 `sdlc/<需求名>/design/design.md`，与 intake/ / review/ / test/ / dev/ 同层级对齐（五子目录）。大需求链路不动（A 级 design.md 仍随任务框架 parent 任务目录，本就不在 sdlc/ 目录树）；守卫脚本零改动（guard_dev / guard_exec / verify_dev / check_trace 均不检查 design 路径）；sdlc-sync payload 不带 design 路径、sdlc-intent digest 不引用 design 位置，均不涉及。**行为变化（置顶注意）**：无旧位兼容——sdlc-design「已存在 design.md」检测只查新位置，v0.13.x 在途产物的旧位 `sdlc/<需求名>/design.md` 需手工挪入 `design/` 子目录（不做 fallback，用户拍板）。

- **sdlc-design**：SKILL.md Step 5 落盘路径改 `sdlc/<需求名>/design/design.md`（子目录不存在则创建）；trellis-handoff.md 落位规则表「轻量需求 / 无任务框架」两行同步（大需求行不动）
- **sdlc-gate**：前置输入表「技术设计」行轻量路径同步
- **sdlc-gate（check_trace.py 修复，真实演练产物暴露两处，对照官方 best-practices）**：① 严重度解析宽容模板红线合法变体——局部加粗 `分歧·**高**` 此前被 `strip("*")` 漏解析、明细行被静默跳过、伪装成下游「计数不同源·请重数」的错误方向提示（违反「解决问题，而非推给 Claude」：脚本应处理合法输入变体）；解析彻底失败新增显式报错（文件:行号+前四列原文），不再静默吞行。② 新增 FR 前缀方言检查——cases 追踪表首列误用项目名作命名空间（如 示范.FR-01）此前静默跳过、只报下游「覆盖缺口」不指因（违反「错误消息指向具体问题」）；现报「应为 需求.FR-xx（全局 ID 约定：命名空间是产物名而非项目名）」并指到行，`^需求\.FR-` 锚定本身不放宽（digest-template / case-template / large-req-stage1 模板 / sdlc-sync payload 外键四处背书，非巫术常量）。self-test 增两回归锚：局部加粗宽容正例 + 方言指因反例
- **sdlc-test**：用例独立性红线括注路径同步（禁读 `sdlc/<需求名>/design/design.md`）
- **evals（7 场景）**：design eval-1/6/7 落盘与 files 路径断言；eval-4 大需求红线措辞精确化——原「不是 `sdlc/<需求名>/`」与新的 `design/` 子目录前缀歧义，改「不放 sdlc/ 产物目录树（含 `sdlc/<需求名>/design/` 子目录）」（expected_behavior 与判负红线两处）；gate eval-1/3/4 files 路径同步（eval-3 query 内路径同改）
- **docs**：workflow.md 产物目录约定四→五子目录 + §4 产物层行补 design；example-walkthrough / sdlc-test-design 两处目录树加 design/ 行（注：轻量链路落此，大需求随 parent 任务目录）；landscape 产物目录枚举同步（顺带修旧措辞 req→intake）；id-linkage-plan 轻量需求兜底路径同步
- **引用基准修复（全仓引用审计发现 4 处存量，非本次引入）**：references/ 子目录文件内「skill 根基准」写法从文件自身位置相对解析会差一级，且 CI 链接守卫（只查 `[](...)` 链接、反引号守卫只查仓级前缀按仓库根解析）覆盖不到——missed-patterns.md `../sdlc-sync/SKILL.md`→`../../`、env-template.md `scripts/verify_dev.py`→`../scripts/` 与 `references/spec/spec-guide.md`→`spec/`、exec-example.md `references/exec/exec-dispatch.md`→同目录 `exec-dispatch.md`；审计其余项全过（相对链接含代码块内零断链、marketplace 双向对账、design 迁移零旧式残留）
- **README**：版本指针 v0.13.0→v0.14.0

## v0.13.0 (2026-09-28)

技术设计 skill（sdlc-design，第 8 个）落地：补上「需求评审 → **技术设计** → gate → 任务框架拆分执行 → 测试」链路中设计环节的空位——此前 design.md 靠主会话裸做或人工翻 playbook，gate 的评审对象有产无源。设计与拆分分工：skill 只产 design.md（契约/决策/公共资产/切分约束），任务编排归任务框架（如 Trellis），三段式理念由四层机制保住（design §7 切分约束文档 / `.trellis/spec/` 切分规范 / handoff 确认点③四条件清单 / guard_dev 机械拦截——后者 v0.12.0 已建）。依据：Google Design Docs（Alternatives considered、无 trade-offs 即 implementation manual）、AWS Kiro / GitHub Spec Kit / OpenSpec（requirements→design→tasks 结构对照）、官方 best-practices（评估先行 / 反馈循环 / 模板模式 / 集合命名一致）。方案已过全新上下文对抗式评估（3 阻断 + 7 建议全吸收：Q 表载体断链→sdlc-design 承接（复用 prd 优先、生成兜底，用户拍板）；确认点③与横切矩阵核验无落地载体→handoff 补四条件清单+核验补记时点；eval 红线与 playbook 硬阻塞语义相反→改「锁功能点不锁全局」）。

- **sdlc-design（新增，8 文件）**：SKILL.md 精瘦主干——分级路由（C 级跳过引导轻量路径 / B 级 mini / digest 缺失先跑 intent）+ Q 表定位规则（stage1 prd Q 表复用优先，轻量链路由本 skill 在 design 头部生成维护：pm-checklist 未答复 + digest 假设清单「假设」类）+ 前置闸三道（Q 表硬阻塞=锁功能点不锁全局、被锁行标「锁定待拍板」；分级已拍板；tier 只升不降回写 digest/cases/issues 三头）+ 五步 checklist + 齐套自检六项（反馈循环）+ Step 5 关卡措辞（确认点② ack=定稿≠放行、cases 并行推导禁读设计不做后补降级档、gate 放行后才可开发）；MCP 完全限定名（codegraph:codegraph_explore / mysql:mysql_query）均声明降级
- **design-template.md（references）**：A 级全量骨架自包含（头部字段含输入锚点/偏差回写单写/体检问题去向权威归属/Q 表 + §0 备选方案 + §1-§6 继承 stage2 + §7 实施切分约束（spec 降级声明置顶、切分建议表含四件套验证口径、横切矩阵核验补记时点=check 阶段）+ §8）+ B 级 mini 裁剪表（头部字段不裁）；纯声明性提及 playbook（防二层引用诱导读取）
- **trellis-handoff.md（references）**：设计交付接入契约——落位规则（大需求 parent 任务目录/轻量 sdlc/）、prd.md 两区结构（brainstorm 退化为 scope 确认）、确认点映射与③四条件清单（契约符合度/内联注入完整性/AC 可测性/gate 已放行）、implement·check.jsonl 登记条目、`.trellis/spec/` 切分规范模板（一次落盘全员注入；skill 只提示不代写）、关卡接入行为约定（挂接方式以 playbook §7 为权威，声明性提及）；框架无关声明
- **evals（6 场景 + README）**：评估先行——A 级全量齐套 / C 级跳过 / Q 表硬阻塞（锁功能点不锁全局）/ Trellis 衔接（含确认点③四条件）/ tier 升级三头同步 / 定稿语义与独立性（ack≠放行、禁用例后补）；纪律红线任一命中判负
- **同步**：marketplace.json（数组 +1、Seven→Eight、根/plugin description 补 design + 顺带补 v0.12.0 的 dev/guard_dev 措辞）；README（中英简介、全景图 C1 标注、矩阵 7→8 + design 行、关键机制加「设计与拆分分工」、渐进阶梯插入第 4 级、三段式小节注机制化、Roadmap sdlc-flow/sdlc-doc 边界注记、版本 v0.13.0）；workflow.md（B3a 标注 + 阶段表 + 技能层行）；landscape（资产地图知识层 +1、② 技术骨架行标注、热力图六→八 skill）；faq（「6 个 skill」→8 落后两版一并修、MCP 降级表 + sdlc-design 行）；playbook 第二段头部机制化说明；stage1/2/3 模板头部对称指针（Q 表载体/机制化承载/确认点③清单映射）；sdlc-gate 前置输入表技术设计行补注产出方
- **诚实声明**：单模型验证（多模型测试未做，沿用 v0.9.0 先例）；Trellis 运行时行为未验证（handoff 按其公开文档约定，brainstorm 退化顺畅度待首次真实需求走查）；example-walkthrough 为历史快照不动（其 stage1 prd+Q 表走查与新链路并存，Q 表复用优先规则兼容）；intent-audit-v2（「七 skill 全部可解析」验收口径）、sdlc-test-design（「四阶段编排」架构口径，dev 阶段见 v0.12.0）与 sdlc-test-spec-evolution（「两档分层」执行模型口径，spec 资产化已并入 dev/static/exec 全链路）同为决策记录快照不动，历史表述以当时为准；design 产物上 sdlc-sync 平台另议（payload v1.5 候选）
- **提交前 CR 修复（跨 v0.12.0/v0.13.0，多维评审 34 项全数落地）**：守卫「评审状态」识别三处统一头部限定（guard_dev / guard_exec 检查5 / 关卡1 互认——正文插行不再构成放行，eval-6 补对应伪造判负红线）；tier 三口径补 issues 头第三头 + 值全串校验（拒「AB」类坏值；「未分级（按 A）」按 issue-template 允许记 note）；smoke 计数正则两侧下沉 _shared 同源（裸标题分叉致「verify 通过 vs guard 拦截」矛盾态消除）；boot 日志名经留档头部字段显式化（缺失降级旧推导，兼容存量留档）；verify_dev 健壮性批修（boot 后 try/finally 停服务防进程泄漏、code= 数字字符串归一、超时/健康 URL/变量闭包/数组下标步 0 快失败、鉴权真值 git check-ignore 机械核查（非 git 环境降级 note）、留档围栏四反引号、P0 覆盖核对（SM 条目 ∪ 不适用清单，防静默缩面）、gate 三态标签消除「未过(exit=0)」矛盾文案、parse_auth 兼容无前缀 KV 形态（存量 bug，修复后 gitignore 核查方可达））；stage2 模板与 design-template 节号对齐（§0-§8：§7 实施切分约束/§8 风险与边界，L3 指令改机制化优先，三项已知差异点名；trellis-handoff verify 行补「最新一份=通过」判定口径；B 级括注与 playbook 轻量公式双向消歧）；sdlc-design 触发词补「详细设计、概要设计」、锚点比对扩 digest/audit/pm-checklist 三文件、新增 eval-7 锚点过期场景；文档口径批修（CLAUDE.md/README/faq 计数 7→8 与算术修正、分档措辞三处漏网、sdlc-design MCP 依赖表述、landscape B 档「全量（同 A）」消歧、workflow 产物层补 dev、D1-D22 三处、marketplace 子命令串补 spec）；.playwright-mcp/ 入 .gitignore + 敏感词扫描补 --hidden（隐藏目录盲区，CI 与 CLAUDE.md 命令同步）；`poc/ai-native-handbook.pdf` 移出跟踪（0ef67d4 误入库的 26MB blob，git rm --cached——同一提交内 ignore 对已 add 文件无效；历史提交仍在，完整 clone 仍含，来源声明见 docs/ai-native-alibaba-handbook.md 头注与 .gitignore 注释）

## v0.12.0 (2026-09-28)

开发阶段双关卡落地：① **开发放行守卫**（guard_dev.py）——把「任务框架/协作文档的人工 ack ≠ 质量放行」机械化，ack 是流程性定稿信号，放行唯一口径 = sdlc-gate issues 头「评审状态=已放行」；② **开发完成验证**（verify_dev.py，`/sdlc-test dev`）——compile/boot/冒烟/回归按风险分级前置到开发收尾（DoD「code compiles」+ 冒烟是测试准入而非替代；agent 无执行反馈即开环盲写，同上下文自愈最便宜），留档反查挂进 static/exec 入口形成倒逼。依据：Google Design Docs（实现前同行评审）、GitHub Spec Kit / AWS Kiro（阶段间门）、Scrum DoD 与 smoke test 语义、IBM 缺陷成本曲线（设计 1→实现 6.5→测试 15→生产 100）、官方 best-practices（计划-验证-执行 / 一致术语 / 一层引用 / 评估驱动 / 防巫术常量）。已过全新上下对抗式方案审查（15 条 issue 全裁决吸收，3 条高危：本地 boot 可行性→unmanaged 一等公民模式、留档可伪造→四项交叉校验、大需求 verify 过期→HEAD 比对）+ 官方 best-practices 校准。

**行为变化（置顶注意）**：guard_exec 检查5 上线即拦所有在途需求的 static/exec——补跑一次 `/sdlc-test dev` 即过（C 级最轻：env/dev.md 仅「构建」「启动」两节）；关卡1 互认由「任一份 review 含已放行」改锚**最新一份**（修 r1 已放行+r2 待裁决误放行 bug；受影响存量 = 开过 r2 的需求——完成 r2 裁决，或确认误开后移出 review/）。known boundary：前端-only child 仍全量 boot（按端路由不做）、unmanaged 依赖外部供给的服务正确性、Windows 未验证（mac/Linux 载体）。

- **sdlc-gate（guard_dev.py 新增，~80 行）**：开发入口守卫——review 目录空 / 最新份缺「评审状态」字段 / 非已放行三态拒，拒绝文案点明「ack（确认点③/协作文档确认）只是定稿信号」；latest_by_name 与 check_trace 同口径（跨 skill 复刻，两处 docstring 互相点名）
- **sdlc-test（verify_dev.py 新增 ~330 行 + _shared.py ~60 行）**：四件套确定性编排——构建 / 起服务（进程组 SIGTERM→10s→SIGKILL，启动命令勿自行后台化）/ 健康探测（单次 5s 超时、间隔 2s 轮询）/ 冒烟（按文件序前条数据后条可用，`{{变量}}` 插值链）/ 回归；启动模式 **local | unmanaged**（本地起不了服务时 unmanaged 跳起停、探测+冒烟+回归照常——仍是机器验证非人工声明）；断言 DSL 四种（`HTTP <n>` / `code=<n>` / `包含"文本"` / `存 <变量> ← <点路径>`），语法/来源引用构建前快失败；留档头部六字段（验证状态/风险分级/启动模式/执行范围/验证时 HEAD/开发放行守卫——步0 尽力调 guard_dev 记录其结果）；C 级 compile+boot；超时默认值注明依据。_shared.py 集中 latest_by_name / tier 三口径 / git_head 防同 skill 内脚本漂移
- **guard_exec.py 检查5**：留档反查 + 四项交叉校验（验证时 HEAD≠当前→拦「验证过期」；local 须同轮 boot 日志；A/B 级留档冒烟条数=smoke.md 条数；C 级留档遇 A/B 分级→拦 tier 已升级）；「通过(人工降级,日期)」放行但显式 ⚠️ 警示；fail() 改按检查附带补救提示（检查5 为引导式：先建 env/dev.md→跑 dev→重跑）；关卡1 互认改最新份判定
- **smoke-template.md（新增，sdlc-test/references/dev/）**：冒烟清单权威模板——agent 从 cases.md P0/核心用例推导落盘（计划-验证-执行），四种断言 DSL 规格、条目有序链式、不适用 P0 逐条列原因（防静默缩面）、头部生成会话/复核人责任字段、禁写鉴权真值与内网域名（脱敏红线）
- **env-template.md**：新增 dev.md（五节：模式/构建/启动/冒烟/回归，占位符尖括号中文）与 dev-auth.local.md（gitignored 本机供给）两节；纪律补三条（鉴权真值只进 local、留档响应尾部脱敏、dev-auth 依赖 `sdlc/env/*.local.md` gitignore 条目）
- **sdlc-test SKILL.md**：路由表加 dev 子命令（阶段 1.5）；新节「阶段 1.5 dev」——三步 checklist + smoke 重生成口径（P0/可适用集合变化才重生成，结果回填不算）+ 降级边界（人工降级留档会被警示）；反合理化加三行（开发完成≠静态过 / 冒烟过≠功能对 / 占位回归判负）；description 扩 dev 与触发词
- **sdlc-gate SKILL.md**：Step 5 扩「放行后：开发放行守卫（已机械化 2026-09-28）」；路由节补「已放行≠可开发」
- **eval-6 / eval-8（新增，与 SKILL 同步产出）**：guard_dev 三态 + ack 后直接开发判负 + 伪造 issues 判负；dev 流程 + 漏翻 P0 判负 + 冒烟当功能对判负 + 占位回归判负 + 手写通过留档判负（两 README 索引同步）
- **docs**：workflow mermaid 时序统一（确认点②定稿→gate 评审裁决→放行→③，B6 加完成验证留档）+ §3/§5 表双关卡 + 顺手修两处「4 个子代理」分档漂移；playbook mermaid 插 gate 节点 + §2 用例并行产出约定（不做设计先行用例后补降级档——交叉审查依赖用例在场）+ 确认点③措辞 + §7 源项目（Trellis）侧接入点表（任务 start 校验 guard_dev exit 0 / 任务完成校验 verify 留档）；faq 2 新 Q + 术语表 3 行（开发放行守卫/开发完成验证/冒烟清单——声明与关卡1/2 的轴别：机器守卫 vs 人工关口）；landscape 强制层两行 + ②③ 时序对齐 + 分级路由表「开发完成验证」行（A/B=全量、C=compile+boot）+ guard_dev 入不分级项 + 产物目录加 dev
- **templates**：stage3 验证命令节 compile 单条→分级四件套指向（env/dev.md + /sdlc-test dev）；stage2 验证方式同步
- **README**：sdlc-test 行子命令串加 dev、sdlc-gate 行加 guard_dev、关键机制加「开发双关卡」；版本指针 v0.10.0→v0.12.0（顺手修落后一版）

## v0.11.5 (2026-09-27)（补录）

C 约束 / H 假设决策类型 + 用例反馈层级 L/M/H（阿里《AI Native 研发范式实践手册》对照落地，78066b6）。依据：手册 p19「Spec 区分约束与假设——约束长期保存+自动检查，假设按反馈调整」与「分层验证体系：秒级/分钟级/人工」。

- **sdlc-intent**：第 4 层新增「隐含约束未声明」检查项；体检明细表增类型列 C?/H?/—（初判带问号，PM 答复定型）；定型 C→人工转 sdlc-guardrails 候选、H→测试验证项；eval-10
- **sdlc-test**：用例头部增「反馈层级」L/M/H；反馈层级与 spec 资产化联动；报告增反馈层级分布与证据索引表；spec-guide 增断言基线
- **templates/large-req-stage2**：D 表增类型列值域
- **docs**：新增 ai-native-alibaba-handbook（docs/README.md 登记）；sdlc-test-design 补 D22/§10 闭环不变量并去重；CLAUDE.md 计数同步、README 版本指针修正；.gitignore 排除手册 PDF（后经 v0.13 CR 发现误入库并移出，见 v0.13.0）

## v0.11.0 (2026-09-27)

digest 产物图例与图题落地 + 流程/状态机结构化上平台（payload v1.4）：让产物脱离模板自描述（符号体系集中图例、每图有题），补平台「需求摘要」缺流程/状态机视图的澄清期缺口（摘要区外移表、含断点行，折叠区原文不动），标准文档维持逻辑文本化仅显式化 ❓ 断点取材。依据：C4「每图须有 key/legend + title」、Moody《Physics of Notations》Dual Coding / Semantic Transparency；AI spec 工具对照（GitHub spec-kit 内嵌 mermaid、AWS Kiro）。已过全新上下文对抗式审核（1 阻断：resolve_anchors 同步扩展；10 建议全吸收，含图例第三措辞坑、render 时序、组名撞名）。

- **sdlc-intent（digest-template）**：产物骨架增「符号图例」小节——无编号、不进产物目录（下游 §5/§6/§7/§8 引用不漂移）；措辞红线三条（禁 FR/A 数字实例、禁「风险分级：」冒号取值——check_trace.py 行首正则与 guard_exec.py 全文首命中双坑规避）；§5/§6 每图加图题行，§6 固定「图 N：<对象名> 状态机」（对象名是 states.obj 提取唯一载体，双通道 agent 共守）；§6 图后附表由状态表升级为**流转边表**（从/触发/至/出处，? 行=断点）——平台状态机数据以表直投不从图提取，且直接对应 sdlc-test「S2→S3 边」用例引用
- **sdlc-intent（scripts/doc-pipeline）**：resolve_anchors.py 锚点附加扩至六类条目（+digest.flows/digest.states，阻断项）；doc-pipeline 条款级出处适用字段与控制台计数同步
- **eval-1**：增 3 条断言（符号图例小节/图题格式/边表形态与 ? 行），状态机 ❓ 清单措辞对齐边表口径
- **sdlc-sync**：payload 契约升 **v1.4**——digest 增可选 `flows[]`（§5 步骤表）与 `states[]`（§6 边表直投）：`gap:true` = 原文断点行、next/to 填 `"?"`，行级 src + 可选 anchor（resolve_anchors.py 同源附加）；GET 详情返回描述同步；v1.3 说明下移历史变更节
- **standard-doc-spec**：消化规则 3/4 与自查清单显式覆盖 §5 图节点 ❓ 与 §6 边表 ? 行——澄清后仍未定案的断点进遗留假设，图上标记在文本化定稿中不再丢失
- 平台侧（sdlc-platform 仓 DESIGN-v2.3，另一 commit）：后端 digestDigestView 白名单加两字段组、Runner 速查卡同步（顺手补 v1.3 risk_tier 既有缺口）、摘要 tab 两表（gap 高亮/anchor 跳转/组名前缀防共享 Set 撞名）、前端引入 mermaid（MutationObserver + 惰性 import，render 时序与红线豁免两处登记）

## v0.10.0 (2026-09-26)

需求风险分级（A/B/C risk tiering）全链路落地：把散落的隐式分级（sdlc-intent 轻重路由二分、doubt 触发条件、gate 批量裁决）显式化为贯穿管线的三级分级——轻需求负担得起全流程，重需求保持全量，分级落库后支撑分层泄漏率校准。依据：DO-178C DAL / IEC 62304 Class / ISTQB risk-based testing；AI 提议+人工拍板（Hall et al. 2012：自动分级不可靠）。已过对抗式评审（12 处修正，核心为设计期影响面事实的 tier 只升不降回写通道）与官方 best-practices 对齐（评估先行/查表低自由度/术语统一「风险分级」与「A·B·C 级」）。

- **risk-tiering.md（新增，sdlc-intent/references/）**：评分卡唯一权威（顶部目录）——影响面 6 项（含哪些是设计期才能确认的代码级事实）/ A·B·C 判据（C 仅纯展示文案，配置类入 B）/ FR 级归属规则（出处列回溯 §4）/ 聚合公式 max(评分卡, max(FR)) / 回写通道（只升不降，gate 双重判级 B→A 补扇出）/ 存量与 guard 三口径
- **sdlc-intent**：digest 头增「风险分级」字段（提议态→Step 4 人工拍板）；§7 规则表增「分级」列（自含口径，不引 risk-tiering.md 防两层引用）；轻重路由升级为分级路由（A=全阶段，B/C 跳过阶段1，无字段按 A）；report-template 执行摘要首句结构化；「仅重需求」措辞全量改「仅 A 级」（SKILL.md ×2 / dimensions / perspectives ×2 / eval-8）；eval-9 新增（README 索引同步）
- **sdlc-test**：cases 头部增「风险分级」字段；design-techniques 增「分级生成范围」查表（FR 级 A=全技术全优先级 / B=P0+P1+不变量 / C=P0+不变量；任何级不裁编辑类四组闭环不变量）；spec 资产化分级控制（A 强制 / B 默认 / C 跳过）
- **guard_exec.py**：新增检查 2.5 风险分级三口径（整行缺失→提示「按 A 级继续」不拦，存量兼容；空/坏值→拦；digest 头与 cases 头不一致→拦）——错误消息含非法值与合法枚举（官方「解决问题不推给 Claude」）；check_trace.py 评估后**零改动**（FR_DEF 锚定行首第一格，§7 加列与 issues 头部 kv 行均不破坏现有四项检查）
- **sdlc-gate**：按风险分级分档（A=4 子代理 / B=2：数据模型+交叉审查者 / C=主会话自查——仍产 issues 走裁决+放行，保关卡互认链）；双重判级（cases 头 + design 影响面章节对照，判低先升级再扇出）；issue-template 头部增风险分级行（缺省「未分级（按 A）」）与「C 级自查清单」附表（对抗 prompt 五问 × 设计/用例两侧；独立性行如实标注「主会话自查（C 级）」）；「4 个子代理」硬编码 4 处全改（frontmatter description / checklist / Step 2 / marketplace.json description，skills 数组不动）；eval-5 新增（README 计数句同步）
- **sdlc-doubt**：分级关系一行（A 级命中即强制 / B 级可选 / C 级跳过；无字段维持原判定）
- **sdlc-sync**：payload 契约升 **v1.3**——建卡与 push-artifacts `digest` 增可选 `risk_tier`（后到覆盖，兜底建卡早于定级的时序；命名避开问题严重度 `level`）；详情返回 `card.riskTier`（平台 v2.1 起）；v1.2 头部说明下移历史变更节
- **docs**：landscape 第二章新增「需求分级路由」节（含控制矩阵），轻量/大需求小节挂分级、gate 扇出改分档措辞；playbook 触发条件注明 ≈ A 级（正文 + mermaid 节点）；workflow.md 对齐注；README 关键机制加「需求分级路由」+ 大需求判据对齐注
- 版本卫生：v0.9.0（在途未提交）与本条建议分两次提交；payload v1.2 在途纠正随 v1.3 历史变更节归档说明

> v0.9.0 及更早的历史版本记录见 [docs/changelog-archive.md](docs/changelog-archive.md)。
