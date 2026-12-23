# D05 进阶讲义 · 选读指南

> 主文 [day05.md](../day05.md) 自成体系，只读它就能通过 D05。本目录是**按需选读**的进阶讲义：每篇开头有 1 分钟前情提要，可以单独读。
> 数字由 `scenarios/d05_extras.py` 和主文的 D05 场景确定性生成（示例数字）；真实数据来自 FRED 和 yfinance，2026-12-23 拉取；离岸美元到资产价格的传导一律是待检验假设（D14）。

## 你卡在哪 → 读这篇

| 你卡在 / 想知道 | 读 | 新增了什么 | 时长 |
|---|---|---|---:|
| 离岸美元能派生多少；两家外国银行之间付美元，在美国怎么清算；2008 年欧洲银行为什么缺美元 | [01 离岸美元进阶](01-offshore-dollar.md) | 派生链（1.67 倍，真美元只有 3.33）；CHIPS / Fedwire；2008 式资金缺口 30 与甩卖损失 | 30 分钟 |
| 「每 3 个月续一次」贵在哪；季末年末为什么借美元特别贵；卖美债和 FIMA 的区别 | [02 FX Swap 与央行互换额度进阶](02-fx-swap-and-swap-lines.md) | 跨年基差（季度 4.26%，1 周 6.49%）；FIMA vs 市场抛售的账；2020-03 三周时间线；FX Swap vs CCS | 35 分钟 |
| 欧洲和日本买家看到的对冲后收益为什么不同；怎么从报价算基差；部分对冲 | [03 对冲成本与交叉货币基差进阶](03-hedging-cost-and-basis.md) | 2023-10 欧洲买家 +3.62% vs 日本买家 −0.36%；反推基差；50% 对冲平衡点 145.4 | 35 分钟 |
| 对冲了为什么还会出事；美元涨多少踩到债务条款；出口企业为什么不怕美元债 | [04 货币错配进阶](04-currency-mismatch.md) | CCS 追保现金缺口；条款触发点（4x 只要 2.22%）；自然对冲；1997 韩国 vs 2021–22 房企的反例检查 | 35 分钟 |
| 对练后想检验自己 | [05 综合自测与交易连接](05-self-test-and-trading-links.md) | 7 题预测表、10 道误区、3 条新闻话术、持仓敏感度清单、假设表、费曼检验 | 45 分钟 |

## 两条路径

- **周末两段通读（约 3 小时）**：上半场读 01 → 02（约 65 分钟，中间休息）；下半场读 03 → 04（约 70 分钟），隔一晚做 05（45 分钟）。
- **按子技能跳读**：对照日志里的 S1–S6 评分，只补低于 4 分的：S1 → 01；S2、S5 → 02；S3 → 03；S4 → 04；S6 → 05 第 3–5 节。

## 一键核验本目录全部数字

```bash
uv run python -m scenarios.d05_extras
```

主文用到的场景：`d05_offshore_layers`（离岸美元三层）、`d05_japanese_bank_fx_swap`（主线 A 账表，可传 `s1`）、`d05_lifer_choices`（三选一、基差、真实对冲后收益）、`d05_corporate_usd_debt`（主线 B 账表，可传 `s1`）、`d05_swap_line`（互换额度三笔账）、`d05_dollar_stress`（2020-03、`SWPT`、1997 韩国）。测试：`uv run pytest tests/test_d05_offshore.py`。

## 概念地图

| 术语 | 英文 | 主文 | 进阶 |
|---|---|---|---|
| 离岸美元、欧洲美元 | Offshore Dollar / Eurodollar | M1 | 01 |
| 代理行、美联储主账户 | Correspondent Bank / Fed Master Account | M1 | 01 |
| 外汇掉期、近端、远端 | FX Swap / Near Leg / Far Leg | M2 | 02 |
| 续借 | Roll Over | M2 | 02 |
| 对冲成本、对冲后收益 | Hedging Cost / Hedged Yield | M3 | 03 |
| 交叉货币基差 | Cross-Currency Basis | M3 | 02、03 |
| 货币错配、自然对冲 | Currency Mismatch / Natural Hedge | M4 | 04 |
| 负债/权益、债务条款 | Debt-to-Equity / Covenant | M4 | 04 |
| 交叉货币互换、信用支持附件 | Cross-Currency Swap (CCS) / CSA | M4 | 02、04 |
| 央行流动性互换额度 | Central Bank Liquidity Swap Lines | M5 | 02 |
| FIMA 回购便利 | FIMA Repo Facility | M5 | 02 |

## 扩展资源（每周只挑 1–2 个）

图例：✅ = 2026-12-23 打开确认；⚠️ = 2026-12-23 本机 curl 未能打开（网站超时），链接沿用旧版讲义；🔎 = 搜索链接。

| 优先级 | 资源 | 为什么推荐 | 配合 |
|---|---|---|---|
| ★★★ | ✅ BIS 季报《[Dollar debt in FX swaps and forwards: huge, missing and growing](https://www.bis.org/publ/qtrpdf/r_qt2212h.htm)》（Borio、McCauley、McGuire，2022-12-05） | 主文「80 万亿」的出处，开头两页讲清楚为什么它「看不见」 | 02 |
| ★★★ | ✅ 美联储 [Central Bank Liquidity Swaps](https://www.federalreserve.gov/monetarypolicy/central-bank-liquidity-swaps.htm) | 一页说明常设互换额度有哪些央行 | 02 |
| ★★☆ | ⚠️ 圣路易斯联储《[What Are the Fed's Dollar Swap Lines and FIMA Repos, and Why Do They Matter?](https://www.stlouisfed.org/on-the-economy/2020/october/fed-dollar-swap-lines-fima-repos)》（2020-10） | 短文，对比两种工具，适合零基础 | 02 |
| ★★☆ | ✅ BIS 季报《[The US dollar shortage in global banking](https://www.bis.org/publ/qtrpdf/r_qt0903f.htm)》（McGuire、von Peter，2009-03） | 2008 年欧洲银行美元缺口的经典分析 | 01 |
| ★★☆ | ✅ BIS 季报《[Covered interest parity lost](https://www.bis.org/publ/qtrpdf/r_qt1609e.htm)》（2016-09） | D04 读过的话，这次重点读「基差为什么为负」 | 03 |
