# D23 进阶讲义 · 选读指南

> 主文 [day23.md](../day23.md) 自成体系，只读它就能通过 D23。本目录**按需选读**。
> ⚠️ **01 是复盘，走完这一场再打开。** 02 不含剧透，随时可读。

## 你卡在哪 → 读这篇

| 你卡在 / 想知道 | 读 | 新增了什么 | 时长 |
|---|---|---|---:|
| 刚才走的是哪一段，背后发生了什么 | [01 复盘](01-debrief.md)（**走完再开**） | 时间线、只改一条会怎样、常见说法对账 | 20 分钟 |
| 成绩单每个数字是怎么来的 | [02 读懂一张成绩单](02-read-the-report.md) | 单笔 R、账户 R、对照组的算法 | 15 分钟 |

## 一键核验

```bash
uv run python -m tools.replay show D23
```

复盘的数字由 `scenarios.w4_debrief` 生成（含剧透），命令写在 01 里。测试：`uv run pytest tests/test_replay.py tests/test_week4_scripts.py`。

## 概念地图

| 术语 | 英文 | 主文 | 进阶 |
|---|---|---|---|
| 单笔 R、账户 R | R-multiple / Account R | M3 | 02 |
