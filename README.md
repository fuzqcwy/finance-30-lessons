# 金融新手 → 进阶交易者 · 30 天边练边学

交易对象：**美股、黄金、BTC**。学习方式：**轻代码、对话优先 + 后台确定性引擎**。

> 本课程的工作假设（属于待检验观点，将在 D14 用历史数据实证）：近几年跨资产大波动的一条核心主线是**利率预期 + 汇率预期 + 美元流动性**。因此课程先从「钱的管道与利率锚」出发，再进入三大资产定价与预期差，随后搭建华尔街双层交易与风控系统，最后通过 4 场历史极端行情盲测检验交易纪律。

⚠️ 本仓库是个人学习材料，**不构成任何投资建议**。是否实盘、选择何种渠道与投入多少，完全由学习者本人决定与操作。

## 每天怎么学（45–60 分钟，零手写代码负担）

每天统一为三段式，学习者不需要编写或填空 Python 代码：

1. **15 分钟直观短讲义（800–1500 字）**：用具体数字推导当天核心机制，结尾固定给出**对美股、黄金、BTC 的传导路径**；机构衍生品细节折叠在 `【可选进阶】` 模块中，不影响主线进度。
2. **25–40 分钟一句话 AI 对练**：直接对当前仓库 AI 发送 `开始 DXX 对练`（例如 `开始 D01 对练`、`开始 D18 对练`、`开始 D23 对练`）。AI 自动切换为本周角色，调用 `tools/` 与 `scenarios/` 输出精确账表、数据指标、回测审计与历史盲测切片，每步给出 2–3 个业务选项供你做决策。若在外部 AI 对话，可复制每周大纲末尾的便携版提示词。
3. **5 分钟验收（3 道快问快答）**：检验当天核心直觉；答错时由 AI 构造一笔反例交易或数据案例辅助纠偏。每日记录模板见 [journal/daily/TEMPLATE.md](journal/daily/TEMPLATE.md)。

## 30 天路线与四阶段 AI 角色

| 周次 | 主题 | AI 角色分工 | 入口 |
|---|---|---|---|
| **第 1 周（D01–D07）** | 货币管道与利率锚：资产负债表、久期、美联储管道、汇率与套息 | 对手方与复式记账会计 | [第 1 周大纲](lessons/week1-money-plumbing/00-outline.md) · [周末复习](lessons/week1-money-plumbing/week1-review.md) · [便携提示词](lessons/week1-money-plumbing/roleplay-prompts.md) · [闪卡](lessons/week1-money-plumbing/flashcards.md) |
| **第 2 周（D08–D14）** | 三大资产定价与预期差：美股、黄金、BTC、Priced-in 与动态相关性 | 苏格拉底定价导师 | [第 2 周大纲](lessons/week2-asset-pricing/00-outline.md) |
| **第 3 周（D15–D21）** | 华尔街双层交易与风控系统：工具、成本、相关性缩仓、回测审计 → 《交易计划 v1》 | 投委会反方质询官与回测审计员 | [第 3 周大纲](lessons/week3-trading-toolkit/00-outline.md) |
| **第 4 周（D22–D30）** | 历史极端行情盲测（4 场）与交易员每周例程 → 《交易计划 v2》 | 历史盲测主持人与风控官 | [第 4 周大纲](lessons/week4-live-practice/00-outline.md) |

完整 30 天课表：[roadmap/30-day-plan.md](roadmap/30-day-plan.md) · 学习资源：[roadmap/resources.md](roadmap/resources.md) · 术语表：[glossary.md](glossary.md) · 交易计划模板：[journal/trading-plan.md](journal/trading-plan.md)

## 快速启动与后台引擎速览

```bash
uv sync                                                                # 安装依赖（Python 3.12）
uv run pytest                                                          # 运行全量集成测试
uv run python -m scenarios.d02_bond_duration                           # D02 债券久期与杠杆银行冲击演示
uv run python -m tools.pricing bond --years 2,10,30 --shock-bps 100    # 债券利率敏感度核算
uv run python -m tools.risk size --account 100000 --entry 500 --stop 480 --existing 0.01,0.01 --corrs 0.85,0.8
uv run python -m tools.backtest overfit --csv data/cache/yf__GSPC.csv  # 100 组参数过拟合退化审计
uv run python -m tools.replay --list-scenarios                         # 查看第 4 周四大历史盲测剧本
```

## 仓库目录

```text
roadmap/      30 天重排课表、学习资源清单
lessons/      四周全部展开的 D01–D30 讲义（week1–week4 四个目录）
scenarios/    第 1 周可重放复式记账场景脚本（d01_bank_basics、d01_contrasts、d02_bond_duration 及 d02–d07、w1_review_shock）
tools/        确定性后台引擎：
                ledger.py   多主体复式记账与平衡校验
                fx.py       CIP 远期、交叉货币基差、对冲成本与套息损益
                data.py     FRED / yfinance 数据拉取、本地缓存与绘图
                pricing.py  债券久期、DCF 敏感度、预期差、滚动相关性与宏观评分
                risk.py     ATR 波动率、相关性折算缩仓、熔断校验、绩效统计与 Brier 分数
                backtest.py 趋势假设检验、100 组参数过拟合审计、双层策略回测
                replay.py   --as-of 硬截断历史盲测切片与逐节点结算
journal/      每日日志模板、预测校准日志、交易计划模板（trading-plan.md）、交易记录（trades.csv）
tests/        全量集成测试（零 Mock）
```
