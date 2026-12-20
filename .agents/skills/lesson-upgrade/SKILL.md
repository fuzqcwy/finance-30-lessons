---
name: "lesson-upgrade"
description: "Audit and upgrade one day's study material in this Finance 30-day repo (lessons/week*/dayXX.md plus dayXX-extras/): learning path and curve, detail, readability, continuity with neighbouring days, Mermaid diagrams, small engine-backed demos (scenarios/dXX_*.py + tests), retrieval checks and spaced review. Trigger phrases: '优化 DXX 课程', '增强 DXX 讲义', '升级 DXX 学习材料', '用 lesson-upgrade 处理 DXX', 'upgrade DXX lesson'. Not for running a practice session (that is `开始 DXX 对练`) or for one-off concept questions."
---

# 课程升级 SOP（lesson-upgrade）

把某一天的讲义从「正确但密集的笔记」升级为**看得见坡度的学习路径**：每一级只加一个概念，先猜再看，引擎当裁判，图文双编码，每级末尾闭卷检查，最后落到学习者自己的持仓与交易决策。

范例：D01（[day01.md](../../../lessons/week1-money-plumbing/day01.md) 与 [day01-extras/](../../../lessons/week1-money-plumbing/day01-extras/README.md)），升级于 2026-12-20。

## 0. 先读（不读不动笔）

| 读什么 | 为什么 |
|---|---|
| `lessons/week*/dayXX.md`、`dayXX-extras/*`、本周 `00-outline.md` | 现状与本周递进关系 |
| 前一天和后一天的 `dayXX.md` | 承接性：前置概念从哪来、伏笔往哪去 |
| `roadmap/learner-profile.md` | 难度、类比（美国体系）、时间预算（工作日 45–60 分钟） |
| `AGENTS.md` | 角色分工、`示例` / 来源 / `待核实` 标注规范、不给投资建议 |
| `scenarios/dXX_*.py`、`tests/test_scenarios.py`、相关 `tools/*.py` | demo 能复用什么，数字从哪来 |
| `roleplay-prompts.md`、`flashcards.md`、`journal/daily/DXX.md`（若有） | 下游要同步的地方 |
| `methods/*.md` | 本仓库认可的学习方法 |
| `tools/gdrive_sync.py` 的 `transform_markdown_for_mobile` | 讲义会被同步成 Google Docs：`<details>` 答案会被移到文末，Mermaid 不渲染 |

## 1. Reframe → Sharpen → Restate（写进计划）

1. **Reframe**：点名业界现成方法，不要自己发明。默认工具箱：逆向设计（Backward Design）、认知负荷与渐隐示例（Faded Worked Examples）、预测-观察-解释（POE）、反驳式文本（Refutation Text）、双重编码（Dual Coding）、提取练习与间隔重复、先修知识图谱、Diátaxis 文档分型。
2. **Sharpen**：说清这些方法落到**这一天**变成什么。D01 的例子：不变式当锚点；总量胜过明细；引擎是裁判；美国本地类比；宏观关联一律标「待检验假设」。
3. **Restate**：用 2–3 句自己的话复述本次任务，并让用户确认。

## 2. 审阅评分（每项 0–2 分，输出问题表）

| 维度 | 2 分的样子 |
|---|---|
| 目标对齐 | 页首有 3–5 条「学完能做到」，每条都有对应的闭卷检查或验收题 |
| 学习曲线 | 概念按依赖排序，一个模块只引入一个新概念；地基在前，不默认学习者已会 |
| 详尽度 | 每个机制都有：直觉 → T 账或数字 → 引擎验证 → 误区；没有「每个字都认识，连起来不懂」的跳步 |
| 可读性 | 短段落、表格对比、术语首次出现附英文；★ 快速通道可在工作日学完 |
| 承接性 | 复用前几天的主线案例和术语；末尾预告并链接后续天；同一概念只有一份主讲 |
| 图示 | 资金流、分层、判定逻辑都有图；每张图后有「读图要点」 |
| 可运行 demo | 关键结论都能用一条 `uv run python -m scenarios.xxx` 复现，并有集成测试 |
| 检验与复习 | 每模块 1 道闭卷检查；有验收题、迁移题；有后续 2–3 天的间隔复习安排 |
| 严谨与标注 | 示例数字标「示例」，真实数据有来源和日期，未核实标「待核实 / ⚠️」，因果假设标「待检验」 |

总分 ≤ 12 时建议重排结构；13–16 分局部补强；≥ 17 分只补图和 demo。

## 3. 文档分工（Diátaxis）

- `dayXX.md` = **主文**（教程 + 讲解），自成体系，按模块推进。
- `dayXX-extras/` = **独立可读的进阶讲义**（禁止裁成只剩 30–50 行的空壳跳转）：
  - **01–0N 篇（均衡深度版，每篇 180–230 行、约 20–25 分钟）**统一五段骨架：① 1 分钟精简前情提要（不翻主文也能通读）；② 2 个向机制边界与现实复杂度延伸的深度主题（配 T 账/算式、1 张不重复主文的 Mermaid 图与读图要点、由汇总脚本 `scenarios/dXX_extras.py` 确定的数字）；③ 真实案例或 FRED/行情数据与金融分析/交易视角（严守后续天课程边界，宏观传导标「待检验假设」）；④ **3 道递进题**（① 基础夯实 → ② 举一反三变式对比 → ③ 新闻/交易实战排雷），每题独立 `<details>` 折叠、答案四段式（结论 / 分步推演 / 常见错因 / 交易与分析启发）；⑤ 1 句 AI 追问口令与精简扩展资源。进阶选读段标 🔍。
  - **综合自测篇（如 05）**：含对照预测表、误区快测、3 条真实风格新闻话术真伪拆解、可对接 D15《交易计划》的持仓/风控审计清单、假设-证伪衔接表与费曼检验。
  - **`README.md`**：给出每篇深度增量清单、`scenarios/dXX_extras.py` 校验命令，以及「周末两段通读」和「按薄弱子技能跳读」两条路径。
- `flashcards.md` = **参考**（闪卡）；`journal/daily/DXX.md` = 学习记录。
- 合并或搬移内容时，先列一份**去向清单**（每节 → 移入主文的哪里 / 留在原处 / 删除及理由），改完后逐条核对，确保没有丢失独有内容。被其他天链接的文件**不改路径**。

## 4. 主文结构

页首依次放：学完能做到、学习地图（Mermaid 依赖图，标子技能编号和时长）、怎么学（3 条规则 + ★ 快速通道 / 完整通道表）。然后是 M0 开场（真实生活里的钩子 + 3 道诊断题 + 贯穿全课的主线案例）、M1…Mn、对练口令、验收（原有题 + 1 道迁移题）、一屏速查卡、间隔复习计划、深挖指引。

每个模块的骨架见 [references/module-template.md](references/module-template.md)：🤔 先猜 → 讲解 → 图 + 读图要点 → 引擎验证 → 误区反驳 → ✅ 闭卷检查。模块前放 `<a id="mN"></a>` 作为稳定锚点。中文标题的自动锚点不可靠，不要依赖。

## 5. Mermaid 规范

- 只用 GitHub 支持的 `flowchart` 和 `sequenceDiagram`；每张图不超过 12 个节点。
- 中文标签一律加引号，例如 `A["准备金<br/>只有银行能持有"]`；边标签用 `-- "文字" -->` 或 `-.->|"文字"|`；注释文本里不要用 `;`、`#`。
- **每张图后紧跟「> 读图要点：…」1–2 句**。Google Docs 和手机端只显示图的源码，这两句必须能独立传达要点。
- 概念 → 图型对照：

| 概念 | 图型 |
|---|---|
| 学习路径、先修依赖 | `flowchart LR` |
| 分层、归属（谁是谁的负债） | `flowchart TB` + `subgraph` |
| 多方资金流、结算顺序 | `sequenceDiagram` + `Note over` 写每个账本怎么变 |
| 「会不会变」的判断逻辑 | `flowchart TD` 判定树（菱形 `{"…"}`） |
| 对比两种情形 | 一个 `flowchart` 里放两个 `subgraph` |
| 待检验的因果假设 | 虚线边 `-.->`，标 H1、H2…，并配一张假设表 |

- T 型账户继续用 ASCII 代码块，不要画成 Mermaid。

## 6. demo 规范（学习者不写代码，AI 后台运行）

- 文件放 `scenarios/dXX_<主题>.py`，60–80 行以内，模块 docstring 写明对应讲义模块、运行命令、单位与「示例数字」。
- 一个 demo 只证明一个结论，末尾打印 `## 要点`。优先输出**总量追踪表**，用 [scenarios/_tracker.py](../../../scenarios/_tracker.py) 的 `render_totals(lg, banks=[...])`（单币种账本；它会逐笔校验准备金恒等式），而不是整页明细。
- 有价值的 demo 类型：
  - **反例 demo**：故意犯错，让引擎拒绝，例如 `d01_invariant`。
  - **平行宇宙 demo**：同一起点分出几个决策分支，输出对比表，例如 `d01_decisions`，用来支撑对练里的决策题。
  - **我的持仓 demo**：把机制落到学习者真实持有的东西上，例如 `d01_holdings`。
- 测试：`main()` 返回 `Ledger` 的加入 `tests/test_scenarios.py` 的 `SCENARIOS` 冒烟列表；另外为每个结论写一条断言测试。改 `tools/` 时先在 `tests/` 写集成测试（不用 Mock）。
- 讲义里引用的每个数字，都要从脚本的真实输出里抄，不凭脑算。

## 7. 分周适配

| 周 | 主文侧重点 | demo 引擎 | 红线 |
|---|---|---|---|
| W1 记账 | T 账、总量追踪、谁是谁的负债 | `tools/ledger.py`、`fx.py`、`pricing.py` | 每笔交易所有主体都要平衡 |
| W2 定价 | 苏格拉底式追问，不直接给结论；敏感度表 | `tools/pricing.py`、`data.py` | 宏观关联标「待检验」 |
| W3 审计 | 反方质询清单、未来函数与过拟合反例 | `tools/risk.py`、`backtest.py` | demo 要能演示一个错误的回测被识破 |
| W4 盲测 | 盲测流程与风控清单，不写结果 | `tools/replay.py --as-of` | **讲义、demo、图里都不得出现截断日之后的任何行情或新闻** |

## 8. 交付前验证

1. `uv run pytest` 全部通过；逐个运行新旧 `dXX` 场景，确认讲义里的数字与输出一致。
2. 链接检查：解析本天主文、extras、journal 中所有相对链接和 `#锚点`，确认目标存在。
3. 去向清单逐条核对；确认其他天链接到本天 extras 的路径仍然有效。
4. Mermaid：逐张检查语法；条件允许时在浏览器里渲染确认。
5. 抽查 `transform_markdown_for_mobile` 的输出，确认先猜答案被移到文末、正文不泄露答案。
6. 同步 `flashcards.md`、`roleplay-prompts.md`，以及 journal 路线表的链接（只改链接和路线，不动学习者自己写的内容）。
7. 审阅完整 diff；**不自动 commit**。汇报改了什么、验证了什么、还有什么没验证。
