# D28 进阶讲义 · 选读指南

> 主文 [day28.md](../day28.md) 自成体系，只读它就能通过 D28。本目录**按需选读**。

## 你卡在哪 → 读这篇

| 你卡在 / 想知道 | 读 | 新增了什么 | 时长 |
|---|---|---|---:|
| 事前验尸怎么做得具体，不走形式 | [01 一次像样的事前验尸](01-pre-mortem.md) | 把原因对到条款，用历史数字估多常见 | 20 分钟 |

## 一键核验

```bash
uv run python -m tools.replay today
uv run python -m scenarios.d28_waiting
```

`d28_waiting` 加 `--live` 会重算。测试：`uv run pytest tests/test_week4_scripts.py tests/test_replay.py`。

## 概念地图

| 术语 | 英文 | 主文 | 进阶 |
|---|---|---|---|
| 事前验尸 | Pre-mortem | M3 | 01 |
| 行动偏差 | Action Bias | M1 | — |
| 漏做 | Missed Trade | M4 | — |

## 扩展资源（每周只挑 1–2 个）

图例：✅ = 2026-12-24 打开确认；⚠️ = 未逐条核实。

| 优先级 | 资源 | 为什么推荐 | 配合 |
|---|---|---|---|
| ★★☆ | ⚠️ Gary Klein《Performing a Project Premortem》（Harvard Business Review，2007） | 提出这个方法的短文，两页 | 01 |
