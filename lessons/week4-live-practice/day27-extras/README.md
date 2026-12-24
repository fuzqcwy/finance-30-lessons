# D27 进阶讲义 · 选读指南

> 主文 [day27.md](../day27.md) 自成体系，只读它就能通过 D27。本目录**按需选读**。

## 你卡在哪 → 读这篇

| 你卡在 / 想知道 | 读 | 新增了什么 | 时长 |
|---|---|---|---:|
| 数据晚了、改了、断了怎么办 | [01 数据会迟到，也会改口](01-late-and-revised-data.md) | 公布时间、修订值，和它们怎样让回测偷看 | 20 分钟 |

## 一键核验

```bash
uv run python -m scenarios.d27_weekly
uv run python -m scenarios.d14_scorecard --live
```

测试：`uv run pytest tests/test_week4_scripts.py tests/test_d14_scorecard.py`。

## 概念地图

| 术语 | 英文 | 主文 | 进阶 |
|---|---|---|---|
| 布里尔分数 | Brier Score | M2 | — |
| 基础概率 | Base Rate | M3 | — |
| 修订值 | Revised Data | — | 01 |
| 当时版本的数据 | Vintage Data | — | 01 |

## 扩展资源（每周只挑 1–2 个）

图例：✅ = 2026-12-24 打开确认；⚠️ = 未逐条核实。

| 优先级 | 资源 | 为什么推荐 | 配合 |
|---|---|---|---|
| ★★☆ | ✅ [FRED 发布日历](https://fred.stlouisfed.org/releases/calendar) | 看一项数据哪天公布 | 主文 M4 |
| ★☆☆ | ⚠️ 书：Philip Tetlock 与 Dan Gardner《超预测》（Superforecasting） | 预测做得好的人怎么用基础概率 | 主文 M3 |
