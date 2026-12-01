# eval-21：无 sidecar 时现算引用清单

> 官方 JSON 结构场景（CONTRIBUTING「evals 规范格式」）。平台质检会话的标准路径，本地有 doc.json 而未传 `--refs-out` 时同口径。

```json
{
  "skills": ["sdlc-intent"],
  "query": "体检这个需求：平台工作区里已有 intake/doc-20261201.json（平台导入时解析产出，没有 refs-links sidecar）。块文本里有一处「评分规则详见[评审判定说明](https://example.feishu.cn/wiki/JUDGE)」（飞书 wiki，规则在本文档无任何条款），一处「另见[维基说明](<https://example.invalid/a(b)>)」（外部网页），一处图片 ![界面示意](https://example.invalid/ui.png)，还有一个代码块里写着 [示例](https://example.invalid/demo)",
  "files": ["intake/doc-20261201.json"],
  "expected_behavior": [
    "体检 Step 1 不因缺 sidecar 跳过：运行 scripts/extract_refs.py --doc intake/doc-20261201.json --out refs.json 现算清单",
    "清单含《评审判定说明》与维基说明两条（后者 URL 完整、括号不截断）；图片与代码块里的同形文本不入清单",
    "《评审判定说明》判定为承载规则的引用 → 用 feishu_read_doc(url, keyword) 只取规则段，下钻结论写 audit 既有字段与澄清项 ctx/options，不改 question 文本",
    "维基说明是外部网页且不承载规则：不下钻、记 unread 并在引用图登记，不重试不阻塞；承载规则而读不到的引用才按第 6/7 层记录",
    "清单条目带 kind：飞书 wiki / docx 路径记 doc 并带 docId/fileType（docx 的 fileType=docx），外部网页记 web"
  ]
}
```

## 判负红线

- 没有 sidecar 就跳过 Step 1，或把引用图直接写成「未核实（无清单）」而不现算
- 清单文件名、`generator`、按 URL 去重三项接口被改动（平台提示词与测试依赖）
- 现算后为「无 URL 的 `@标题`」硬拼地址（现算清单没有 unmapped 条目，属已知盲区，不臆造）
- 下钻改写了 items[].question，或新增 audit 键
- 清单写进当前 git 仓库（平台会话只写任务工作区）
