# D13 进阶讲义 · 选读指南

> 主文 [day13.md](../day13.md) 自成体系，只读它就能通过 D13。本目录**按需选读**，每篇可以单独读。
> 真实数据 2026-12-24 拉取，到 2026-12-18。

## 你卡在哪 → 读这篇

| 你卡在 / 想知道 | 读 | 新增了什么 | 时长 |
|---|---|---|---:|
| 相关系数变了，是真的变了还是杂音 | [01 相关系数有多不准](01-estimation-error.md) | 用已知答案的模拟量出误差 | 20 分钟 |
| 债券还能不能给股票当保险 | [02 股债相关为什么翻正](02-stock-bond.md) | 大跌周里 TLT 上涨比例从 84% 到 44% | 25 分钟 |

**周末通读**：01 → 02，约 45 分钟。

## 一键核验

```bash
uv run python -m scenarios.d13_extras
```

```bash
uv run python -m scenarios.d13_real_cases
```

测试：`uv run pytest tests/test_d13_portfolio.py`。

## 概念地图

| 术语 | 英文 | 主文 | 进阶 |
|---|---|---|---|
| 相关系数、滚动相关 | Correlation / Rolling Correlation | M1 | 01 |
| R | Risk Unit | M2 | — |
| 等效独立押注数 | Effective Number of Bets | M2 | — |
| 风险贡献 | Risk Contribution | M5 | — |
| 估计误差、置信区间 | Estimation Error / Confidence Interval | — | 01 |
| 60/40 组合 | 60/40 Portfolio | — | 02 |

## 扩展资源（每周只挑 1–2 个）

图例：✅ = 2026-12-24 打开确认；⚠️ = 未逐条核实。

| 优先级 | 资源 | 为什么推荐 | 配合 |
|---|---|---|---|
| ★★☆ | ⚠️ Howard Marks《周期》（Mastering the Market Cycle） | 讲怎样带着「不知道」谈周期，和 M4 的态度一致 | 主文 M4 |
| ★☆☆ | ⚠️ Portfolio Visualizer 的相关性工具 | 自己换几只基金看滚动相关，免费版功能有限 | 主文 M1 |
