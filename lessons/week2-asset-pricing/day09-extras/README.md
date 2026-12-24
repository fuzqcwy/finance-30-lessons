# D09 进阶讲义 · 选读指南

> 主文 [day09.md](../day09.md) 自成体系，只读它就能通过 D09。本目录**按需选读**，每篇可以单独读。
> 数字由 `scenarios/d09_extras.py`、`d09_index_weight.py` 给出；真实数据 2026-12-24 拉取。

## 你卡在哪 → 读这篇

| 你卡在 / 想知道 | 读 | 新增了什么 | 时长 |
|---|---|---|---:|
| 「被动资金」是不是在托着整个市场 | [01 被动资金争论](01-passive-flows.md) | 分清「谁相对更贵」和「整体更贵」两个问题；1 美元推高 5 美元的研究 | 25 分钟 |
| 「回购静默期」要不要躲 | [02 回购静默期的证据](02-buyback-blackout.md) | 公司确实买得少；指数波动却看不出差别 | 20 分钟 |

**周末通读**：01 → 02，约 45 分钟。

## 一键核验

```bash
uv run python -m scenarios.d09_extras
```

测试：`uv run pytest tests/test_d09_index.py`。

## 概念地图

| 术语 | 英文 | 主文 | 进阶 |
|---|---|---|---|
| 估值变动 | Multiple Expansion / Contraction | M1 | — |
| 回购 | Share Buyback | M2 | 02 |
| 市值加权、等权 | Market-Cap / Equal Weight | M3 | 01 |
| 等效公司数 | Effective Number of Holdings | M3 | — |
| 市场宽度 | Market Breadth | M4 | — |
| 需求弹性、价格乘数 | Elasticity / Price Multiplier | — | 01 |
| 静默期 | Blackout Period | — | 02 |

## 扩展资源（每周只挑 1–2 个）

图例：✅ = 2026-12-24 打开确认；⚠️ = 未逐条核实。

| 优先级 | 资源 | 为什么推荐 | 配合 |
|---|---|---|---|
| ★★★ | ✅ 道富《[SPY 每日持仓](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy)》 | 自己查前十大，两分钟 | 主文 M3 |
| ★★☆ | ✅ Gabaix、Koijen《[Inelastic Markets Hypothesis](https://www.nber.org/papers/w28967)》 | 读摘要就够，「1 美元推高 5 美元」的出处 | 01 |
| ★☆☆ | ✅ Dittmann 等《[公司日历与回购时点](https://papers.tinbergen.nl/21101.pdf)》 | 静默期影响回购量的直接证据 | 02 |
