# D10 进阶讲义 · 选读指南

> 主文 [day10.md](../day10.md) 自成体系，只读它就能通过 D10。本目录**按需选读**，每篇可以单独读。
> 真实数据 2026-12-24 拉取。

## 你卡在哪 → 读这篇

| 你卡在 / 想知道 | 读 | 新增了什么 | 时长 |
|---|---|---|---:|
| 黄金需求报告里的数字怎么用、怎么误用 | [01 读懂黄金需求报告](01-demand-data.md) | 需求永远等于供给；首次公布值会改 | 20 分钟 |
| 想买黄金，金条、ETF、期货差在哪 | [02 三种黄金](02-gold-forms.md) | 谁的负债、每年漏多少、美国税务上的一个坑 | 25 分钟 |

**周末通读**：01 → 02，约 45 分钟。

## 一键核验

```bash
uv run python -m scenarios.d10_extras
```

测试：`uv run pytest tests/test_d10_gold.py`。

## 概念地图

| 术语 | 英文 | 主文 | 进阶 |
|---|---|---|---|
| 实际利率、盈亏平衡通胀 | Real Yield / Breakeven | M1 | — |
| 机会成本 | Opportunity Cost | M1 | 02 |
| 水平相关、变化相关 | Correlation of Levels / Changes | M3 | — |
| 事件检验 | Event Study | M4 | [D14](../day14.md#m2) |
| 边际买家 | Marginal Buyer | M5 | 01 |
| 期货升水 | Contango | — | 02 |
| 未分配账户 | Unallocated Account | — | 02 |

## 扩展资源（每周只挑 1–2 个）

图例：✅ = 2026-12-24 打开确认；⚠️ = 未逐条核实。

| 优先级 | 资源 | 为什么推荐 | 配合 |
|---|---|---|---|
| ★★★ | ✅ 世界黄金协会《[2026 年三季度需求报告](https://www.gold.org/goldhub/research/gold-demand-trends/gold-demand-trends-q3-2026)》 | 只读第一页的要点，对照主文 M5 | 01 |
| ★★☆ | ✅ 世界黄金协会《[金价归因模型 GRAM](https://www.gold.org/goldhub/tools/gold-return-attribution-model)》 | 看它把一个月的涨跌分给几类因素，剩多少说不清 | 主文 M2 |
| ★☆☆ | ✅ FRED《[DFII10](https://fred.stlouisfed.org/series/DFII10)》 | 主文唯一要盯的利率 | 主文 M1 |
