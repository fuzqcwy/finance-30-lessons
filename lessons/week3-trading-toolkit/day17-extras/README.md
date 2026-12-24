# D17 进阶讲义 · 选读指南

> 主文 [day17.md](../day17.md) 自成体系，只读它就能通过 D17。本目录**按需选读**，每篇可以单独读。
> 真实数据 2026-12-24 拉取，截到 2026-12-18。

## 你卡在哪 → 读这篇

| 你卡在 / 想知道 | 读 | 新增了什么 | 时长 |
|---|---|---|---:|
| 换成 50 日、100 日均线，结论会变吗 | [01 换一把尺子](01-other-lengths.md) | 五种长度 × 三个标的，怎么看「稳不稳」 | 20 分钟 |
| 几千个样本，为什么还说「不可靠」 | [02 重叠的样本会骗人](02-overlap.md) | 误差被低估四五倍的例子 | 25 分钟 |

**周末通读**：01 → 02，约 45 分钟。

## 一键核验

```bash
uv run python -m scenarios.d17_ma_filter
```

加 `--live` 会重算。测试：`uv run pytest tests/test_d17_rules.py`。

## 概念地图

| 术语 | 英文 | 主文 | 进阶 |
|---|---|---|---|
| 200 日均线 | SMA 200 | M1 | 01 |
| 未来函数 | Look-ahead Bias | M1、[D19](../day19.md#m1) | — |
| 期望值 | Expectancy | M4 | — |
| 整块重抽 | Block Bootstrap | — | 02 |

## 扩展资源（每周只挑 1–2 个）

图例：✅ = 2026-12-24 打开确认；⚠️ = 未逐条核实。

| 优先级 | 资源 | 为什么推荐 | 配合 |
|---|---|---|---|
| ★★☆ | ⚠️ Mebane Faber《[A Quantitative Approach to Tactical Asset Allocation](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=962461)》 | 均线过滤最常被引用的论文；拿它的结论和 M5 的表对一遍 | 主文 M5 |
| ★☆☆ | ⚠️ Moskowitz 等《[Time Series Momentum](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2089463)》 | 趋势规则的学术版本，看它用了多少个市场 | 主文 M4 |
