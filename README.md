# 金融新手 → 进阶交易者 · 30 课边练边学

交易对象：**美股、黄金、BTC**。学习方式：**轻代码、对话优先 + 后台确定性引擎**。

> 本课程的工作假设（待检验；第 2 周逐条检验，结果有支持也有不支持，见 [假设总账](lessons/week2-asset-pricing/hypotheses.md)）：近几年跨资产大波动的一条核心主线是**利率预期 + 汇率预期 + 美元流动性**。因此课程先从「钱的管道与利率锚」出发，再进入三大资产定价与预期差，随后搭建华尔街双层交易与风控系统，最后通过 4 场历史极端行情盲测检验交易纪律。

⚠️ 本仓库是个人学习材料，**不构成任何投资建议**。是否实盘、选择何种渠道与投入多少，完全由学习者本人决定与操作。

## 怎么学（零手写代码负担）

「D01–D30」是 **30 课**，不是 30 个日历天。学得慢没关系，跳着学才有关系。

| 阶段 | 一次多久 | 要几次 | 怎么开始 |
|---|---|---|---|
| **第 1 周（D01–D07 + 复习）** | 25–55 分钟 | **必修 20 次**，约 16 小时；每周学 9 次约 2.2 周 | 对仓库 AI 发 `开始 D01 第 1 段`，[20 次的顺序](lessons/week1-money-plumbing/00-outline.md#path) |
| **第 2 周（D08–D14 + 复习）** | 35–55 分钟 | **必修 20 次**，约 16 小时（时长是推断） | 对仓库 AI 发 `开始 D08 第 1 段`，[20 次的顺序](lessons/week2-asset-pricing/00-outline.md#path) |
| **第 3 周（D15–D21 + 复习）** | 40–55 分钟 | **必修 20 次**，约 15 小时（时长是推断） | 对仓库 AI 发 `开始 D15 第 1 段`，[20 次的顺序](lessons/week3-trading-toolkit/00-outline.md#path) |
| **第 4 周（D22–D30）** | 40–50 分钟 | **必修 18 次**，约 14.5 小时（时长是推断） | 对仓库 AI 发 `开始 D22 第 1 段`，[18 次的顺序](lessons/week4-live-practice/00-outline.md#path) |

- **每一段都是一次对话**：闭卷回忆 → 先猜 → 拆解 → 换个场景 → 讲回来。讲义是查阅用的，不用从头读到尾。
- **选修不影响后面**：后面几周用得少的内容标了「选修」，想补再补。
- **日志由 AI 写，你只确认**：每段一行，记实际用时、错题和下次复习日期，见 [模板](journal/daily/TEMPLATE.md)。
- **复习按天数算**：学完一课后 +2、+7、+21 天各回来一次，只做错题。

## 30 课路线与四阶段 AI 角色

| 周次 | 主题 | AI 角色分工 | 入口 |
|---|---|---|---|
| **第 1 周（D01–D07）** | 货币管道与利率锚：资产负债表、久期、美联储管道、汇率与套息 | 对手方与复式记账会计 | [第 1 周大纲](lessons/week1-money-plumbing/00-outline.md) · [周末复习](lessons/week1-money-plumbing/week1-review.md) · [便携提示词](lessons/week1-money-plumbing/roleplay-prompts.md) · [闪卡](lessons/week1-money-plumbing/flashcards.md) |
| **第 2 周（D08–D14）** | 三大资产定价与假设检验：美股、黄金、BTC、预期差、分散、评分表 | 苏格拉底定价导师 | [第 2 周大纲](lessons/week2-asset-pricing/00-outline.md) · [周末复习](lessons/week2-asset-pricing/week2-review.md) · [便携提示词](lessons/week2-asset-pricing/roleplay-prompts.md) · [闪卡](lessons/week2-asset-pricing/flashcards.md) · [假设总账](lessons/week2-asset-pricing/hypotheses.md) |
| **第 3 周（D15–D21）** | 把想法写成能执行、能检验的计划：工具、成本、进场规则、仓位、审回测 → 《交易计划 v1》 | 投委会反方质询官与回测审计员 | [第 3 周大纲](lessons/week3-trading-toolkit/00-outline.md) · [周末复习](lessons/week3-trading-toolkit/week3-review.md) · [便携提示词](lessons/week3-trading-toolkit/roleplay-prompts.md) · [闪卡](lessons/week3-trading-toolkit/flashcards.md) |
| **第 4 周（D22–D30）** | 4 场匿名历史盲测，再用今天的市场走一遍例程、决定和统计 → 《交易计划 v2》 | 历史盲测主持人与风控官 | [第 4 周大纲](lessons/week4-live-practice/00-outline.md) · [便携提示词](lessons/week4-live-practice/roleplay-prompts.md) · [闪卡](lessons/week4-live-practice/flashcards.md) |

完整 30 课课表：[roadmap/30-day-plan.md](roadmap/30-day-plan.md) · 学习资源：[roadmap/resources.md](roadmap/resources.md) · 术语表：[glossary.md](glossary.md) · 交易计划模板：[journal/trading-plan.md](journal/trading-plan.md)

## 快速启动与后台引擎速览

```bash
uv sync                                                                # 安装依赖（Python 3.12）
uv run pytest                                                          # 运行全量集成测试
uv run python -m scenarios.d02_bond_duration                           # D02 债券久期与杠杆银行冲击演示
uv run python -m tools.pricing bond --years 2,10,30 --shock-bps 100    # 债券利率敏感度核算
uv run python -m scenarios.d14_scorecard --live                        # 每周宏观评分表（从 FRED 拉最新值）
uv run python -m tools.risk size --account 100000 --entry 500 --stop 480 --existing 0.01,0.01 --corrs 0.85,0.8
uv run python -m tools.backtest run --yf SPY --fee-bps 3 --slippage-bps 0 --tbill  # 交易计划的历史体检，和同样少的仓位比
uv run python -m tools.replay cases                                    # 第 4 周四场匿名盲测的进度
uv run python -m tools.replay today                                    # 今天三个标的，计划允不允许买
```

## 仓库目录

```text
roadmap/      30 课课表、学习资源清单
lessons/      四周全部展开的 D01–D30 讲义（week1–week4 四个目录）
scenarios/    可重放的场景脚本：第 1 周复式记账（d01–d07、w1_review_shock），第 2 周定价与检验（d08–d14、w2_review_shock），第 3 周交易与体检（d15–d21、w3_review_trade），第 4 周检查与统计（d22、d27–d30；w4_debrief 是盲测复盘，走完再看）
tools/        确定性后台引擎：
                ledger.py   多主体复式记账与平衡校验
                fx.py       CIP 远期、交叉货币基差、对冲成本与套息损益
                data.py     FRED / yfinance 数据拉取、本地缓存与绘图
                pricing.py  债券久期、DCF 敏感度、预期差、滚动相关性、事件检验与宏观评分
                risk.py     ATR 波动率、相关性折算缩仓、熔断校验、绩效统计与 Brier 分数
                backtest.py 均线规则检验、100 组参数样本外审计、交易计划回测（含同等仓位对照）
                replay.py   匿名历史盲测：先交决定才往前走，和 backtest.py 同一套持仓规则；成绩单、汇总、今天的状态
journal/      每日日志模板、预测校准日志、交易计划模板（trading-plan.md）、交易记录（trades.csv）、盲测进度（replay/）、30 天总复盘
tests/        全量集成测试（零 Mock）
```
