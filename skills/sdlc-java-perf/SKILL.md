---
name: sdlc-java-perf
description: "在 macOS 本地用 Arthas 诊断 Java 服务的慢接口、重复调用、CPU 热点和线程阻塞。识别 IDEA 多实例与混合 JDK，限时采样并核验清理。Diagnoses slow Java endpoints, repeated calls, CPU hotspots and blocked threads in local JVMs on macOS with Arthas. Use when 用户说接口慢、查 Java 性能、跟踪方法耗时、排查 N+1、查锁竞争、用 Arthas 看调用栈。用法：/sdlc-java-perf 服务名或 PID + 现象"
license: MIT
metadata:
  display-name: "SDLC·Java 性能诊断"
  version: "1.0.0"
---

# Java 性能诊断（sdlc-java-perf）

> **定位**　开发与联调时按需采样，找出一次请求的时间花在哪个方法、同一调用重复了几次，以及哪些结论还缺证据。仅解释概念或审查静态代码时无需挂载。

**前置依赖**　macOS、Python 3.9+ 标准库、目标进程使用的完整 JDK、本机 Arthas 4.x 解压目录。优先读取 `ARTHAS_HOME`，默认 `~/Downloads/arthas-bin`。通过回环 HTTP 诊断，无需为项目配置 MCP。

**路径基准**　脚本和参考文档均相对本文件所在目录。执行时把示例中的脚本路径解析为绝对路径，保留业务项目工作目录。

## 按现象选动作

| 用户意图 | 首选动作 | 观察重点 |
|---|---|---|
| 「找一下本地服务」「确认能否挂载」 | `list` → 必要时 `check` | PID、主类、JDK、监听端口、实际 Arthas 版本 |
| 「订单列表有时要两秒」 | `trace` | 直接子调用的累计耗时和次数 |
| 「查了多少次」「谁在反复调用」 | `monitor` 或 `stack` | 分窗口统计或调用来源 |
| 「CPU 飙高」「线程卡住」 | `threads` 或 `threads --blocked` | 热点栈、等待状态、锁持有者 |

参数、输出字段及异常处理见 [命令与判读](references/diagnostics.md)。

## 工作流

- [ ] **① 锁定实例**　执行 `python3 scripts/diagnose.py list`，按工作目录名、主类、端口核对用户指定的本地开发 JVM。同名实例以 PID 区分，重启后重新发现。经网关分流时用请求标识比对实例日志。无法唯一定位时先澄清。
- [ ] **② 选择采样点**　确认接口、复现条件和基准耗时。按项目规则定位路由及实际实现类。有 CodeGraph 时用它查看调用路径。只有连接验证才单独跑 `check`，采样命令已核验目标类。
- [ ] **③ 采集与复现**　按下例替换目标、类和方法。在可轮询的终端启动采样，看到 `Sampling` 后留出约一秒增强时间，再复现已获授权的只读请求或请用户操作。等脚本返回完整 JSON。
- [ ] **④ 核验与下钻**　每轮先核实无 `error`、`portClosed` 和 `originalListenersPresent` 均为真。检查 `matched`、`timedOut`、`samples`。无样本时核实流量和方法，必要时去掉阈值复测一次。沿 `totalCostMs`、`times` 和行号追踪最耗时的下一层。不同请求分开解释。
- [ ] **⑤ 交付结论**　列出服务与 PID、采样条件与样本数、关键方法及源码行、实测耗时与次数、清理结果。分开写已证实的事实和待验证的推断，给出最小改动及同条件复测办法。没有足够证据时说明缺口。

```sh
python3 scripts/diagnose.py trace order-api com.example.OrderController list --min-ms 300 --count 2 --seconds 30
```

## 纪律红线

- 只有 `list` 不挂载。其余动作会临时加载 Agent，仅用于用户要求诊断的本机开发实例。清理失败时停止后续采样，保留已有会话和业务进程。
- 不自动重放会写入、扣费或发送通知的请求。命令和报告中不带凭据、业务入参或返回值。
- Mapper 耗时高只能定位到访问路径。确认 N+1 还需核对单次请求内的重复 SQL 和调用来源。跨 JVM 关联要有独立证据。
