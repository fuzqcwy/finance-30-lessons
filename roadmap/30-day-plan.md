# 30 课路线图（轻代码、对话优先 + 后台确定性引擎）

> 30 课不等于 30 个日历天。**第 1 周**必修 20 次、每次 25–55 分钟，按每周 9 次约 2.2 周，用 `开始 DXX 第 N 段` 一段一段学，顺序见 [第 1 周大纲](../lessons/week1-money-plumbing/00-outline.md#path)。**第 2 周**同样必修 20 次、每次 35–55 分钟，顺序见 [第 2 周大纲](../lessons/week2-asset-pricing/00-outline.md#path)。**第 3 周**也是必修 20 次、每次 40–55 分钟，顺序见 [第 3 周大纲](../lessons/week3-trading-toolkit/00-outline.md#path)。**第 4 周**目前每课 1 次、45–60 分钟：短讲义 → `开始 DXX 对练` → 3 题验收（时长待实测）。零手写代码。
> 路线逻辑：**先懂货币管道与利率锚 → 再懂三大资产定价与预期差 → 再建华尔街双层交易与风控系统 → 最后通过 4 场历史盲测与当下例程检验纪律**。

```text
第 1 周（D01–D07） 货币管道与利率锚    复式记账 + 久期直觉 + 美联储管道 + 汇率与套息
        ↓
第 2 周（D08–D14） 三大资产定价与预期差  美股 / 黄金 / BTC 驱动因子 + Priced-in + 宏观评分表 v1
        ↓
第 3 周（D15–D21） 把想法写成计划        工具 + 成本 + 进场规则 + 仓位 + 审回测 → 《交易计划 v1》
        ↓
第 4 周（D22–D30） 历史盲测与实盘例程    4 场极端行情盲测 + 当下市场推演 + 校准统计 → 《交易计划 v2》
```

| 天 | 主题 | AI 后台引擎 / 脚本 | 每日产出与验收 |
|---|---|---|---|
| **第 1 周** | **货币管道与利率锚** · [大纲](../lessons/week1-money-plumbing/00-outline.md) · [便携提示词](../lessons/week1-money-plumbing/roleplay-prompts.md) | AI 角色：对手方与复式记账会计 | |
| [D01](../lessons/week1-money-plumbing/day01.md) | 钱是谁的负债：贷款创造存款与准备金边界 | `scenarios.d01_bank_basics` | 理解流动性分层与三大资产关系 + 3 题验收 |
| [D02](../lessons/week1-money-plumbing/day02.md) | 利率与债券价格直觉（基础缓冲课）：贴现、票息、久期与反向变动 | `scenarios.d02_bond_duration` + `tools.pricing bond` | 理解 30Y 美债上行如何压制纳指与黄金 + 3 题验收 |
| [D03](../lessons/week1-money-plumbing/day03.md) | 美联储流动性管道：TGA、谁买国债、QT 对账与回购【🔍 国债期现基差】 | `scenarios.d03_fed_plumbing` + `d03_who_buys_bills` + `d03_qt_rolloff` + `d01_fed_h41` + `d03_extras` | 核实净流动性对 BTC 与美股的顺逆风传导 |
| [D04](../lessons/week1-money-plumbing/day04.md) | 汇率与远期锁汇：读报价、CIP 三步合成、远期不是预测、三种锁汇方案与表外 | `scenarios.d04_exporter_forward` + `d04_forward_not_forecast` + `d04_hedge_choices` + `d04_my_fx_exposure` + `d04_extras` | 掌握远期价非预测本质及美元强弱对黄金/跨国美股影响 |
| [D05](../lessons/week1-money-plumbing/day05.md) | 离岸美元与货币错配：离岸美元三层、表外 FX Swap、对冲成本与基差、货币错配、美联储互换额度 | `scenarios.d05_offshore_layers`、`d05_japanese_bank_fx_swap`、`d05_lifer_choices`、`d05_corporate_usd_debt`、`d05_swap_line`、`d05_dollar_stress`、`d05_extras` | 理解海外机构美债需求变化与汇率→信用风险传导 |
| [D06](../lessons/week1-money-plumbing/day06.md) | 套息交易与去杠杆反身性：杠杆与保证金、套息损益、加息与日元、反身性、2024-08 时间线 | `scenarios.d06_carry_choices`、`d06_yen_carry_trade`、`d06_deleveraging`、`d06_real_cases`、`d06_margin_account` | 算出自己账户的触线跌幅；说清被迫减仓怎样互相放大 |
| [D07](../lessons/week1-money-plumbing/day07.md) | 宏观状态表 v0 + 首份概率预测：读数、对账、布里尔分数、基础概率 | `scenarios.d07_dashboard`、`d07_forecasts` + `journal/predictions.md` | 状态表 v0 + 4 条可证伪预测 |
| [周末复习](../lessons/week1-money-plumbing/week1-review.md) | 第 1 周边学边练：诊断 → 按错题补漏 → 综合案例（必修 2 次）；+7 天做 10 题总自测 | `scenarios.w1_review_shock` | 全球美元流动图 + 必修诊断 9/11 + 错题重测表 |
| **第 2 周** | **三大资产定价与预期差** · [大纲](../lessons/week2-asset-pricing/00-outline.md) · [便携提示词](../lessons/week2-asset-pricing/roleplay-prompts.md) · [假设总账](../lessons/week2-asset-pricing/hypotheses.md) | AI 角色：苏格拉底定价导师 | |
| [D08](../lessons/week2-asset-pricing/day08.md) | 美股（上）：从利润到 PE、贴现率的两个零件、现金流久期、反推隐含增长 | `scenarios.d08_share_value`、`d08_discount_rate`、`d08_real_cases` + `tools.pricing dcf` | 看到 PE 能反推「假设了多少增长」 |
| [D09](../lessons/week2-asset-pricing/day09.md) | 美股（下）：盈利与估值拆分、回购、市值加权集中度与宽度 | `scenarios.d09_return_split`、`d09_index_weight`、`d09_real_cases` | 一张自己指数基金的成分账 |
| [D10](../lessons/week2-asset-pricing/day10.md) | 黄金：实际利率与机会成本、水平与变化、第一次事件检验、央行与 ETF 买家 | `scenarios.d10_opportunity_cost`、`d10_real_cases` + `tools.pricing event` | 一套可重复用的六步检验 |
| [D11](../lessons/week2-asset-pricing/day11.md) | BTC：边际定价、减半样本、现货 ETF 管道、资金费率、流动性检验 | `scenarios.d11_marginal_price`、`d11_funding`、`d11_real_cases` | 能算出杠杆多头每月付多少钱 |
| [D12](../lessons/week2-asset-pricing/day12.md) | 预期差与拥挤：概率加权、数据方向、302 次财报、拥挤与抢跑预期 | `scenarios.d12_expectations`、`d12_crowding`、`d12_real_cases` + `tools.pricing surprise` | 一张事件前检查卡 |
| [D13](../lessons/week2-asset-pricing/day13.md) | 分散与相关性：三笔 1R、一起跌不等于相关性高、宏观状态表的用法 | `scenarios.d13_portfolio_risk`、`d13_real_cases` + `tools.pricing corr` | 组合体检：风险在谁身上 |
| [D14](../lessons/week2-asset-pricing/day14.md) | 检验假设与评分表 v1：布里尔打分、自己设计检验、写死的阈值 | `scenarios.d14_hypothesis_tests`、`d14_scorecard` + `tools.risk brier` | 周度评分表 v1（100% / 70% / 40% / 20%）+ 第 2 轮预测 |
| [周末复习](../lessons/week2-asset-pricing/week2-review.md) | 第 2 周边学边练：诊断 → 综合案例 → 给说法贴标签（必修 2 次）；+7 天做 10 题总自测 | `scenarios.w2_review_shock` | 诊断 10/12 + 错题重测表 |
| **第 3 周** | **把想法写成能执行、能检验的计划** · [大纲](../lessons/week3-trading-toolkit/00-outline.md) · [便携提示词](../lessons/week3-trading-toolkit/roleplay-prompts.md) | AI 角色：投委会反方质询官与回测审计员 | |
| [D15](../lessons/week3-trading-toolkit/day15.md) | 用什么买：三倍基金的损耗看路径，期货先看名义价值，永续、费用、税与出事找谁 | `scenarios.d15_vehicles`、`d15_real_cases` | 三张工具卡 |
| [D16](../lessons/week3-trading-toolkit/day16.md) | 按下按钮之后：四种订单、看不见的成本、换算成 R、跳空时的止损 | `scenarios.d16_orders`、`d16_real_cases` | 下单卡 |
| [D17](../lessons/week3-trading-toolkit/day17.md) | 「站上均线就做多」：先写标准再检验，换时间段和资产；期望值与连亏 | `tools.backtest hypothesis` + `scenarios.d17_ma_filter`、`d17_expectancy` | 规则卡（进、出、停用条件） |
| [D18](../lessons/week3-trading-toolkit/day18.md) | 买多少：一道除法、ATR、相关性折算和它的四个盲区、坏情形直接相加 | `tools.risk size` + `scenarios.d18_sizing`、`d18_real_cases` | 仓位卡，由「坏一天」倒推单笔风险 |
| [D19](../lessons/week3-trading-toolkit/day19.md) | 审回测：偷看一天的代价、随机数据里的冠军、样本外和谁比、六个问题 | `tools.backtest overfit` + `scenarios.d19_audit`、`d19_overfit` | 准入红线 |
| [D20](../lessons/week3-trading-toolkit/day20.md) | 给自己的计划做体检：三把尺子、换时间段、宏观档位有没有用 | `tools.backtest run` + `scenarios.d20_checkup` | 诚实结论卡 |
| [D21](../lessons/week3-trading-toolkit/day21.md) | 定稿《交易计划 v1》：陌生人测试、依据栏、停手规则、三个压力局面 | `tools.risk breaker` + `scenarios.d21_stress` | [交易计划 v1](../journal/trading-plan.md)，冻结到 D30 |
| [周末复习](../lessons/week3-trading-toolkit/week3-review.md) | 第 3 周边学边练：诊断 → 一笔交易从头走到尾 → 给说法贴标签（必修 2 次）；+7 天做 10 题总自测 | `scenarios.w3_review_trade` | 诊断 10/12 + 错题重测表 |
| **第 4 周** | **历史极端行情盲测与交易员例程** · [大纲](../lessons/week4-live-practice/00-outline.md) | AI 角色：历史盲测主持人与风控官 | |
| [D22](../lessons/week4-live-practice/day22.md) | 战前准备：下单前 5 项风控清单、重大事件规避日历与历史盲测协议 | `tools.replay --list-scenarios` + `tools.risk breaker` | 熟悉盲测硬规则与 5 项下单前检查 |
| [D23](../lessons/week4-live-practice/day23.md) | 历史盲测一（2020-02~04 美元流动性危机）：压力期相关性缩仓与熔断检验 | `tools.replay --as-of` + `--settle` | 完成 5 节点盲测与危机风控复盘 |
| [D24](../lessons/week4-live-practice/day24.md) | 历史盲测二（2022-01~10 激进加息股债双杀）：逆风降仓与过滤抄底检验 | `tools.replay --as-of` + `--settle` | 完成 5 节点盲测，检验是否忍住逆势抄底 |
| [D25](../lessons/week4-live-practice/day25.md) | 历史盲测三（2024-07~08 日元套息平仓冲击）：汇率预警与跳空风控检验 | `tools.replay --as-of` + `--settle` | 完成 5 节点盲测，检验事件日规避与跳空处理 |
| [D26](../lessons/week4-live-practice/day26.md) | 历史盲测四（2023-10~2024-03 流动性顺风趋势期）：持仓耐心与跟踪止损 | `tools.replay --as-of` + `--settle` | 完成 5 节点盲测，检验顺风趋势持仓纪律 |
| [D27](../lessons/week4-live-practice/day27.md) | 当下市场每周宏观例程：拉取最新数据更新宏观状态表 v2 与周度预测 | `tools.data` + `tools.pricing regime` | 最新宏观状态评分表 v2 + 本周预测 |
| [D28](../lessons/week4-live-practice/day28.md) | 当下市场交易计划推演：接受 AI 投委会反方质询并记录开仓/空仓决策 | `tools.risk size` + `journal/trades.csv` | 一份经受反方质询的真实行情决策记录 |
| [D29](../lessons/week4-live-practice/day29.md) | 绩效与纪律统计：交易次数、胜率、平均 R、期望值、违规次数与 Brier 校准 | `tools.risk stats` + `tools.risk brier` | 盲测与实操绩效统计表 + 预测校准报告 |
| [D30](../lessons/week4-live-practice/day30.md) | 30 天总复盘与《交易计划 v2》：认知对比、规则修订依据与 60 天进阶路线 | `journal/trading-plan.md` | 《30 天总复盘》+《交易计划 v2》+ 60 天计划 |

## 不做什么（最小通路原则）
- 30 课内不引入：期权希腊字母数学推导、高频微观做市、机器学习选股、复杂链上数据挖掘、第三方重型回测框架。
- 拒绝追逐碎片化财经新闻与外部喊单；信息输入严格限定于本仓库课程、固定宏观数据面板与每周一次的例程更新。
