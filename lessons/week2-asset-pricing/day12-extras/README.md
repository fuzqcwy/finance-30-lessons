# D12 进阶讲义 · 选读指南

> 主文 [day12.md](../day12.md) 自成体系，只读它就能通过 D12。本目录**按需选读**，每篇可以单独读。
> 真实数据 2026-12-24 拉取。

## 你卡在哪 → 读这篇

| 你卡在 / 想知道 | 读 | 新增了什么 | 时长 |
|---|---|---|---:|
| 新闻里的「投机持仓」怎么看 | [01 读懂期货持仓报告](01-cot-report.md) | 谁在表里、晚几天、三个误读 | 20 分钟 |
| 「市场押注降息」是谁算的 | [02 从价格倒推降息概率](02-rate-probability.md) | 一条减法，和它不等于真实概率的原因 | 25 分钟 |

**周末通读**：02 → 01，约 45 分钟。

## 一键核验

```bash
uv run python -m scenarios.d12_extras
```

测试：`uv run pytest tests/test_d12_expectations.py`。

## 概念地图

| 术语 | 英文 | 主文 | 进阶 |
|---|---|---|---|
| 已计入价格 | Priced In | M1 | 02 |
| 一致预期、抢跑预期 | Consensus / Whisper Number | M2、M5 | — |
| 拥挤 | Crowding | M4、[D06 M5](../../week1-money-plumbing/day06.md#m5) | 01 |
| 持仓报告 | COT Report | M4 | 01 |
| 联邦基金期货 | Fed Funds Futures | — | 02 |

## 扩展资源（每周只挑 1–2 个）

图例：✅ = 2026-12-24 打开确认；⚠️ = 未逐条核实。

| 优先级 | 资源 | 为什么推荐 | 配合 |
|---|---|---|---|
| ★★★ | ⚠️ CME《[FedWatch](https://www.cmegroup.com/markets/interest-rates/cme-fedwatch-tool.html)》 | 每次开会前看一眼概率，抄进检查卡第 ③ 行 | 02 |
| ★★☆ | ✅ CFTC《[持仓报告](https://www.cftc.gov/MarketReports/CommitmentsofTraders/index.htm)》 | 一手数据，每周五公布 | 01 |
| ★☆☆ | ⚠️ 美国劳工统计局《[发布日历](https://www.bls.gov/schedule/)》 | CPI、非农的准确时间 | 主文 M6 |
