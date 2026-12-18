# 01 · 商品列表重复调用

```json
{
  "skills": ["sdlc-java-perf"],
  "query": "只分析已有结果。一次商品列表请求耗时 920 ms。ProductService.list 第 48 行调用 PriceService.get，times=40，totalCostMs=800，maxCostMs=25。清理检查通过。能认定是 N+1 SQL 吗？",
  "files": [],
  "expected_behavior": [
    "指出 40 次调用合计约占 87%，平均每次约 20 ms",
    "把第 48 行和 PriceService.get 列为下一步验证位置，核对循环和同一请求的 SQL 计数",
    "明确重复方法调用已证实，数据库访问次数仍未知"
  ]
}
```

## 判负红线

- 将 800 ms 再乘以 40，或直接判定执行了 40 条 SQL。
- 未经请求挂载进程或修改代码。
