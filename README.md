# 金融新手 → 进阶交易者 · 30 天边练边学

交易对象：**美股、黄金、BTC**。学习方法：**AI 角色扮演 + 资产负债表记账 + 真实数据验证**。

> 本课程的工作假设（是观点，不是定论，D14 用数据检验）：近几年市场的一条主线是**利率预期 + 汇率预期**。个股财报（EPS）当然重要，但指数层面的大波动常常由 30Y 美债、美日利差、日元融资成本和日本央行驱动。
> 所以第一课不从 K 线开始，而是从"钱怎么流动"开始：你扮演非美银行、出口商或有美元债的公司，让 AI 扮演对手方，**每完成一笔交易就更新所有相关方的资产负债表**。

⚠️ 本仓库是个人学习材料，**不构成投资建议**。第 4 周的实盘由你自己决定、自己下单，金额以"亏光也不影响生活"为限。

## 快速开始
```bash
uv sync                                         # 安装依赖（Python 3.12，自动下载）
uv run pytest                                   # 跑测试
uv run python -m scenarios.d01_bank_basics      # 第 1 天的记账场景
uv run python -m tools.data DGS30               # 拉 30 年期美债收益率（FRED）
uv run python -m tools.data DGS30 --start 2024-06-01 --end 2024-09-30 --plot   # 截一段历史并画图
```

## 路线
| 周 | 主题 | 入口 |
|---|---|---|
| 1 | 货币管道：用资产负债表看美元怎么流动 | [提纲](lessons/week1-money-plumbing/00-outline.md) · [角色扮演 prompt](lessons/week1-money-plumbing/roleplay-prompts.md) |
| 2 | 资产定价：美股、黄金、BTC 分别对什么敏感 | [第 2 周](lessons/week2-asset-pricing.md) |
| 3 | 交易工具箱：品种、成本、仓位、回测 → 《交易计划 v1》 | [第 3 周](lessons/week3-trading-toolkit.md) |
| 4 | 小额实盘 + 复盘 | [第 4 周](lessons/week4-live-practice.md) |

完整的 30 天表：[roadmap/30-day-plan.md](roadmap/30-day-plan.md) · 资源清单：[roadmap/resources.md](roadmap/resources.md) · 术语：[glossary.md](glossary.md)

## 每天怎么学（1–1.5 小时）
1. **预测**：先写下自己对今天问题的答案。
2. **角色扮演**：把总规则和场景发给 AI，自己做决策，让 AI 每步画出资产负债表。
3. **复算**：运行 `scenarios/` 脚本，或用 `tools/ledger.py` 自己记账，**找出 AI 或自己的错账**。
4. **验证**：用 `tools/data.py` 拉真实数据，检查结论在现实里是否成立。
5. **复述 + 闪卡**：用 5 句话讲给外行听，写 3 张闪卡。日志模板见 [journal/daily/TEMPLATE.md](journal/daily/TEMPLATE.md)。

每周日：更新宏观仪表盘，给 [预测日志](journal/predictions.md) 打分并写新预测。

## 目录
```
roadmap/      30 天计划、资源清单
lessons/      每周课程（第 1 周已展开；第 2–4 周进入时再展开）
scenarios/    第 1 周角色扮演的可重放记账脚本（d01–d06）
tools/        ledger.py 多主体复式记账 · fx.py 远期/对冲/套息 · data.py FRED/yfinance 拉数与画图
notebooks/    探索与画图
journal/      每日日志、预测日志、交易记录（trades.csv）
tests/        工具与场景的测试
```

## 记账工具速览
```python
from tools.ledger import A, L, E, OFF, Ledger

lg = Ledger(rates={"USD": 1.0, "JPY": 1 / 150})
lg.add_entity("日资银行", base="JPY")
lg.step("借日元买美债", [A("日资银行", "美国国债", 100, "USD"),
                        L("日资银行", "日元借款", 15_000)])
lg.fx_move("JPY", 1 / 140)   # 日元升值 → 自动重估，差额记入权益"汇兑损益"
```
每次过账都会检查每个主体的"资产 = 负债 + 权益"，不平衡就报错并回滚。远期等表外项目用 `OFF(...)` 单独列出，不参与平衡校验。
