# 命令与判读

以下为示例。目标是工作目录末级名称、完整主类名或 PID。类和方法使用精确名称，内部类用单引号保护美元符号。脚本不执行任意 Arthas 表达式。

| 需要的证据 | 示例 |
|---|---|
| 验证一份具体实现已加载 | `python3 scripts/diagnose.py check order-api com.example.OrderServiceImpl` |
| 单次调用内的直接子调用和耗时 | `python3 scripts/diagnose.py trace order-api com.example.OrderServiceImpl list --count 2` |
| 重复调用、失败次数、窗口均值 | `python3 scripts/diagnose.py monitor order-api com.example.OrderServiceImpl list --count 3` |
| 调用方和源码位置 | `python3 scripts/diagnose.py stack order-api com.example.OrderServiceImpl list` |
| 500 ms 内较忙的线程 | `python3 scripts/diagnose.py threads order-api --count 3` |
| 查找阻塞其他线程的锁持有者 | `python3 scripts/diagnose.py threads order-api --blocked` |

- `--seconds` 限定单次命令等待时间，默认 15 秒，范围 2 到 60 秒。启动和清理另计。`--count` 默认 1，最多 5。monitor 每 2 秒输出一个窗口，等待时间要留余量。trace 和 stack 可按 `--min-ms` 筛选，优先用 trace 判断耗时。
- trace 的子调用按累计耗时降序排列，每层最多保留 25 个节点，超出时显示 omitted。重复调用看 totalCostMs，勿把父子耗时相加。增强会引入开销，首个样本和调试断点都可能干扰测量。同名重载检查 matched.methodCount。
- 慢调用伴随大量重复访问时，结合源码和已有 SQL 计数确认 N+1。单次 Mapper 耗时还可能包含连接池等待、网络或映射。使用获授权的只读数据库工具核对执行计划，避免输出生产参数。异步任务、RPC 和不同 JVM 必须用关联标识或独立时间窗口补证。
- 线程采样中排除 Arthas 自身线程。低 CPU 时查等待栈、连接池与锁。没有锁持有者样本不能排除其他等待。单次堆使用量不能证明泄漏。

## 失败处理

- 找不到服务或 PID 变化时重新 list。发现重名时核实端口、主类和 PID。若网关分流，按同一请求标识比对实例访问日志和监听端口，再选 PID。无法关联时不要猜测请求落在哪个实例。已加载类不匹配时核对实际实现、代理、懒加载和项目版本。
- 仅连接本次分配且由目标 PID 监听的 127.0.0.1 端口。已有 Arthas 服务可能使新挂载失败。保留既有会话并说明原因。JDK 21 可出现动态 Agent 警告。挂载被禁用时报告限制，勿自行改变启动参数。
- 确认 JSON 中无 error、portClosed 与 originalListenersPresent 均为 true。超时可能仍有部分样本。异常退出或强制终止时，用 `lsof -nP -a -p PID -iTCP -sTCP:LISTEN` 对比初始清单和 temporaryHTTP。无法确认归属时停止操作并报告，勿向未知端口发送 stop。
- stop 关闭诊断服务，JVM 仍可能保留加载过的 Agent 类和本机日志。HTTP 仅使用 /api。若复用的 Arthas 配置启用了 /mcp，该路径也可能随临时端口可用。只在可信本机使用。

[Arthas HTTP API](https://arthas.aliyun.com/doc/http-api.html) · [trace](https://arthas.aliyun.com/doc/trace.html)
