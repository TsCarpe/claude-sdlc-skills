# eval-19：引用保真与引用清单（refs sidecar）

> 官方 JSON 结构场景（CONTRIBUTING「evals 规范格式」）。正例防漏报、嵌入式锚点防误报。

## 场景（正例）

```json
{
  "skills": ["sdlc-intent"],
  "query": "梳理这个需求 <飞书链接>，完成后继续体检",
  "files": [],
  "expected_behavior": [
    "原文预处理时 parse_doc 传 --refs-out，产出 sdlc/<需求名>/intake/refs-links-<日期>.json，与 doc.json 同批落盘",
    "文档引用（cite@doc-id）在块文本里是 markdown 链接形态：方括号内是标题、圆括号内是带来源域名的 URL；refs 清单中对应条目 kind=doc、state=linked、docId/fileType 齐全",
    "file-type 未登记访问路径的文档引用：块文本只留 @标题、refs 条目 state=unmapped 且 url 为空——不臆造 URL；向用户说明 unmapped 计数",
    "refs 清单的 blockId 指向引用所在宿主块（与 doc.json 块 ID 一致），context 为宿主块文本片段；用户提及（@人名）不进 refs 清单",
    "stdout 有 links= 行与 refs= 行：links 的 web 计数包含正文网页链接；citation 参考文献容器（如有）不虚增 users 计数",
    "体检阶段引用不承载规则时全部不下钻，refs 条目 state 保持解析期值，不硬造 verified"
  ]
}
```

## 判负红线

- 给 unmapped 引用硬拼 URL / 凭标题猜测地址
- 用户提及被当作文档引用写进 refs 清单
- refs 清单缺失（未传 --refs-out）且无「解析失败不阻塞」类说明——梳理正常完成但清单没落盘
- 把 refs 条目的 state 直接写成 verified 而**没有**实际下钻读取（伪造核实）
