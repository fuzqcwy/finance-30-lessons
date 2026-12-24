# D15 进阶讲义 · 选读指南

> 主文 [day15.md](../day15.md) 自成体系，只读它就能通过 D15。本目录**按需选读**，每篇可以单独读。
> 真实数据 2026-12-24 拉取，截到 2026-12-18。

## 你卡在哪 → 读这篇

| 你卡在 / 想知道 | 读 | 新增了什么 | 时长 |
|---|---|---|---:|
| 损耗大概有多大，能不能事先估 | [01 损耗有多大](01-decay-formula.md) | 一条公式，和它漏掉的利息 | 20 分钟 |
| 反向基金、高息备兑基金能不能碰 | [02 看不懂的产品怎么拆](02-unpack-products.md) | 四个问题，拆两种产品 | 20 分钟 |

**周末通读**：01 → 02，约 40 分钟。

## 一键核验

```bash
uv run python -m scenarios.d15_extras
```

加 `--live` 会从 yfinance 重算。测试：`uv run pytest tests/test_d15_vehicles.py`。

## 概念地图

| 术语 | 英文 | 主文 | 进阶 |
|---|---|---|---|
| 波动损耗 | Volatility Decay | M1 | 01 |
| 名义价值 | Notional Value | M2 | — |
| 展期 | Roll | M2 | — |
| 反向 ETF | Inverse ETF | — | 02 |
| 备兑基金 | Covered Call Fund | — | 02 |

## 扩展资源（每周只挑 1–2 个）

图例：✅ = 2026-12-24 打开确认；⚠️ = 未逐条核实。

| 优先级 | 资源 | 为什么推荐 | 配合 |
|---|---|---|---|
| ★★★ | ✅ ProShares《[TQQQ 产品页](https://www.proshares.com/our-etfs/leveraged-and-inverse/tqqq)》 | 看它怎么写「每日目标」和费率减免 | 01 |
| ★★☆ | ✅ IRS《[Topic 409](https://www.irs.gov/taxtopics/tc409)》 | 长短期收益和收藏品税率的原文 | 主文 M3 |
| ★☆☆ | ⚠️ CME《[合约规格](https://www.cmegroup.com/markets.html)》 | 查任何期货的乘数和到期日 | 主文 M2 |
