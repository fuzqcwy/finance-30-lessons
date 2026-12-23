# D07 进阶讲义 · 选读指南

> 主文 [day07.md](../day07.md) 自成体系，只读它就能通过 D07。本目录是**按需选读**的进阶讲义，可以单独读。
> 真实数据来自 FRED，2026-12-23 拉取；分数与概率由 `scenarios/d07_forecasts.py` 算出。
> 全景图、危机对照表和 10 道总自测已移到 [第 1 周复习](../week1-review.md)。

## 你卡在哪 → 读这篇

| 你卡在 / 想知道 | 读 | 新增了什么 | 时长 |
|---|---|---|---:|
| 忘了某个术语，想知道回哪一节、跑哪个脚本 | [01 第 1 周概念索引](01-week1-map.md) | D01–D07 全部术语的查找表（工具页，不用通读） | 5 分钟 |
| 每个数据星期几、几点公布；对账的差额到底是什么 | [02 发布日历与对账残差](02-macro-dashboard-indicators.md) | 一周的发布节奏；把 197 亿的「其他」拆干净；周度数据的噪声 | 30 分钟 |
| 怎么画自己的校准曲线；写多少条才算数；四条预测为什么不算四条 | [03 校准曲线与样本量](03-forecasting-and-brier.md) | 校准表模板；「准」和「有用」的区别；相关性怎样吃掉样本量 | 30 分钟 |
| 对练后想检验自己 | [04 综合自测](04-self-test-and-trading-links.md) | 5 题预测表、8 道误区、3 条新闻排雷 | 25 分钟 |

## 两条路径

- **周末通读（约 1.5 小时）**：02 → 03，隔一晚做 04。01 只在忘了术语时查。
- **按子技能跳读**：S1、S2 低于 4 分 → 02；S3、S4、S5 低于 4 分 → 03。

## 一键核验本目录的数字

```bash
uv run python -m scenarios.d07_dashboard
```

```bash
uv run python -m scenarios.d07_forecasts
```

测试：`uv run pytest tests/test_d07_dashboard.py`。

## 概念地图

| 术语 | 英文 | 主文 | 进阶 |
|---|---|---|---|
| 宏观状态表 | Macro Dashboard | M1 | 02 |
| 发布滞后 | Release Lag | M1 | 02 |
| 残差 | Residual | M2 | 02 |
| 可证伪预测 | Falsifiable Forecast | M3 | 03 |
| 布里尔分数 | Brier Score | M4 | 03 |
| 校准 | Calibration | M4 | 03 |
| 区分力 | Discrimination | — | 03 |
| 基础概率 | Base Rate | M5 | 03 |

## 扩展资源（每周只挑 1–2 个）

图例：✅ = 2026-12-23 打开确认；⚠️ = 未逐条核实。

| 优先级 | 资源 | 为什么推荐 | 配合 |
|---|---|---|---|
| ★★★ | ✅ 美联储 [H.4.1](https://www.federalreserve.gov/releases/h41/) | 准备金、TGA、ON RRP 的源头，每周四发布 | 02 |
| ★★★ | ⚠️ Philip Tetlock、Dan Gardner《Superforecasting》（2015） | 概率预测的经典通俗读物，先读讲「超级预测者」习惯的章节 | 03 |
| ★★☆ | ✅ [Good Judgment Open](https://www.gjopen.com/) | 公开的预测练习平台；想多攒样本时用 | 03 |
