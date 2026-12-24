# D18 进阶讲义 · 选读指南

> 主文 [day18.md](../day18.md) 自成体系，只读它就能通过 D18。本目录**按需选读**，每篇可以单独读。
> 真实数据 2026-12-24 拉取，截到 2026-12-18。

## 你卡在哪 → 读这篇

| 你卡在 / 想知道 | 读 | 新增了什么 | 时长 |
|---|---|---|---:|
| 为什么不下重一点 | [01 估错一点，凯利会怎样](01-kelly.md) | 胜率估高 5 个点的后果 | 20 分钟 |
| 先开的占便宜，能不能更公平 | [02 预算怎么分给三笔](02-fair-split.md) | 三种分法各自的代价 | 20 分钟 |

**周末通读**：01 → 02，约 40 分钟。

## 一键核验

```bash
uv run python -m scenarios.d18_sizing
uv run python -m scenarios.d18_real_cases
```

第二条加 `--live` 会重算。测试：`uv run pytest tests/test_d18_sizing.py`。

## 概念地图

| 术语 | 英文 | 主文 | 进阶 |
|---|---|---|---|
| 1R、单笔风险 | Risk Unit | M1 | — |
| 平均真实波幅 | ATR | M2 | — |
| 相关性折算 | Correlation Haircut | M3、M4 | 02 |
| 凯利公式 | Kelly Criterion | — | 01 |

## 扩展资源（每周只挑 1–2 个）

图例：✅ = 2026-12-24 打开确认；⚠️ = 未逐条核实。

| 优先级 | 资源 | 为什么推荐 | 配合 |
|---|---|---|---|
| ★★☆ | ⚠️ 书：Van Tharp《Trade Your Way to Financial Freedom》 | R 倍数和仓位的通俗讲法；书里的收益案例不要当证据 | 主文 M1 |
| ★☆☆ | ⚠️ Ed Thorp《[The Kelly Criterion in Blackjack, Sports Betting and the Stock Market](https://www.eecs.harvard.edu/cs286r/courses/fall12/papers/Thorpe_KellyCriterion2007.pdf)》 | 凯利公式的原始应用者怎么谈它的风险 | 01 |
