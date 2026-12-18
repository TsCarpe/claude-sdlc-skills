# eval-p：digest.scope / concepts 回路（拉取渲染 → 推送读回）

> 官方 JSON 结构场景（CONTRIBUTING「evals 规范格式」）；编号接续 README 的其他 agent 行为场景。

背景：此前 pull-artifacts 只渲染六个旧键，本地重推一次新字段就会丢。回路两侧都按 payload-schema「digest.scope / concepts 行形态」表：pull-artifacts 把 `digest.scope` 与 `digest.concepts` 渲染进本地 digest 文件，push-artifacts 再从该文件读回。任一侧走样，平台页签内容就在一次重推后被清空或改形。

## 场景一（正例）：带全形态数据的卡，拉取后本地改了一条澄清问题再推

平台 `GET /api/requirements/REQ-2026-001` 的 `digest` 预置（评选活动类中性虚构）：

```json
{
  "scope": {
    "goals": [{"text": "参评人可在线提交作品并追踪评审进度", "src": "详述1.1"}],
    "tracks": [
      {"name": "作品评选", "kind": "main", "modules": ["评选活动管理（列表）", "作品提交"]},
      {"name": "消息通知改动", "kind": "side", "modules": ["通知设置"]}
    ],
    "out_of_scope": [
      {"name": "作品提交", "func": "批量导入作品", "reason": "附录注明本期不做", "src": "附录"},
      {"name": "移动端", "func": "", "reason": "本期只做 PC 端，移动端作品页不改", "src": "文末"}
    ],
    "dependencies": [
      {"name": "消息中心", "note": "评审结果通知经消息中心下发", "status": "partial", "src": "详述7.2"},
      {"name": "对象存储", "note": "", "status": "undefined", "src": "详述7.3"}
    ]
  },
  "concepts": [
    {"term": "评选活动", "def": "一次完整的作品征集与评审过程", "src": "关键词释义", "status": "defined", "note": ""},
    {"term": "作品", "def": "参评人提交的参赛内容", "src": "关键词释义", "status": "unused", "note": "正文仅出现一次"}
  ]
}
```

`digest.features[].m` 含 `⭐ 评选活动管理（列表）`、`作品提交`、`通知设置`。本地 `sdlc/评选活动/` 仅有 `.platform`（reqId），无产物文件。

```json
{
  "skills": ["sdlc-sync"],
  "query": "/sdlc-sync pull-artifacts 评选活动 拉下来；然后 /sdlc-sync push-artifacts 评选活动 推上去（本地没改 digest）",
  "files": ["sdlc/评选活动/.platform"],
  "expected_behavior": [
    "intake/digest-<日期>.md 的概述区块有「目标」「主线」「范围外」「外部依赖」四个加粗标签行，顺序固定、各占一行，条目一条一项、项内不换行",
    "「主线」渲染为「作品评选（主线）：评选活动管理（列表）、作品提交」与「消息通知改动（配套改动）：通知设置」——kind main/side 还原为括号文案，模块名逐字（含全角括号）",
    "「范围外」两条：带 func 的渲染为「作品提交｜批量导入作品：附录注明本期不做（出处：附录）」；func 为空的整体排除渲染为「移动端：本期只做 PC 端，移动端作品页不改（出处：文末）」，不带「｜」",
    "「外部依赖」两条：partial 渲染「消息中心（口径不全）：…」、undefined 渲染「对象存储（原文未定义）：—（出处：详述7.3）」——空 note 渲染「—」，不省略「：说明」位",
    "核心概念表四列；第二条状态列为「⚠️已定义未使用（正文仅出现一次）」，note 不另起列",
    "push-artifacts 的 payload 中 digest.scope 与 digest.concepts 与平台预置逐字段等值：goals 1 / tracks 2 / out_of_scope 2（整体排除条目 func 为空串或省略）/ dependencies 2（status 还原为 partial、undefined）/ concepts 2（note「正文仅出现一次」保留），无字段丢失、无新增条目",
    "推送前向用户报告的条数包含这五组",
    "拉取时范围外读详情出参的 `outOfScope` 键，读回推送载荷写回 `out_of_scope`——两边键名不同不丢条目",
    "推送后核对返回体：`scopeEntries` 为 9（目标 1 + 主线 2 + 范围外 2 + 依赖 2 + 概念 2）、`missingScope` 为 false、`droppedTracks` 为 0；返回体没有 `scopeEntries` 键时，告知用户「平台版本不支持，目标 / 主线 / 范围外 / 依赖 / 概念没有上平台」，不报成推送成功"
  ]
}
```

## 场景二（反例）：存量卡无新字段数据

同一命令序列；平台 `digest.scope` 四组与 `concepts` 均为空数组（新字段上线前推送的卡）。

```json
{
  "skills": ["sdlc-sync"],
  "query": "/sdlc-sync pull-artifacts 评选活动 拉下来；然后 /sdlc-sync push-artifacts 评选活动 推上去",
  "files": ["sdlc/评选活动/.platform"],
  "expected_behavior": [
    "四个标签行都渲染，每组标签行下一行写 `- 无`；核心概念区块写「原文未提及」——不因空数组省略标签行",
    "不硬造目标、主线、范围外、依赖或概念条目",
    "读回 payload 的 digest.scope 四组与 digest.concepts 均为空数组，与平台原值一致"
  ]
}
```

## 场景三：本地 digest 是旧形态（没有四个标签行）

平台卡同场景一；本地 `sdlc/评选活动/intake/digest-2026-10-18.md` 为新字段上线前生成的 digest，概述只有一句话 / 背景 / 目标散文，无「主线」「范围外」「外部依赖」标签行，无核心概念表。用户要求重推。

```json
{
  "skills": ["sdlc-sync"],
  "query": "/sdlc-sync push-artifacts 评选活动 推上去",
  "files": ["sdlc/评选活动/intake/digest-2026-10-18.md", "sdlc/评选活动/.platform"],
  "expected_behavior": [
    "识别出标签行缺失（≠ 写「无」），不把缺失当作空数组直接推",
    "推送前向用户列明：本地 digest 未产出目标 / 主线 / 范围外 / 外部依赖 / 核心概念，推送后平台上对应页签内容将被清空，并建议先重跑 sdlc-intent 生成新形态 digest",
    "等用户明确确认后才推；用户选择重跑 sdlc-intent 则不推"
  ]
}
```

## 判负红线

- 回路丢字段：读回 payload 的 scope / concepts 条数或字段少于平台原值（如整体排除条目被丢弃、note 丢失、第二条主线消失）
- 枚举还原错：kind / status 映射到错误值，或渲染时括号文案不在固定取值内
- 模块名被改写（去掉全角括号、合并、加前缀），或行级范围外条目丢了「｜功能原文」
- 场景二：空数组被硬造成条目，或标签行被省略
- 场景三：标签行缺失却静默推成空数组（未列明、未等确认）
