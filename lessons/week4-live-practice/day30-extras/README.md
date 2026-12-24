# D30 进阶讲义 · 选读指南

> 主文 [day30.md](../day30.md) 自成体系，只读它就能通过 D30。本目录**按需选读**。

## 你卡在哪 → 读这篇

| 你卡在 / 想知道 | 读 | 新增了什么 | 时长 |
|---|---|---|---:|
| 候选攒多了，怎么像管代码一样管 | [01 把计划当代码管](01-plan-as-code.md) | 候选清单的格式、半年一次的评审、什么时候停用 | 20 分钟 |

## 一键核验

```bash
uv run python -m scenarios.d30_rule_change
```

加 `--live` 会重算长历史部分。测试：`uv run pytest tests/test_week4_scripts.py`。

## 概念地图

| 术语 | 英文 | 主文 | 进阶 |
|---|---|---|---|
| 过拟合 | Overfitting | M2 | — |
| 去掉一场再看 | Leave-one-out | M2 | 01 |
| 冻结 | Freeze | M3 | 01 |

## 扩展资源（只选一个方向）

图例：✅ = 2026-12-24 打开确认；⚠️ = 未逐条核实。

| 方向 | 资源 | 为什么推荐 |
|---|---|---|
| 期权基础 | ⚠️ Options Industry Council 的[免费课程](https://www.optionseducation.org/) | 从买入看跌期权当保险开始；先不碰卖方 |
| 更严格的回测 | ⚠️ 书：Ernest Chan《量化交易》（Quantitative Trading） | 讲检验流程，比讲策略多 |
| 货币管道 | ⚠️ Perry Mehrling《Economics of Money and Banking》公开课 | 第 1 周的完整版 |
| 货币管道 | ⚠️ 书：Joseph Wang《Central Banking 101》 | 前美联储交易员写的，短 |
