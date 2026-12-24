# D08 进阶讲义 · 选读指南

> 主文 [day08.md](../day08.md) 自成体系，只读它就能通过 D08。本目录**按需选读**：每篇开头有 1 分钟前情提要，可以单独读。
> 数字由 `scenarios/d08_extras.py` 给出；真实数据来自 FRED 和 Damodaran，2026-12-24 拉取。

## 你卡在哪 → 读这篇

| 你卡在 / 想知道 | 读 | 新增了什么 | 时长 |
|---|---|---|---:|
| 「收益率曲线倒挂」是什么，倒挂之后怎么办 | [01 收益率曲线](01-yield-curve.md) | 五次灵验、一次至今没有；解除倒挂的两种方式 | 25 分钟 |
| ERP 为什么每家不一样；PE 高了是不是该躲开 | [02 ERP 与估值的预测力](02-erp-and-valuation.md) | 估值对 1 年几乎没用，对 10 年有用但样本少 | 25 分钟 |

**周末通读**：01 → 02，约 50 分钟。

## 一键核验

```bash
uv run python -m scenarios.d08_extras
```

测试：`uv run pytest tests/test_d08_equity_value.py`。

## 概念地图

| 术语 | 英文 | 主文 | 进阶 |
|---|---|---|---|
| 利润表、净利润 | Income Statement / Net Income | M1 | — |
| 每股盈利、市盈率、盈利收益率 | EPS / PE / Earnings Yield | M1 | 02 |
| 永续增长公式 | Gordon Growth Model | M2 | — |
| 无风险利率、股权风险溢价 | Risk-Free Rate / ERP | M3 | 02 |
| 现金流久期 | Cash-Flow Duration | M5 | — |
| 隐含增长 | Implied Growth | M6 | 02 |
| 收益率曲线、倒挂 | Yield Curve / Inversion | — | 01 |
| 期限溢价 | Term Premium | [D02 M2](../../week1-money-plumbing/day02.md#m2) | 01 |

## 扩展资源（每周只挑 1–2 个）

图例：✅ = 2026-12-24 打开确认；⚠️ = 未逐条核实。

| 优先级 | 资源 | 为什么推荐 | 配合 |
|---|---|---|---|
| ★★★ | ✅ Damodaran《[Implied ERP by year](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/histimpl.html)》 | 主文 2008、2022 年的数字就来自这张表，1960 年起 | 02 |
| ★★☆ | ✅ FRED《[10 年期减 2 年期](https://fred.stlouisfed.org/series/T10Y2Y)》 | 灰色竖条就是衰退，一眼看全 | 01 |
| ★☆☆ | ⚠️ Damodaran 的 YouTube 频道（`@AswathDamodaranonValuation`） | 估值课里讲 ERP 的几讲 | 02 |
