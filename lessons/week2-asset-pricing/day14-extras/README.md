# D14 进阶讲义 · 选读指南

> 主文 [day14.md](../day14.md) 自成体系，只读它就能通过 D14。本目录**按需选读**，每篇可以单独读。
> 真实数据 2026-12-24 拉取，到 2026-12-18。

## 你卡在哪 → 读这篇

| 你卡在 / 想知道 | 读 | 新增了什么 | 时长 |
|---|---|---|---:|
| 为什么要记「试了几种问法」 | [01 多重检验](01-multiple-testing.md) | 20 条假的假设，会有几条过关 | 20 分钟 |
| 评分表的阈值是拍脑袋的吗 | [02 评分表有多脆](02-scorecard-sensitivity.md) | 改阈值、拿掉一个维度，多少周会换档 | 20 分钟 |

**周末通读**：01 → 02，约 40 分钟。

## 一键核验

```bash
uv run python -m scenarios.d14_extras
```

重算评分表历史（要联网）：

```bash
uv run python -m scenarios.d14_scorecard --history
```

测试：`uv run pytest tests/test_d14_scorecard.py`。

## 概念地图

| 术语 | 英文 | 主文 | 进阶 |
|---|---|---|---|
| 布里尔分数 | Brier Score | M1、[D07 M4](../../week1-money-plumbing/day07.md#m4) | — |
| 事件检验 | Event Study | M2、[D10 M4](../day10.md#m4) | 01 |
| 多重检验 | Multiple Testing | M2 | 01 |
| 样本外 | Out of Sample | — | 01、D19 |
| 首次申请失业金、核心 CPI | Initial Claims / Core CPI | M3 | — |
| 敏感度分析 | Sensitivity Analysis | — | 02 |

## 扩展资源（每周只挑 1–2 个）

图例：✅ = 2026-12-24 打开确认；⚠️ = 未逐条核实。

| 优先级 | 资源 | 为什么推荐 | 配合 |
|---|---|---|---|
| ★★☆ | ✅ xkcd《[Significant](https://xkcd.com/882/)》 | 一页漫画讲完多重检验 | 01 |
| ★★☆ | ⚠️ FRED《[ICSA](https://fred.stlouisfed.org/series/ICSA)》 | 评分表增长维度的原始数据 | 主文 M3 |
| ★☆☆ | ⚠️ Tetlock《超预测》（Superforecasting） | 怎样从基础概率出发，一点点修正 | 主文 M1、M4 |
