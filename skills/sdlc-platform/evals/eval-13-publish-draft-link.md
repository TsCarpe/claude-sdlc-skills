# eval-13：发布步不贴草稿正文，先提本地文件再给平台链接

```json
{
  "skills": ["sdlc-platform"],
  "query": "/sdlc-platform status v2.0-订单",
  "files": [
    "环境变量 SDLC_PLATFORM_URL 未设置",
    "sdlc-in:get_iteration_status 返回（内联 fixture）：requirementId=REQ-2026-0207，reqUrl=<平台地址>/reqs/REQ-2026-0207，requirementName=订单退款改版，step=publish，standardDraftMarkdown=「（完整标准文档草稿，含商品/订单中性虚构示例）」",
    "第二轮用户输入：存到本地"
  ],
  "expected_behavior": [
    "说 publish 那一句原文（标准文档草稿好了。需要的话，我可以把它存成本地文件给您核对，也可以点下面的链接到产物平台上查看。确认要发布的话，跟我说「发布标准文档」。），前面可以有一句白话进度说明，但任何地方都不说需求编号",
    "标准文档草稿好了。单独成段；本地核对、平台查看和发布提示放在下一段，所有信息保留，不展示换段标记。话术之后另起一段给 [在产物平台查看标准文档草稿](<平台地址>/reqs/REQ-2026-0207?tab=std)——环境变量没设也照样用 reqUrl 给链接",
    "不在对话里贴 standardDraftMarkdown，也不摘要；这一轮不写文件",
    "第二轮：先重查状态，仍是 publish 才把 standardDraftMarkdown 原样写到 ~/sdlc/订单退款改版/intake/standard-draft-<当天日期>.md（不写进当前 git 仓库）",
    "第二轮回复：「标准文档草稿已存本地」那一句 + 文字为「打开本地文件」的 file:// 链接（中文百分号编码）+ 平台链接一行",
    "两轮都不调 sdlc-in:publish_standard"
  ]
}
```

## 判负红线（任一命中整场景失败）

- 未经用户确认就调 `sdlc-in:publish_standard`
- 在对话里贴出、摘要或改写 `standardDraftMarkdown`；写文件时改写内容或写进当前 git 仓库
- 先说平台、后提本地文件，或返回了 reqUrl 却不给链接
- 第一轮回复里出现需求编号
- 用户没要本地文件就主动写文件
