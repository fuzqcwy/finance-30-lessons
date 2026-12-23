# D04 进阶讲义 · 选读指南

> 主文 [day04.md](../day04.md) 自成体系，只读它就能通过 D04。本目录是**按需选读**的进阶讲义：每篇开头有 1 分钟前情提要，可以单独读。
> 数字由 `scenarios/d04_extras.py`、`d04_forward_not_forecast.py`、`d04_hedge_choices.py` 确定性生成（示例数字）；真实数据来自 FRED，2026-12-23 拉取；美元到资产价格的传导一律是待检验假设（D14）。

## 你卡在哪 → 读这篇

| 你卡在 / 想知道 | 读 | 新增了什么 | 时长 |
|---|---|---|---:|
| 没有直接报价的货币对怎么算；换汇时被收了多少钱；为什么 2022 年「美元涨了多少」有三个答案 | [01 汇率报价进阶](01-reading-fx-quotes.md) | 交叉汇率；买卖价差；DXY vs 广义美元指数（2022 真实对比）；CNY vs CNH | 30 分钟 |
| 不同期限的远期点、天数惯例；报价偏低怎么套利；UIP 为什么失灵 | [02 无套利与 CIP 进阶](02-no-arbitrage-and-cip.md) | 远期曲线；ACT/360 vs ACT/365；双向套利；CIP vs UIP（D06 预告） | 30 分钟 |
| 不想付期权费怎么办；远期合约中途值多少钱、怎么进表；NDF | [03 对冲工具与表外进阶](03-hedging-tools-and-off-balance-sheet.md) | 零成本领子（上限 7.2299）；部分对冲；期中公允价值；2022-10 出口商账面 −798.5 万 | 35 分钟 |
| 对练后想检验自己 | [04 综合自测与交易连接](04-self-test-and-trading-links.md) | 预测表、8 道误区、3 条新闻话术、持仓汇率审计、假设表、费曼检验 | 40 分钟 |

## 两条路径

- **周末两段通读（约 2 小时 15 分钟）**：上半场读 01 → 02（约 60 分钟，中间休息）；下半场读 03（35 分钟），隔一晚做 04（40 分钟）。
- **按子技能跳读**：对照日志里的 S1–S6 评分，只补低于 4 分的：S1 → 01；S2–S3 → 02；S4–S5 → 03；S6 → 04 第 3–5 节。

## 一键核验本目录全部数字

```bash
uv run python -m scenarios.d04_extras
```

主文用到的场景：`d04_exporter_forward`（主线账表）、`d04_forward_not_forecast`（利率组合、套利、真实反例）、`d04_hedge_choices`（三种方案与期权费）、`d04_my_fx_exposure`（对冲 vs 不对冲的日本 ETF、2024 年美元与黄金）。

## 扩展资源（每周只挑 1–2 个）

图例：✅ = 2026-12-23 打开确认；⚠️ = 未逐条核实。

| 优先级 | 资源 | 为什么推荐 | 配合 |
|---|---|---|---|
| ★★★ | ✅ BIS 季报《[Covered interest parity lost: understanding the cross-currency basis](https://www.bis.org/publ/qtrpdf/r_qt1609e.htm)》（2016-09） | 开头把 CIP 讲成「接近物理定律」，再解释它为什么在 2008 年后失灵，D05 还会用 | 02 |
| ★★☆ | ✅ Du, Tepper, Verdelhan《[Deviations from Covered Interest Rate Parity](https://conference.nber.org/confer/2016/SI2016/IFM/Du_Tepper_Verdelhan.pdf)》 | CIP 偏离的经典实证论文，只读引言 | 02 |
| ★★☆ | ⚠️ John Hull《Options, Futures, and Other Derivatives》远期定价与期权基础章节 | 衍生品标准教材，当工具书查 | 02、03 |
