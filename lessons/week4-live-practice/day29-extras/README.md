# D29 进阶讲义 · 选读指南

> 主文 [day29.md](../day29.md) 自成体系，只读它就能通过 D29。本目录**按需选读**。

## 你卡在哪 → 读这篇

| 你卡在 / 想知道 | 读 | 新增了什么 | 时长 |
|---|---|---|---:|
| 到底要多少笔才够，能不能快一点 | [01 要多少笔才看得出来](01-how-many-trades.md) | 一个好记的公式，和三种「加快」的办法错在哪 | 20 分钟 |

## 一键核验

```bash
uv run python -m scenarios.d29_small_sample
uv run python -m tools.risk stats --trades journal/trades.csv
```

前者加 `--live` 会重算抽样。测试：`uv run pytest tests/test_week4_scripts.py tests/test_risk.py`。

## 概念地图

| 术语 | 英文 | 主文 | 进阶 |
|---|---|---|---|
| 误差范围 | Confidence Interval | M1 | 01 |
| 校准 | Calibration | M3 | — |
| 标准差 | Standard Deviation | — | 01 |

## 扩展资源（每周只挑 1–2 个）

图例：✅ = 2026-12-24 打开确认；⚠️ = 未逐条核实。

| 优先级 | 资源 | 为什么推荐 | 配合 |
|---|---|---|---|
| ★★☆ | ⚠️ 书：Daniel Kahneman《思考，快与慢》，「小数定律」一章 | 为什么人总是高估小样本 | 主文 M1 |
