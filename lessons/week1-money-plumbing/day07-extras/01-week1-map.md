# 01 · 第 1 周概念索引：卡壳了回哪一节

> 返回：[导读](README.md) · 下一篇：[02 发布日历与对账残差](02-macro-dashboard-indicators.md)
> 这是一张**查找表**，不用通读。想检验自己能不能把六天串起来，请先默写[四个问题和一道乘法](../00-outline.md#skeleton)，再做 [第 1 周复习](../week1-review.md)（全景图、危机对照表都在那里）。

---

## 怎么用

1. 遇到忘了的词，在下表找到它，**先用一句话说出你记得的意思**，再点开主文。
2. 主文读完还是不懂，再看进阶那一列。
3. 想看数字，对仓库 AI 说「跑一下」加脚本名。

## 钱与银行（D01）

| 概念 | 主文 | 进阶 | 脚本 |
|---|---|---|---|
| 资产、负债、权益；复式记账 | [D01 M1](../day01.md#m1) | [D01-01](../day01-extras/01-balance-sheet-basics.md) | `d01_bank_basics` |
| 准备金与存款是两种钱 | [D01 M2](../day01.md#m2) | [D01-02](../day01-extras/02-money-hierarchy-reserves-vs-deposits.md) | `d01_contrasts` |
| 贷款创造存款 | [D01 M3](../day01.md#m3) | [D01-03](../day01-extras/03-loans-create-deposits-and-qe.md) | `d01_bank_basics` |
| QE 是资产互换 | [D01 M4](../day01.md#m4) | [D01-03](../day01-extras/03-loans-create-deposits-and-qe.md) | `d01_bank_basics` |
| 货币基金、ON RRP | [D01 M5](../day01.md#m5) | [D01-04](../day01-extras/04-mmf-repo-and-on-rrp.md) | `d01_contrasts` |
| 准备金总量什么时候变 | [D01 M6](../day01.md#m6) | — | `d01_fed_h41` |

## 利率与债券（D02）

| 概念 | 主文 | 进阶 | 脚本 |
|---|---|---|---|
| 票面利率、价格、收益率、bp | [D02 M1](../day02.md#m1) | [D02-01](../day02-extras/01-what-is-a-bond.md) | `d02_bond_duration` |
| 贴现、现值 | [D02 M2](../day02.md#m2) | [D02-02](../day02-extras/02-time-value-and-discounting.md) | `d02_bond_duration` |
| 久期、修正久期 | [D02 M4](../day02.md#m4) | [D02-03](../day02-extras/03-duration-and-convexity.md) | `d02_bond_duration` |
| 凸性 | [D02 M5](../day02.md#m5) | [D02-03](../day02-extras/03-duration-and-convexity.md) | `d02_bond_duration` |
| 银行杠杆、HTM、SVB | [D02 M6](../day02.md#m6) | [D02-04](../day02-extras/04-mark-to-market-and-leverage.md) | `d02_run_decisions` |

## 美联储管道（D03）

| 概念 | 主文 | 进阶 | 脚本 |
|---|---|---|---|
| TGA | [D03 M1](../day03.md#m1) | [D03-01](../day03-extras/01-treasury-and-tga.md) | `d03_fed_plumbing` |
| 谁买国债、用什么钱买 | [D03 M2](../day03.md#m2) | [D03-01](../day03-extras/01-treasury-and-tga.md) | `d03_who_buys_bills` |
| 准备金恒等式、QT | [D03 M3](../day03.md#m3) | [D03-02](../day03-extras/02-reading-the-fed-balance-sheet.md) | `d03_qt_rolloff` |
| H.4.1 对账 | [D03 M4](../day03.md#m4) | [02 本目录](02-macro-dashboard-indicators.md) | `d01_fed_h41` |
| 非银、回购、SOFR、基差交易 | [D03 M5](../day03.md#m5) | [D03-03](../day03-extras/03-nbfi-and-repo-market.md) | `d03_extras` |

## 汇率（D04）

| 概念 | 主文 | 进阶 | 脚本 |
|---|---|---|---|
| 汇率报价、美元指数 | [D04 M1](../day04.md#m1) | [D04-01](../day04-extras/01-reading-fx-quotes.md) | `d04_extras` |
| 远期价、抛补利率平价（CIP） | [D04 M2](../day04.md#m2) | [D04-02](../day04-extras/02-no-arbitrage-and-cip.md) | `d04_exporter_forward` |
| 远期不是预测、升水与贴水 | [D04 M3](../day04.md#m3) | [D04-02](../day04-extras/02-no-arbitrage-and-cip.md) | `d04_forward_not_forecast` |
| 期权、三种锁汇方案 | [D04 M4](../day04.md#m4) | [D04-03](../day04-extras/03-hedging-tools-and-off-balance-sheet.md) | `d04_hedge_choices` |
| 表外、公允价值 | [D04 M5](../day04.md#m5) | [D04-03](../day04-extras/03-hedging-tools-and-off-balance-sheet.md) | `d04_exporter_forward` |

## 离岸美元（D05）

| 概念 | 主文 | 进阶 | 脚本 |
|---|---|---|---|
| 离岸美元 | [D05 M1](../day05.md#m1) | [D05-01](../day05-extras/01-offshore-dollar.md) | `d05_offshore_layers` |
| FX Swap、「隐藏的美元债务」 | [D05 M2](../day05.md#m2) | [D05-02](../day05-extras/02-fx-swap-and-swap-lines.md) | `d05_japanese_bank_fx_swap` |
| 对冲成本、交叉货币基差 | [D05 M3](../day05.md#m3) | [D05-03](../day05-extras/03-hedging-cost-and-basis.md) | `d05_lifer_choices` |
| 货币错配、债务条款 | [D05 M4](../day05.md#m4) | [D05-04](../day05-extras/04-currency-mismatch.md) | `d05_corporate_usd_debt` |
| 互换额度、FIMA | [D05 M5](../day05.md#m5) | [D05-02](../day05-extras/02-fx-swap-and-swap-lines.md) | `d05_swap_line` |

## 杠杆与套息（D06）

| 概念 | 主文 | 进阶 | 脚本 |
|---|---|---|---|
| 杠杆会自动升高 | [D06 M1](../day06.md#m1) | [D06-01](../day06-extras/01-leverage-margin-liquidation.md) | `d06_carry_choices` |
| 保证金、强平、路径依赖 | [D06 M2](../day06.md#m2) | [D06-01](../day06-extras/01-leverage-margin-liquidation.md) | `d06_margin_account` |
| 套息、盈亏平衡汇率 | [D06 M3](../day06.md#m3) | [D06-02](../day06-extras/02-carry-trade-pnl.md) | `d06_yen_carry_trade` |
| 加息与日元 | [D06 M4](../day06.md#m4) | [D06-02](../day06-extras/02-carry-trade-pnl.md) | `d06_real_cases` |
| 反身性、拥挤交易 | [D06 M5](../day06.md#m5) | [D06-03](../day06-extras/03-reflexivity-and-2024-08.md) | `d06_deleveraging` |

## 观测与预测（D07）

| 概念 | 主文 | 进阶 | 脚本 |
|---|---|---|---|
| 状态表、时点值与周均值 | [D07 M1](../day07.md#m1) | [02](02-macro-dashboard-indicators.md) | `d07_dashboard` |
| 可证伪预测 | [D07 M3](../day07.md#m3) | [03](03-forecasting-and-brier.md) | — |
| 布里尔分数、校准 | [D07 M4](../day07.md#m4) | [03](03-forecasting-and-brier.md) | `d07_forecasts` |
| 基础概率 | [D07 M5](../day07.md#m5) | [03](03-forecasting-and-brier.md) | `d07_forecasts` |
