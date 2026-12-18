# claude-sdlc-skills 仓库导航（给在此仓库工作的 AI 与贡献者）

这是一个 Claude Code skill 集合仓库：12 个可安装 skill + 大需求三段式方法论文档。本文件是仓库结构约定与改动护栏。

## 仓库结构

```
skills/<name>/SKILL.md        # 12 个 skill（生命周期序：sdlc-intent/design/test/gate/doubt/ui-visual/java-perf/release-check/sync + 横切引擎 sdlc-guardrails + 横切 sdlc-handoff + 原始需求转标准文档 sdlc-platform）
  references/                  # skill 的详细参考文档（模板/维度表/姿势手册），SKILL.md 只留精瘦主干+指针
  evals/                       # 评估场景（新场景官方 JSON 结构，存量 md 勾选清单，见下「evals 约定」）
  scripts/ · engine/           # 守卫与阶段脚本用 scripts/；随 skill 分发、跨项目唯一份的引擎用 engine/（现仅 sdlc-guardrails）
templates/                     # 大需求三段式产物模板（stage1/2/3），与 docs/large-req-playbook.md 配套
docs/                          # workflow（全流程叙述）/ large-req-playbook / example-walkthrough / faq / sdlc-test-design
.claude-plugin/marketplace.json  # 发布清单（plugin 渠道 + skills CLI 共用）
```

## 改动护栏（硬规则）

1. **新增/删除/改名 skill 必须同步 `.claude-plugin/marketplace.json` 的 `plugins[0].skills` 数组**——该数组是 plugin 渠道的完整集合（strict:false 下未列目录不加载）；漏登记 = 两渠道产物不一致；同时同步 `scripts/build_suite_bundle.py` 的 `MEMBERS`（SkillHub 套件成员，不一致时脚本拒绝出包）
2. SKILL.md frontmatter：`name` 必须 kebab-case（marketplace 校验）；`description` 中英混合（中文语义句在前 + 英文语义句 + 中文触发词），这是触发与 /plugin 列表展示的唯一入口；版本号写在 `metadata.version`（各 skill 独立演进，1.0.0 起，改到哪个升哪个），SkillHub 展示名写在 `metadata.display-name`（「SDLC·中文名」）
3. **SKILL.md 保持精瘦**：细节放 references/，正文只留流程主干 + 指针；连续两层引用禁止（A 引 B、B 再引 C）
4. 跨 skill 引用用**同级相对路径**（`../sdlc-doubt/SKILL.md`）并声明「单独安装时仅作来源说明」——不同用户安装 scope（全局/项目）不同，禁止写死绝对路径
5. **脱敏红线**：不得出现真实项目名、公司名、内网地址、真实鉴权头字段、账号凭据；业务示例一律用中性虚构（商品/订单/评选活动类）。提交前跑机检（两级词表：fail 零容忍 / review 人工复核，词表与豁免清单在 `scripts/desens_words.json`——扩词改词表，不改脚本）：
   ```bash
   python3 scripts/desens_scan.py
   ```
   fail 级应零命中（CI 同款拦截，扫描范围=git 跟踪+未忽略的未跟踪文件）。注意：fail 零命中不等于脱敏通过——review 级泛词输出仍需人工核对；发现新的真实业务域词后补进词表 fail 级。
6. 权限/配置示例只能新写条目，**禁止从任何本机 settings 文件复制**
7.（软约定）**三段式规则三写同步**：三段式规则存在三处镜像（README「大需求三段式」/ `docs/workflow.md` §2 / `docs/large-req-playbook.md` 权威版）；改三段式规则时三处必须同步改（CI 无法机检此项，靠本条约定兜底）

## 本地验证（改完 skill 后）

```bash
npx skills@latest add ~/IdeaProjects/claude-sdlc-skills --list   # 应列出全部 skill（frontmatter 可解析）
python3 -m json.tool .claude-plugin/marketplace.json > /dev/null # JSON 合法
claude plugin validate . --strict                                # 插件 manifest（保留字/元数据）
git ls-files -s skills/sdlc-guardrails/templates/pre-commit skills/sdlc-test/templates/run_regression.sh  # 应为 100755
```

需要真实冒烟时：在 /tmp 建试验项目 `npx skills add <本仓库路径> -s <skill名> --copy -y` 安装后新开会话触发，验完删除。

## 打 SkillHub 套件包

```bash
python3 scripts/build_suite_bundle.py                                           # 新建套件，出 outputs/sdlc-suite-bundle-1.0.0.zip
python3 scripts/build_suite_bundle.py --mode UPDATE --base-version 1.0.0 --version 1.1.0   # 出新版本
```

只打 git 已提交的 skills/。在 SkillHub「创建技能套件 → 本地导入」上传这一个 ZIP。改过的 skill 先改大 `metadata.version`（已发布版本不可覆盖）。

## evals 约定

每个 skill 的 evals/README.md 是评估场景索引；**新场景一律用官方 JSON 结构**（skills / query / files / expected_behavior）+ 判负红线节（规范见 [CONTRIBUTING.md](CONTRIBUTING.md)）；存量 md 勾选清单形态（输入 + expected_behavior 清单）按批次迁移中。手动回归用（无自动运行器），纪律红线（如「关卡未过就执行」）判负即整场景失败。
