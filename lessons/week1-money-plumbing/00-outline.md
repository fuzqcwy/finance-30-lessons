# 第 1 周 · 货币管道与利率锚

> 本周目标：不死背金融定义，而是通过**复式记账（Double-Entry Bookkeeping）**与**利率贴现直觉**，看懂美元怎么流动、美债长端利率为什么是全球资产定价锚，以及离岸美元与套息杠杆平仓如何把冲击传导到美股、黄金和 BTC。
>
> 本周 AI 角色：**对手方与复式记账会计（Counterparty & Accountant）**。学习者无需手写代码，对当前仓库 AI 发送 `开始 D01 第 1 段` 就能开始，它会带着你一问一答并启动后台引擎（`tools/ledger.py`、`tools/fx.py`、`tools/pricing.py`、`scenarios/`）。外部 AI 用户请使用 [便携复制版提示词](roleplay-prompts.md)。

配套入口：[便携复制版提示词](roleplay-prompts.md) · [第 1 周闪卡](flashcards.md) · [记账场景脚本](../../scenarios/) · 零基础补充讲义：[D01](day01-extras/README.md) · [D02](day02-extras/README.md) · [D03](day03-extras/README.md) · [D04](day04-extras/README.md) · [D05](day05-extras/README.md) · [D06](day06-extras/README.md) · [D07](day07-extras/README.md)

---

<a id="skeleton"></a>

## 先看骨架：四个问题，一道乘法

这一周学的银行、基金、企业和你自己的账户，都用同一套问题来看。现在看不懂很正常，每学一天就填上一格。

> 1. **这是谁的资产、谁的负债？**
> 2. **谁在用借来的钱，借多久？**
> 3. **什么会逼他现在就卖？**
> 4. **谁来接，钱从哪个账户出？**
>
> **一道乘法：净值变化 % = 敞口 ÷ 净值 × 敞口的变动 %**
>
> 敞口就是「会涨会跌的那一块有多大」。例（示例数字）：自己出 1 万、借 1 万买股票，敞口 ÷ 净值 = 2；股票跌 10%，你的净值跌 20%。

| 天 | 填哪一格 | 用谁的例子 |
|---|---|---|
| D01 | 问题 1 | 你的存款、券商现金、BTC |
| D02 | 问题 2 + 乘法（利率） | 用活期存款买长期国债的银行 |
| D03 | 问题 4（钱从哪个账户来） | 财政部、美联储、货基 |
| D04 | 工具课：汇率和利差怎么报价 | 出口商，和你持有的海外资产 |
| D05 | 问题 2、3，换成美元融资再看一遍 | 美国以外缺美元的银行 |
| D06 | 问题 3 + 乘法（汇率与保证金） | 日元套息基金，和你的融资账户 |
| D07 | 把四个问题写成能打分的预测 | 你自己 |
| 复习 | 白纸默写四个问题，套到一次新冲击上 | 六次真实危机 |

---

<a id="path"></a>

## 学习路径：必修 20 次，约 16 小时

每次对仓库 AI 发 `开始 DXX 第 N 段`。工作日一天一次、周末一天最多两次，约 2.2 周学完。讲义标注合计 875 分钟（14.6 小时），加上对话来回按 16 小时估；**这是推断，学完 D01 后按你的实际用时重排**。

| 次 | 口令 | 模块 | 分钟 | 这几次只回答一个问题 |
|---:|---|---|---:|---|
| 1 | `开始 D01 第 1 段` | [M0](day01.md#m0) [M1](day01.md#m1) | 30 | **我的「现金」是谁的负债？** |
| 2 | `开始 D01 第 2 段` | [M2](day01.md#m2) [M5](day01.md#m5) | 50 | |
| 3 | `开始 D01 第 3 段` | [M6](day01.md#m6) [M7](day01.md#m7) | 35 | |
| 4 | `开始 D02 第 1 段` | [M0](day02.md#m0) [M1](day02.md#m1) [M2](day02.md#m2) | 35 | **利率一动，谁亏、亏多少、谁会倒？** |
| 5 | `开始 D02 第 2 段` | [M3](day02.md#m3) [M4](day02.md#m4) | 45 | |
| 6 | `开始 D02 第 3 段` | [M6](day02.md#m6) | 40 | |
| 7 | `开始 D02 第 4 段` | [M7](day02.md#m7) | 25 | |
| 8 | `开始 D03 第 1 段` | [M0](day03.md#m0) [M1](day03.md#m1) [M2](day03.md#m2) | 50 | **钱从哪个账户来，到哪个账户去？** |
| 9 | `开始 D03 第 2 段` | [M3](day03.md#m3) [M4](day03.md#m4) | 45 | |
| 10 | `开始 D03 第 3 段` | [M5](day03.md#m5)（跳过 5.4） [M6](day03.md#m6) | 40 | |
| 11 | `开始 D04 第 1 段` | [M1](day04.md#m1) [M2](day04.md#m2) | 55 | **汇率怎么读，远期价怎么算出来？** |
| 12 | `开始 D05 第 1 段` | [M0](day05.md#m0) [M1](day05.md#m1) [M2](day05.md#m2) | 45 | **为什么危机时大家一起抢美元？** |
| 13 | `开始 D05 第 2 段` | [D04 M6](day04.md#m6) [M5](day05.md#m5) [M6](day05.md#m6) | 45 | |
| 14 | `开始 D06 第 1 段` | [M0](day06.md#m0) [M1](day06.md#m1) [M2](day06.md#m2) | 45 | **谁会被迫卖，我会不会是其中一个？** |
| 15 | `开始 D06 第 2 段` | [M3](day06.md#m3) [M4](day06.md#m4) | 50 | |
| 16 | `开始 D06 第 3 段` | [M5](day06.md#m5) [M6](day06.md#m6) [M7](day06.md#m7) | 50 | |
| 17 | `开始 D07 第 1 段` | [M0](day07.md#m0) [M1](day07.md#m1) [M2](day07.md#m2) | 50 | **怎样写出一条能打分的预测？** |
| 18 | `开始 D07 第 2 段` | [M3](day07.md#m3) [M4](day07.md#m4) [M5](day07.md#m5) | 50 | |
| 19 | `开始 W1 第 1 段` | [M0](week1-review.md#m0) [M1](week1-review.md#m1) | 40 | **合上书，我能自己推完一次冲击吗？** |
| 20 | `开始 W1 第 2 段` | [M5](week1-review.md#m5) [M6](week1-review.md#m6) | 50 | |

**选修**：对后面几周用得少，或离个人交易较远。结论在必修段里会直接给出，跳过不影响往下学。

| 选修 | 讲什么 | 分钟 | 什么时候值得补 |
|---|---|---:|---|
| D01 [M3](day01.md#m3) [M4](day01.md#m4) | 贷款创造存款、QE 的推导 | 45 | **建议最先补**：你在[画像](../../roadmap/learner-profile.md)里写过这是卡点 |
| D02 [M5](day02.md#m5) | 凸性 | 15 | 持有长期国债基金，想把跌幅估准 |
| D03 [5.4](day03.md#m5) | 国债期现基差交易 | — | 看到「基差交易平仓」的新闻 |
| D04 [M0](day04.md#m0) [M3](day04.md#m3) [M4](day04.md#m4) [M5](day04.md#m5) | 远期不是预测、企业锁汇、表外 | 70 | 工作或生意里要换外币 |
| D05 [M3](day05.md#m3) [M4](day05.md#m4) | 对冲成本、货币错配 | 40 | 想看懂「日本买家为什么不买美债」 |
| 复习 [M2](week1-review.md#m2) [M3](week1-review.md#m3) [M4](week1-review.md#m4) | 三条管道补漏 | ≤ 55 | 诊断答错了对应的题 |
| `开始 DXX 对练` | 把一整天串一遍 | 每课 40 | 隔几天想检验自己 |

---

## 每课内容与引擎（查阅用）

| 天数 | 讲义 | 核心维度 | 后台确定性引擎 | 对三大资产的核心传导 |
|---|---|---|---|---|
| **D01** | [钱是谁的负债](day01.md) | 资产负债表、贷款创造存款、准备金边界 | `scenarios.d01_bank_basics` | 货币分层与信用扩张如何驱动风险资产流动性 |
| **D02** | [利率与债券价格直觉](day02.md) | 贴现、票息、修正久期、正凸性、杠杆错配 | `scenarios.d02_bond_duration`、`d02_breakeven`、`d02_run_decisions`、`d02_holdings` + `tools.pricing bond` | 30Y 美债收益率上行为何同步压制纳指与黄金 |
| **D03** | [美联储流动性管道](day03.md) | 准备金、TGA、谁买国债、QT 对账与回购【🔍 国债期现基差】 | `scenarios.d03_fed_plumbing` + `d03_who_buys_bills` + `d03_qt_rolloff` + `d01_fed_h41` + `d03_extras` | 美元净流动性抽水/放水对 BTC 与美股的顺逆风 |
| **D04** | [汇率与远期锁汇](day04.md) | 读报价、CIP 三步合成、远期不是预测、三种锁汇方案与表外 | `scenarios.d04_exporter_forward` + `d04_forward_not_forecast` + `d04_hedge_choices` + `d04_my_fx_exposure` + `d04_extras` | 美元强弱如何影响黄金计价与跨国美股 EPS |
| **D05** | [离岸美元与货币错配](day05.md) | 离岸美元三层、FX Swap 表外美元债务、对冲成本与基差、货币错配四步链条、美联储互换额度与 FIMA | `scenarios.d05_offshore_layers`、`d05_japanese_bank_fx_swap`、`d05_lifer_choices`、`d05_corporate_usd_debt`、`d05_swap_line`、`d05_dollar_stress`、`d05_extras` | 对冲成本上升如何削弱海外机构美债买盘 |
| **D06** | [套息交易与去杠杆反身性](day06.md) | 杠杆自动升高、两条保证金线、套息的两个平衡点、加息与日元、反身性、2024-08 时间线 | `scenarios.d06_carry_choices`、`d06_yen_carry_trade`、`d06_deleveraging`、`d06_real_cases`、`d06_margin_account` | 杠杆资金同时减仓时，哪些资产会一起跌、哪些不会 |
| **D07** | [状态表 v0 与首份预测](day07.md) | 九个指标的单位与口径、看变化与对账、可证伪预测、布里尔分数、基础概率 | `scenarios.d07_dashboard`（`--live` 拉最新值）、`d07_forecasts` + `journal/predictions.md` | 建立每周 20 分钟的观测与校准习惯 |
| **周末复习** | [第 1 周复习 · 边学边练](week1-review.md) | 闭卷诊断 → 按错题补漏 → 综合案例与六次危机 → 10 题总自测 | `scenarios.w1_review_shock` | 三件事同时发生时，逐张资产负债表推演 |

---

## 每周固定观测面板（宏观状态表 v0，D07 起每周更新）

一条命令拉齐：`uv run python -m scenarios.d07_dashboard --live`。单个指标：

| 指标 | 观测目的 | 获取方式（由 AI 或命令行调用） |
|---|---|---|
| 30Y / 10Y 美债收益率 | 全球久期资产定价锚 | `uv run python -m tools.data DGS30` / `DGS10` |
| 10Y 实际利率（TIPS） | 黄金与长久期资产机会成本 | `uv run python -m tools.data DFII10` |
| SOFR | 美元短端无风险融资利率 | `uv run python -m tools.data SOFR` |
| ON RRP / TGA / 准备金 | 美元净流动性水位 | `WLRRAOL`、`WDTGAL`、`WRBWFRBL`（周三时点值，可互相对账；不要和周均值 `WRESBAL`、`WTREGEN` 混用） |
| USDJPY | 日元套息的顺风或逆风（看变化，不看水平） | `uv run python -m tools.data DEXJPUS` |
| 广义美元指数 | 全球美元金融条件松紧 | `uv run python -m tools.data DTWEXBGS` |
| 3M 交叉货币基差（选看） | 离岸美元稀缺压力 | 用 `tools.fx.implied_basis` 反推或查阅 BIS / 研报 |

---

## 第 1 周复习与 10 道闭卷总自测

题目和参考答案都在 [第 1 周复习 · 总自测](week1-review.md#self-test)，必修诊断做完后 +7 天再考。更多混合题见 [练习册](week1-review-extras/01-practice-set.md)。
