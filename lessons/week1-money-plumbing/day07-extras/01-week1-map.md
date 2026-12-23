# 01 · 第 1 周全景图与概念索引

> 返回：[导读](README.md) · 下一篇：[02 宏观状态表的 9 个指标](02-macro-dashboard-indicators.md)
> 对应 day07：§1「一张文字版全球美元流动图」+ 验收第 1、3 题
> 本篇目标：把六天的概念串成一张图；遇到卡壳的术语，马上知道回哪一篇复习。

---

## 🤔 先画

**先不往下看。** 拿一张纸，画出你记得的所有主体（美联储、银行、财政部……），在它们之间画箭头，箭头上写「用什么工具连接」。限时 10 分钟。画完再对照下面的图。

---

## 1. 一张图：9 个主体，5 种连接工具

```
                          ┌──────────────┐
                 TGA      │   美联储     │   Swap Lines / FIMA
   财政部  ◀────────────▶ │（准备金之源）│ ◀──────────────────▶ 外国央行
                          └──────┬───────┘                          │
                     准备金 │    │ ON RRP                           │ 转借美元
                            ▼    ▼                                  ▼
   企业 / 居民 ◀─贷款/存款─▶ 商业银行      货币基金 ─回购─▶ 一级交易商 ◀─FX Swap / 远期─▶ 非美银行 / 寿险 / 出口商
                            │                 ▲                │
                            │ 长债（久期错配）│ 回购           │ 国债现货/期货
                            ▼                 │                ▼
                         美国国债 ◀──────── 对冲基金（基差交易）

   宏观对冲基金（套息）：借日元（日资银行）→ 卖日元买美元 → 买美国风险资产
```

| 连接工具 | 谁和谁 | 哪一天 | 风险开关 |
|---|---|---|---|
| **准备金**（Reserves） | 美联储 ↔ 银行；财政部通过 TGA、货基通过 ON RRP 影响它 | D01、D03 | QT、TGA 回补、ON RRP 耗尽 |
| **贷款 / 存款** | 银行 ↔ 企业、居民 | D01、D02 | 存款外流 + 长债浮亏（久期错配） |
| **回购**（Repo） | 货基、对冲基金 ↔ 交易商 | D03 | 抵押品贬值、折扣率上升、隔夜续不上 |
| **FX 远期 / FX Swap / CCS** | 出口商、非美银行、海外企业 ↔ 美资交易商 | D04、D05 | 表外美元债务续不上、基差走负 |
| **日元借款** | 宏观对冲基金 ↔ 日资银行 | D06 | 日元急升 + 资产下跌 → 强平 |

## 2. 三条管道（day07 传导总表的骨架）

把上面的连接归成三类，day07 的传导路径表就是按这三条组织的：

| 管道 | 核心问题 | 关键指标 | 补充讲义 |
|---|---|---|---|
| **利率与久期锚** | 长端利率变了，谁的资产缩水？ | `DGS30`、`DGS10`、`DFII10` | [D02](../day02-extras/README.md) |
| **美元净流动性** | 美联储负债端的钱在准备金、TGA、ON RRP 之间怎么搬？ | `WRBWFRBL`、`WDTGAL`、`WLRRAOL`（周三时点值，可直接相加对账） | [D01](../day01-extras/README.md)、[D03](../day03-extras/README.md) |
| **汇率与套息杠杆** | 美元和日元的价格、利差，谁在借、谁会被强平？海外缺不缺美元？ | `DEXJPUS`、`DTWEXBGS`、`SWPT`（美联储互换额度余额） | [D04](../day04-extras/README.md)、[D05](../day05-extras/README.md)、[D06](../day06-extras/README.md) |

day07 验收第 1 题（TGA 回补 + 30Y 上行 + 日元急升同时发生）就是三条管道同时收紧。

## 3. 同一个结构，六种样子

第 1 周反复出现同一种危机结构：**表面安全的资产 + 短期、可被抽走的融资（或者藏在表外的义务）**。

| 例子 | 看起来安全的部分 | 危险藏在哪里 | 哪一天 |
|---|---|---|---|
| SVB | 资产是美国国债 | 用活期存款买长债，久期错配 + 挤兑 | D02 |
| 对冲基金基差交易 | 现货和期货对冲，几乎无方向风险 | 隔夜回购融资，折扣率一升就被迫平仓 | D03 |
| 2020-03 「现金为王」 | 美债是避险资产 | 所有人同时卖美债换现金 | D03 |
| 日资银行 FX Swap | 表内只有美债资产，没有美元负债 | 远端美元义务在表外，每 3 个月续借 | D05 |
| 亚洲企业美元债 | 工厂和收入都正常 | 货币错配，美元升值吃掉权益，触发条款 | D05 |
| 日元套息 | 一年稳赚 4% 利差 | 6 倍杠杆 + 汇率风险，强平引发反身性 | D06 |

day07 验收第 3 题要你从中举一个例子。能讲清楚其中两个，就说明第 1 周的核心已经掌握了。

## 4. 概念索引：卡壳了回哪里

| 概念 | 补充讲义 | 场景脚本（文件名 ≠ 课号时注意） |
|---|---|---|
| 资产负债表、复式记账 | [D01-01](../day01-extras/01-balance-sheet-basics.md) | `d01_bank_basics` |
| 准备金 vs 存款 | [D01-02](../day01-extras/02-money-hierarchy-reserves-vs-deposits.md) | `d01_contrasts` |
| 贷款创造存款、QE | [D01-03](../day01-extras/03-loans-create-deposits-and-qe.md) | `d01_bank_basics` |
| 货基、ON RRP | [D01-04](../day01-extras/04-mmf-repo-and-on-rrp.md) | — |
| 债券、收益率、bp | [D02-01](../day02-extras/01-what-is-a-bond.md) | `d02_bond_duration` |
| 贴现、现值 | [D02-02](../day02-extras/02-time-value-and-discounting.md) | `tools.pricing` |
| 久期、凸性 | [D02-03](../day02-extras/03-duration-and-convexity.md) | `d02_bond_duration` |
| 按市值计价、杠杆、SVB | [D02-04](../day02-extras/04-mark-to-market-and-leverage.md) | `d02_bond_duration` |
| 财政部、TGA、债务上限 | [D03-01](../day03-extras/01-treasury-and-tga.md) | `d03_who_buys_bills`、`d03_extras` |
| 美联储资产负债表、QT、SRF | [D03-02](../day03-extras/02-reading-the-fed-balance-sheet.md) | `d03_qt_rolloff`、`d01_fed_h41`、`d03_extras` |
| 非银、回购、利率走廊、SOFR | [D03-03](../day03-extras/03-nbfi-and-repo-market.md) | `d03_fed_plumbing`、`d03_extras` |
| 汇率报价、交叉汇率、美元指数 | [D04-01](../day04-extras/01-reading-fx-quotes.md) | `d04_extras` |
| 无套利、CIP、远期曲线、UIP | [D04-02](../day04-extras/02-no-arbitrage-and-cip.md) | `d04_forward_not_forecast`、`d04_extras` |
| 期权、领子、表外与期中公允价值 | [D04-03](../day04-extras/03-hedging-tools-and-off-balance-sheet.md) | `d04_hedge_choices`、`d04_extras` |
| 离岸美元、派生链、2008 美元缺口 | [D05-01](../day05-extras/01-offshore-dollar.md) | `d05_offshore_layers`、`d05_extras` |
| FX Swap、续借、Swap Lines、FIMA | [D05-02](../day05-extras/02-fx-swap-and-swap-lines.md) | `d05_japanese_bank_fx_swap`、`d05_swap_line`、`d05_dollar_stress`、`d05_extras` |
| 对冲成本、基差、部分对冲 | [D05-03](../day05-extras/03-hedging-cost-and-basis.md) | `d05_lifer_choices`、`d05_extras` |
| 货币错配、D/E、CCS 追保、债务条款 | [D05-04](../day05-extras/04-currency-mismatch.md) | `d05_corporate_usd_debt`、`d05_extras` |
| 杠杆、保证金、强平 | [D06-01](../day06-extras/01-leverage-margin-liquidation.md) | `d06_yen_carry_trade` |
| 套息、盈亏平衡汇率 | [D06-02](../day06-extras/02-carry-trade-pnl.md) | `d06_yen_carry_trade` |
| 反身性、2024-08 | [D06-03](../day06-extras/03-reflexivity-and-2024-08.md) | `tools.data` |

---

## 5. 常见误区

| 误区 | 纠正 |
|---|---|
| 「六天讲的是六件不相关的事」 | 都是同一张资产负债表网络上的不同节点，用同一种复式记账就能推演。 |
| 「看懂了就等于记住了」 | 能不看材料画出全景图、讲出危机结构，才算掌握。 |
| 「危机来自坏资产」 | 第 1 周的大部分危机里，资产本身是安全的（国债、正常工厂），出问题的是融资和期限结构。 |

---

## ✅ 3 道自测

1. 美联储通过哪两个工具给美国以外的机构提供美元？
2. 说出「美元净流动性」管道里的 3 个指标，以及它们之间的关系。
3. 从第 3 节的表里挑一个例子，用一句话说出「看起来安全的部分」和「危险藏在哪里」。

<details><summary>看答案</summary>

1. 央行流动性互换额度（Swap Lines）和 FIMA 回购便利（[D05-02](../day05-extras/02-fx-swap-and-swap-lines.md)）。
2. `WRBWFRBL`（准备金）、`WDTGAL`（TGA）、`WLRRAOL`（ON RRP），都用 H.4.1 周三时点值，别和周均值 `WRESBAL`、`WTREGEN` 或单位为十亿的日度 `RRPONTSYD` 混用。美联储总资产不变时，TGA 或 ON RRP 增加，准备金就减少（[D03 主文 M4](../day03.md#m4)）。
3. 例如日资银行：表内只有美债资产，看起来没借美元；危险在于 FX Swap 远端的美元义务在表外，且每 3 个月要续借。
</details>

---

## 📚 扩展资源

| 渠道 | 资源 | 怎么用 |
|---|---|---|
| 本仓库 | [第 1 周闪卡](../flashcards.md) | 用本篇第 4 节的索引，把卡壳的闪卡对应到补充讲义 |
| 本仓库 | [第 1 周大纲](../00-outline.md) | 10 道闭卷题，每题后面的括号就是对应的天 |
