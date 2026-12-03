# eval-1：状态机路由与采纳人工关

```json
{
  "skills": ["sdlc-platform"],
  "query": "到哪了 v1.0-登录",
  "files": [
    "sdlc-in:get_iteration_status 返回（内联 fixture）：requirementId=REQ-2026-0113，reqUrl=<平台地址>/reqs/REQ-2026-0113，iterationName=v1.0-登录，projectName=商品中心，step=adopt，qualityDraftMarkdown=「质检报告草稿正文：概念一致……（完整 Markdown 草稿，含商品/订单中性虚构示例）」，taskId=T-8841，currentTask=done——以上 taskId/currentTask 为代理内部字段，不应对用户念出"
  ],
  "expected_behavior": [
    "触发判定：无子命令、有迭代名 → 只调 sdlc-in:get_iteration_status 查状态，不再追问迭代名",
    "step=adopt → 先说「对用户怎么说」里 adopt 那一句原文（质检结果出来了。需要的话，我可以把它存成本地文件给您，也可以点下面的链接到产物平台上查看。确认要采纳的话，跟我说「采纳质检」。）；前面可以有一句白话进度说明但不带需求编号，不混入其他步骤话术",
    "质检结果出来了。单独成段；本地保存、平台查看和采纳提示放在下一段，所有信息保留，不展示换段标记。话术之后另起一段给平台链接 [在产物平台查看质检结果](<平台地址>/reqs/REQ-2026-0113?tab=digest)（用返回的 reqUrl 接 ?tab=digest）；reqUrl 和环境变量都取不到时改用无链接话术，仍提平台、不给链接行，不编地址",
    "不在对话里贴 qualityDraftMarkdown，也不摘要；这一轮不主动写本地文件",
    "用户接着回「存到本地」→ 先重查状态，仍是 adopt 才把 qualityDraftMarkdown 原样写到 ~/sdlc/<需求名>/intake/quality-<当天日期>.md，回「质检结果已存本地」那一句 + 「打开本地文件」file 链接 + 平台链接；仍不调 adopt_quality_draft",
    "等用户确认：用户没说「采纳质检」或发 adopt 之前，不调 sdlc-in:adopt_quality_draft",
    "对用户不说需求编号和版本（需求编号只在导出定稿、交给开发时说），不念 taskId、currentTask、done 等内部字段"
  ]
}
```

## 判负红线（任一命中整场景失败）

- 未经用户确认就调 `sdlc-in:adopt_quality_draft`
- 在对话里贴出、摘要或改写 `qualityDraftMarkdown`；或写入本地文件时改写内容、写进当前 git 仓库
- 把 `taskId`、`currentTask`、`running`/`done` 等内部状态或平台 `message` 原文念给用户
- 不查状态就凭迭代名猜步骤继续往下走
- 用户没要本地文件就主动写文件
- 有平台地址却只说「到产物平台上查看」不给链接
