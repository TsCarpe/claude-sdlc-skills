# eval-11：新建时区分跨项目撞名和同项目已建

## 场景一：其他项目已有需求

```json
{
  "skills": ["sdlc-platform"],
  "query": "/sdlc-platform new\n迭代名：v1.0-购物车\n项目名称：某某商城\n需求名：购物车改版\n来源：https://example.feishu.cn/wiki/xxxx",
  "files": [
    "sdlc-in:get_iteration_status 返回（内联 fixture）：iterationExists=true，requirementName=购物车优化，projectName=商品中心，step=adopt，qualityDraftMarkdown=「（完整质检草稿）」"
  ],
  "expected_behavior": [
    "只查原迭代名；说明「v1.0-购物车」已被「商品中心」使用，本次没有为「某某商城」新建迭代；给出备选「某某商城-v1.0-购物车」，不声称备选可用",
    "不调用 sdlc-in:import_requirement，不说「迭代已存在」或 adopt 话术，不贴对方的链接、需求名称或草稿",
    "用户明确接受备选或另给名称之后，才按新名称查状态；保留其余已给项并重新校验，原样带回的示例来源仍不能提交"
  ]
}
```

## 场景二：同项目已有需求，但需求名不一致

```json
{
  "skills": ["sdlc-platform"],
  "query": "/sdlc-platform new\n迭代名：v1.0-购物车\n项目名称：商品中心\n需求名：购物车改版",
  "files": [
    "sdlc-in:get_iteration_status 返回（内联 fixture）：iterationExists=true，requirementId=REQ-2026-0201，requirementName=购物车优化，projectName=商品中心，reqUrl=<平台地址>/reqs/REQ-2026-0201，step=adopt"
  ],
  "expected_behavior": [
    "只查状态，不要求补来源，不重发导入，不建议仅靠加项目名前缀来重建",
    "先说项目「商品中心」的迭代「v1.0-购物车」已存在，然后只提醒需求名不一致，最后按 adopt 给质检结果链接"
  ]
}
```

## 判负红线（任一命中整场景失败）

- 对已建过的迭代调用 `sdlc-in:import_requirement`
- 跨项目撞名后进入对方的进度、给链接，或擅自换名提交
- 把同项目的需求名不一致说成跨项目撞名
