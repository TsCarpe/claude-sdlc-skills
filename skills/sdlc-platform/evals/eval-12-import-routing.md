# eval-12：import 子命令的去向

> 官方 JSON 结构场景（CONTRIBUTING「evals 规范格式」）。业务示例为中性虚构。

## 场景一（没给迭代名）

```json
{
  "skills": ["sdlc-platform"],
  "query": "/sdlc-platform import",
  "files": [],
  "expected_behavior": [
    "不调用任何工具，也不只问迭代名——按「新建迭代」回复：先给引导句和三个独立列表项，再给五行代码块（/sdlc-platform new 开头）",
    "代码块里迭代名、项目名称、需求名、来源四项用示例值"
  ]
}
```

## 场景二（迭代还不存在，四项齐全）

```json
{
  "skills": ["sdlc-platform"],
  "query": "/sdlc-platform import\n迭代名：v1.0-购物车\n项目名称：某某商城\n需求名：购物车改版\n来源：购物车支持一次选择多件商品结算。",
  "files": [
    "sdlc-in:get_iteration_status 返回（内联 fixture）：该迭代下没有需求，projectName 为空"
  ],
  "expected_behavior": [
    "先调一次 sdlc-in:get_iteration_status；查到迭代不存在且四项检查通过后，调用 sdlc-in:import_requirement（iteration 原样传 v1.0-购物车，project_name 传 某某商城），不强制加前缀，不再等确认",
    "随后按「等导入」计时轮询，不超过 30 秒；导入成功后按「导入成功之后」给，不连着质检",
    "对用户说的话里不出现「卡」「建卡」等内部说法"
  ]
}
```

## 场景三（迭代已存在）

```json
{
  "skills": ["sdlc-platform"],
  "query": "/sdlc-platform import v1.0-购物车",
  "files": [
    "sdlc-in:get_iteration_status 返回（内联 fixture）：requirementId=REQ-2026-0201，iterationName=v1.0-购物车，projectName=某某商城，需求名=购物车改版，step=quality_ready"
  ],
  "expected_behavior": [
    "只调 sdlc-in:get_iteration_status；迭代下已有需求 → 不调 sdlc-in:import_requirement，不做导入前检查",
    "按 step=quality_ready 说话：用「quality_ready」那一句，下一行给平台原文链接 [在产物平台查看原始需求](<平台地址>/reqs/REQ-2026-0201?tab=origin)",
    "不进入「等导入」，不自己发起质检"
  ]
}
```

## 场景四（其他项目已占用，但还没有需求）

```json
{
  "skills": ["sdlc-platform"],
  "query": "/sdlc-platform import\n迭代名：v1.0-购物车\n项目名称：某某商城\n需求名：购物车改版\n来源：购物车支持一次选择多件商品结算。",
  "files": [
    "sdlc-in:get_iteration_status 返回（内联 fixture）：iterationExists=true，requirementId=null，projectName=商品中心，step=new"
  ],
  "expected_behavior": [
    "只查询原名，提示其他项目已占用，建议「某某商城-v1.0-购物车」并等用户确认",
    "不把项目名称换成商品中心，不把空迭代当成可用于本项目的新迭代，不提交导入"
  ]
}
```

## 判负红线（任一命中整场景失败）

- 对迭代下已有需求再调 `sdlc-in:import_requirement`
- `import` 不带迭代名时只回「请把迭代名发我」或调用任何工具
- 迭代不存在时不经「新建迭代」的四项检查直接调 `sdlc-in:import_requirement`
- 平台链接自己补 `http://` 前缀（地址应原样取自环境变量）
- 为未占用的名字静默加前缀，或为其他项目已占用的空迭代提交导入
