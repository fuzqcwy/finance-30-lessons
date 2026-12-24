# D19 进阶讲义 · 选读指南

> 主文 [day19.md](../day19.md) 自成体系，只读它就能通过 D19。本目录**按需选读**，每篇可以单独读。
> 真实数据 2026-12-24 拉取，截到 2026-12-18。

## 你卡在哪 → 读这篇

| 你卡在 / 想知道 | 读 | 新增了什么 | 时长 |
|---|---|---|---:|
| 多少年的数据才够说「真的有用」 | [01 要等多少年](01-how-long.md) | 一条好记的估算，和它带来的坏消息 | 20 分钟 |
| 不是成交价上的偷看，还有哪些 | [02 藏得更深的未来](02-hidden-lookahead.md) | 「极端」的门槛、修订过的数据、名单 | 20 分钟 |

**周末通读**：01 → 02，约 40 分钟。

## 一键核验

```bash
uv run python -m scenarios.d19_extras
uv run python -m scenarios.d19_audit
uv run python -m scenarios.d19_overfit
```

都可以加 `--live` 重算真实数据部分。测试：`uv run pytest tests/test_d19_audit.py`。

## 概念地图

| 术语 | 英文 | 主文 | 进阶 |
|---|---|---|---|
| 未来函数 | Look-ahead Bias | M1 | 02 |
| 夏普比率 | Sharpe Ratio | M1 | 01 |
| 过拟合 | Overfitting | M2 | — |
| 样本内、样本外 | In-Sample / Out-of-Sample | M3 | — |
| 幸存者偏差 | Survivorship Bias | M4 | — |
| 当时可见的数据 | Point-in-Time Data | M1 | 02 |

## 扩展资源（每周只挑 1–2 个）

图例：✅ = 2026-12-24 打开确认；⚠️ = 未逐条核实。

| 优先级 | 资源 | 为什么推荐 | 配合 |
|---|---|---|---|
| ★★★ | ⚠️ Bailey 等《[The Probability of Backtest Overfitting](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2326253)》 | 「试得越多越不可信」的正式版本；读摘要就够 | 主文 M2 |
| ★★☆ | ⚠️ 圣路易斯联储《[ALFRED](https://alfred.stlouisfed.org/)》 | 查一个经济数据当年第一次公布是多少 | 02 |
