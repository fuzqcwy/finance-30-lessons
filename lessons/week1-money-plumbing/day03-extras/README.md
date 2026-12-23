# D03 进阶讲义 · 选读指南

> 主文 [day03.md](../day03.md) 自成体系，只读它就能通过 D03。本目录是**按需选读**的进阶讲义：每篇开头有 1 分钟前情提要，可以单独读。
> 账本数字由 `scenarios/d03_extras.py` 确定性生成（示例数字）；真实数据来自 FRED（美联储 H.4.1 周三时点值），2026-12-23 拉取；宏观到价格的传导一律是待检验假设（D14）。

## 你卡在哪 → 读这篇

| 你卡在 / 想知道 | 读 | 新增了什么 | 时长 |
|---|---|---|---:|
| 「债务上限」新闻看不懂；为什么同样重建 TGA，2025 年比 2023 年疼得多；短债和长债有什么不同 | [01 财政部与 TGA 进阶](01-treasury-and-tga.md) | 债务上限两阶段账本；2023 vs 2025 真实对比；国库券 vs 附息债的准备金与 DV01 | 30 分钟 |
| 主文 M4 里「其他（倒推）」是什么；美联储为什么停止 QT | [02 美联储资产负债表进阶](02-reading-the-fed-balance-sheet.md) | 美联储亏损（递延资产约 2,400 亿）为什么增加准备金；SRF；2025-10 回购信号 | 30 分钟 |
| 货基为什么从 ON RRP 撤钱；2019-09 回购危机；为什么美债也会被甩卖 | [03 利率走廊与回购危机](03-nbfi-and-repo-market.md) | 利率走廊（[#corridor](03-nbfi-and-repo-market.md#corridor)）；2019-09 完整数据（[#sofr-2019](03-nbfi-and-repo-market.md#sofr-2019)）；折扣率螺旋公式；2020-03 | 35 分钟 |
| 对练后想检验自己 | [04 综合自测与交易连接](04-self-test-and-trading-links.md) | 主线预测表、2025 真实对账、8 道误区、3 条新闻话术、持仓审计清单、假设表、费曼检验 | 40 分钟 |

## 两条路径

- **周末两段通读（约 2 小时 15 分钟）**：上半场读 01 → 02（约 60 分钟，中间休息）；下半场读 03（35 分钟），隔一晚做 04（40 分钟）。
- **按子技能跳读**：对照日志里的 S1–S6 评分，只补低于 4 分的：S1–S2 → 01；S3–S4 → 02；S2、S5 → 03；S6 → 04 第 4–6 节。

## 一键核验本目录全部账本数字

```bash
uv run python -m scenarios.d03_extras
```

主文用到的场景：`d03_fed_plumbing`（主线 4 笔）、`d03_who_buys_bills`（M2 平行宇宙）、`d03_qt_rolloff`（M3 QT 两步）、`d01_fed_h41`（M4 真实数据，D01 维护）。

## 扩展资源（每周只挑 1–2 个）

图例：✅ = 2026-12-23 打开确认。

| 优先级 | 资源 | 为什么推荐 | 配合 |
|---|---|---|---|
| ★★★ | ✅ Joseph Wang《Central Banking 101》 | 前纽约联储交易员写的管道实务入门，TGA、RRP、QT 讲得最通俗 | 01、02 |
| ★★★ | ✅ 美联储 FEDS Note《[What Happened in Money Markets in September 2019?](https://www.federalreserve.gov/econres/notes/feds-notes/what-happened-in-money-markets-in-september-2019-20200227.html)》 | 一个案例同时用到 TGA、准备金、回购 | 03 |
| ★★☆ | ✅ 美联储 [H.4.1](https://www.federalreserve.gov/releases/h41/)（每周四更新） | 从今天起每周看一次，D07 宏观状态表会用到 | 02、04 |
| ★★☆ | ✅ 纽约联储 Liberty Street《[The Global Dash for Cash in March 2020](https://libertystreeteconomics.newyorkfed.org/2022/07/the-global-dash-for-cash-in-march-2020/)》 | 「最安全的美债也被抛售」是怎么发生的 | 03 |
