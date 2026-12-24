# D22 进阶讲义 · 选读指南

> 主文 [day22.md](../day22.md) 自成体系，只读它就能通过 D22。本目录**按需选读**。

## 你卡在哪 → 读这篇

| 你卡在 / 想知道 | 读 | 新增了什么 | 时长 |
|---|---|---|---:|
| 止损之后老是涨回来，是不是放得太近 | [01 止损之后，价格去了哪里](01-after-the-stop.md) | 和「随便哪一天」比，止损放远的代价 | 20 分钟 |

## 一键核验

```bash
uv run python -m scenarios.d22_desk
```

加 `--live` 会重算历史部分。测试：`uv run pytest tests/test_week4_scripts.py`。

## 概念地图

| 术语 | 英文 | 主文 | 进阶 |
|---|---|---|---|
| 历史盲测 | Blind Replay | M3 | — |
| 只看结果评价决定 | Resulting | M2 | 01 |
| 开仓检查清单 | Pre-trade Checklist | M1 | — |

## 扩展资源（每周只挑 1–2 个）

图例：✅ = 2026-12-24 打开确认；⚠️ = 未逐条核实。

| 优先级 | 资源 | 为什么推荐 | 配合 |
|---|---|---|---|
| ★★☆ | ⚠️ 书：Annie Duke《对赌》（Thinking in Bets） | 把决定和结果分开看，讲得最通俗 | 主文 M2 |
| ★☆☆ | ⚠️ 书：Atul Gawande《清单革命》（The Checklist Manifesto） | 熟练的人为什么也需要清单 | 主文 M1 |
