# D5 · 非银与美联储管道：TGA、RRP、准备金、基差交易

> 时长 75–90 分钟 · 产出 `journal/daily/D05.md`

## 今天要回答的问题
1. 财政部发债、财政支出、货基进出 RRP，各自如何改变银行准备金？
2. 非银（货基、对冲基金、保险、养老金）在美元体系里扮演什么角色？
3. 为什么非银的规模已经超过银行（FSB：298.1 万亿美元，52.5%）？这意味着什么风险？

## 步骤
| 时间 | 做什么 |
|---|---|
| 5′ | 复习闪卡。 |
| 25′ | 用"场景 4"和 AI 角色扮演：先当货基，再当做基差交易的对冲基金。 |
| 15′ | 运行 `uv run python -m scenarios.d05_nonbank_plumbing`，核对准备金的变化路径。 |
| 20′ | **用真实数据验证**：<br>`uv run python -m tools.data RRPONTSYD`<br>`uv run python -m tools.data WTREGEN`<br>`uv run python -m tools.data WRESBAL`<br>写下最近一个月三者的变化，检查是否符合"TGA 或 RRP 涨，准备金就跌"（还有哪些其他因素？）。 |
| 15′ | **事实核查**：打开 FSB《Global Monitoring Report on Non-Bank Financial Intermediation》2026 版的公告和报告，核实 298.1 万亿、52.5%，以及"贡献银行业 26.3% 存款"的说法是否存在、口径是什么。把结论写进日志。 |
| 5′ | 闪卡。 |

## 自测
- 美联储资产不变时，TGA 增加 2,000 亿，准备金怎么变？
- 基差交易的三条腿分别是什么？哪个变量出问题会让它被迫平仓？
