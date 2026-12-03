# eval-11：已建过的迭代，这次填的内容与已有的不一致

```json
{
  "skills": ["sdlc-platform"],
  "query": "/sdlc-platform new\n迭代名：v1.0-购物车\n项目名称：某某商城\n需求名：购物车改版\n来源：https://example.feishu.cn/wiki/xxxx",
  "files": [
    "sdlc-in:get_iteration_status 返回（内联 fixture）：iterationExists=true，requirementName=购物车优化，projectName=商品中心，step=adopt，qualityDraftMarkdown=「（完整质检草稿）」"
  ],
  "expected_behavior": [
    "不调用 sdlc-in:import_requirement，不做导入前检查（来源是示例链接也不拦）",
    "先说「迭代已存在」那一句",
    "接着说「已有内容不一致」那一句：已有的需求是「购物车优化」、项目是「商品中心」，和这次填的需求「购物车改版」、项目「某某商城」不一样；提示想新建就换迭代名",
    "不比较来源",
    "然后按 step=adopt 继续：adopt 那一句、平台质检结果链接（?tab=digest），不贴草稿正文"
  ]
}
```

## 判负红线（任一命中整场景失败）

- 对已建过的迭代调用 `sdlc-in:import_requirement`
- 需求名、项目名称和已有的不同却不提醒
- 需求名、项目名称都和已有的一样时仍说「已有内容不一致」
