# D21 进阶讲义 · 选读指南

> 主文 [day21.md](../day21.md) 自成体系，只读它就能通过 D21。本目录**按需选读**，每篇可以单独读。

## 你卡在哪 → 读这篇

| 你卡在 / 想知道 | 读 | 新增了什么 | 时长 |
|---|---|---|---:|
| 规则总有漏洞，怎么系统地找 | [01 给计划做边界测试](01-edge-cases.md) | 八种边界情形，逐条问「计划怎么说」 | 20 分钟 |
| 我亏了之后会不会变急 | [02 用日志检验自己](02-test-yourself.md) | 事先写好的自我检验，和它需要的笔数 | 20 分钟 |

**周末通读**：01 → 02，约 40 分钟。

## 一键核验

```bash
uv run python -m scenarios.d21_stress
```

加 `--live` 会重跑历史部分。测试：`uv run pytest tests/test_d21_stress.py`。

## 概念地图

| 术语 | 英文 | 主文 | 进阶 |
|---|---|---|---|
| 熔断、停手规则 | Circuit Breaker | M3 | 02 |
| 账户 R | Account R | M3 | — |
| 边界测试 | Edge-case Test | — | 01 |
| 急着回本 | Revenge Trading / Tilt | M3 | 02 |

## 扩展资源（每周只挑 1–2 个）

图例：✅ = 2026-12-24 打开确认；⚠️ = 未逐条核实。

| 优先级 | 资源 | 为什么推荐 | 配合 |
|---|---|---|---|
| ★★☆ | ⚠️ 书：Atul Gawande《清单革命》（The Checklist Manifesto） | 为什么熟练的人也需要清单 | 主文 M1 |
| ★☆☆ | ⚠️ Barber 与 Odean《[Trading Is Hazardous to Your Wealth](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=219228)》 | 散户换手越高、净收益越差的经典研究；读摘要 | 02 |
