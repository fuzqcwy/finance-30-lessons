# D01 进阶讲义 · 按需查阅

> **先说结论：这里不是必读。** 只读主文 [day01.md](../day01.md) 就能通过 D01。学完主文后，从下表挑**你答错的那一块**读一篇就够。
> 每篇开头有 1 分钟前情提要，可以单独读；每篇末尾有 3 道递进题。
> 约定：账表数字由 `scenarios/` 核算并标「示例」；真实数据注明来源和日期；宏观到资产价格的传导一律是「待检验假设」（D14 实证）。

---

## 1. 我该读哪一篇？

| 你卡在哪 | 读这篇 | 你会得到什么 | 时长 |
|---|---|---|---:|
| M1 闭卷检查答错，或画 T 账要翻讲义（S1） | [01 存款变少，为什么反而更富了](01-balance-sheet-basics.md) | 你自己一个月的 8 笔账；利润表怎么连到资产负债表 | 25 分钟 |
| 想弄懂稳定币和银行间结算（S2） | [02 货币分层与兑付链条](02-money-hierarchy-reserves-vs-deposits.md) | 净额轧差；USDC 为什么跌到 0.87 而不是 0.92 | 25 分钟 |
| 总想说「QE = 印钱 = 通胀」（S3、S4） | [03 贷款约束、QE 与财政直达](03-loans-create-deposits-and-qe.md) | 货币乘数的真实反例；四种「买债 / 发钱」对照 | 25 分钟 |
| 「RRP 抽水」还会说反（S5、S6） | [04 货基与 ON RRP](04-mmf-repo-and-on-rrp.md) | 货基的四条去路；2021–2026 真实数据与 D03 谜题 | 20 分钟 |
| 对练做完，想验收（S1–S7） | [05 综合自测与交易连接](05-self-test-and-trading-links.md) | 7 笔预测、8 道误区、3 条新闻话术、持仓审计 | 35 分钟 |

**全部想读**：分两个周末，第一个读 01、02，第二个读 03、04，05 放在对练隔天。

**移到后面几天的内容**：利率走廊与 2019-09 回购危机在 [D03 进阶 03](../day03-extras/03-nbfi-and-repo-market.md)，Margin 强平在 [D06 进阶 01](../day06-extras/01-leverage-margin-liquidation.md)，资不抵债 vs 流动性枯竭在 [D02 进阶 06](../day02-extras/06-insolvency-vs-illiquidity.md)。

后台核验本目录的账本数字：

```bash
uv run python -m scenarios.d01_month
```

```bash
uv run python -m scenarios.d01_extras
```

---

## 3. 概念地图：D01 核心术语在哪里查

| 术语 | 英文 | day01 主文 | 进阶深挖 |
|---|---|---|---|
| 资产 / 负债 / 权益、复式记账 | Asset / Liability / Equity / Double-Entry | [M1](../day01.md#m1) | [01](01-balance-sheet-basics.md) |
| 利润表、留存收益 | Income Statement / Retained Earnings | — | [01](01-balance-sheet-basics.md) |
| 资不抵债 / 流动性枯竭；融资强平 | Insolvency / Illiquidity；Margin Call | — | [D02 进阶 06](../day02-extras/06-insolvency-vs-illiquidity.md)；[D06 进阶 01](../day06-extras/01-leverage-margin-liquidation.md) |
| 准备金 / 存款 / 货币分层 | Reserves / Deposit / Hierarchy of Money | [M2](../day01.md#m2)、[M6](../day01.md#m6) | [02](02-money-hierarchy-reserves-vs-deposits.md) |
| 日终净额轧差 / 稳定币脱锚 | Netting / Stablecoin Depeg | [M2](../day01.md#m2)（USDC） | [02](02-money-hierarchy-reserves-vs-deposits.md) |
| 贷款创造存款 / 资本与流动性约束 | Loans Create Deposits / Capital & Liquidity | [M3](../day01.md#m3) | [03](03-loans-create-deposits-and-qe.md) |
| 量化宽松（QE）/ 准备金管理购买 / 财政补贴直达 | QE / Reserve Management Purchases / Fiscal Transfer | [M4](../day01.md#m4) | [03](03-loans-create-deposits-and-qe.md) |
| 货币基金 / 回购与折扣率 / ON RRP | MMF / Repo & Haircut / ON RRP | [M5](../day01.md#m5) | [04](04-mmf-repo-and-on-rrp.md) |
| 利率走廊（IORB / ON RRP）/ SOFR | Interest Rate Corridor / SOFR | [M3](../day01.md#m3)、[M5](../day01.md#m5) | [D03 进阶 03](../day03-extras/03-nbfi-and-repo-market.md#corridor) |
| 财政部一般账户（预告，D03 主讲） | TGA (Treasury General Account) | [M6](../day01.md#m6) | [04](04-mmf-repo-and-on-rrp.md)、[05](05-self-test-and-trading-links.md) |
| 对手方风险、SIPC 与 FDIC | Counterparty Risk / SIPC / FDIC | [M7](../day01.md#m7) | [05](05-self-test-and-trading-links.md) |

---

## 4. 扩展资源总表（每周只挑 1–2 个）

图例：✅ = 已检索确认链接存在（2026-12-18）；🔎 = YouTube / X 搜索链接；⚠️ = 未逐条核实。

| 优先级 | 类型 | 资源 | 推荐理由 | 配合哪篇 |
|---|---|---|---|---|
| ★★★ | 论文 + 视频 | 英格兰银行（BoE）《Money creation in the modern economy》（2014 Q1）及配套视频 | 央行官方阐明「贷款创造存款、货币乘数是误解」，14 页，英文清晰 | [03](03-loans-create-deposits-and-qe.md) |
| ★★★ | 公开课 | Perry Mehrling《Economics of Money and Banking》（Coursera 免费旁听） | 全程用资产负债表讲货币分层，前 4 讲对应本周骨架 | [02](02-money-hierarchy-reserves-vs-deposits.md)、[03](03-loans-create-deposits-and-qe.md) |
| ★★☆ | 官方博客 | 纽约联储 Liberty Street Economics《How the Fed's Overnight Reverse Repo Facility Works》（2022-01） | 一页讲清 ON RRP 交易方向、参与者与利率地板作用 | [04](04-mmf-repo-and-on-rrp.md) |
| ★★☆ | 经典书 | Joseph Wang《Central Banking 101》 | 前纽约联储交易员写的管道实务入门，D03 也会继续用 | [03](03-loans-create-deposits-and-qe.md)、[04](04-mmf-repo-and-on-rrp.md) |
| ★★☆ | GitHub | `beancount/beancount` | 工程师友好的纯文本复式记账，记一个月自己的账可彻底内化恒等式 | [01](01-balance-sheet-basics.md) |
| ★☆☆ | 经典书 | Lyn Alden《Broken Money》（2023） | 以「货币即分层账本」串联银行货币、黄金与 BTC（批判性阅读） | [02](02-money-hierarchy-reserves-vs-deposits.md)、[05](05-self-test-and-trading-links.md) |
| ★☆☆ | X | Joseph Wang `@FedGuy12`、Nick Timiraos `@NickTimiraos` | 前者看流动性管道，后者跟踪美联储政策事实 | [04](04-mmf-repo-and-on-rrp.md)、[05](05-self-test-and-trading-links.md) |

学完 D01 应达到的 5 项过关标准见 [day01.md 页首](../day01.md)。
