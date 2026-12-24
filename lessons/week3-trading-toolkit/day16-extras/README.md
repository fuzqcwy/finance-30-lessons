# D16 进阶讲义 · 选读指南

> 主文 [day16.md](../day16.md) 自成体系，只读它就能通过 D16。本目录**按需选读**，每篇可以单独读。
> 真实数据 2026-12-24 拉取，截到 2026-12-18。

## 你卡在哪 → 读这篇

| 你卡在 / 想知道 | 读 | 新增了什么 | 时长 |
|---|---|---|---:|
| 限价单省了价差，为什么还说有代价 | [01 没买到的那些天](01-limit-orders.md) | 逆向选择，三个标的的真实成交率 | 20 分钟 |
| 跳空防不住，那该怎么扛 | [02 跳空这件事怎么扛](02-living-with-gaps.md) | 四种办法各自的代价，一张预算表 | 20 分钟 |

**周末通读**：01 → 02，约 40 分钟。

## 一键核验

```bash
uv run python -m scenarios.d16_real_cases
```

加 `--live` 会重算（五分钟线只有最近 60 天，数字会变）。测试：`uv run pytest tests/test_d16_orders.py`。

## 概念地图

| 术语 | 英文 | 主文 | 进阶 |
|---|---|---|---|
| 订单簿、买卖价差 | Order Book / Bid-Ask Spread | M1 | — |
| 滑点 | Slippage | M1、M2 | — |
| 止损单、止损限价单 | Stop / Stop-Limit Order | M1 | — |
| 逆向选择 | Adverse Selection | — | 01 |
| 跳空 | Gap | M4 | 02 |

## 扩展资源（每周只挑 1–2 个）

图例：✅ = 2026-12-24 打开确认；⚠️ = 未逐条核实。

| 优先级 | 资源 | 为什么推荐 | 配合 |
|---|---|---|---|
| ★★★ | ✅ FINRA《[Stop Orders](https://www.finra.org/investors/insights/stop-orders-factors-consider-during-volatile-markets)》 | 止损单不保证价格的原文，很短 | 主文 M1 |
| ★★☆ | ✅ FINRA《[Extended-Hours Trading](https://www.finra.org/investors/insights/extended-hours-trading)》 | 盘前盘后、23 小时交易的风险 | 主文 M2 |
| ★☆☆ | ✅ FINRA《[Notice 26-10](https://www.finra.org/rules-guidance/notices/26-10)》 | 日内交易新规的生效与过渡日期 | 主文 M3 |
