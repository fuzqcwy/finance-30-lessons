# D11 进阶讲义 · 选读指南

> 主文 [day11.md](../day11.md) 自成体系，只读它就能通过 D11。本目录**按需选读**，每篇可以单独读。
> 真实数据 2026-12-24 拉取。

## 你卡在哪 → 读这篇

| 你卡在 / 想知道 | 读 | 新增了什么 | 时长 |
|---|---|---|---:|
| 收资金费率听起来像白拿的钱 | [01 资金费率的历史和套利](01-funding-history.md) | 每年能收多少；钱从哪来、风险藏在哪 | 25 分钟 |
| 「ETF 净流入」究竟动了谁的表 | [02 ETF 申购账表](02-etf-creation.md) | 用复式记账走一遍三笔 | 20 分钟 |

**周末通读**：02 → 01，约 45 分钟。

## 一键核验

```bash
uv run python -m scenarios.d11_extras
```

```bash
uv run python -m scenarios.d11_real_cases
```

测试：`uv run pytest tests/test_d11_btc.py`。

## 概念地图

| 术语 | 英文 | 主文 | 进阶 |
|---|---|---|---|
| 边际定价 | Marginal Pricing | M1 | — |
| 减半 | Halving | M2 | — |
| 现货 ETF、申购与赎回 | Spot ETF / Creation & Redemption | M3 | 02 |
| 永续合约、资金费率 | Perpetual Futures / Funding Rate | M4、[D06 进阶 01](../../week1-money-plumbing/day06-extras/README.md) | 01 |
| 期现套利 | Cash-and-Carry | M4 | 01 |

## 扩展资源（每周只挑 1–2 个）

图例：✅ = 2026-12-24 打开确认；⚠️ = 未逐条核实。

| 优先级 | 资源 | 为什么推荐 | 配合 |
|---|---|---|---|
| ★★★ | ✅ 贝莱德《[IBIT 官网](https://www.ishares.com/us/products/333011/ishares-bitcoin-trust-etf)》 | 份额总数和持币量每天更新，比新闻里的「流入」可靠 | 主文 M3、02 |
| ★★☆ | ✅ Deribit《[BTC 永续行情](https://www.deribit.com/futures/BTC-PERPETUAL)》 | 看当前费率和它的单位 | 01 |
| ★☆☆ | ✅《[比特币白皮书](https://bitcoin.org/bitcoin.pdf)》 | 只读第 6 节「激励」，减半的来历 | 主文 M2 |
