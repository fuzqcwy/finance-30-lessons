# D06 进阶讲义 · 选读指南

> 主文 [day06.md](../day06.md) 自成体系，只读它就能通过 D06。本目录是**按需选读**的进阶讲义：每篇开头有 1 分钟前情提要，可以单独读。
> 数字由 `scenarios/d06_*.py` 确定性生成（示例数字）；真实数据来自 FRED、yfinance、日本央行和日本财务省，2026-12-23 拉取。

## 你卡在哪 → 读这篇

| 你卡在 / 想知道 | 读 | 新增了什么 | 时长 |
|---|---|---|---:|
| 强平价怎么算；券商会卖多少；永续合约的资金费率、逐仓和全仓 | [01 强平价怎么算](01-leverage-margin-liquidation.md) | 一条公式算两种账户；10 倍多单放 30 天，资金费率吃掉 9% 保证金（示例） | 30 分钟 |
| 日元套息长期到底赚不赚钱；最惨的时候有多惨 | [02 24 年套息账单](02-carry-trade-pnl.md) | 24 年里 13 年赚钱，最大回撤 −40.4%；检验「压路机前捡硬币」 | 30 分钟 |
| 螺旋什么时候自己停；75 只和 100 只基金为什么差那么多 | [03 反身性的增益](03-reflexivity-and-2024-08.md) | 增益 g 小于 1 还是大于 1；2024-08 为什么几天就停；分散投资何时失灵 | 30 分钟 |
| 对练后想检验自己 | [04 综合自测与交易连接](04-self-test-and-trading-links.md) | 6 题预测表、8 道误区、3 条新闻排雷、急跌时的检查清单 | 35 分钟 |

## 两条路径

- **周末通读（约 2 小时）**：01 → 02 → 03（90 分钟，中间休息），隔一晚做 04。
- **按子技能跳读**：对照日志里的 S1–S7 评分，只补低于 4 分的：S1、S2、S7 → 01；S3、S4 → 02；S5、S6 → 03。

## 一键核验本目录的数字

```bash
uv run python -m scenarios.d06_margin_account
```

```bash
uv run python -m scenarios.d06_real_cases
```

```bash
uv run python -m scenarios.d06_deleveraging
```

主文还用到 `d06_carry_choices`（杠杆选择）和 `d06_yen_carry_trade`（主线账表）。测试：`uv run pytest tests/test_d06_carry.py`。

## 概念地图

| 术语 | 英文 | 主文 | 进阶 |
|---|---|---|---|
| 杠杆倍数 | Leverage | M1 | 01 |
| 初始 / 维持保证金 | Initial / Maintenance Margin | M2 | 01 |
| 追加保证金、强制平仓 | Margin Call / Forced Liquidation | M2 | 01 |
| 路径依赖 | Path Dependence | M2 | 02 |
| 永续合约、资金费率 | Perpetual Futures / Funding Rate | — | 01 |
| 套息交易、融资货币 | Carry Trade / Funding Currency | M3 | 02 |
| 负偏度 | Negative Skew | — | 02 |
| 反身性、拥挤交易 | Reflexivity / Crowded Trade | M5 | 03 |
| 环路增益（工程类比） | Loop Gain | — | 03 |

## 扩展资源（每周只挑 1–2 个）

图例：✅ = 2026-12-23 打开确认；⚠️ = 未逐条核实。

| 优先级 | 资源 | 为什么推荐 | 配合 |
|---|---|---|---|
| ★★★ | ✅ BIS Bulletin No 90《[The market turbulence and carry trade unwind of August 2024](https://www.bis.org/publ/bisbull90.htm)》（2024-08-27） | 官方复盘。注意它给的 40 万亿日元（约 2,500 亿美元）是各种估计的**大致中间值**，并说明可能偏低 | 03 |
| ★★☆ | ✅ BIS 季报《[Carry off, carry on](https://www.bis.org/publ/qtrpdf/r_qt2409a.htm)》（2024-09） | 同一事件的季报版本，把各个市场放在一起看 | 02、03 |
| ★★☆ | ✅ 日本央行 [2024-07-31 货币政策声明](https://www.boj.or.jp/en/mopo/mpmdeci/state_2024/k240731a.htm) | 时间线里的一手材料 | 03 |
| ★☆☆ | ⚠️ George Soros《The Alchemy of Finance》 | 「反身性」一词的出处，偏哲学 | 03 |
