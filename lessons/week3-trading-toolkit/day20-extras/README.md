# D20 进阶讲义 · 选读指南

> 主文 [day20.md](../day20.md) 自成体系，只读它就能通过 D20。本目录**按需选读**，每篇可以单独读。
> 真实数据 2026-12-24 拉取，截到 2026-12-18。

## 你卡在哪 → 读这篇

| 你卡在 / 想知道 | 读 | 新增了什么 | 时长 |
|---|---|---|---:|
| 哪个零件在起作用，能不能改好 | [01 拆零件，和忍住不调](01-take-apart.md) | 八个版本的对照，和一次真实的诱惑 | 25 分钟 |
| 加上税会怎样 | [02 税后再比一次](02-after-tax.md) | 每年交税和最后交税差多少 | 15 分钟 |

**周末通读**：01 → 02，约 40 分钟。

## 一键核验

```bash
uv run python -m scenarios.d20_checkup
```

加 `--live` 会从头重跑全部回测（约半分钟）。单跑一个标的：

```bash
uv run python -m tools.backtest run --yf GLD --fee-bps 5 --slippage-bps 0 --tbill
```

测试：`uv run pytest tests/test_d20_checkup.py`。

## 概念地图

| 术语 | 英文 | 主文 | 进阶 |
|---|---|---|---|
| 平均仓位 | Average Exposure | M2 | — |
| 超额夏普 | Excess Sharpe Ratio | M2 | 01 |
| 最大回撤 | Max Drawdown | M2 | — |
| 消融检验 | Ablation | — | 01 |
| 递延纳税 | Tax Deferral | — | 02 |

## 扩展资源（每周只挑 1–2 个）

图例：✅ = 2026-12-24 打开确认；⚠️ = 未逐条核实。

| 优先级 | 资源 | 为什么推荐 | 配合 |
|---|---|---|---|
| ★★☆ | ✅ IRS《[Topic 409](https://www.irs.gov/taxtopics/tc409)》 | 长短期收益税率 | 02 |
| ★☆☆ | ⚠️ SPIVA《[主动基金和指数的对比报告](https://www.spglobal.com/spdji/en/research-insights/spiva/)》 | 专业人士也常输给「一直拿着」 | 主文 M2 |
